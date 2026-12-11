import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, create_autospec

from openpyxl import load_workbook

from address_processing.address_processor import AddressProcessor
from address_processing.geocoder import AddressNotFoundError
from domain.geocoded_address import GeocodedAddress
from domain.geocoded_person import GeocodedPerson
from excel_io.excel_output_writer import ExcelOutputWriter
from excel_io.excel_result_gateway import ExcelResultGateway
from services.needed_zones import NeededZones
from services.needed_zones_calculator import NeededZonesCalculator
from services.person_route_service import PersonRouteService
from transport_route.route_deciding.route_picker import RoutePicker
from transport_route.route_deciding.route_picker_expensive import MostExpensiveRoutePicker
from transport_route.route_deciding.zoned_route import ZonedRoute
from domain.person import Person
from transport_route.route_load.route import GeocodedRoute, Station
from transport_route.route_load.route_gateway import RouteGateway, RouteGatewayError
from transport_route.route_load.route_loader import GeoDestinationRoutes, RouteLoader
from zone_extraction.zone_assembler import ZoneAssembler, ZoneAssemblyError
from zone_extraction.zone_extractor import ZoneExtractor


class NeededZonesCalculatorTests(unittest.TestCase):
    def setUp(self):
        self.gateway = create_autospec(RouteGateway, instance=True)
        self.extractor = create_autospec(ZoneExtractor, instance=True)
        self.address_processor = create_autospec(AddressProcessor, instance=True)
        self.home = GeocodedAddress("Home", 47.0, 8.0)
        self.office = GeocodedAddress("Office", 47.1, 8.1)
        self.school = GeocodedAddress("School", 47.2, 8.2)
        self.addresses = {"Home": self.home, "Office": self.office, "School": self.school}
        self.address_processor.process_person.side_effect = lambda person: GeocodedPerson(
            person.name, self.addresses[person.address],
            [self.addresses[destination] for destination in person.destinations],
        )
        self.loader = RouteLoader(self.gateway)
        self.route_service = PersonRouteService(self.address_processor, self.loader)
        self.assembler = ZoneAssembler(self.extractor)

    def test_selects_zones_per_destination_including_repeated_destinations(self):
        person = Person("Person", "Home", ["Office", "School", "Office"])
        stations = [Station(str(i), 47.0, 8.0) for i in range(4)]
        routes = [
            GeocodedRoute(self.home, destination, [station])
            for destination, station in zip(
                [self.office, self.office, self.school, self.office], stations
            )
        ]
        self.gateway.get_possible_geo_routes.side_effect = [
            routes[:2], [routes[2]], [routes[3]],
        ]
        self.extractor.extract_zone.side_effect = [[110], [110, 120], [130], [140]]
        calculator = NeededZonesCalculator(self.route_service, self.assembler, MostExpensiveRoutePicker())

        result = calculator.calculate(person)

        self.assertIs(result.person, person)
        self.assertEqual(result.zone_packages, [[110, 120], [130], [140]])
        self.address_processor.process_person.assert_called_once_with(person)
        self.assertEqual(self.gateway.get_possible_geo_routes.call_args_list, [
            call(self.home, self.office), call(self.home, self.school), call(self.home, self.office),
        ])
        self.assertEqual(
            self.extractor.extract_zone.call_args_list,
            [call(station) for station in stations],
        )

    def test_uses_the_injected_picker_with_all_zoned_candidates(self):
        route_service = create_autospec(PersonRouteService, instance=True)
        assembler = create_autospec(ZoneAssembler, instance=True)
        picker = create_autospec(RoutePicker, instance=True)
        person = Person("Person", "Home", ["Office"])
        first = GeocodedRoute(self.home, self.office, [])
        second = GeocodedRoute(self.home, self.office, [Station("Alternative", 47.0, 8.0)])
        route_service.load_routes.return_value = [GeoDestinationRoutes(self.office, [first, second])]
        assembler.assemble_geocoded_zones.side_effect = [[110], [110, 120]]
        picker.pick.side_effect = lambda candidates: candidates[0]
        calculator = NeededZonesCalculator(route_service, assembler, picker)

        result = calculator.calculate(person)

        self.assertEqual(result, NeededZones(person, [[110]]))
        route_service.load_routes.assert_called_once_with(person)
        self.assertEqual(assembler.assemble_geocoded_zones.call_args_list, [
            call(first), call(second),
        ])
        picker.pick.assert_called_once_with([
            ZonedRoute(first, [110]), ZonedRoute(second, [110, 120]),
        ])

    def test_empty_destinations_return_no_zone_packages(self):
        person = Person("Person", "Home", [])
        calculator = NeededZonesCalculator(self.route_service, self.assembler, MostExpensiveRoutePicker())

        self.assertEqual(calculator.calculate(person), NeededZones(person, []))
        self.gateway.get_possible_geo_routes.assert_not_called()
        self.extractor.extract_zone.assert_not_called()

    def test_missing_routes_raise_error_identifying_destination(self):
        self.gateway.get_possible_geo_routes.return_value = []
        calculator = NeededZonesCalculator(self.route_service, self.assembler, MostExpensiveRoutePicker())

        with self.assertRaisesRegex(ValueError, "Office"):
            calculator.calculate(Person("Person", "Home", ["Office"]))

        self.extractor.extract_zone.assert_not_called()

    def test_route_loading_and_zone_assembly_errors_propagate(self):
        person = Person("Person", "Home", ["Office"])
        calculator = NeededZonesCalculator(self.route_service, self.assembler, MostExpensiveRoutePicker())
        gateway_error = RouteGatewayError("Route lookup failed")
        self.gateway.get_possible_geo_routes.side_effect = gateway_error
        with self.assertRaises(RouteGatewayError) as caught:
            calculator.calculate(person)
        self.assertIs(caught.exception, gateway_error)

        self.gateway.get_possible_geo_routes.side_effect = None
        self.gateway.get_possible_geo_routes.return_value = [GeocodedRoute(self.home, self.office, [])]
        with self.assertRaises(ZoneAssemblyError):
            calculator.calculate(person)

    def test_address_processing_error_propagates_without_route_lookup(self):
        error = AddressNotFoundError("Address lookup failed")
        self.address_processor.process_person.side_effect = error
        calculator = NeededZonesCalculator(self.route_service, self.assembler, MostExpensiveRoutePicker())

        with self.assertRaises(AddressNotFoundError) as caught:
            calculator.calculate(Person("Person", "Home", ["Office"]))

        self.assertIs(caught.exception, error)
        self.gateway.get_possible_geo_routes.assert_not_called()

    def test_selected_zones_can_be_saved_by_result_gateway(self):
        person = Person("Person", "Home", ["Office"])
        station = Station("Stop", 47.0, 8.0)
        self.gateway.get_possible_geo_routes.return_value = [
            GeocodedRoute(self.home, self.office, [station])
        ]
        self.extractor.extract_zone.return_value = [110, 120]
        calculator = NeededZonesCalculator(self.route_service, self.assembler, MostExpensiveRoutePicker())

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "output.xlsx"
            ExcelResultGateway(ExcelOutputWriter(str(path))).save_result([
                calculator.calculate(person),
            ])
            workbook = load_workbook(path, read_only=True, data_only=True)
            try:
                rows = list(workbook["Auswertung"].iter_rows(values_only=True))
            finally:
                workbook.close()
            self.assertEqual(rows[1], ("Person", "Home", "Office", "110, 120"))


if __name__ == "__main__":
    unittest.main()

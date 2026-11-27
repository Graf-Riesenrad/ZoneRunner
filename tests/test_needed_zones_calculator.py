import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, create_autospec

from openpyxl import load_workbook

from excel_io.excel_output_writer import ExcelOutputWriter
from excel_io.excel_result_gateway import ExcelResultGateway
from services.needed_zones import NeededZones
from services.needed_zones_calculator import NeededZonesCalculator
from transport_route.route_deciding.route_picker import RoutePicker
from transport_route.route_deciding.route_picker_expensive import MostExpensiveRoutePicker
from transport_route.route_deciding.zoned_route import ZonedRoute
from transport_route.route_load.person import Person
from transport_route.route_load.route import Route, Station
from transport_route.route_load.route_gateway import RouteGateway, RouteGatewayError
from transport_route.route_load.route_loader import DestinationRoutes, RouteLoader
from zone_extraction.zone_assembler import ZoneAssembler, ZoneAssemblyError
from zone_extraction.zone_extractor import ZoneExtractor


class NeededZonesCalculatorTests(unittest.TestCase):
    def setUp(self):
        self.gateway = create_autospec(RouteGateway, instance=True)
        self.extractor = create_autospec(ZoneExtractor, instance=True)
        self.loader = RouteLoader(self.gateway)
        self.assembler = ZoneAssembler(self.extractor)

    def test_selects_zones_per_destination_including_repeated_destinations(self):
        person = Person("Person", "Home", ["Office", "School", "Office"])
        stations = [Station(str(i), 47.0, 8.0) for i in range(4)]
        routes = [Route("Home", "Stop", [station]) for station in stations]
        self.gateway.get_possible_routes.side_effect = [
            routes[:2], [routes[2]], [routes[3]],
        ]
        self.extractor.extract_zone.side_effect = [[110], [110, 120], [130], [140]]
        calculator = NeededZonesCalculator(self.loader, self.assembler, MostExpensiveRoutePicker())

        result = calculator.calculate(person)

        self.assertIs(result.person, person)
        self.assertEqual(result.zone_packages, [[110, 120], [130], [140]])
        self.assertEqual(self.gateway.get_possible_routes.call_args_list, [
            call("Home", "Office"), call("Home", "School"), call("Home", "Office"),
        ])
        self.assertEqual(
            self.extractor.extract_zone.call_args_list,
            [call(station) for station in stations],
        )

    def test_uses_the_injected_picker_with_all_zoned_candidates(self):
        loader = create_autospec(RouteLoader, instance=True)
        assembler = create_autospec(ZoneAssembler, instance=True)
        picker = create_autospec(RoutePicker, instance=True)
        person = Person("Person", "Home", ["Office"])
        first = Route("A", "B", [])
        second = Route("A", "C", [])
        loader.load_routes.return_value = [DestinationRoutes("Office", [first, second])]
        assembler.assemble_zones.side_effect = [[110], [110, 120]]
        picker.pick.side_effect = lambda candidates: candidates[0]
        calculator = NeededZonesCalculator(loader, assembler, picker)

        result = calculator.calculate(person)

        self.assertEqual(result, NeededZones(person, [[110]]))
        picker.pick.assert_called_once_with([
            ZonedRoute(first, [110]), ZonedRoute(second, [110, 120]),
        ])

    def test_empty_destinations_return_no_zone_packages(self):
        person = Person("Person", "Home", [])
        calculator = NeededZonesCalculator(self.loader, self.assembler, MostExpensiveRoutePicker())

        self.assertEqual(calculator.calculate(person), NeededZones(person, []))
        self.gateway.get_possible_routes.assert_not_called()
        self.extractor.extract_zone.assert_not_called()

    def test_missing_routes_raise_error_identifying_destination(self):
        self.gateway.get_possible_routes.return_value = []
        calculator = NeededZonesCalculator(self.loader, self.assembler, MostExpensiveRoutePicker())

        with self.assertRaisesRegex(ValueError, "Office"):
            calculator.calculate(Person("Person", "Home", ["Office"]))

        self.extractor.extract_zone.assert_not_called()

    def test_route_loading_and_zone_assembly_errors_propagate(self):
        person = Person("Person", "Home", ["Office"])
        calculator = NeededZonesCalculator(self.loader, self.assembler, MostExpensiveRoutePicker())
        gateway_error = RouteGatewayError("Route lookup failed")
        self.gateway.get_possible_routes.side_effect = gateway_error
        with self.assertRaises(RouteGatewayError) as caught:
            calculator.calculate(person)
        self.assertIs(caught.exception, gateway_error)

        self.gateway.get_possible_routes.side_effect = None
        self.gateway.get_possible_routes.return_value = [Route("A", "B", [])]
        with self.assertRaises(ZoneAssemblyError):
            calculator.calculate(person)

    def test_selected_zones_can_be_saved_by_result_gateway(self):
        person = Person("Person", "Home", ["Office"])
        station = Station("Stop", 47.0, 8.0)
        self.gateway.get_possible_routes.return_value = [Route("A", "B", [station])]
        self.extractor.extract_zone.return_value = [110, 120]
        calculator = NeededZonesCalculator(self.loader, self.assembler, MostExpensiveRoutePicker())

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

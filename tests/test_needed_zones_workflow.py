import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, create_autospec

from openpyxl import load_workbook

from address_processing.address_decider import AddressDecider
from address_processing.address_processor import AddressProcessor
from address_processing.geocoder import Geocoder
from domain.geocoded_address import GeocodedAddress
from excel_io.excel_output_writer import ExcelOutputWriter
from excel_io.excel_result_gateway import ExcelResultGateway
from services.input_reader import InputReader
from services.needed_zones import NeededZones
from services.needed_zones_calculator import NeededZonesCalculator
from services.needes_zones_workfloy import NeededZonesWorkflow
from services.person_route_service import PersonRouteService
from services.result_gateway import ResultGateway
from transport_route.route_deciding.route_picker_expensive import MostExpensiveRoutePicker
from domain.person import Person
from transport_route.route_load.route import GeocodedRoute, Station
from transport_route.route_load.route_gateway import RouteGateway
from transport_route.route_load.route_loader import RouteLoader
from zone_extraction.zone_assembler import ZoneAssembler
from zone_extraction.zone_extractor import ZoneExtractor


class NeededZonesWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.reader = create_autospec(InputReader, instance=True)
        self.gateway = create_autospec(ResultGateway, instance=True)
        self.calculator = create_autospec(NeededZonesCalculator, instance=True)
        self.workflow = NeededZonesWorkflow(self.reader, self.gateway, self.calculator)

    def test_reads_calculates_in_order_and_saves_once(self):
        people = [Person("Alice", "A", ["X"]), Person("Bob", "B", ["Y"])]
        results = [NeededZones(people[0], [[110]]), NeededZones(people[1], [[120]])]
        self.reader.read_input.return_value = people
        self.calculator.calculate.side_effect = results

        self.assertIsNone(self.workflow.run())

        self.reader.read_input.assert_called_once_with()
        self.assertEqual(self.calculator.calculate.call_args_list, [
            call(people[0]), call(people[1]),
        ])
        self.gateway.save_result.assert_called_once_with(results)

    def test_empty_input_is_passed_to_the_result_gateway(self):
        self.reader.read_input.return_value = []

        self.workflow.run()

        self.calculator.calculate.assert_not_called()
        self.gateway.save_result.assert_called_once_with([])

    def test_reader_failure_propagates_without_calculating_or_saving(self):
        error = ValueError("Invalid input")
        self.reader.read_input.side_effect = error

        with self.assertRaises(ValueError) as caught:
            self.workflow.run()

        self.assertIs(caught.exception, error)
        self.calculator.calculate.assert_not_called()
        self.gateway.save_result.assert_not_called()

    def test_calculation_failure_propagates_without_saving_partial_results(self):
        people = [Person("Alice", "A", ["X"]), Person("Bob", "B", ["Y"])]
        self.reader.read_input.return_value = people
        error = ValueError("No routes")
        self.calculator.calculate.side_effect = [NeededZones(people[0], [[110]]), error]

        with self.assertRaises(ValueError) as caught:
            self.workflow.run()

        self.assertIs(caught.exception, error)
        self.gateway.save_result.assert_not_called()

    def test_result_gateway_failure_propagates(self):
        self.reader.read_input.return_value = []
        error = OSError("Cannot save")
        self.gateway.save_result.side_effect = error

        with self.assertRaises(OSError) as caught:
            self.workflow.run()

        self.assertIs(caught.exception, error)

    def test_calculated_results_are_saved_to_an_excel_workbook(self):
        person = Person("Alice", "Home", ["Office"])
        self.reader.read_input.return_value = [person]
        route_gateway = create_autospec(RouteGateway, instance=True)
        extractor = create_autospec(ZoneExtractor, instance=True)
        geocoder = create_autospec(Geocoder, instance=True)
        decider = create_autospec(AddressDecider, instance=True)
        home = GeocodedAddress("Home", 47.0, 8.0)
        office = GeocodedAddress("Office", 47.1, 8.1)
        alternative = GeocodedAddress("Alternative home", 47.3, 8.3)
        geocoder.search.side_effect = [[alternative, home], [office]]
        decider.decide.return_value = home
        address_processor = AddressProcessor(geocoder, decider)
        route_gateway.get_possible_geo_routes.return_value = [
            GeocodedRoute(home, office, [Station("Stop", 47.0, 8.0)]),
        ]
        extractor.extract_zone.return_value = [110, 120]
        calculator = NeededZonesCalculator(
            PersonRouteService(address_processor, RouteLoader(route_gateway)),
            ZoneAssembler(extractor),
            MostExpensiveRoutePicker(),
        )

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "output.xlsx"
            gateway = ExcelResultGateway(ExcelOutputWriter(str(path)))
            NeededZonesWorkflow(self.reader, gateway, calculator).run()
            workbook = load_workbook(path, read_only=True, data_only=True)
            try:
                rows = list(workbook["Auswertung"].iter_rows(values_only=True))
            finally:
                workbook.close()
            self.assertEqual(rows[1], ("Alice", "Home", "Office", "110, 120"))
        decider.decide.assert_called_once_with("Alice", "Home", [alternative, home])
        route_gateway.get_possible_geo_routes.assert_called_once_with(home, office)


if __name__ == "__main__":
    unittest.main()

import unittest
from pathlib import Path
from unittest.mock import DEFAULT, patch

import main


class CreateWorkflowTests(unittest.TestCase):
    def test_builds_workflow_with_concrete_components_and_given_paths(self):
        input_file = Path("input.xlsx")
        output_file = Path("output.xlsx")
        zones_file = Path("zones.gpkg")
        component_names = [
            "ExcelInputReader",
            "ExcelOutputWriter",
            "ExcelResultGateway",
            "OpendataRouteGateway",
            "RouteLoader",
            "SwisstopoAddressAdapter",
            "SwisstopoGeocoder",
            "ConsoleAddressDecider",
            "AddressProcessor",
            "PersonRouteService",
            "GpkgZoneAdapter",
            "GpkgZoneExtractor",
            "ZoneAssembler",
            "MostExpensiveRoutePicker",
            "NeededZonesCalculator",
        ]

        with patch.multiple("main", **{name: DEFAULT for name in component_names}) as mocks:
            workflow = main.create_workflow(input_file, output_file, zones_file)

        mocks["ExcelInputReader"].assert_called_once_with(str(input_file), "Eingabe")
        mocks["ExcelOutputWriter"].assert_called_once_with(str(output_file))
        mocks["ExcelResultGateway"].assert_called_once_with(
            mocks["ExcelOutputWriter"].return_value
        )
        mocks["RouteLoader"].assert_called_once_with(
            mocks["OpendataRouteGateway"].return_value
        )
        mocks["SwisstopoGeocoder"].assert_called_once_with(
            mocks["SwisstopoAddressAdapter"].return_value
        )
        mocks["AddressProcessor"].assert_called_once_with(
            mocks["SwisstopoGeocoder"].return_value,
            mocks["ConsoleAddressDecider"].return_value,
        )
        mocks["PersonRouteService"].assert_called_once_with(
            mocks["AddressProcessor"].return_value,
            mocks["RouteLoader"].return_value,
        )
        mocks["GpkgZoneAdapter"].assert_called_once_with(str(zones_file))
        mocks["GpkgZoneExtractor"].assert_called_once_with(
            mocks["GpkgZoneAdapter"].return_value
        )
        mocks["ZoneAssembler"].assert_called_once_with(
            mocks["GpkgZoneExtractor"].return_value
        )
        mocks["NeededZonesCalculator"].assert_called_once_with(
            mocks["PersonRouteService"].return_value,
            mocks["ZoneAssembler"].return_value,
            mocks["MostExpensiveRoutePicker"].return_value,
        )
        self.assertIs(workflow.input_reader, mocks["ExcelInputReader"].return_value)
        self.assertIs(workflow.result_gateway, mocks["ExcelResultGateway"].return_value)
        self.assertIs(
            workflow.zones_calc, mocks["NeededZonesCalculator"].return_value
        )


if __name__ == "__main__":
    unittest.main()

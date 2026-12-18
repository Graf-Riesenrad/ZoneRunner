import builtins
import io
import runpy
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


class ConsoleEntryPointTests(unittest.TestCase):
    def test_success_reports_completion_and_waits(self):
        with (
            patch("gpkg_zone_extraction.gpkg_zone_adapter.GpkgZoneAdapter"),
            patch("services.needes_zones_workfloy.NeededZonesWorkflow.run") as run,
            patch("builtins.input") as wait,
            patch("sys.stdout", new_callable=io.StringIO) as output,
        ):
            runpy.run_path(main.__file__, run_name="__main__")

        run.assert_called_once_with()
        self.assertIn("Finished successfully.", output.getvalue())
        wait.assert_called_once_with("Press Enter to exit...")

    def test_workflow_failure_reports_error_waits_and_exits_with_failure(self):
        with (
            patch("gpkg_zone_extraction.gpkg_zone_adapter.GpkgZoneAdapter"),
            patch(
                "services.needes_zones_workfloy.NeededZonesWorkflow.run",
                side_effect=RuntimeError("workflow failed"),
            ),
            patch("builtins.input") as wait,
            patch("sys.stdout", new_callable=io.StringIO) as output,
            self.assertRaises(SystemExit) as exit_error,
        ):
            runpy.run_path(main.__file__, run_name="__main__")

        self.assertEqual(exit_error.exception.code, 1)
        self.assertIn("RuntimeError: workflow failed", output.getvalue())
        self.assertNotIn("Finished successfully.", output.getvalue())
        wait.assert_called_once_with("Press Enter to exit...")

    def test_startup_import_failure_reports_error_and_waits(self):
        original_import = builtins.__import__

        def fail_import(name, *args, **kwargs):
            if name == "address_processing.address_processor":
                raise ImportError("startup failed")
            return original_import(name, *args, **kwargs)

        with (
            patch("builtins.__import__", side_effect=fail_import),
            patch("builtins.input") as wait,
            patch("sys.stdout", new_callable=io.StringIO) as output,
            self.assertRaises(SystemExit) as exit_error,
        ):
            runpy.run_path(main.__file__, run_name="__main__")

        self.assertEqual(exit_error.exception.code, 1)
        self.assertIn("ImportError: startup failed", output.getvalue())
        wait.assert_called_once_with("Press Enter to exit...")

    def test_wait_handles_closed_standard_input(self):
        with (
            patch("builtins.input", side_effect=EOFError),
            patch("sys.stdout", new_callable=io.StringIO),
        ):
            main.wait_for_exit()


if __name__ == "__main__":
    unittest.main()

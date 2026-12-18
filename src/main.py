from pathlib import Path


def wait_for_exit() -> None:
    try:
        input("Press Enter to exit...")
    except EOFError:
        print()


def exit_with_error(error: Exception) -> None:
    print(f"Error: {type(error).__name__}: {error}")
    wait_for_exit()
    raise SystemExit(1) from error


try:
    from address_processing.address_processor import AddressProcessor
    from api_geoadmin.swisstopo_address_adapter import SwisstopoAddressAdapter
    from api_geoadmin.swisstopo_geocoder import SwisstopoGeocoder
    from api_opendata.opendata_route_gateway import OpendataRouteGateway
    from excel_io.excel_input_reader import ExcelInputReader
    from excel_io.excel_output_writer import ExcelOutputWriter
    from excel_io.excel_result_gateway import ExcelResultGateway
    from gpkg_zone_extraction.gpkg_zone_adapter import GpkgZoneAdapter
    from gpkg_zone_extraction.gpkg_zone_extractor import GpkgZoneExtractor
    from services.needed_zones_calculator import NeededZonesCalculator
    from services.needes_zones_workfloy import NeededZonesWorkflow
    from services.person_route_service import PersonRouteService
    from transport_route.route_deciding.route_picker_expensive import (
        MostExpensiveRoutePicker,
    )
    from transport_route.route_load.route_loader import RouteLoader
    from ui.console_address_decider import ConsoleAddressDecider
    from zone_extraction.zone_assembler import ZoneAssembler
except Exception as error:
    if __name__ == "__main__":
        exit_with_error(error)
    raise


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT_FILE = PROJECT_ROOT / "Input.xlsx"
DEFAULT_OUTPUT_FILE = PROJECT_ROOT / "Output.xlsx"
DEFAULT_ZONES_FILE = PROJECT_ROOT / "gps_data" / "tarifzonen.gpkg"
INPUT_SHEET = "Eingabe"


def create_workflow(
    input_file: Path = DEFAULT_INPUT_FILE,
    output_file: Path = DEFAULT_OUTPUT_FILE,
    zones_file: Path = DEFAULT_ZONES_FILE,
) -> NeededZonesWorkflow:
    input_reader = ExcelInputReader(str(input_file), INPUT_SHEET)
    result_gateway = ExcelResultGateway(ExcelOutputWriter(str(output_file)))
    route_loader = RouteLoader(OpendataRouteGateway())
    address_processor = AddressProcessor(
        SwisstopoGeocoder(SwisstopoAddressAdapter()), ConsoleAddressDecider()
    )
    person_route_service = PersonRouteService(address_processor, route_loader)
    zone_assembler = ZoneAssembler(
        GpkgZoneExtractor(GpkgZoneAdapter(str(zones_file)))
    )
    zones_calculator = NeededZonesCalculator(
        person_route_service,
        zone_assembler,
        MostExpensiveRoutePicker(),
    )
    return NeededZonesWorkflow(input_reader, result_gateway, zones_calculator)


def main() -> None:
    create_workflow().run()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        exit_with_error(error)
    else:
        print("Finished successfully.")
        wait_for_exit()

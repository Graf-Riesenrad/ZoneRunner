from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

from services.needed_zones import NeededZones


MAX_EXCEL_COLUMNS = 16_384
MAX_EXCEL_ROWS = 1_048_576


class ExcelOutputWriter:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def save_to_file(self, needed_zones: list[NeededZones]) -> None:
        self._validate_results(needed_zones)

        destination_count = self._get_destination_count(needed_zones)
        workbook = Workbook()
        try:
            sheet = workbook.active
            if sheet is None:
                raise RuntimeError("Workbook has no active worksheet")
            sheet.title = "Auswertung"
            self._format_sheet(sheet, destination_count)
            sheet.append(
                ["Name", "Adresse"]
                + [f"Zielort {index}" for index in range(1, destination_count + 1)]
                + [f"Zonen {index}" for index in range(1, destination_count + 1)]
            )
            for result in needed_zones:
                self._append_result(sheet, result, destination_count)

            with open(self.file_path, "xb") as output:
                workbook.save(output)
        finally:
            workbook.close()

    @staticmethod
    def _get_destination_count(results: list[NeededZones]) -> int:
        return max((len(result.person.destinations) for result in results), default=0)

    @staticmethod
    def _validate_results(results: list[NeededZones]) -> None:
        if len(results) + 1 > MAX_EXCEL_ROWS:
            raise ValueError("Results exceed the Excel row limit")
        for result in results:
            if len(result.person.destinations) != len(result.zone_packages):
                raise ValueError("The number of destinations must match the number of zone packages.")
        destination_count = ExcelOutputWriter._get_destination_count(results)
        column_count = ExcelOutputWriter._calc_column_count(destination_count)
        if column_count > MAX_EXCEL_COLUMNS:
            raise ValueError("Results exceed the Excel column limit")

    @staticmethod
    def _calc_column_count(destination_count: int) -> int:
        return 2 + 2 * destination_count

    @staticmethod
    def _format_sheet(sheet: Worksheet, destination_count: int) -> None:
        sheet.freeze_panes = "A2"
        widths = [22, 32] + [32] * destination_count + [23] * destination_count
        for index, width in enumerate(widths, start=1):
            sheet.column_dimensions[get_column_letter(index)].width = width

    @staticmethod
    def _append_result(sheet: Worksheet, result: NeededZones, destination_count: int) -> None:
        person = result.person
        padding = destination_count - len(person.destinations)
        zones = [", ".join(str(zone) for zone in package) for package in result.zone_packages]
        sheet.append(
            [person.name, person.address]
            + person.destinations + [None] * padding
            + zones + [None] * padding
        )
        for cell in sheet[sheet.max_row][:2 + len(person.destinations)]:
            cell.data_type = "s"
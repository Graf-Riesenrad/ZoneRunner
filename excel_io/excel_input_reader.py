


from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.worksheet import Worksheet

from services.input_error import (
    InputError,
    InputFileError,
    MissingAddressError,
    MissingDestinationError,
    MissingNameError,
)
from services.input_reader import InputReader
from transport_route.route_load.input_data import Person


FIRST_DATA_ROW = 2  # row 1 is the title row
NAME_COL = 0
ADDRESS_COL = 1
EXPECTED_COL_COUNT = 3  # name, address, at least one destination


def _text(value: object) -> str:
    if value is None:
        return ""
    
    return str(value).strip()


class ExcelInputReader(InputReader):

    def __init__(self, file_path: str, sheet_name: str):
        self.file_path = file_path
        self.sheet_name = sheet_name

    def read_input(self) -> list[Person]:
        workbook = self._open_workbook()
        try:
            sheet = self._get_sheet(workbook)
            persons = self._read_persons(sheet)
        finally:
            workbook.close()

        if not persons:
            raise InputError(f"No persons found in sheet '{self.sheet_name}'")
        return persons

    def _open_workbook(self) -> Workbook:
        try:
            return load_workbook(self.file_path, read_only=True, data_only=True)
        except (OSError, ValueError, KeyError) as e:
            raise InputFileError(f"Cannot open '{self.file_path}': {e}") from e

    def _get_sheet(self, workbook: Workbook) -> Worksheet:
        if self.sheet_name not in workbook.sheetnames:
            raise InputFileError(
                f"Sheet '{self.sheet_name}' not found in '{self.file_path}'"
            )
        return workbook[self.sheet_name]

    def _read_persons(self, sheet: Worksheet) -> list[Person]:
        persons: list[Person] = []
        rows = sheet.iter_rows(min_row=FIRST_DATA_ROW, values_only=True)
        for row_number, row in enumerate(rows, start=FIRST_DATA_ROW):
            cells = [_text(c) for c in row]
            if any(cells):
                person = self._parse_row(row_number, cells)
                persons.append(person)
        return persons

    @staticmethod
    def _parse_row(row_number: int, cells: list[str]) -> Person:
        cells = cells + [""] * (EXPECTED_COL_COUNT - len(cells))
        name, address = cells[NAME_COL], cells[ADDRESS_COL]
        if not name:
            raise MissingNameError(row_number)
        if not address:
            raise MissingAddressError(row_number)
        destinations = [c for c in cells[EXPECTED_COL_COUNT - 1:] if c]
        if not destinations:
            raise MissingDestinationError(row_number)
        return Person(name=name, address=address, destinations=destinations)

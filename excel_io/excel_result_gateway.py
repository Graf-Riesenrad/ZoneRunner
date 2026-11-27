from services.result_gateway import ResultGateway
from services.needed_zones import NeededZones

from .excel_output_writer import ExcelOutputWriter


class ExcelResultGateway(ResultGateway):
    def __init__(self, writer: ExcelOutputWriter):
        self.writer = writer

    def save_result(self, needed_zones: list[NeededZones]) -> None:
        self.writer.save_to_file(needed_zones)
from services.needed_zones_calculator import NeededZonesCalculator
from services.input_reader import InputReader
from services.result_gateway import ResultGateway


class NeededZonesWorkflow:
    def __init__(self, input_reader: InputReader, result_gateway: ResultGateway, zones_calc: NeededZonesCalculator):
        self.input_reader = input_reader
        self.result_gateway = result_gateway
        self.zones_calc = zones_calc

    def run(self) -> None:
        people = self.input_reader.read_input()
        results = [self.zones_calc.calculate(person) for person in people]
        self.result_gateway.save_result(results)
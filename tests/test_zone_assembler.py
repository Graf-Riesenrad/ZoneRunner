import unittest
from unittest.mock import call, create_autospec

from transport_route.route_load.route import Route, Station
from zone_extraction.zone_assembler import ZoneAssembler, ZoneAssemblyError
from zone_extraction.zone_extractor import ZoneExtractionError, ZoneExtractor


class ZoneAssemblerTests(unittest.TestCase):
    def setUp(self):
        self.extractor = create_autospec(ZoneExtractor, instance=True)
        self.assembler = ZoneAssembler(self.extractor)

    def test_extracts_unique_zones_in_route_order(self):
        stations = [
            Station("A", 47.1, 8.1),
            Station("B", 47.2, 8.2),
            Station("C", 47.3, 8.3),
        ]
        self.extractor.extract_zone.side_effect = [[110, 120], [120, 130], [110]]

        zones = self.assembler.assemble_zones(Route("A", "C", stations))

        self.assertEqual(zones, [110, 120, 130])
        self.assertEqual(
            self.extractor.extract_zone.call_args_list,
            [call(station) for station in stations],
        )

    def test_rejects_route_without_stations(self):
        with self.assertRaises(ZoneAssemblyError):
            self.assembler.assemble_zones(Route("A", "B", []))

        self.extractor.extract_zone.assert_not_called()

    def test_wraps_extraction_error_with_station_and_cause(self):
        station = Station("B", 47.2, 8.2)
        error = ZoneExtractionError("No matching zone")
        self.extractor.extract_zone.side_effect = error

        with self.assertRaises(ZoneAssemblyError) as caught:
            self.assembler.assemble_zones(Route("A", "B", [station]))

        self.assertIn("B", str(caught.exception))
        self.assertIs(caught.exception.__cause__, error)

    def test_does_not_hide_unexpected_errors(self):
        error = RuntimeError("Unexpected failure")
        self.extractor.extract_zone.side_effect = error

        with self.assertRaises(RuntimeError) as caught:
            self.assembler.assemble_zones(
                Route("A", "B", [Station("A", 47.1, 8.1)])
            )

        self.assertIs(caught.exception, error)


if __name__ == "__main__":
    unittest.main()

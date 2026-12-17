import unittest
from unittest.mock import create_autospec

from gpkg_zone_extraction.gpkg_zone_adapter import GpkgZoneAdapter
from gpkg_zone_extraction.gpkg_zone_extractor import GpkgZoneExtractor
from transport_route.route_load.route import Station


class GpkgZoneExtractorTests(unittest.TestCase):
    def setUp(self):
        self.adapter = create_autospec(GpkgZoneAdapter, instance=True)
        self.extractor = GpkgZoneExtractor(self.adapter)
        self.station = Station("Stop", latitude=47.1, longitude=8.2)

    def test_passes_coordinates_and_returns_all_matching_zones(self):
        self.adapter.get_zone.return_value = [110, 120]

        self.assertEqual(self.extractor.extract_zone(self.station), [110, 120])
        self.adapter.get_zone.assert_called_once_with(latitude=47.1, longitude=8.2)


if __name__ == "__main__":
    unittest.main()

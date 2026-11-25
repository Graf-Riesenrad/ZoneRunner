import unittest
from unittest.mock import create_autospec, patch

import geopandas as gpd
from shapely.geometry import box

from gpkg_zone_extraction.gpkg_zone_adapter import GpkgZoneAdapter
from gpkg_zone_extraction.gpkg_zone_extractor import GpkgZoneExtractor
from transport_route.route_load.route import Route, Station
from zone_extraction.zone_assembler import ZoneAssembler, ZoneAssemblyError
from zone_extraction.zone_extractor import ZoneExtractionError


class GpkgZoneExtractorTests(unittest.TestCase):
    def setUp(self):
        self.adapter = create_autospec(GpkgZoneAdapter, instance=True)
        self.extractor = GpkgZoneExtractor(self.adapter)
        self.station = Station("Stop", latitude=47.1, longitude=8.2)

    def test_passes_coordinates_and_returns_all_matching_zones(self):
        self.adapter.get_zone.return_value = [110, 120]

        self.assertEqual(self.extractor.extract_zone(self.station), [110, 120])
        self.adapter.get_zone.assert_called_once_with(latitude=47.1, longitude=8.2)

    def test_no_matching_zone_is_reported_by_assembler(self):
        self.adapter.get_zone.return_value = []
        assembler = ZoneAssembler(self.extractor)

        with self.assertRaises(ZoneAssemblyError) as caught:
            assembler.assemble_zones(Route("A", "B", [self.station]))

        self.assertIsInstance(caught.exception.__cause__, ZoneExtractionError)
        self.assertIn("Stop", str(caught.exception.__cause__))

    def test_real_adapter_and_assembler_include_overlapping_zones(self):
        zone_data = gpd.GeoDataFrame(
            {"zone": [110, 120]},
            geometry=[box(8.0, 47.0, 8.3, 47.3), box(8.1, 47.0, 8.4, 47.3)],
            crs="EPSG:4326",
        )
        with patch("gpkg_zone_extraction.gpkg_zone_adapter.gpd.read_file", return_value=zone_data):
            adapter = GpkgZoneAdapter("unused.gpkg")

        assembler = ZoneAssembler(GpkgZoneExtractor(adapter))
        stations = [self.station, Station("Second", latitude=47.2, longitude=8.35)]

        self.assertEqual(assembler.assemble_zones(Route("A", "B", stations)), [110, 120])


if __name__ == "__main__":
    unittest.main()

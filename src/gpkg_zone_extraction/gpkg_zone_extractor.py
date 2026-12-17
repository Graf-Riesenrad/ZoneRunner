


from zone_extraction.zone_extractor import ZoneExtractor, ZoneExtractionError
from transport_route.route_load.route import Station

from .gpkg_zone_adapter import GpkgZoneAdapter


class GpkgZoneExtractor(ZoneExtractor):

    def __init__(self, adapter: GpkgZoneAdapter):
        self.adapter = adapter

    def extract_zone(self, stop: Station) -> list[int]:
        zones = self.adapter.get_zone(
            latitude=stop.latitude,
            longitude=stop.longitude,
        )
        if not zones:
            raise ZoneExtractionError(f"No zones found for station {stop.name!r}")
        return zones


from transport_route.route_load.route import Route

from .zone_extractor import ZoneExtractionError, ZoneExtractor


class ZoneAssemblyError(Exception):
    """Raised when zones cannot be assembled for a route."""


class ZoneAssembler:

    def __init__(self, zone_extractor: ZoneExtractor):
        self.zone_extractor = zone_extractor

    def assemble_zones(self, route: Route) -> list[int]:
        if not route.stations:
            raise ZoneAssemblyError("Cannot assemble zones for a route without stations")

        zones: list[int] = []
        seen: set[int] = set()
        for station in route.stations:
            try:
                station_zones = self.zone_extractor.extract_zone(station)
            except ZoneExtractionError as exc:
                message = f"Could not extract zones for station {station.name!r}"
                raise ZoneAssemblyError(message) from exc
            for zone in station_zones:
                if zone not in seen:
                    seen.add(zone)
                    zones.append(zone)
        return zones
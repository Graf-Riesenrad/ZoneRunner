from services.needed_zones import NeededZones
from services.person_route_service import PersonRouteService
from transport_route.route_deciding.route_picker import RoutePicker
from transport_route.route_deciding.zoned_route import ZonedRoute
from domain.person import Person
from transport_route.route_load.route_loader import DestinationRouteGroup
from zone_extraction.zone_assembler import ZoneAssembler


class NeededZonesCalculator:
    def __init__(
        self, person_route_service: PersonRouteService, zone_assembler: ZoneAssembler, route_picker: RoutePicker
    ):
        self.person_route_service = person_route_service
        self.zone_assembler = zone_assembler
        self.route_picker = route_picker

    def calculate(self, person: Person) -> NeededZones:
        destination_routes = self.person_route_service.load_routes(person)
        zone_packages: list[list[int]] = []
        for group in destination_routes:
            zones = self._select_zones(group)
            zone_packages.append(zones)
        return NeededZones(person, zone_packages)

    def _select_zones(self, group: DestinationRouteGroup) -> list[int]:
        if not group.routes:
            raise ValueError(f"No routes found for destination {group.destination.address!r}")

        zoned_routes: list[ZonedRoute] = []
        for route in group.routes:
            zones = self.zone_assembler.assemble_geocoded_zones(route)
            zoned_route = ZonedRoute(route, zones)
            zoned_routes.append(zoned_route)

        zoned_route = self.route_picker.pick(zoned_routes)
        return zoned_route.zones
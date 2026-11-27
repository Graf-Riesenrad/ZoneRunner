from services.needed_zones import NeededZones
from transport_route.route_deciding.route_picker import RoutePicker
from transport_route.route_deciding.zoned_route import ZonedRoute
from transport_route.route_load.person import Person
from transport_route.route_load.route_loader import DestinationRoutes, RouteLoader
from zone_extraction.zone_assembler import ZoneAssembler


class NeededZonesCalculator:
    def __init__(
        self, route_loader: RouteLoader, zone_assembler: ZoneAssembler, route_picker: RoutePicker
    ):
        self.route_loader = route_loader
        self.zone_assembler = zone_assembler
        self.route_picker = route_picker

    def calculate(self, person: Person) -> NeededZones:
        destination_routes = self.route_loader.load_routes(person)
        zone_packages: list[list[int]] = []
        for group in destination_routes:
            zones = self._select_zones(group)
            zone_packages.append(zones)
        return NeededZones(person, zone_packages)

    def _select_zones(self, group: DestinationRoutes) -> list[int]:
        if not group.routes:
            raise ValueError(f"No routes found for destination {group.destination!r}")

        zoned_routes = [
            ZonedRoute(route, self.zone_assembler.assemble_zones(route))
            for route in group.routes
        ]
        zoned_route = self.route_picker.pick(zoned_routes)
        return zoned_route.zones
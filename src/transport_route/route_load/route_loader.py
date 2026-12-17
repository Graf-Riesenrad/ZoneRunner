from dataclasses import dataclass

from domain.address_location import AddressLocation
from domain.person_with_locations import PersonWithLocations
from transport_route.route_load.route import GeocodedRoute

from .route_gateway import RouteGateway


@dataclass
class DestinationRouteGroup:
    destination: AddressLocation
    routes: list[GeocodedRoute]


class RouteLoader:

    def __init__(self, route_gateway: RouteGateway):
        self.route_gateway = route_gateway

    def load_geo_routes(self, person: PersonWithLocations) -> list[DestinationRouteGroup]:
        """Return one group per requested destination, in input order."""
        groups: list[DestinationRouteGroup] = []
        for destination in person.destinations:
            routes = self.route_gateway.get_possible_routes(person.address, destination)
            groups.append(DestinationRouteGroup(destination, routes))
        return groups
from dataclasses import dataclass

from domain.geocoded_address import GeocodedAddress
from domain.geocoded_person import GeocodedPerson
from domain.person import Person
from transport_route.route_load.route import GeocodedRoute

from .route_gateway import RouteGateway
from .route import Route


@dataclass
class DestinationRoutes:
    destination: str
    routes: list[Route]

@dataclass
class GeoDestinationRoutes:
    destination: GeocodedAddress
    routes: list[GeocodedRoute]


class RouteLoader:

    def __init__(self, route_gateway: RouteGateway):
        self.route_gateway = route_gateway

    def load_routes(self, person: Person) -> list[DestinationRoutes]:
        """Return one group per requested destination, in input order."""
        groups: list[DestinationRoutes] = []
        for destination in person.destinations:
            routes = self.route_gateway.get_possible_routes(person.address, destination)
            groups.append(DestinationRoutes(destination, routes))
        return groups

    def load_geo_routes(self, person: GeocodedPerson) -> list[GeoDestinationRoutes]:
        """Return one group per requested destination, in input order."""
        groups: list[GeoDestinationRoutes] = []
        for destination in person.destinations:
            routes = self.route_gateway.get_possible_geo_routes(person.address, destination)
            groups.append(GeoDestinationRoutes(destination, routes))
        return groups
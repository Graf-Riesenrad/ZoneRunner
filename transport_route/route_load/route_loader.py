from dataclasses import dataclass

from .route_gateway import RouteGateway
from .route import Route
from domain.person import Person


@dataclass
class DestinationRoutes:
    destination: str
    routes: list[Route]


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
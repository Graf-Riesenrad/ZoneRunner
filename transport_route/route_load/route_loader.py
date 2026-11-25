

    
from .route_gateway import RouteGateway
from .route import Route
from .input_data import Person


class RouteLoader:

    def __init__(self, route_gateway: RouteGateway):
        self.route_gateway = route_gateway

    def load_routes(self, person: Person) -> list[Route]:
        routes: list[Route] = []
        for destination in person.destinations:
            start = person.address
            destination_routes = self.route_gateway.get_possible_routes(start, destination)
            routes.extend(destination_routes)
        return routes
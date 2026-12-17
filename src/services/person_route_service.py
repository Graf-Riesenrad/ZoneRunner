

from address_processing.address_processor import AddressProcessor
from domain.person import Person
from transport_route.route_load.route_loader import DestinationRouteGroup, RouteLoader


class PersonRouteService:

    def __init__(self, address_processor: AddressProcessor, route_loader: RouteLoader):
        self.address_processor = address_processor
        self.route_loader = route_loader

    def load_routes(self, person: Person) -> list[DestinationRouteGroup]:
        person_with_locations = self.address_processor.process_person(person)
        return self.route_loader.load_geo_routes(person_with_locations)
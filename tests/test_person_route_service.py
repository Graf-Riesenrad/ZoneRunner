import unittest
from unittest.mock import create_autospec

from address_processing.address_processor import AddressProcessor
from address_processing.geocoder import AddressNotFoundError
from domain.geocoded_address import GeocodedAddress
from domain.geocoded_person import GeocodedPerson
from domain.person import Person
from services.person_route_service import PersonRouteService
from transport_route.route_load.route import GeocodedRoute
from transport_route.route_load.route_gateway import RouteGatewayError
from transport_route.route_load.route_loader import DestinationRouteGroup, RouteLoader


class PersonRouteServiceTests(unittest.TestCase):
    def setUp(self):
        self.address_processor = create_autospec(AddressProcessor, instance=True)
        self.route_loader = create_autospec(RouteLoader, instance=True)
        self.service = PersonRouteService(self.address_processor, self.route_loader)
        self.person = Person("Person", "Home", ["Office"])
        self.home = GeocodedAddress("Home", 47.0, 8.0)
        self.office = GeocodedAddress("Office", 47.1, 8.1)
        self.geocoded_person = GeocodedPerson("Person", self.home, [self.office])
        self.address_processor.process_person.return_value = self.geocoded_person

    def test_loads_routes_for_the_geocoded_person(self):
        routes = [DestinationRouteGroup(
            self.office, [GeocodedRoute(self.home, self.office, [])]
        )]
        self.route_loader.load_geo_routes.return_value = routes

        result = self.service.load_routes(self.person)

        self.address_processor.process_person.assert_called_once_with(self.person)
        self.route_loader.load_geo_routes.assert_called_once_with(self.geocoded_person)
        self.assertIs(result, routes)

    def test_address_processing_error_propagates_without_loading_routes(self):
        error = AddressNotFoundError("Address not found")
        self.address_processor.process_person.side_effect = error

        with self.assertRaises(AddressNotFoundError) as caught:
            self.service.load_routes(self.person)

        self.assertIs(caught.exception, error)
        self.route_loader.load_geo_routes.assert_not_called()

    def test_route_loading_error_propagates(self):
        error = RouteGatewayError("Route lookup failed")
        self.route_loader.load_geo_routes.side_effect = error

        with self.assertRaises(RouteGatewayError) as caught:
            self.service.load_routes(self.person)

        self.assertIs(caught.exception, error)
        self.route_loader.load_geo_routes.assert_called_once_with(self.geocoded_person)


if __name__ == "__main__":
    unittest.main()

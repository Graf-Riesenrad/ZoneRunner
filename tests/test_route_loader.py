import unittest
from unittest.mock import Mock, call

from domain.address_location import AddressLocation
from domain.person_with_locations import PersonWithLocations
from transport_route.route_load.route import GeocodedRoute
from transport_route.route_load.route_gateway import RouteGateway, RouteGatewayError
from transport_route.route_load.route_loader import DestinationRouteGroup, RouteLoader


class RouteLoaderTests(unittest.TestCase):
    def setUp(self):
        self.gateway = Mock(spec=RouteGateway)
        self.loader = RouteLoader(self.gateway)

    def test_geo_routes_group_destinations_including_repeats_and_empty_results(self):
        home = AddressLocation("Home", 47.0, 8.0)
        office = AddressLocation("Office", 47.1, 8.1)
        school = AddressLocation("School", 47.2, 8.2)
        first_route = GeocodedRoute(home, office, [])
        second_route = GeocodedRoute(home, office, [])
        self.gateway.get_possible_routes.side_effect = [[first_route], [], [second_route]]
        person = PersonWithLocations("Person", home, [office, school, office])

        result = self.loader.load_geo_routes(person)

        self.assertEqual(result, [
            DestinationRouteGroup(office, [first_route]),
            DestinationRouteGroup(school, []),
            DestinationRouteGroup(office, [second_route]),
        ])
        self.assertEqual(self.gateway.get_possible_routes.call_args_list, [
            call(home, office),
            call(home, school),
            call(home, office),
        ])

    def test_geo_routes_with_no_destinations_do_not_call_gateway(self):
        home = AddressLocation("Home", 47.0, 8.0)
        self.assertEqual(self.loader.load_geo_routes(PersonWithLocations("Person", home, [])), [])
        self.gateway.get_possible_routes.assert_not_called()

    def test_geo_route_gateway_failure_propagates(self):
        home = AddressLocation("Home", 47.0, 8.0)
        office = AddressLocation("Office", 47.1, 8.1)
        error = RouteGatewayError("Route lookup failed")
        self.gateway.get_possible_routes.side_effect = error

        with self.assertRaises(RouteGatewayError) as caught:
            self.loader.load_geo_routes(PersonWithLocations("Person", home, [office]))

        self.assertIs(caught.exception, error)


if __name__ == "__main__":
    unittest.main()

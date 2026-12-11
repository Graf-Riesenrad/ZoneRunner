import unittest
from unittest.mock import Mock, call

from domain.geocoded_address import GeocodedAddress
from domain.geocoded_person import GeocodedPerson
from domain.person import Person
from transport_route.route_load.route import GeocodedRoute, Route
from transport_route.route_load.route_gateway import RouteGateway, RouteGatewayError
from transport_route.route_load.route_loader import DestinationRoutes, GeoDestinationRoutes, RouteLoader


class RouteLoaderTests(unittest.TestCase):
    def setUp(self):
        self.gateway = Mock(spec=RouteGateway)
        self.loader = RouteLoader(self.gateway)

    def test_groups_routes_by_destination_including_repeats_and_empty_results(self):
        first_route = Route("Origin stop", "First stop", [])
        second_route = Route("Origin stop", "Alternative stop", [])
        repeated_route = Route("Origin stop", "Another stop", [])
        self.gateway.get_possible_routes.side_effect = [
            [first_route, second_route],
            [],
            [repeated_route],
        ]
        person = Person("Person", "Home address", ["Office", "School", "Office"])

        result = self.loader.load_routes(person)

        self.assertEqual(result, [
            DestinationRoutes("Office", [first_route, second_route]),
            DestinationRoutes("School", []),
            DestinationRoutes("Office", [repeated_route]),
        ])
        self.assertEqual(self.gateway.get_possible_routes.call_args_list, [
            call("Home address", "Office"),
            call("Home address", "School"),
            call("Home address", "Office"),
        ])

    def test_empty_destinations_do_not_call_gateway(self):
        self.assertEqual(self.loader.load_routes(Person("Person", "Home", [])), [])
        self.gateway.get_possible_routes.assert_not_called()

    def test_gateway_failure_propagates(self):
        error = RouteGatewayError("Route lookup failed")
        self.gateway.get_possible_routes.side_effect = error

        with self.assertRaises(RouteGatewayError) as caught:
            self.loader.load_routes(Person("Person", "Home", ["Office"]))

        self.assertIs(caught.exception, error)

    def test_geo_routes_group_destinations_including_repeats_and_empty_results(self):
        home = GeocodedAddress("Home", 47.0, 8.0)
        office = GeocodedAddress("Office", 47.1, 8.1)
        school = GeocodedAddress("School", 47.2, 8.2)
        first_route = GeocodedRoute(home, office, [])
        second_route = GeocodedRoute(home, office, [])
        self.gateway.get_possible_geo_routes.side_effect = [[first_route], [], [second_route]]
        person = GeocodedPerson("Person", home, [office, school, office])

        result = self.loader.load_geo_routes(person)

        self.assertEqual(result, [
            GeoDestinationRoutes(office, [first_route]),
            GeoDestinationRoutes(school, []),
            GeoDestinationRoutes(office, [second_route]),
        ])
        self.assertEqual(self.gateway.get_possible_geo_routes.call_args_list, [
            call(home, office),
            call(home, school),
            call(home, office),
        ])

    def test_geo_routes_with_no_destinations_do_not_call_gateway(self):
        home = GeocodedAddress("Home", 47.0, 8.0)
        self.assertEqual(self.loader.load_geo_routes(GeocodedPerson("Person", home, [])), [])
        self.gateway.get_possible_geo_routes.assert_not_called()

    def test_geo_route_gateway_failure_propagates(self):
        home = GeocodedAddress("Home", 47.0, 8.0)
        office = GeocodedAddress("Office", 47.1, 8.1)
        error = RouteGatewayError("Route lookup failed")
        self.gateway.get_possible_geo_routes.side_effect = error

        with self.assertRaises(RouteGatewayError) as caught:
            self.loader.load_geo_routes(GeocodedPerson("Person", home, [office]))

        self.assertIs(caught.exception, error)


if __name__ == "__main__":
    unittest.main()

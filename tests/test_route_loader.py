import unittest
from unittest.mock import Mock, call

from transport_route.route_load.person import Person
from transport_route.route_load.route import Route
from transport_route.route_load.route_gateway import RouteGateway, RouteGatewayError
from transport_route.route_load.route_loader import DestinationRoutes, RouteLoader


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


if __name__ == "__main__":
    unittest.main()

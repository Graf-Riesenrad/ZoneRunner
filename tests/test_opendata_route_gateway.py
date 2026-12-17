import unittest
from unittest.mock import Mock, patch

import requests

from api_opendata.opendata_route_gateway import OpendataRouteGateway
from domain.address_location import AddressLocation
from transport_route.route_load.route import GeocodedRoute, Station
from transport_route.route_load.route_gateway import RouteGatewayError


def connection(stops):
    endpoint = {"station": {"name": "Endpoint"}}
    return {
        "from": endpoint,
        "to": endpoint,
        "sections": [{"journey": {"passList": stops}}],
    }


class OpendataRouteGatewayTests(unittest.TestCase):
    def setUp(self):
        self.gateway = OpendataRouteGateway()
        self.start = AddressLocation("Home", 47.0, 8.0)
        self.destination = AddressLocation("Work", 47.1, 8.1)
        self.response = Mock()
        self.request = patch.object(
            self.gateway.session, "get", return_value=self.response
        )
        self.get = self.request.start()
        self.addCleanup(self.request.stop)
        self.addCleanup(self.gateway.session.close)

    def test_requests_ten_routes_and_parses_zero_coordinate(self):
        stop = {"station": {"name": "Stop", "coordinate": {"x": 0, "y": 8.5}}}
        result = connection([stop])
        result["sections"].insert(0, {"journey": None})
        self.response.json.return_value = {"connections": [result]}

        routes = self.gateway.get_possible_routes(self.start, self.destination)

        self.get.assert_called_once_with(
            self.gateway.BASE_URL,
            params={"from": "47.0,8.0", "to": "47.1,8.1", "limit": 10},
            timeout=15,
        )
        self.response.raise_for_status.assert_called_once_with()
        self.assertEqual(routes[0].stations[0].name, "Stop")
        self.assertEqual(routes[0].stations[0].latitude, 0.0)
        self.assertEqual(routes[0].stations[0].longitude, 8.5)

    def test_request_failures_are_translated_and_chained(self):
        for error in (
            requests.HTTPError("HTTP failure"),
            requests.Timeout("timeout"),
            requests.ConnectionError("connection failure"),
        ):
            with self.subTest(error=type(error).__name__):
                self.get.reset_mock(side_effect=True)
                self.response.raise_for_status.reset_mock(side_effect=True)
                if isinstance(error, requests.HTTPError):
                    self.response.raise_for_status.side_effect = error
                else:
                    self.get.side_effect = error

                with self.assertRaises(RouteGatewayError) as caught:
                    self.gateway.get_possible_routes(self.start, self.destination)
                self.assertIs(caught.exception.__cause__, error)

    def test_missing_station_or_coordinates_fail_instead_of_skipping(self):
        valid_stop = {"station": {"name": "Valid", "coordinate": {"x": 47.0, "y": 8.5}}}
        for station in (
            None,
            {"name": "Stop"},
            {"name": "Stop", "coordinate": None},
            {"name": "Stop", "coordinate": {"x": None, "y": 8.5}},
            {"name": "Stop", "coordinate": {"x": 47.0, "y": None}},
        ):
            with self.subTest(station=station):
                self.response.json.return_value = {
                    "connections": [connection([valid_stop, {"station": station}])]
                }
                with self.assertRaises(RouteGatewayError):
                    self.gateway.get_possible_routes(self.start, self.destination)

    def test_invalid_json_and_missing_pass_list_fail(self):
        with self.subTest("invalid JSON"):
            self.response.json.side_effect = ValueError("invalid JSON")
            with self.assertRaises(RouteGatewayError) as caught:
                self.gateway.get_possible_routes(self.start, self.destination)
            self.assertIsInstance(caught.exception.__cause__, ValueError)

        with self.subTest("missing pass list"):
            self.response.json.side_effect = None
            result = connection([])
            result["sections"][0]["journey"].pop("passList")
            self.response.json.return_value = {"connections": [result]}
            with self.assertRaises(RouteGatewayError) as caught:
                self.gateway.get_possible_routes(self.start, self.destination)
            self.assertIsInstance(caught.exception.__cause__, KeyError)

    def test_missing_endpoint_fails(self):
        for endpoint in ("from", "to"):
            with self.subTest(endpoint=endpoint):
                result = connection([])
                del result[endpoint]
                self.response.json.return_value = {"connections": [result]}

                with self.assertRaises(RouteGatewayError) as caught:
                    self.gateway.get_possible_routes(self.start, self.destination)
                self.assertIsInstance(caught.exception.__cause__, KeyError)

    def test_invalid_endpoint_station_fails(self):
        for endpoint in ("from", "to"):
            for station, cause in (({}, KeyError), (None, TypeError)):
                with self.subTest(endpoint=endpoint, station=station):
                    result = connection([])
                    result[endpoint] = {"station": station}
                    self.response.json.return_value = {"connections": [result]}

                    with self.assertRaises(RouteGatewayError) as caught:
                        self.gateway.get_possible_routes(self.start, self.destination)
                    self.assertIsInstance(caught.exception.__cause__, cause)

    def test_geo_routes_use_coordinates_and_keep_requested_addresses(self):
        start = AddressLocation("Home", 0.0, 8.5)
        destination = AddressLocation("Work", 47.2, 8.6)
        stop = {"station": {"name": "Stop", "coordinate": {"x": 47.0, "y": 8.5}}}
        self.response.json.return_value = {"connections": [connection([stop]), connection([])]}

        routes = self.gateway.get_possible_routes(start, destination)

        self.get.assert_called_once_with(
            self.gateway.BASE_URL,
            params={"from": "0.0,8.5", "to": "47.2,8.6", "limit": 10},
            timeout=15,
        )
        self.assertEqual(routes, [
            GeocodedRoute(start, destination, [Station("Stop", 47.0, 8.5)]),
            GeocodedRoute(start, destination, []),
        ])
        self.assertIs(routes[0].start, start)
        self.assertIs(routes[0].end, destination)

    def test_geo_routes_propagate_empty_results_and_gateway_errors(self):
        start = AddressLocation("Home", 47.0, 8.0)
        destination = AddressLocation("Work", 47.1, 8.1)
        self.response.json.return_value = {"connections": []}
        self.assertEqual(self.gateway.get_possible_routes(start, destination), [])

        error = requests.Timeout("timeout")
        self.get.side_effect = error
        with self.assertRaises(RouteGatewayError) as caught:
            self.gateway.get_possible_routes(start, destination)
        self.assertIs(caught.exception.__cause__, error)

        self.get.side_effect = None
        self.response.json.return_value = {"connections": [connection([{"station": None}])]}
        with self.assertRaises(RouteGatewayError):
            self.gateway.get_possible_routes(start, destination)


if __name__ == "__main__":
    unittest.main()

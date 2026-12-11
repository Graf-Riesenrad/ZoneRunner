
from domain.geocoded_address import GeocodedAddress
from transport_route.route_load.route_gateway import RouteGateway, RouteGatewayError
from transport_route.route_load.route import Route, Station, GeocodedRoute

import requests


class OpendataRouteGateway(RouteGateway):

    BASE_URL = "https://transport.opendata.ch/v1/connections"
    ROUTE_LIMIT = 10
    TIMEOUT_SECONDS = 15

    def __init__(self):
        self.session = requests.Session()

    def get_possible_routes(self, start: str, destination: str) -> list[Route]:
        params = {
            "from": start,
            "to": destination,
            "limit": self.ROUTE_LIMIT,
        }

        try:
            response = self.session.get(
                self.BASE_URL,
                params=params,
                timeout=self.TIMEOUT_SECONDS
            )
            response.raise_for_status()
        except requests.RequestException as exc:
            raise RouteGatewayError("Failed to retrieve routes") from exc

        try:
            data = response.json()
            return [
                self._parse_route(connection)
                for connection in data["connections"]
            ]
        except (KeyError, TypeError, ValueError) as exc:
            raise RouteGatewayError("Invalid route response") from exc

    def _parse_route(self, connection: dict) -> Route:
        stations = []

        for section in connection["sections"]:
            journey = section["journey"]
            if journey is None:
                continue

            for stop in journey["passList"]:
                stations.append(self._parse_station(stop))

        return Route(
            start=connection["from"]["station"]["name"],
            end=connection["to"]["station"]["name"],
            stations=stations
        )

    @staticmethod
    def _parse_station(stop: dict) -> Station:
        station = stop["station"]
        if not isinstance(station, dict):
            raise RouteGatewayError("Route stop is missing a station")

        coordinates = station.get("coordinate")
        if not isinstance(coordinates, dict):
            raise RouteGatewayError("Route station is missing coordinates")

        latitude = coordinates.get("x")
        longitude = coordinates.get("y")

        if latitude is None or longitude is None:
            raise RouteGatewayError("Route station is missing coordinates")

        return Station(
            name=station["name"],
            latitude=float(latitude),
            longitude=float(longitude)
        )

    def get_possible_geo_routes(self, start: GeocodedAddress, destination: GeocodedAddress) -> list[GeocodedRoute]:
        start_coordinates = f"{start.latitude},{start.longitude}"
        destination_coordinates = f"{destination.latitude},{destination.longitude}"
        routes = self.get_possible_routes(start_coordinates, destination_coordinates)
        return [
            GeocodedRoute(start=start, end=destination, stations=route.stations)
            for route in routes
        ]

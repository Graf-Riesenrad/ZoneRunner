from domain.geocoded_address import GeocodedAddress
from transport_route.route_load.route_gateway import RouteGateway, RouteGatewayError
from transport_route.route_load.route import Station, GeocodedRoute

import requests


class OpendataRouteGateway(RouteGateway):

    BASE_URL = "https://transport.opendata.ch/v1/connections"
    ROUTE_LIMIT = 10
    TIMEOUT_SECONDS = 15

    def __init__(self):
        self.session = requests.Session()

    def get_possible_routes(self, start: GeocodedAddress, destination: GeocodedAddress) -> list[GeocodedRoute]:
        start_coordinates = f"{start.latitude},{start.longitude}"
        destination_coordinates = f"{destination.latitude},{destination.longitude}"
        station_lists = self._get_station_lists(start_coordinates, destination_coordinates)
        return [
            GeocodedRoute(start=start, end=destination, stations=stations)
            for stations in station_lists
        ]

    def _get_station_lists(self, start: str, destination: str) -> list[list[Station]]:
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
                self._parse_stations(connection)
                for connection in data["connections"]
            ]
        except (KeyError, TypeError, ValueError) as exc:
            raise RouteGatewayError("Invalid route response") from exc

    def _parse_stations(self, connection: dict) -> list[Station]:
        stations = []

        for section in connection["sections"]:
            journey = section["journey"]
            if journey is None:
                continue

            for stop in journey["passList"]:
                stations.append(self._parse_station(stop))

        self._validate_endpoints(connection)
        return stations

    @staticmethod
    def _validate_endpoints(connection: dict) -> None:
        for endpoint in ("from", "to"):
            value = connection
            for key in (endpoint, "station", "name"):
                if not isinstance(value, dict):
                    raise TypeError(f"Invalid route endpoint: {endpoint}")
                if key not in value:
                    raise KeyError(key)
                value = value[key]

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

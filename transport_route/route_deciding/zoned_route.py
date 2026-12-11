


from dataclasses import dataclass

from transport_route.route_load.route import GeocodedRoute, Route


@dataclass
class ZonedRoute:
    route: Route | GeocodedRoute
    zones: list[int]
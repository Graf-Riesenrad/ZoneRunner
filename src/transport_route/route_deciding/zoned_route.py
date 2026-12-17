


from dataclasses import dataclass

from transport_route.route_load.route import GeocodedRoute


@dataclass
class ZonedRoute:
    route: GeocodedRoute
    zones: list[int]



from dataclasses import dataclass

from transport_route.route_load.route import Route


@dataclass
class ZonedRoute:
    route: Route
    zones: list[int]
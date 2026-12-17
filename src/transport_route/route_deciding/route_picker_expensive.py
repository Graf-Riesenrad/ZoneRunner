
from .route_picker import RoutePicker
from .zoned_route import ZonedRoute


class MostExpensiveRoutePicker(RoutePicker):

    def pick(self, routes: list[ZonedRoute]) -> ZonedRoute:
        if not routes:
            raise ValueError("Cannot pick a route without at least one route")

        return self._first_route_with_most_zones(routes)

    def _first_route_with_most_zones(self, routes: list[ZonedRoute]) -> ZonedRoute:
        return max(routes, key=lambda route: len(set(route.zones)))
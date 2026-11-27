import unittest

from transport_route.route_deciding.route_picker_expensive import MostExpensiveRoutePicker
from transport_route.route_deciding.zoned_route import ZonedRoute
from transport_route.route_load.route import Route


class MostExpensiveRoutePickerTests(unittest.TestCase):
    def setUp(self):
        self.picker = MostExpensiveRoutePicker()

    def test_selects_route_with_most_distinct_zones(self):
        repeated_zones = ZonedRoute(Route("A", "B", []), [110, 110, 110])
        more_zones = ZonedRoute(Route("A", "B", []), [110, 120])
        routes = [repeated_zones, more_zones]

        self.assertIs(self.picker.pick(routes), more_zones)
        self.assertEqual(routes, [repeated_zones, more_zones])

    def test_selects_first_route_in_tie(self):
        first = ZonedRoute(Route("A", "B", []), [110, 120])
        second = ZonedRoute(Route("A", "B", []), [130, 140])

        self.assertIs(self.picker.pick([first, second]), first)

    def test_accepts_route_with_no_zones(self):
        route = ZonedRoute(Route("A", "B", []), [])

        self.assertIs(self.picker.pick([route]), route)

    def test_rejects_empty_route_list(self):
        with self.assertRaisesRegex(ValueError, "at least one route"):
            self.picker.pick([])


if __name__ == "__main__":
    unittest.main()

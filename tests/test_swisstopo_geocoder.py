import unittest
from unittest.mock import Mock, patch

import requests

from address_processing.geocoder import AddressNotFoundError, Geocoder
from api_geoadmin.swisstopo_address_adapter import SwisstopoAddressAdapter
from api_geoadmin.swisstopo_geocoder import SwisstopoGeocoder
from transport_route.route_load.geocoded_address import GeocodedAddress


class SwisstopoGeocoderTests(unittest.TestCase):
    def setUp(self):
        self.adapter = SwisstopoAddressAdapter()
        self.geocoder: Geocoder = SwisstopoGeocoder(self.adapter)
        self.response = Mock()
        request = patch.object(
            self.adapter.session, "get", return_value=self.response
        )
        self.get = request.start()
        self.addCleanup(request.stop)
        self.addCleanup(self.adapter.session.close)

    def test_returns_all_candidates_in_order(self):
        self.response.json.return_value = {"results": [
            {"attrs": {
                "origin": "address", "lat": 47.1, "lon": 8.1,
                "label": "<b>Main</b> 1",
            }},
            {"attrs": {
                "origin": "address", "lat": 47.2, "lon": 8.2,
                "label": "<b>Main</b> 2",
            }},
        ]}

        self.assertEqual(self.geocoder.search("Main"), [
            GeocodedAddress("Main 1", 47.1, 8.1),
            GeocodedAddress("Main 2", 47.2, 8.2),
        ])
        self.assertEqual(self.get.call_args.kwargs["params"]["searchText"], "Main")

    def test_no_candidates_raises_address_not_found(self):
        self.response.json.return_value = {"results": []}

        with self.assertRaises(AddressNotFoundError):
            self.geocoder.search("Unknown")

    def test_adapter_failures_propagate(self):
        error = requests.Timeout("timeout")
        self.get.side_effect = error

        with self.assertRaises(requests.Timeout) as caught:
            self.geocoder.search("Main")
        self.assertIs(caught.exception, error)


if __name__ == "__main__":
    unittest.main()

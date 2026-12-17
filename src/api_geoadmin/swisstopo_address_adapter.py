import html
import re

import requests

from domain.address_location import AddressLocation


class SwisstopoAddressAdapter:
    BASE_URL = (
        "https://api3.geo.admin.ch"
        "/rest/services/ech/SearchServer"
    )
    RESULT_LIMIT = 10
    TIMEOUT_SECONDS = 15

    def __init__(self):
        self.session = requests.Session()

    def search(self, address: str) -> list[AddressLocation]:
        params = {
            "searchText": address,
            "type": "locations",
            "origins": "address",
            "limit": self.RESULT_LIMIT,
        }
        response = self.session.get(
            self.BASE_URL,
            params=params,
            timeout=self.TIMEOUT_SECONDS,
        )
        response.raise_for_status()

        return self._parse_results(response.json()["results"])

    @staticmethod
    def _parse_results(items: list[dict]) -> list[AddressLocation]:
        results = []
        for item in items:
            attrs = item.get("attrs", {})
            if attrs.get("origin") != "address":
                continue

            latitude = attrs.get("lat")
            longitude = attrs.get("lon")
            if latitude is None or longitude is None:
                continue

            label = attrs.get("label", "")
            results.append(
                AddressLocation(
                    address=html.unescape(re.sub(r"<[^>]+>", "", label)),
                    latitude=float(latitude),
                    longitude=float(longitude),
                )
            )

        return results
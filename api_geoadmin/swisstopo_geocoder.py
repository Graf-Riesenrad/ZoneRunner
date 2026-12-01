
from address_processing.geocoder import AddressNotFoundError, Geocoder
from transport_route.route_load.geocoded_address import GeocodedAddress

from .swisstopo_address_adapter import SwisstopoAddressAdapter


class SwisstopoGeocoder(Geocoder):
    def __init__(self, adapter: SwisstopoAddressAdapter):
        self.adapter = adapter

    def search(self, address: str) -> list[GeocodedAddress]:
        results = self.adapter.search(address)
        if not results:
            raise AddressNotFoundError("No matching address found")
        return results

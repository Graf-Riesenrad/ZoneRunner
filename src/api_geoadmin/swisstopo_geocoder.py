
from address_processing.geocoder import AddressNotFoundError, Geocoder
from domain.address_location import AddressLocation

from .swisstopo_address_adapter import SwisstopoAddressAdapter


class SwisstopoGeocoder(Geocoder):
    def __init__(self, adapter: SwisstopoAddressAdapter):
        self.adapter = adapter

    def search(self, address: str) -> list[AddressLocation]:
        results = self.adapter.search(address)
        if not results:
            raise AddressNotFoundError("No matching address found")
        return results

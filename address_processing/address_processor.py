
from domain.person import Person
from transport_route.route_load.geocoded_address import GeocodedAddress

from .geocoder import Geocoder


class AddressProcessor:
    def __init__(self, geocoder: Geocoder):
        self.geocoder = geocoder

    def process_address(self, address: str) -> GeocodedAddress:
        raise NotImplementedError()
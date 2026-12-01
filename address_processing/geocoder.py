
from abc import ABC
from abc import abstractmethod

from transport_route.route_load.geocoded_address import GeocodedAddress


class AddressNotFoundError(LookupError):
    """Raised when a geocoder finds no address candidates."""


class Geocoder(ABC):

    @abstractmethod
    def search(self, address: str) -> list[GeocodedAddress]:
        """Return address candidates, or raise AddressNotFoundError if none exist."""
        raise NotImplementedError()
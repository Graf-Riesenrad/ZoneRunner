
from abc import ABC
from abc import abstractmethod

from domain.address_location import AddressLocation


class AddressNotFoundError(LookupError):
    """Raised when a geocoder finds no address candidates."""


class Geocoder(ABC):

    @abstractmethod
    def search(self, address: str) -> list[AddressLocation]:
        """Return address candidates, or raise AddressNotFoundError if none exist."""
        raise NotImplementedError()

from abc import ABC, abstractmethod

from domain.geocoded_address import GeocodedAddress


class AddressSelectionCancelled(Exception):
    """Raised when the user cancels address selection."""


class AddressDecider(ABC):
    @abstractmethod
    def decide(self, person_name: str, address: str, candidates: list[GeocodedAddress]) -> GeocodedAddress:
        """Return a candidate or raise AddressSelectionCancelled."""
        raise NotImplementedError()
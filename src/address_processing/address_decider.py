
from abc import ABC, abstractmethod

from domain.address_location import AddressLocation


class AddressSelectionCancelled(Exception):
    """Raised when the user cancels address selection."""


class AddressDecider(ABC):
    @abstractmethod
    def decide(self, person_name: str, address: str, candidates: list[AddressLocation]) -> AddressLocation:
        """Return a candidate or raise AddressSelectionCancelled."""
        raise NotImplementedError()
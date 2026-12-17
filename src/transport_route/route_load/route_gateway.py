
from abc import ABC, abstractmethod

from abc import ABC

from domain.address_location import AddressLocation

from .route import GeocodedRoute


class RouteGatewayError(Exception):
    """Raised when routes cannot be retrieved or the response is invalid."""


class RouteGateway(ABC):

    @abstractmethod
    def get_possible_routes(self, start: AddressLocation, destination: AddressLocation) -> list[GeocodedRoute]:
        pass
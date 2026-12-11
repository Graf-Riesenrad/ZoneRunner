
from abc import ABC, abstractmethod

from abc import ABC

from domain.geocoded_address import GeocodedAddress

from .route import GeocodedRoute, Route


class RouteGatewayError(Exception):
    """Raised when routes cannot be retrieved or the response is invalid."""


class RouteGateway(ABC):

    @abstractmethod
    def get_possible_routes(self, start: str, destination: str) -> list[Route]:
        pass

    @abstractmethod
    def get_possible_geo_routes(self, start: GeocodedAddress, destination: GeocodedAddress) -> list[GeocodedRoute]:
        pass
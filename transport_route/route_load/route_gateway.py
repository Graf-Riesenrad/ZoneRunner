
from abc import ABC, abstractmethod

from abc import ABC

from .route import Route


class RouteGatewayError(Exception):
    """Raised when routes cannot be retrieved or the response is invalid."""


class RouteGateway(ABC):

    @abstractmethod
    def get_possible_routes(self, start: str, destination: str) -> list[Route]:
        pass
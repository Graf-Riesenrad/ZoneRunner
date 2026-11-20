
from abc import ABC, abstractmethod

from abc import ABC

from .route import Route



class RouteGateway(ABC):

    @abstractmethod
    def get_routes(self, start: str, destination: str) -> list[Route]:
        pass
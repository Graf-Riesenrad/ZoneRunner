
from abc import ABC
from abc import abstractmethod  

from services.needed_zones import NeededZones

class ResultGateway(ABC):

    @abstractmethod
    def save_result(self, needed_zones: list [NeededZones]) -> None:
        pass

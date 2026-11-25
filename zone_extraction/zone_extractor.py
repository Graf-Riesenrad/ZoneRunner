
    

from abc import ABC, abstractmethod

from transport_route.route_load.route import Station


class ZoneExtractionError(Exception):
    """Raised when a station's zones cannot be extracted."""


class ZoneExtractor(ABC):
    
    @abstractmethod
    def extract_zone(self, stop: Station) -> list[int]:
        pass
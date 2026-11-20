
    

from abc import ABC, abstractmethod


class ZoneExtractor(ABC):
    
    @abstractmethod
    def extract_zone(self, stop: str) -> int:
        pass
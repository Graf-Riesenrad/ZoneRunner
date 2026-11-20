

from dataclasses import dataclass


@dataclass
class Route:
    start: str
    end: str
    stations: list[str]
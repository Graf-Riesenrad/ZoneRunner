

from dataclasses import dataclass


@dataclass
class Station:
    name: str
    latitude: float
    longitude: float


@dataclass
class Route:
    start: str
    end: str
    stations: list[Station]
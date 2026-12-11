

from dataclasses import dataclass

from domain.geocoded_address import GeocodedAddress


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

@dataclass
class GeocodedRoute:
    start: GeocodedAddress
    end: GeocodedAddress
    stations: list[Station]


from dataclasses import dataclass

from domain.address_location import AddressLocation


@dataclass
class Station:
    name: str
    latitude: float
    longitude: float

@dataclass
class GeocodedRoute:
    start: AddressLocation
    end: AddressLocation
    stations: list[Station]
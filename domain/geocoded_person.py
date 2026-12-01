from dataclasses import dataclass

from domain.geocoded_address import GeocodedAddress


@dataclass
class GeocodedPerson:
    name: str
    address: GeocodedAddress
    destinations: list[GeocodedAddress]

from dataclasses import dataclass

from domain.address_location import AddressLocation


@dataclass
class PersonWithLocations:
    name: str
    address: AddressLocation
    destinations: list[AddressLocation]

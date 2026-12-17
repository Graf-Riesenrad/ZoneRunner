from dataclasses import dataclass


@dataclass
class AddressLocation:
    address: str
    latitude: float
    longitude: float
    


from dataclasses import dataclass


@dataclass
class GeocodedAddress:
    address: str
    latitude: float
    longitude: float
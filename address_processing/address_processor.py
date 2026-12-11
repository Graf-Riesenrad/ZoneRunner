
from domain.person import Person
from domain.geocoded_address import GeocodedAddress
from domain.geocoded_person import GeocodedPerson

from .geocoder import AddressNotFoundError, Geocoder
from .address_decider import AddressDecider


class AddressProcessor:
    def __init__(self, geocoder: Geocoder, decider: AddressDecider):
        self.geocoder = geocoder
        self.decider = decider

    def process_person(self, person: Person) -> GeocodedPerson:
        geocoded_home_address = self.process_address(person.name, person.address)
        geocoded_destinations = []
        for destination in person.destinations:
            geocoded_destination = self.process_address(person.name, destination)
            geocoded_destinations.append(geocoded_destination)

        return GeocodedPerson(
            name=person.name,
            address=geocoded_home_address,
            destinations=geocoded_destinations,
        )

    def process_address(self, person_name: str, address: str) -> GeocodedAddress:
        candidates = self.geocoder.search(address)
        if not candidates:
            raise AddressNotFoundError(f"No matching address found for {address!r}")
        if len(candidates) == 1:
            return candidates[0]

        valid_candidates = tuple(candidates)
        selected = self.decider.decide(person_name, address, candidates)
        if selected not in valid_candidates:
            raise ValueError("Address decider did not return one of the supplied candidates")
        return selected


from dataclasses import dataclass

from transport_route.route_load.input_data import Person


@dataclass
class NeededZones:
    person: Person
    zone_packages: list[list[int]]

    def __post_init__(self):
        destinations_count = len(self.person.destinations)
        packages_count = len(self.zone_packages)
        if destinations_count != packages_count:
            raise ValueError("The number of destinations must match the number of zone packages.")

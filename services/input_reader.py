

from abc import ABC, abstractmethod

from transport_route.route_load.person import Person


class InputReader(ABC):

    @abstractmethod
    def read_input(self) -> list[Person]:
        pass
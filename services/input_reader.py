

from abc import ABC, abstractmethod

from domain.person import Person


class InputReader(ABC):

    @abstractmethod
    def read_input(self) -> list[Person]:
        pass
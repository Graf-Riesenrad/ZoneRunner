


from abc import ABC, abstractmethod

from .zoned_route import ZonedRoute


class RoutePicker(ABC):

    @abstractmethod
    def pick(self, routes: list[ZonedRoute]) -> ZonedRoute:
        pass
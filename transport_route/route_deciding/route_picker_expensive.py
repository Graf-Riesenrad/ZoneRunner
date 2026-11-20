
from .route_picker import RoutePicker
from .zoned_route import ZonedRoute 

class MostExpensiveRoutePicker(RoutePicker):
    
    def pick(self, routes: list[ZonedRoute]) -> ZonedRoute:
        raise NotImplementedError()
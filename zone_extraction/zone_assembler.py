

from transport_route.route_load.route import Route


class ZoneAssembler:
    
    def assemble_zones(self, route: Route) -> list[int]:
        raise NotImplementedError()
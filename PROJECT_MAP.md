# ZoneRunner project map

This is a snapshot of the code and working tree, intended as a quick way back into the project. The diagram shows the flow suggested by the modules; it is **not yet a fully wired, runnable application**.

## What the project is building

ZoneRunner appears to be taking people and their destinations from an Excel workbook, finding possible public-transport routes, converting stops or route details into fare zones, and assembling the zones needed for each person.

## Code map

```mermaid
flowchart TD
    XLSX["Excel workbook"] --> Reader["ExcelInputReader"]
    Reader --> People["Person records"]
    People --> Loader["RouteLoader"]
    Loader --> Gateway["RouteGateway<br/>(abstract; implementation needed)"]
    Gateway --> Routes["Route candidates"]
    Routes --> Picker["RoutePicker<br/>(abstract)"]
    Picker --> Zoned["ZonedRoute"]
    Zoned --> Assembler["ZoneAssembler<br/>(not implemented)"]
    Assembler --> Needed["NeededZones<br/>person + zones per destination"]

    Stops["Stops / coordinates"] -. "zone lookup contract" .-> Extractor["ZoneExtractor<br/>(abstract)"]
    Geo["Tariff-zone GeoPackage"] -. "coordinate lookup" .-> Adapter["GpkgZoneAdapter"]
    Adapter -. "not wired to ZoneExtractor yet" .-> Extractor
```

### Main areas

| Area | Responsibility | Current state |
|---|---|---|
| `excel_io/` | Reads people and destinations from an Excel sheet and validates required cells. | `ExcelInputReader` is implemented; it expects a title row followed by name, address, and at least one destination. |
| `transport_route/route_load/` | Holds the person/route data models and loads possible routes for each destination. | `RouteLoader` delegates to `RouteGateway`; the gateway is abstract, so no route provider is connected here yet. |
| `transport_route/route_deciding/` | Chooses a route and represents a route with its fare zones. | Interfaces/data model exist; `MostExpensiveRoutePicker.pick()` is not implemented. |
| `zone_extraction/` | Defines zone extraction and route-zone assembly responsibilities. | `ZoneExtractor` is abstract; `ZoneAssembler.assemble_zones()` is not implemented. |
| `services/` | Shared input errors and a result model for a person's required zones. | `NeededZones` checks that there is one zone package per destination. |
| `gpkg_zone_extraction/` | Looks up fare zones from coordinates using GeoPandas and a GeoPackage. | `GpkgZoneAdapter` is a separate implementation in progress; it is not connected to the `ZoneExtractor` interface. |
| `gps_data/` | Local geospatial source and derived data. | Contains the fare-zone GeoPackage and other GIS files. |
| `example_input/` | Example input/output workbooks and a zone-readout text file. | Sample files; the reader's integration with the application entry point is not in place. |

## Current route-loading change

The current working changes rename the gateway method from `get_routes()` to `get_possible_routes()` and update `RouteLoader` to call it. `RouteLoader` loops through a person's destinations, asks the gateway for candidate routes from the person's address, and combines those candidates into one list.

## What is not connected yet

- `main.py` is currently empty, so there is no application workflow to launch.
- There is no concrete `RouteGateway` implementation or route-selection behavior yet.
- Zone lookup currently has two different shapes: `ZoneExtractor.extract_zone(stop: str) -> int` takes a stop name and returns one integer, while `GpkgZoneAdapter.get_zone(latitude, longitude)` takes coordinates and returns a list of zone numbers. These need to be reconciled before they can be used interchangeably.
- `GpkgZoneAdapter` defaults to `zvv_tarifzonen.gpkg`, while the visible local dataset is `gps_data/tarifzonen.gpkg`; pass the actual path explicitly or align these names when wiring it in.
- The route-to-zone assembly and `MostExpensiveRoutePicker` are placeholders.

## Working-tree reminder

At the time this map was written, Git showed edits to the route-loading files and `input_data.py`, deletions of tracked files under `gps_data/`, and untracked GIS/input artifacts including `gps_data/alt/`, `gps_data/tarifzonen.gpkg`, `gpkg_zone_extraction/`, `example_input/tarifzonen_readout.txt`, and `test.py`. Those changes were left untouched; review them before committing.

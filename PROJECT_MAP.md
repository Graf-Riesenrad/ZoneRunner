# ZoneRunner project map

This is a snapshot of the code and working tree, intended as a quick way back into the project. `main.py` wires the application to the example workbook, local GeoPackage, and Open Data route service.

## What the project is building

ZoneRunner appears to be taking people and their destinations from an Excel workbook, finding possible public-transport routes, converting stops or route details into fare zones, and assembling the zones needed for each person.

## Code map

```mermaid
flowchart TD
    XLSX["Excel workbook"] --> Reader["ExcelInputReader"]
    Reader --> People["Person records"]
    People --> PersonRoutes["PersonRouteService"]
    PersonRoutes --> AddressProcessor["AddressProcessor"]
    PersonRoutes --> Loader["RouteLoader"]
    Loader --> Gateway["OpendataRouteGateway"]
    Gateway --> Routes["Route candidates"]
    Routes --> Assembler["ZoneAssembler"]
    Assembler --> Zoned["ZonedRoute"]
    Zoned --> Picker["MostExpensiveRoutePicker"]
    Picker --> Needed["NeededZones<br/>person + zones per destination"]
    Needed --> ResultGateway["ExcelResultGateway"]
    ResultGateway --> Writer["ExcelOutputWriter"]
    Writer --> Output["Excel output workbook"]

    Stops["Stops / coordinates"] --> Extractor["GpkgZoneExtractor"]
    Geo["Tariff-zone GeoPackage"] --> Adapter["GpkgZoneAdapter"]
    Adapter --> Extractor
```

### Main areas

| Area | Responsibility | Current state |
|---|---|---|
| `excel_io/` | Reads people and destinations and writes their zone results to Excel. | `ExcelInputReader` validates input rows; `ExcelOutputWriter` saves batches of results to a new workbook. |
| `domain/` | Holds shared domain models. | `Person` contains input addresses; `GeocodedPerson` contains `GeocodedAddress` values. |
| `address_processing/` | Defines address geocoding and processing responsibilities. | `AddressProcessor` converts a person to a geocoded person using a geocoder and address decider. |
| `ui/` | Provides user-interaction implementations. | `ConsoleAddressDecider` prompts for a candidate or cancellation. |
| `transport_route/route_load/` | Holds route data models and loads possible routes for each destination. | `RouteLoader` delegates to `RouteGateway`; `OpendataRouteGateway` retrieves candidate routes from transport.opendata.ch. |
| `transport_route/route_deciding/` | Chooses a route and represents a route with its fare zones. | `MostExpensiveRoutePicker` selects the first route with the most distinct zones; it rejects an empty route list. |
| `zone_extraction/` | Defines zone extraction and route-zone assembly responsibilities. | `ZoneExtractor` is abstract; `ZoneAssembler` collects distinct zones for each route. |
| `services/` | Shared input errors and a result model for a person's required zones. | `NeededZonesCalculator` loads and zones candidates, then uses a picker to select one package per destination. |
| `gpkg_zone_extraction/` | Looks up fare zones from coordinates using GeoPandas and a GeoPackage. | `GpkgZoneExtractor` adapts each station to `GpkgZoneAdapter` coordinate lookups. |
| `gps_data/` | Local geospatial source and derived data. | Contains the fare-zone GeoPackage and other GIS files. |
| `examples/` | Example input/output workbooks, route data, and a zone-readout text file. | `main.py` uses the example input workbook by default. |

`Geocoder.search` returns all available address candidates and raises `AddressNotFoundError` if none are found. Swisstopo searches are limited to ten candidates; request and response errors propagate to the caller.

`AddressProcessor` uses a single candidate directly and asks `AddressDecider` to choose when there are multiple candidates. The decider must return a supplied candidate or raise `AddressSelectionCancelled` if the user cancels. The workflow uses Swisstopo and the console decider before loading routes.
`ConsoleAddressDecider` accepts a candidate number or `q`; EOF and Ctrl+C also cancel the selection.

## Current route-loading change

`PersonRouteService` geocodes a person and uses `RouteLoader` to retrieve one `GeoDestinationRoutes` group per requested destination, in input order. Groups remain present when no routes are found, and repeated destinations are kept separately. Geocoded route endpoints retain the selected addresses.

`NeededZonesCalculator` assembles zones for every candidate in each group and uses the injected `RoutePicker` to select one route per destination. It returns `NeededZones` in destination order and raises an error if a destination has no routes.

`NeededZonesWorkflow` reads people, calculates their zones in order, and saves the complete result batch. Input, calculation, and save errors propagate to the caller; calculation failures prevent the save.

## Excel output

`ExcelResultGateway(ExcelOutputWriter(file_path)).save_result(results)` delegates a list of `NeededZones` to the writer, which creates a new workbook without overwriting existing files. The `Auswertung` sheet contains name and address columns, followed by destination columns and corresponding zone columns. The number of destination and zone columns follows the largest destination count in the batch, and zone numbers are comma-separated in each cell.

## Runtime configuration

- `main.py` wires `NeededZonesWorkflow` using `Input.xlsx`, the `Eingabe` sheet, `gps_data/tarifzonen.gpkg`, and `ZoneRunner_Auswertung.xlsx` by default.
- The GeoPackage path is passed explicitly because `GpkgZoneAdapter`'s standalone default filename differs from the project's local dataset.
- `SwisstopoGeocoder` and `OpendataRouteGateway` make live requests; address and route retrieval require network access. Ambiguous addresses prompt for a console selection.

## Working-tree reminder

At the time this map was written, Git showed edits to the route-loading files and `input_data.py`, deletions of tracked files under `gps_data/`, and untracked GIS/input artifacts including `gps_data/alt/`, `gps_data/tarifzonen.gpkg`, `gpkg_zone_extraction/`, `example_input/tarifzonen_readout.txt`, and `test.py`. Those changes were left untouched; review them before committing.

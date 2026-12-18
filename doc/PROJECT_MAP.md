# Component diagram

Arrows point from a component to the components or external resources it depends on.

```mermaid
flowchart LR
    Main["Application<br/>src/main.py"]
    Services["Application services<br/>services"]
    Excel["Excel I/O<br/>excel_io"]
    Address["Address processing<br/>address_processing"]
    GeoAdmin["Swisstopo integration<br/>api_geoadmin"]
    Console["Console address choice<br/>ui"]
    RouteLoading["Route loading<br/>transport_route/route_load"]
    OpenData["Open Data integration<br/>api_opendata"]
    RouteDeciding["Route selection<br/>transport_route/route_deciding"]
    ZoneAssembly["Zone assembly<br/>zone_extraction"]
    Gpkg["GeoPackage integration<br/>gpkg_zone_extraction"]
    Domain["Domain models<br/>domain"]
    Workbook["Excel workbooks"]
    TariffData["Tariff-zone GeoPackage"]
    SwisstopoAPI["Swisstopo API"]
    OpenDataAPI["Public transport API"]

    Main --> Services
    Main --> Excel
    Main --> Address
    Main --> GeoAdmin
    Main --> Console
    Main --> OpenData
    Main --> Gpkg
    Main --> RouteDeciding

    Services --> Address
    Services --> RouteLoading
    Services --> ZoneAssembly
    Services --> RouteDeciding
    Services --> Domain
    Address --> Domain
    GeoAdmin --> Address
    GeoAdmin --> Domain
    Console --> Address
    Console --> Domain
    RouteLoading --> Domain
    OpenData --> RouteLoading
    OpenData --> Domain
    RouteDeciding --> RouteLoading
    ZoneAssembly --> RouteLoading
    Gpkg --> ZoneAssembly
    Gpkg --> RouteLoading
    Excel --> Domain
    Excel --> Services

    Excel --> Workbook
    Gpkg --> TariffData
    GeoAdmin --> SwisstopoAPI
    OpenData --> OpenDataAPI
```

Install dependencies from `requirements.txt`, then install the project in editable mode with `python -m pip install -e .`. Run the app with `python -m main`.

On Windows, install the project dependencies and PyInstaller in `.env-build`, then run `build_win.bat` from the repository root to build the console application and copy the tariff-zone data into `dist\ZoneRunner`. PyInstaller prompts before replacing an existing distribution folder; replacing it deletes files stored there, including workbooks.

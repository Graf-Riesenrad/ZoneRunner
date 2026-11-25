

import geopandas as gpd
from shapely.geometry import Point


class GpkgZoneAdapter:
    def __init__(self, gpkg_path: str = "zvv_tarifzonen.gpkg"):
        # ZVV-Tarifzonen einmalig laden
        self.zones = gpd.read_file(gpkg_path)

        # Flächen ohne Zonennummer entfernen
        self.zones = self.zones.dropna(subset=["zone"])

        # Zonennummern in Integer umwandeln
        self.zones["zone"] = self.zones["zone"].astype(int)

    def get_zone(self, latitude: float, longitude: float) -> list[int]:
        """
        Ermittelt die ZVV-Tarifzone anhand geografischer Koordinaten.

        latitude: Breitengrad (WGS84)
        longitude: Längengrad (WGS84)

        Rückgabe: Liste mit Zonennummern
        """

        # Geografischen Punkt erstellen
        point = gpd.GeoDataFrame(
            geometry=[Point(longitude, latitude)],
            crs="EPSG:4326"
        )

        # Von WGS84 nach LV95 transformieren
        point = point.to_crs(self.zones.crs)

        # Schnittpunkte mit Tarifzonen suchen
        result = gpd.sjoin(
            point,
            self.zones,
            how="inner",
            predicate="intersects"
        )

        return sorted(result["zone"].unique().tolist())


if __name__ == "__main__":
    # Test: Zürich HB
    adapter = GpkgZoneAdapter()
    result = adapter.get_zone(
        latitude=47.378176,
        longitude=8.540212
    )

    print("Zürich HB:", result)


import geopandas as gpd
import pyogrio

# Dateiname entsprechend anpassen
file = "gps_data/tarifzonen.gpkg"

zones = gpd.read_file(file, layer="zvv_tarifzonen_f")

# Erste fünf Zeilen
print(zones.head())

# Alle Spaltennamen
print(zones.columns.tolist())

# Anzahl Datensätze
print(len(zones))

# Koordinatensystem
print(zones.crs)

# Geometrietypen
print(zones.geom_type.value_counts())

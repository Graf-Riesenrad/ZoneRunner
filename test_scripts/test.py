import requests

url = "https://api3.geo.admin.ch/rest/services/ech/SearchServer"

addresses = [
    "Dorfstrasse 44B 8816 Hirzel",
    "Dorfstrasse 44B Hirzel",
    "Dorfstrasse 44 8816 Hirzel",
    "Dorfstrasse Hirzel",
    "Universitätstrasse 6 Zürich",
    "General-Werdmüller-Strasse 9 Au ZH",
    "Seefeldstrasse 224 Zürich"
]

for address in addresses:

    response = requests.get(
        url,
        params={
            "searchText": address,
            "type": "locations",
            "origins": "address",
            "limit": 5
        },
        timeout=15
    )

    response.raise_for_status()

    results = response.json().get("results", [])

    print(f"\nSuche: {address}")
    print(f"Gefundene Resultate: {len(results)}")

    for result in results:
        attrs = result["attrs"]

        print(
            f"  {attrs['label']} "
            f"({attrs['lat']}, {attrs['lon']})"
        )
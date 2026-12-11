import requests
from datetime import datetime
from zoneinfo import ZoneInfo


API_URL = "https://transport.opendata.ch/v1/connections"
CONNECTION_LIMIT = 3

START = {
    "address": "Seefeldstrasse 224, 8008 Zürich",
    "coordinates": (47.35237121582031, 8.559326171875),
}

DESTINATIONS = [
    {
        "address": "Dorfstrasse 3b, 8816 Hirzel",
        "coordinates": (47.214263916015625, 8.610901832580566),
    },
    {
        "address": "Dorfstrasse 44b, 8816 Hirzel",
        "coordinates": (47.21588897705078, 8.606829643249512),
    },
    {
        "address": "General-Werdmüller-Strasse 9, 8804 Au ZH",
        "coordinates": (47.24238967895508, 8.646979331970215),
    },
    {
        "address": "Universitätstrasse 6, 8006 Zürich",
        "coordinates": (47.37834548950195, 8.548736572265625),
    },
]


def format_coordinates(coordinates: tuple[float, float]) -> str:
    latitude, longitude = coordinates
    return f"{latitude},{longitude}"


def format_time(value: str | None) -> str:
    if not value:
        return "--:--"

    return datetime.fromisoformat(value).strftime("%H:%M")


def get_connections(
    start: tuple[float, float],
    destination: tuple[float, float],
    departure: datetime,
    limit: int = CONNECTION_LIMIT,
) -> list[dict]:

    params = {
        "from": format_coordinates(start),
        "to": format_coordinates(destination),
        "date": departure.strftime("%Y-%m-%d"),
        "time": departure.strftime("%H:%M"),
        "isArrivalTime": 0,
        "limit": limit,
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=30,
    )

    print(f"Request: {response.url}")
    response.raise_for_status()

    return response.json()["connections"]


def get_duration(connection: dict) -> float:
    departure = connection["from"]["departureTimestamp"]
    arrival = connection["to"]["arrivalTimestamp"]

    return (arrival - departure) / 60


def get_walking_duration(connection: dict) -> float:
    seconds = sum(
        section["walk"].get("duration") or 0
        for section in connection["sections"]
        if section.get("walk")
    )

    return seconds / 60


def print_connection(connection: dict, index: int) -> None:
    departure = format_time(connection["from"]["departure"])
    arrival = format_time(connection["to"]["arrival"])

    duration = get_duration(connection)
    walking = get_walking_duration(connection)

    print(f"\nConnection {index}")
    print("-" * 60)
    print(f"Departure:     {departure}")
    print(f"Arrival:       {arrival}")
    print(f"Duration:      {duration:.1f} min")
    print(f"Walking:       {walking:.1f} min")
    print(f"Transfers:     {connection['transfers']}")

    print("\nJourney sections:")

    for section in connection["sections"]:
        origin = section["departure"]["station"]["name"]
        destination = section["arrival"]["station"]["name"]

        section_departure = format_time(
            section["departure"].get("departure")
        )
        section_arrival = format_time(
            section["arrival"].get("arrival")
        )

        journey = section.get("journey")
        walk = section.get("walk")

        if journey:
            transport = (
                f"{journey.get('category', '')} "
                f"{journey.get('number', '')}"
            )

        elif walk:
            minutes = (walk.get("duration") or 0) / 60
            transport = f"Walk ({minutes:.1f} min)"

        else:
            transport = "Unknown"

        print(
            f"  {section_departure} - {section_arrival} | "
            f"{transport:<20} | "
            f"{origin} -> {destination}"
        )


def main() -> None:
    departure = datetime.now(ZoneInfo("Europe/Zurich"))

    print(f"Start: {START['address']}")
    print(f"Departure: {departure:%Y-%m-%d %H:%M}")

    for destination in DESTINATIONS:

        print("\n" + "=" * 80)
        print(f"Destination: {destination['address']}")
        print(f"Coordinates: {destination['coordinates']}")
        print("=" * 80)

        try:
            connections = get_connections(
                start=START["coordinates"],
                destination=destination["coordinates"],
                departure=departure,
            )

            if not connections:
                print("No connections found.")
                continue

            print(f"Connections returned: {len(connections)}")

            for index, connection in enumerate(connections, start=1):
                print_connection(connection, index)

        except (requests.RequestException, ValueError, KeyError) as error:
            print(f"ERROR: {error}")


if __name__ == "__main__":
    main()
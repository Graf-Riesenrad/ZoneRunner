from address_processing.address_decider import AddressDecider, AddressSelectionCancelled
from domain.address_location import AddressLocation


class ConsoleAddressDecider(AddressDecider):
    def decide(
        self, person_name: str, address: str, candidates: list[AddressLocation]
    ) -> AddressLocation:
        if not candidates:
            raise ValueError("At least one address candidate is required")

        print(f"Select an address for {person_name}: {address}")
        for index, candidate in enumerate(candidates, start=1):
            print(f"{index}. {candidate.address} ({candidate.latitude}, {candidate.longitude})")

        while True:
            try:
                selection = input("Enter a number or q to cancel: ").strip()
            except (EOFError, KeyboardInterrupt) as exc:
                raise AddressSelectionCancelled("Address selection cancelled") from exc

            if selection.lower() == "q":
                raise AddressSelectionCancelled("Address selection cancelled")
            try:
                index = int(selection)
            except ValueError:
                print("Enter a valid candidate number or q to cancel.")
                continue
            if 1 <= index <= len(candidates):
                return candidates[index - 1]
            print("Enter a valid candidate number or q to cancel.")

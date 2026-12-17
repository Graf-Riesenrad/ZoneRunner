import unittest
from unittest.mock import call, create_autospec

from address_processing.address_decider import AddressDecider, AddressSelectionCancelled
from address_processing.address_processor import AddressProcessor
from address_processing.geocoder import AddressNotFoundError, Geocoder
from domain.address_location import AddressLocation
from domain.person_with_locations import PersonWithLocations
from domain.person import Person


class AddressProcessorTests(unittest.TestCase):
    def setUp(self):
        self.geocoder = create_autospec(Geocoder, instance=True)
        self.decider = create_autospec(AddressDecider, instance=True)
        self.processor = AddressProcessor(self.geocoder, self.decider)
        self.home = AddressLocation("Home", 47.0, 8.0)
        self.first = AddressLocation("First", 47.1, 8.1)
        self.second = AddressLocation("Second", 47.2, 8.2)

    def test_processes_person_and_preserves_destination_order(self):
        self.geocoder.search.side_effect = [
            [self.home], [self.first, self.second], [self.first]
        ]
        self.decider.decide.return_value = self.second

        result = self.processor.process_person(Person("Name", "Home", ["Work", "School"]))

        self.assertEqual(result, PersonWithLocations("Name", self.home, [self.second, self.first]))
        self.assertEqual(self.geocoder.search.call_args_list, [
            call("Home"), call("Work"), call("School")
        ])
        self.decider.decide.assert_called_once_with(
            "Name", "Work", [self.first, self.second]
        )

    def test_missing_candidates_raise_address_not_found(self):
        self.geocoder.search.return_value = []

        with self.assertRaisesRegex(AddressNotFoundError, "Unknown"):
            self.processor.process_address("Name", "Unknown")
        self.decider.decide.assert_not_called()

    def test_geocoder_error_propagates(self):
        error = AddressNotFoundError("No matching address")
        self.geocoder.search.side_effect = error

        with self.assertRaises(AddressNotFoundError) as caught:
            self.processor.process_address("Name", "Unknown")
        self.assertIs(caught.exception, error)
        self.decider.decide.assert_not_called()

    def test_cancelled_selection_propagates(self):
        self.geocoder.search.return_value = [self.first, self.second]
        self.decider.decide.side_effect = AddressSelectionCancelled("Selection cancelled")

        with self.assertRaises(AddressSelectionCancelled):
            self.processor.process_person(Person("Name", "Home", []))

    def test_rejects_selection_outside_original_candidates(self):
        self.geocoder.search.return_value = [self.first, self.second]

        def select_added_candidate(person_name, address, candidates):
            candidates.append(self.home)
            return self.home

        self.decider.decide.side_effect = select_added_candidate
        with self.assertRaisesRegex(ValueError, "supplied candidates"):
            self.processor.process_address("Name", "Home")

    def test_rejects_none_as_selection(self):
        self.geocoder.search.return_value = [self.first, self.second]
        self.decider.decide.return_value = None

        with self.assertRaisesRegex(ValueError, "supplied candidates"):
            self.processor.process_address("Name", "Home")


if __name__ == "__main__":
    unittest.main()

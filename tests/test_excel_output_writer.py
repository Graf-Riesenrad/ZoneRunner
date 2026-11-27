import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

from excel_io.excel_output_writer import ExcelOutputWriter
from excel_io.excel_result_gateway import ExcelResultGateway
from services.result_gateway import ResultGateway
from services.needed_zones import NeededZones
from transport_route.route_load.person import Person


class ExcelOutputWriterTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "output.xlsx"
        self.writer = ExcelOutputWriter(str(self.path))

    def test_writes_aligned_destination_and_zone_columns_for_all_people(self):
        results = [
            NeededZones(
                Person("Alice", "Home", ["A", "B", "A", "D"]),
                [[110, 120], [130], [], [140, 150]],
            ),
            NeededZones(Person("Bob", "Other", ["C"]), [[160, 170]]),
        ]

        self.writer.save_to_file(results)

        workbook = load_workbook(self.path, data_only=True)
        self.addCleanup(workbook.close)
        self.assertEqual(workbook.sheetnames, ["Auswertung"])
        sheet = workbook["Auswertung"]
        self.assertEqual(sheet.freeze_panes, "A2")
        self.assertEqual(sheet.column_dimensions["A"].width, 22)
        self.assertEqual(sheet.column_dimensions["F"].width, 32)
        self.assertEqual(sheet.column_dimensions["G"].width, 23)
        rows = list(sheet.iter_rows(values_only=True))
        self.assertEqual(rows, [
            ("Name", "Adresse", "Zielort 1", "Zielort 2", "Zielort 3", "Zielort 4",
             "Zonen 1", "Zonen 2", "Zonen 3", "Zonen 4"),
            ("Alice", "Home", "A", "B", "A", "D", "110, 120", "130", None, "140, 150"),
            ("Bob", "Other", "C", None, None, None, "160, 170", None, None, None),
        ])

    def test_treats_person_text_as_literal_not_excel_formula(self):
        result = NeededZones(Person("=1+1", "Home", ["=2+2"]), [[110]])

        self.writer.save_to_file([result])

        workbook = load_workbook(self.path, read_only=True, data_only=False)
        self.addCleanup(workbook.close)
        sheet = workbook["Auswertung"]
        self.assertEqual(sheet["A2"].value, "=1+1")
        self.assertEqual(sheet["A2"].data_type, "s")
        self.assertEqual(sheet["C2"].value, "=2+2")
        self.assertEqual(sheet["C2"].data_type, "s")

    def test_empty_batch_has_name_and_address_headers(self):
        self.writer.save_to_file([])

        workbook = load_workbook(self.path, read_only=True, data_only=True)
        self.addCleanup(workbook.close)
        rows = list(workbook["Auswertung"].iter_rows(values_only=True))
        self.assertEqual(rows, [("Name", "Adresse")])

    def test_does_not_overwrite_existing_file(self):
        self.path.write_bytes(b"existing")

        with self.assertRaises(FileExistsError):
            self.writer.save_to_file([])

        self.assertEqual(self.path.read_bytes(), b"existing")

    def test_rejects_mismatched_destination_and_zone_counts(self):
        result = NeededZones(Person("Alice", "Home", ["A"]), [[110]])
        result.zone_packages.clear()

        with self.assertRaisesRegex(ValueError, "number of destinations"):
            self.writer.save_to_file([result])

        self.assertFalse(self.path.exists())

    def test_rejects_more_destination_columns_than_excel_supports(self):
        destinations = ["A"] * 8192
        result = NeededZones(Person("Alice", "Home", destinations), [[] for _ in destinations])

        with self.assertRaisesRegex(ValueError, "Excel.*column"):
            self.writer.save_to_file([result])

        self.assertFalse(self.path.exists())


class ExcelResultGatewayTests(unittest.TestCase):
    def test_saves_results_with_the_supplied_writer_and_propagates_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "output.xlsx"
            gateway = ExcelResultGateway(ExcelOutputWriter(str(path)))
            results = [
                NeededZones(Person("Alice", "Home", ["A", "B"]), [[110], [120, 130]]),
                NeededZones(Person("Bob", "Other", ["C"]), [[140]]),
            ]

            self.assertIsInstance(gateway, ResultGateway)
            gateway.save_result(results)

            workbook = load_workbook(path, read_only=True, data_only=True)
            try:
                rows = list(workbook["Auswertung"].iter_rows(values_only=True))
            finally:
                workbook.close()
            self.assertEqual(rows, [
                ("Name", "Adresse", "Zielort 1", "Zielort 2", "Zonen 1", "Zonen 2"),
                ("Alice", "Home", "A", "B", "110", "120, 130"),
                ("Bob", "Other", "C", None, "140", None),
            ])

            with self.assertRaises(FileExistsError):
                gateway.save_result(results)


if __name__ == "__main__":
    unittest.main()

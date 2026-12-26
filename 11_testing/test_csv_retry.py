"""Check the export example using fresh local SQLite databases."""

import runpy
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

solution = Path(__file__).resolve().parents[1] / "projects/05_csv_retry/solution.py"
example = runpy.run_path(str(solution))
make_report = example["make_report"]
save_report = example["save_report"]
experiment = example["experiment"]


class TestCsvRetry(TestCase):
    def test_report_includes_header_and_final_newline(self) -> None:
        self.assertEqual(make_report(2), b"id,total\n1,10\n2,20\n")

    def test_two_histories_can_produce_identical_files(self) -> None:
        report = make_report(200)
        with TemporaryDirectory() as folder:
            same = experiment(Path(folder) / "same.db", "export-1", report)
            new = experiment(Path(folder) / "new.db", "export-2", report)
        self.assertEqual(same, [report])
        self.assertEqual(new, [report, report])

    def test_changed_report_preserves_original(self) -> None:
        with TemporaryDirectory() as folder:
            database = Path(folder) / "one.db"
            save_report(database, "export-1", make_report(1))
            with self.assertRaises(ValueError):
                save_report(database, "export-1", make_report(2))
            with closing(sqlite3.connect(database)) as db:
                rows = db.execute("SELECT report FROM exports").fetchall()
            self.assertEqual(rows, [(make_report(1),)])

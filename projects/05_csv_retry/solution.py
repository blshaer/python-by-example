"""
================================================================================
Project 05: Retrying a CSV export
Difficulty: 🚀 Professional
================================================================================

Can you tell how many times a worker saved a report by looking at the CSV?

Concepts Used:
- CSV in memory
- SQLite transactions and primary keys
- Idempotency after a lost reply

================================================================================
"""

import argparse
import csv
import sqlite3
from contextlib import closing
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory


def make_report(rows: int) -> bytes:
    """Make a predictable file so we can compare every byte after a retry."""
    output = StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["id", "total"])
    for number in range(1, rows + 1):
        writer.writerow([number, number * 10])
    return output.getvalue().encode("utf-8")


def save_report(database: Path, request_id: str, report: bytes) -> None:
    """Store one result for a request. A retry must agree with that result."""
    # The transaction commits on normal exit. closing then closes the connection.
    with closing(sqlite3.connect(database)) as db, db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS exports "
            "(request_id TEXT PRIMARY KEY NOT NULL, report BLOB NOT NULL)"
        )
        db.execute(
            "INSERT INTO exports (request_id, report) VALUES (?, ?) "
            "ON CONFLICT(request_id) DO NOTHING",
            (request_id, report),
        )
        # A caller might accidentally reuse an old ID for a different report.
        (saved,) = db.execute(
            "SELECT report FROM exports WHERE request_id = ?", (request_id,)
        ).fetchone()
        if saved != report:
            raise ValueError("This request ID already belongs to a different report")


def experiment(database: Path, retry_id: str, report: bytes) -> list[bytes]:
    """Model the same lost reply in each experiment, starting with an empty DB."""
    save_report(database, "export-1", report)
    # Imagine the worker stopped here, after commit and before telling the caller.
    # The retry opens a new connection and knows only the ID and the input.
    save_report(database, retry_id, report)
    with closing(sqlite3.connect(database)) as db:
        return [row[0] for row in db.execute("SELECT report FROM exports")]


def main() -> None:
    parser = argparse.ArgumentParser(description="Retry a CSV write offline.")
    parser.add_argument("--compare", type=Path, help="check a local 200-row sample")
    args = parser.parse_args()
    report = make_report(200)
    with TemporaryDirectory() as folder:
        same = experiment(Path(folder) / "same.db", "export-1", report)
        new = experiment(Path(folder) / "new.db", "export-2", report)

    print(f"Saved exports with the same request ID: {len(same)}")
    print(f"Saved exports with a new request ID: {len(new)}")
    identical = all(data == report for data in same + new)
    print(f"All saved files match the original: {identical}")
    if args.compare:
        # Read one extra byte so a longer file with a matching prefix fails too.
        try:
            with args.compare.open("rb") as sample:
                data = sample.read(len(report) + 1)
        except OSError:
            raise SystemExit("Cannot read the comparison file.") from None
        if data != report:
            raise SystemExit("File differs from the 200-row sample.")
        print(f"File matches all {len(report)} bytes. Write count remains unknown.")


if __name__ == "__main__":
    main()

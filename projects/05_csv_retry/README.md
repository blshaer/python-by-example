# Project 05 · Retrying a CSV Export

## Difficulty

Professional · Python 3.10+ with SQLite, standard library only

## Challenge

In [Project 02](../02_expense_tracker/) you can add a CSV export. Imagine
a background worker saves the report. It finishes writing, but the
caller never gets a reply. Should the caller assign a new ID on retry?

Build two experiments. Predict the number of exports in each database
and whether you can tell the difference by opening one of the CSVs.

1. Make a synthetic CSV with the header `id,total`. Use IDs 1 through 200
   and a total of ten times each ID. End every line with a single LF.
2. Store the CSV bytes and a request ID together in a SQLite table.
   Make the ID the primary key. Commit and close the connection.
3. Model a lost reply by retrying from a fresh connection. In one
   experiment reuse the ID. In the other start with a fresh database,
   repeat the first write and retry with a new ID.
4. Count saved exports and compare their contents. What happens if the
   ID stays the same but the input changes? Protect the original result.

## Run the solution

From this folder, run `python solution.py`. It works offline and deletes
both temporary databases on exit.

```text
Saved exports with the same request ID: 1
Saved exports with a new request ID: 2
All saved files match the original: True
```

The ID belongs to the request. A unique key makes a repeated request
idempotent here, which means repeating it leaves the same saved result.
Two separate requests can legitimately have identical files. Counting
distinct CSV contents would hide that difference.

In `experiment`, try passing `make_report(199)` to the second call to
`save_report`. Reusing the original ID should raise `ValueError`.
This example stores the file inside SQLite.
A separate upload or email would need its own protection against retries.

## Optional comparison

Make a file in a Python session in this folder. Use a new filename.

```python
from solution import make_report

with open("report.csv", "xb") as output:
    output.write(make_report(200))
```

Run `python solution.py --compare report.csv` in your terminal. Append
a blank line to a copy and compare it again. The check reads the file
locally and catches even one extra byte.

## Compare attempts with writes

The [Primitive Systems Python example](https://github.com/primitivesystemsdev/examples/blob/c2ac3b28553198d44224ce9447fa4bb404682321/python/README.md#verify-a-free-hosted-export-from-python)
uses the same 1,593 bytes. Its offline `--check-local` prints
`sameIdWrites` and `changedIdWrites`. How do they compare with your counts?

If you have a verified CSV and receipt from the hosted exercise, try
`--compare` with that file. Keep it private. Use only a download that the
client confirmed with exit code 0 and `Saved the verified CSV in the current directory.`
You can finish this project without starting a hosted job.

Does a matching file tell you how many times the worker ran? Compare
`attempts` in the receipt (exit codes 42 and 0) with `writes` (one).
Which value would you check to decide whether two reports were saved?

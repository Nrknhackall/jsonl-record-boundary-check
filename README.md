# JSONL Record Boundary Check

Validate newline-delimited JSON as one independent JSON value per nonblank physical line. Reports valid record count and line/column diagnostics; blank lines are ignored. A JSON array on a line is one record. Input is read only.

```powershell
python jsonl_record_boundary_check.py events.jsonl
```

Exit status is 0 for valid records, 1 for invalid JSON lines, and 2 for input errors. Requires Python 3.10+.

Run tests with `python -m unittest discover -s tests -v`.

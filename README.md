# JSONL Record Boundary Check

Validate newline-delimited JSON as one independent RFC 8259 JSON value per nonblank physical line. Reports valid record count and line/column diagnostics; blank lines are ignored. CRLF, LF, and CR separate records, while Unicode separators inside JSON strings remain data. Non-standard constants such as NaN and Infinity are rejected. A JSON array on a line is one record. Input is read only.

```powershell
python jsonl_record_boundary_check.py events.jsonl
```

Exit status is 0 for valid records, 1 for invalid JSON lines or a record that exceeds the interpreter's JSON nesting limit, and 2 for input errors. Nesting-limit failures are reported with line diagnostics instead of terminating the process. Requires Python 3.10+.

Run tests with `python -m unittest discover -s tests -v`.

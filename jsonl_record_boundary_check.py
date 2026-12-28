"""Validate JSON Lines files one record per nonblank physical line."""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

def _reject_nonstandard_constant(_value: str) -> None:
    raise ValueError("non-standard JSON constant")

def _ignore_number(_value: str) -> None:
    # This tool validates JSON syntax, not numeric values. Avoid rejecting a
    # valid number because Python's int/float conversion has implementation limits.
    return None

def validate(text: str) -> dict[str, object]:
    records = 0
    errors = []
    for line_no, line in enumerate(re.split(r"\r\n|\n|\r", text), 1):
        if not line.strip(" \t"): continue
        try:
            json.loads(line, parse_constant=_reject_nonstandard_constant,
                       parse_int=_ignore_number, parse_float=_ignore_number)
            records += 1
        except json.JSONDecodeError as exc:
            errors.append({"line": line_no, "column": exc.colno, "message": exc.msg})
        except ValueError as exc:
            errors.append({"line": line_no, "column": 1, "message": str(exc)})
        except RecursionError:
            errors.append({"line": line_no, "column": 1, "message": "JSON nesting exceeds the parser limit"})
    return {"recordCount": records, "errorCount": len(errors), "errors": errors, "valid": not errors}

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate JSON Lines input with physical line diagnostics.")
    parser.add_argument("input", type=Path)
    args = parser.parse_args(argv)
    try: text = args.input.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        print(f"error: {exc}", file=sys.stderr); return 2
    result = {"file": str(args.input), **validate(text)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1

if __name__ == "__main__": raise SystemExit(main())

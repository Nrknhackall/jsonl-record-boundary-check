import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from jsonl_record_boundary_check import main, validate

class JsonlTests(unittest.TestCase):
    def test_multiple_records(self):
        result = validate('{"a":1}\n[2]\n"text"')
        self.assertEqual(result["recordCount"], 3)
        self.assertTrue(result["valid"])
    def test_error_line_and_column(self):
        result = validate('{"ok":true}\n{bad}\n{}')
        self.assertFalse(result["valid"])
        self.assertEqual(result["errors"][0]["line"], 2)
        self.assertGreater(result["errors"][0]["column"], 0)
    def test_blank_lines_skipped(self):
        self.assertEqual(validate("\n{}\n  \n[]")["recordCount"], 2)
    def test_json_array_is_single_record(self):
        self.assertEqual(validate("[1,2,3]")["recordCount"], 1)

    def test_unicode_line_separator_stays_inside_json_string(self):
        result = validate('"before\u2028after"')
        self.assertTrue(result["valid"])
        self.assertEqual(result["recordCount"], 1)

    def test_non_json_unicode_whitespace_is_not_a_blank_line(self):
        for value in ("\u2028", "\u00a0", "\v"):
            with self.subTest(value=ascii(value)):
                result = validate(value)
                self.assertFalse(result["valid"])
                self.assertEqual(result["errorCount"], 1)

    def test_nonstandard_numeric_constants_are_rejected(self):
        result = validate("NaN\nInfinity\n-Infinity")
        self.assertEqual(result["recordCount"], 0)
        self.assertEqual(result["errorCount"], 3)
        self.assertTrue(all(error["message"] == "non-standard JSON constant" for error in result["errors"]))

    def test_large_valid_json_integer_is_accepted(self):
        result = validate("9" * 5000)
        self.assertTrue(result["valid"])
        self.assertEqual(result["recordCount"], 1)
        self.assertEqual(result["errorCount"], 0)

    def test_parser_recursion_limit_is_reported_as_a_record_error(self):
        with patch("jsonl_record_boundary_check.json.loads", side_effect=RecursionError):
            result = validate("[[[0]]]")
        self.assertEqual(result["recordCount"], 0)
        self.assertEqual(result["errors"], [{"line": 1, "column": 1, "message": "JSON nesting exceeds the parser limit"}])
        self.assertFalse(result["valid"])

    def test_cli_returns_findings_for_nonstandard_constants(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.jsonl"
            path.write_text("NaN\n", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([str(path)]), 1)
            self.assertEqual(json.loads(output.getvalue())["errors"][0]["line"], 1)
    def test_empty(self):
        self.assertTrue(validate("")["valid"])

if __name__ == "__main__": unittest.main()

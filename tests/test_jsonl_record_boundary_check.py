import unittest
from jsonl_record_boundary_check import validate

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
    def test_empty(self):
        self.assertTrue(validate("")["valid"])

if __name__ == "__main__": unittest.main()

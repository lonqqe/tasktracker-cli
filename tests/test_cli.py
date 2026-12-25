"""Тесты проверки аргументов командной строки."""

import unittest

from main import non_negative_int, parse_args


class TestCLI(unittest.TestCase):

    def test_non_negative_int_accepts_zero(self):
        self.assertEqual(non_negative_int("0"), 0)

    def test_non_negative_int_accepts_positive_number(self):
        self.assertEqual(non_negative_int("7"), 7)

    def test_non_negative_int_rejects_negative_number(self):
        with self.assertRaises(Exception):
            non_negative_int("-1")

    def test_non_negative_int_rejects_text(self):
        with self.assertRaises(Exception):
            non_negative_int("abc")

    def test_parser_rejects_negative_due_days(self):
        with self.assertRaises(SystemExit) as error:
            parse_args(["-i", "data/input.json", "--due-within-days", "-1"])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()

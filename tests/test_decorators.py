"""Тесты декораторов."""

import sys
from pathlib import Path
_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))


import unittest

from tasktracker.decorators import count_calls, log_calls, retry


class TestDecorators(unittest.TestCase):
    def test_count_calls(self):
        @count_calls
        def double(value):
            return value * 2

        self.assertEqual(double(3), 6)
        self.assertEqual(double(4), 8)
        self.assertEqual(double.call_count, 2)

    def test_log_calls_returns_result(self):
        @log_calls
        def add(left, right):
            return left + right

        self.assertEqual(add(2, 5), 7)

    def test_retry_succeeds_after_failure(self):
        attempts = {"count": 0}

        @retry(times=3)
        def sometimes_fails():
            attempts["count"] += 1
            if attempts["count"] < 2:
                raise ValueError("temporary")
            return "ok"

        self.assertEqual(sometimes_fails(), "ok")
        self.assertEqual(attempts["count"], 2)


if __name__ == "__main__":
    unittest.main()

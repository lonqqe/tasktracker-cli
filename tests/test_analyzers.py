"""Тесты класса-анализатора."""

import sys
from pathlib import Path
_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))


import unittest

from tasktracker.analyzers import TaskBoard
from tasktracker.factories import create_status_filter


class TestTaskBoard(unittest.TestCase):
    def setUp(self):
        self.tasks = [
            {"id": 1, "status": "open"},
            {"id": 2, "status": "done"},
        ]

    def test_filter_and_length(self):
        board = TaskBoard(self.tasks)
        board(create_status_filter("open"))
        self.assertEqual(len(board), 1)

    def test_history_and_string(self):
        board = TaskBoard(self.tasks)
        board(create_status_filter("open"))
        self.assertEqual(board.history(), ["status_filter"])
        self.assertIn("TaskBoard", str(board))



    def test_initial_list_is_copied(self):
        board = TaskBoard(self.tasks)
        self.tasks.append({"id": 3, "status": "open"})
        self.assertEqual(len(board), 2)

if __name__ == "__main__":
    unittest.main()

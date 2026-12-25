"""Тесты класса-конвейера."""

import sys
from pathlib import Path
_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))


import unittest

from tasktracker.factories import create_priority_filter, create_status_filter
from tasktracker.pipeline import TaskPipeline


class TestTaskPipeline(unittest.TestCase):
    def setUp(self):
        self.tasks = [
            {"id": 1, "priority": 1, "status": "open"},
            {"id": 2, "priority": 4, "status": "open"},
            {"id": 3, "priority": 5, "status": "done"},
        ]

    def test_process(self):
        filters = [create_status_filter("open"), create_priority_filter(3)]
        pipeline = TaskPipeline(filters)
        result = pipeline.process(self.tasks, verbose=False)
        self.assertEqual([task["id"] for task in result], [2])

    def test_length_and_iteration(self):
        filters = [create_status_filter("open"), create_priority_filter(2)]
        pipeline = TaskPipeline(filters)
        self.assertEqual(len(pipeline), 2)
        self.assertEqual(list(pipeline), filters)


if __name__ == "__main__":
    unittest.main()

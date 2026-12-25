"""Тесты фабрик фильтрации задач."""

import sys
from pathlib import Path
_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))


import unittest
from datetime import date, timedelta

from tasktracker.factories import (
    create_deadline_filter,
    create_pipeline,
    create_priority_filter,
    create_status_filter,
)


class TestFactories(unittest.TestCase):
    def setUp(self):
        self.tasks = [
            {"id": 1, "priority": 1, "status": "done", "deadline": str(date.today())},
            {
                "id": 2, "priority": 3, "status": "open",
                "deadline": str(date.today() + timedelta(days=2)),
            },
            {
                "id": 3, "priority": 5, "status": "open",
                "deadline": str(date.today() + timedelta(days=5)),
            },
        ]

    def test_priority_filter(self):
        result = create_priority_filter(3)(self.tasks)
        self.assertEqual([task["id"] for task in result], [2, 3])

    def test_status_filter(self):
        result = create_status_filter("open")(self.tasks)
        self.assertEqual([task["id"] for task in result], [2, 3])

    def test_deadline_filter(self):
        result = create_deadline_filter(2)(self.tasks)
        self.assertEqual([task["id"] for task in result], [1, 2])

    def test_empty_input(self):
        self.assertEqual(create_priority_filter(1)([]), [])

    def test_pipeline_factory(self):
        filters = [create_status_filter("open"), create_priority_filter(4)]
        pipeline = create_pipeline(filters)
        self.assertEqual([task["id"] for task in pipeline(self.tasks)], [3])


if __name__ == "__main__":
    unittest.main()

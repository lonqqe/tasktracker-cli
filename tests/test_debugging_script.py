"""Регрессионные тесты исправлений из Closure_2."""
import unittest
from debugging.fixed_closure_2 import (
    TASKS, TaskBoard, TaskPipeline, create_deadline_filter,
    create_pipeline, create_priority_filter, create_status_filter,
)


class TestFixedClosure2(unittest.TestCase):
    def test_priority_filter_keeps_minimum_and_higher(self):
        self.assertEqual(len(create_priority_filter(5)(TASKS)), 4)

    def test_status_filter_strips_whitespace(self):
        self.assertEqual(len(create_status_filter("open")(TASKS)), 5)

    def test_deadline_filter_skips_missing_deadline(self):
        self.assertEqual(len(create_deadline_filter(3)(TASKS)), 3)

    def test_pipeline_preserves_filter_order(self):
        result = create_pipeline([
            create_priority_filter(5), create_status_filter("open")
        ])(TASKS)
        self.assertEqual(len(result), 4)

    def test_board_copies_input_and_records_history(self):
        original = list(TASKS)
        board = TaskBoard(original)
        original.append({"title": "external"})
        self.assertEqual(len(board), 6)
        filter_func = create_priority_filter(5)
        board(filter_func)
        self.assertEqual(board.history(), [filter_func.__name__])

    def test_task_pipeline_processes_all_filters_and_returns_list(self):
        pipeline = TaskPipeline([
            create_priority_filter(5), create_status_filter("open")
        ])
        result = pipeline.process(TASKS)
        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 4)
        self.assertEqual(TaskPipeline([]).process(TASKS), TASKS)


if __name__ == "__main__":
    unittest.main()

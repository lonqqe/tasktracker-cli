"""Тесты класса TaskPipeline."""
from tasktracker.factories import create_priority_filter, create_status_filter
from tasktracker.pipeline import TaskPipeline


def test_process_applies_filters_sequentially(sample_tasks):
    pipeline = TaskPipeline([create_status_filter("open"), create_priority_filter(4)])
    assert [task["id"] for task in pipeline.process(sample_tasks)] == [3]


def test_len_returns_number_of_filters():
    assert len(TaskPipeline([create_status_filter("open"), create_priority_filter(2)])) == 2


def test_iter_yields_filters_in_original_order():
    filters = [create_status_filter("open"), create_priority_filter(2)]
    assert list(TaskPipeline(filters)) == filters


def test_empty_pipeline_returns_copy_of_input(sample_tasks):
    result = TaskPipeline([]).process(sample_tasks)
    assert result == sample_tasks
    assert result is not sample_tasks

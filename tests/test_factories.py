"""Тесты фабрик преобразователей на pytest."""
import pytest
from tasktracker.factories import (
    create_deadline_filter, create_pipeline, create_priority_filter, create_status_filter,
)


def test_priority_filter_keeps_tasks_at_or_above_threshold(sample_tasks):
    assert [task["id"] for task in create_priority_filter(3)(sample_tasks)] == [2, 3, 4]


def test_status_filter_selects_requested_status(sample_tasks):
    assert [task["id"] for task in create_status_filter("open")(sample_tasks)] == [2, 3]


def test_deadline_filter_includes_today_and_limit(sample_tasks):
    assert [task["id"] for task in create_deadline_filter(2)(sample_tasks)] == [1, 2]


def test_empty_input_returns_empty_list():
    assert create_priority_filter(1)([]) == []
    assert create_status_filter("open")([]) == []


@pytest.mark.parametrize(("threshold", "expected"), [(0, 4), (3, 3), (8, 1), (10, 0)])
def test_priority_filter_is_parametrized(sample_tasks, threshold, expected):
    assert len(create_priority_filter(threshold)(sample_tasks)) == expected


def test_factories_are_independent(sample_tasks):
    high_priority = create_priority_filter(5)
    open_status = create_status_filter("open")
    assert [task["id"] for task in high_priority(sample_tasks)] == [3, 4]
    assert [task["id"] for task in open_status(sample_tasks)] == [2, 3]


def test_create_pipeline_applies_filters_in_order(sample_tasks):
    pipeline = create_pipeline([create_status_filter("open"), create_priority_filter(4)])
    assert [task["id"] for task in pipeline(sample_tasks)] == [3]

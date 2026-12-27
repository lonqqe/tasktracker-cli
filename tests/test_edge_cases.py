"""Граничные случаи и обработка исключений."""
from datetime import date, timedelta
import pytest
from tasktracker.factories import create_deadline_filter, create_priority_filter, create_status_filter
from tasktracker.decorators import retry


def test_missing_priority_key_uses_default_zero():
    tasks = [{"id": 1}, {"id": 2, "priority": 3}]
    assert [task["id"] for task in create_priority_filter(1)(tasks)] == [2]


def test_no_items_pass_filter_returns_empty_result():
    assert create_status_filter("archived")([{"status": "open"}]) == []


def test_single_task_is_processed_correctly():
    task = {"id": 1, "priority": 5}
    assert create_priority_filter(5)([task]) == [task]


def test_deadline_filter_skips_missing_deadline():
    assert create_deadline_filter(3)([{"id": 1}]) == []


def test_invalid_deadline_format_raises_value_error():
    with pytest.raises(ValueError):
        create_deadline_filter(3)([{"deadline": "not-a-date"}])


def test_retry_propagates_exception_after_exhaustion():
    calls = []
    @retry(times=2)
    def fail():
        calls.append(1)
        raise RuntimeError("unavailable")
    with pytest.raises(RuntimeError, match="unavailable"):
        fail()
    assert len(calls) == 2

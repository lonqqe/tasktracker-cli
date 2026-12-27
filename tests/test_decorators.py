"""Тесты декораторов на pytest."""
import logging
import pytest
from tasktracker.decorators import count_calls, log_calls, retry


def test_log_calls_logs_call_and_returns_result(caplog):
    @log_calls
    def add(left, right):
        return left + right
    with caplog.at_level(logging.DEBUG, logger="tasktracker"):
        assert add(2, 5) == 7
    assert "Вызов 'add'" in caplog.text
    assert "Результат 'add': 7" in caplog.text


def test_count_calls_increments_counter():
    @count_calls
    def double(value):
        return value * 2
    assert double(3) == 6
    assert double(4) == 8
    assert double.call_count == 2


def test_count_calls_are_independent_between_functions():
    @count_calls
    def first(): return "first"
    @count_calls
    def second(): return "second"
    first(); first(); second()
    assert (first.call_count, second.call_count) == (2, 1)


def test_retry_succeeds_after_temporary_failures():
    attempts = {"count": 0}
    @retry(times=3)
    def sometimes_fails():
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise ValueError("temporary")
        return "ok"
    assert sometimes_fails() == "ok"
    assert attempts["count"] == 3


def test_retry_reraises_last_exception_after_all_attempts():
    @retry(times=2)
    def always_fails():
        raise ValueError("failure")
    with pytest.raises(ValueError, match="failure"):
        always_fails()


def test_decorators_preserve_function_metadata():
    @log_calls
    def documented_function():
        """Useful docstring."""
        return True
    assert documented_function.__name__ == "documented_function"
    assert documented_function.__doc__ == "Useful docstring."


def test_retry_rejects_zero_attempts():
    with pytest.raises(ValueError, match="не меньше 1"):
        retry(times=0)

"""Исходный багнутый вариант Closure_2, перенесённый из задания."""
from __future__ import annotations
import functools
from typing import Any, Callable
Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]

def create_priority_filter(min_priority: int) -> TaskFilter:
    def priority_filter(tasks: list[Task]) -> list[Task]:
        return [t for t in tasks if t.get('priority', 0) <= min_priority]  # BUG 1
    return priority_filter

def create_status_filter(status: str) -> TaskFilter:
    def status_filter(tasks: list[Task]) -> list[Task]:
        return [t for t in tasks if t.get('status', '') == status]  # BUG 2
    return status_filter

def create_deadline_filter(days_left: int) -> TaskFilter:
    def deadline_filter(tasks: list[Task]) -> list[Task]:
        return [t for t in tasks if t['days_left'] <= days_left]  # BUG 3
    return deadline_filter

def create_pipeline(filters: list[TaskFilter]) -> TaskFilter:
    def pipeline(tasks: list[Task]) -> list[Task]:
        result = tasks
        for func in reversed(filters):  # BUG 4
            result = func(result)
        return result
    return pipeline

def log_calls(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__} -> {result}")  # BUG 5: print instead of logging
        return result
    return wrapper

class TaskBoard:
    def __init__(self, tasks: list[Task]):
        self._tasks = tasks  # BUG 6: shared external list
        self._history: list[str] = []
    def __call__(self, filter_func: TaskFilter) -> None:
        self._tasks = filter_func(self._tasks)
        # BUG 6: operation is not recorded in history
    def __len__(self) -> int:
        return len(self._tasks)
    def history(self) -> list[str]:
        return list(self._history)

class TaskPipeline:
    def __init__(self, filters: list[TaskFilter]):
        self._filters = list(filters)
    def process(self, tasks: list[Task]) -> list[Task] | None:
        current = list(tasks)
        for func in self._filters:
            current = func(current)
            return current  # BUG 7: exits after first filter; no final result for empty filters

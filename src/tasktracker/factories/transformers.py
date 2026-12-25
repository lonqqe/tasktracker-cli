"""Фабрики функций для фильтрации и обработки списка задач."""

from __future__ import annotations

import datetime
from collections.abc import Callable
from typing import Any

Task = dict[str, Any]
TaskList = list[Task]
TaskFilter = Callable[[TaskList], TaskList]


def create_priority_filter(min_priority: int) -> TaskFilter:
    """Возвращает фильтр задач с приоритетом не ниже min_priority."""
    def priority_filter(tasks: TaskList) -> TaskList:
        return [task for task in tasks if task.get("priority", 0) >= min_priority]
    return priority_filter


def create_status_filter(status: str) -> TaskFilter:
    """Возвращает фильтр задач с указанным статусом."""
    def status_filter(tasks: TaskList) -> TaskList:
        return [task for task in tasks if task.get("status") == status]
    return status_filter


def create_deadline_filter(days_left: int) -> TaskFilter:
    """Возвращает фильтр задач со сроком от сегодня до days_left дней."""
    def deadline_filter(tasks: TaskList) -> TaskList:
        today = datetime.date.today()
        filtered = []
        for task in tasks:
            deadline = task.get("deadline")
            if isinstance(deadline, str):
                deadline = datetime.datetime.strptime(deadline, "%Y-%m-%d").date()
            if isinstance(deadline, datetime.date):
                delta = (deadline - today).days
                if 0 <= delta <= days_left:
                    filtered.append(task)
        return filtered
    return deadline_filter


def create_pipeline(filters: list[TaskFilter]) -> TaskFilter:
    """Возвращает функцию, последовательно применяющую переданные фильтры."""
    def pipeline(tasks: TaskList) -> TaskList:
        result = tasks
        for func in filters:
            result = func(result)
        return result
    return pipeline

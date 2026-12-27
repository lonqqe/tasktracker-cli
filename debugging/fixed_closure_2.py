"""Исправленная версия багнутого скрипта для варианта Closure_2."""
from __future__ import annotations

import functools
import logging
from typing import Any, Callable

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]
logger = logging.getLogger("tasktracker.debugging")


def create_priority_filter(min_priority: int) -> TaskFilter:
    def priority_filter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if task.get("priority", 0) >= min_priority]
    priority_filter.__name__ = f"priority_filter(>={min_priority})"
    return priority_filter


def create_status_filter(status: str) -> TaskFilter:
    expected = status.strip().casefold()
    def status_filter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if str(task.get("status", "")).strip().casefold() == expected]
    status_filter.__name__ = f"status_filter('{expected}')"
    return status_filter


def create_deadline_filter(days_left: int) -> TaskFilter:
    def deadline_filter(tasks: list[Task]) -> list[Task]:
        return [task for task in tasks if task.get("days_left") is not None
                and task["days_left"] <= days_left]
    deadline_filter.__name__ = f"deadline_filter(<={days_left})"
    return deadline_filter


def create_pipeline(filters: list[TaskFilter]) -> TaskFilter:
    def pipeline(tasks: list[Task]) -> list[Task]:
        result = list(tasks)
        for filter_func in filters:
            result = filter_func(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline


def log_calls(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        logger.debug("Вызов %s: args=%s kwargs=%s", func.__name__, args, kwargs)
        result = func(*args, **kwargs)
        logger.debug("Результат %s: %s", func.__name__, result)
        return result
    return wrapper


class TaskBoard:
    def __init__(self, tasks: list[Task] | None = None):
        self._tasks = list(tasks) if tasks is not None else []
        self._history: list[str] = []

    def __call__(self, filter_func: TaskFilter) -> None:
        self._tasks = filter_func(self._tasks)
        self._history.append(getattr(filter_func, "__name__", str(filter_func)))

    def __len__(self) -> int:
        return len(self._tasks)

    def history(self) -> list[str]:
        return list(self._history)


class TaskPipeline:
    def __init__(self, filters: list[TaskFilter]):
        self._filters = list(filters)

    def process(self, tasks: list[Task]) -> list[Task]:
        current = list(tasks)
        for filter_func in self._filters:
            name = getattr(filter_func, "__name__", str(filter_func))
            current = filter_func(current)
            logger.debug("[%s] осталось задач: %s", name, len(current))
        logger.info("Итоговый результат: %s задач", len(current))
        return current

    def __len__(self) -> int:
        return len(self._filters)


TASKS = [
    {"title": "Написать отчёт", "priority": 5, "status": "open ", "days_left": 3},
    {"title": "Исправить баг", "priority": 7, "status": "open", "days_left": 1},
    {"title": "Обновить документацию", "priority": 3, "status": "done", "days_left": 5},
    {"title": "Провести код-ревью", "priority": 5, "status": "open", "days_left": 3},
    {"title": "Подготовить релиз", "priority": 9, "status": "open", "days_left": 7},
    {"title": "Задача без дедлайна", "priority": 4, "status": "open"},
]

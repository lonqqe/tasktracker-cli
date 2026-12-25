"""Класс-конвейер последовательного применения фильтров к задачам."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]


class TaskPipeline:
    """Хранит последовательность фильтров и применяет её к задачам."""

    def __init__(self, filters: list[TaskFilter]) -> None:
        """Создаёт конвейер из списка фильтров."""
        self._filters = list(filters)

    def process(self, tasks: list[Task], verbose: bool = True) -> list[Task]:
        """Последовательно обрабатывает задачи; verbose включает подробный вывод."""
        current_tasks = tasks
        if verbose:
            print(
                "--- Запуск конвейера. Начальное количество задач: "
                f"{len(current_tasks)} ---"
            )
        for func in self._filters:
            name = getattr(func, "__name__", "unknown_filter")
            current_tasks = func(current_tasks)
            if verbose:
                print(f"После фильтра '{name}' осталось задач: {len(current_tasks)}")
                print(f"Текущий список: {current_tasks}")
        return current_tasks

    def __len__(self) -> int:
        """Возвращает количество фильтров в конвейере."""
        return len(self._filters)

    def __iter__(self):
        """Возвращает итератор по фильтрам конвейера."""
        return iter(self._filters)

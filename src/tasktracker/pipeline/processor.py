"""Класс-конвейер последовательного применения фильтров к задачам."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]


class TaskPipeline:
    """Хранит последовательность фильтров и применяет её к задачам."""

    def __init__(self, filters: list[TaskFilter]) -> None:
        self._filters = list(filters)
        self._logger = logging.getLogger("tasktracker")

    def process(self, tasks: list[Task], verbose: bool = False) -> list[Task]:
        """Последовательно обрабатывает задачи; шаги фиксируются на DEBUG."""
        current_tasks = list(tasks)
        self._logger.debug("Старт конвейера: %s задач", len(current_tasks))
        for func in self._filters:
            name = getattr(func, "__name__", "unknown_filter")
            current_tasks = func(current_tasks)
            self._logger.debug("После фильтра '%s' осталось задач: %s", name, len(current_tasks))
        self._logger.info("Обработка завершена: %s задач", len(current_tasks))
        return current_tasks

    def __len__(self) -> int:
        return len(self._filters)

    def __iter__(self):
        return iter(self._filters)

"""Класс-анализатор списка задач с историей фильтрации."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

Task = dict[str, Any]
TaskFilter = Callable[[list[Task]], list[Task]]


class TaskBoard:
    """Хранит задачи, применяет фильтры и записывает историю операций."""

    def __init__(self, initial_tasks: list[Task]) -> None:
        """Создаёт доску с начальным списком задач."""
        self._tasks = list(initial_tasks)
        self._history: list[str] = []
        self._logger = logging.getLogger("tasktracker")

    def __call__(self, filter_func: TaskFilter) -> TaskBoard:
        """Применяет фильтр к задачам и добавляет его имя в историю."""
        self._tasks = filter_func(self._tasks)
        name = getattr(filter_func, "__name__", "unknown_filter")
        self._history.append(name)
        self._logger.debug("TaskBoard применил фильтр %s; осталось задач: %s", name, len(self._tasks))
        return self

    def __len__(self) -> int:
        """Возвращает количество текущих задач."""
        return len(self._tasks)

    def __str__(self) -> str:
        """Возвращает краткое текстовое представление доски."""
        preview = self._tasks[:3]
        if len(self._tasks) > 3:
            return f"TaskBoard: {preview} ... (и еще {len(self._tasks) - 3} задач)"
        return f"TaskBoard: {preview}"

    def history(self) -> list[str]:
        """Возвращает историю применённых фильтров."""
        return list(self._history)

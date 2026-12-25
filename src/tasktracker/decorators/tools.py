"""Декораторы логирования, подсчёта вызовов и повторных попыток."""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import Any, TypeVar, cast

F = TypeVar("F", bound=Callable[..., Any])


def log_calls(func: F) -> F:
    """Печатает имя функции, аргументы и результат её вызова."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        print(
            f"[LOG] Вызов '{func.__name__}' с аргументами: "
            f"args={args}, kwargs={kwargs}"
        )
        result = func(*args, **kwargs)
        print(f"[LOG] Результат: {result}")
        return result
    return cast(F, wrapper)


def count_calls(func: F) -> F:
    """Добавляет функции атрибут call_count с количеством вызовов."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)
    wrapper.call_count = 0  # type: ignore[attr-defined]
    return cast(F, wrapper)


def retry(times: int = 3) -> Callable[[F], F]:
    """Повторяет вызов функции до times раз при возникновении исключения."""
    if times < 1:
        raise ValueError("times должен быть не меньше 1")

    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception: Exception | None = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as error:
                    last_exception = error
                    print(f"[RETRY] Попытка {attempt + 1} не удалась: {error}")
            if last_exception is not None:
                raise last_exception
            raise RuntimeError("Не удалось выполнить функцию")
        return cast(F, wrapper)
    return decorator

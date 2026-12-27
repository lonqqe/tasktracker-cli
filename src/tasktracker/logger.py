"""Настройка логирования проекта Task Tracker."""
from __future__ import annotations

import logging
from pathlib import Path


def setup_logging(log_file: Path, verbose: bool = False) -> logging.Logger:
    """Настраивает вывод логов в консоль и файл.

    В консоль выводятся INFO и выше, либо DEBUG при verbose=True.
    В файл всегда записываются все сообщения начиная с DEBUG.
    """
    logger = logging.getLogger("tasktracker")
    logger.setLevel(logging.DEBUG)
    logger.propagate = False

    # Повторный вызов настройки не должен дублировать сообщения.
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG if verbose else logging.INFO)
    console.setFormatter(formatter)

    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console)
    logger.addHandler(file_handler)
    return logger

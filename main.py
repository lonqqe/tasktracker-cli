"""Точка входа CLI-утилиты Task Tracker."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from tasktracker import __version__
from tasktracker.analyzers import TaskBoard
from tasktracker.decorators import log_calls
from tasktracker.factories import (
    create_deadline_filter,
    create_priority_filter,
    create_status_filter,
)
from tasktracker.logger import setup_logging
from tasktracker.pipeline import TaskPipeline


logger = logging.getLogger("tasktracker")


def non_negative_int(value: str) -> int:
    """Проверяет, что аргумент является неотрицательным целым числом."""
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "значение должно быть целым числом"
        ) from error

    if number < 0:
        raise argparse.ArgumentTypeError(
            "значение не может быть отрицательным"
        )
    return number


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Фильтрация и анализ задач из JSON-файла.",
        epilog=(
            "Пример: python main.py -i data/input.json "
            "--mode process --min-priority 3"
        ),
    )
    parser.add_argument(
        "-i", "--input", required=True, help="Путь к входному JSON-файлу"
    )
    parser.add_argument(
        "-o", "--output", default="data/output.json",
        help="Путь к выходному JSON-файлу (по умолчанию: data/output.json)",
    )
    parser.add_argument(
        "-m", "--mode", choices=("process", "analyze", "stats"),
        default="process", help="Режим работы: process, analyze или stats",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true",
        help="Подробный вывод шагов обработки",
    )
    parser.add_argument(
        "--min-priority", type=int, default=None,
        help="Минимальный приоритет задачи (целое число)",
    )
    parser.add_argument(
        "--status", type=str, default=None,
        help="Оставить задачи с указанным статусом, например open",
    )
    parser.add_argument(
        "--due-within-days", type=non_negative_int, default=None,
        help="Оставить задачи со сроком в ближайшие N дней",
    )
    return parser.parse_args(argv)


def write_log(message: str, level: str = "INFO") -> None:
    """Записывает сообщение через стандартный модуль logging."""
    getattr(logger, level.lower())(message)


def load_data(path_value: str) -> tuple[list[dict[str, Any]] | None, int]:
    """Загружает и проверяет список задач из JSON."""
    path = Path(path_value)

    try:
        if not path.exists():
            write_log(f"Ошибка: входной файл не найден: {path}", "ERROR")
            return None, 1

        if not path.is_file():
            write_log(f"Ошибка: путь не является файлом: {path}", "ERROR")
            return None, 1

        content = path.read_text(encoding="utf-8")

    except PermissionError:
        write_log(f"Ошибка: нет прав на чтение файла: {path}", "ERROR")
        return None, 1

    except OSError as error:
        write_log(f"Ошибка чтения файла {path}: {error}", "ERROR")
        return None, 1

    if not content.strip():
        write_log(
            "Предупреждение: входной файл пуст, продолжаю с пустым списком.",
            "WARNING",
        )
        return [], 0

    try:
        data = json.loads(content)
    except json.JSONDecodeError as error:
        write_log(
            f"Ошибка формата JSON в {path}: {error.msg} "
            f"(строка {error.lineno})",
            "ERROR",
        )
        return None, 3

    if not isinstance(data, list) or any(
        not isinstance(item, dict) for item in data
    ):
        write_log(
            "Ошибка формата: ожидается JSON-массив объектов задач.",
            "ERROR",
        )
        return None, 3

    required = {"id", "title", "priority", "status", "deadline"}

    for index, task in enumerate(data):
        if not required.issubset(task):
            missing = sorted(required - set(task))
            write_log(
                f"Ошибка структуры: задача #{index + 1}, "
                f"отсутствуют поля: {', '.join(missing)}",
                "ERROR",
            )
            return None, 3

        invalid_priority = not isinstance(
            task["priority"], (int, float)
        )
        invalid_priority = (
            invalid_priority or isinstance(task["priority"], bool)
        )

        if invalid_priority:
            write_log(
                f"Ошибка структуры: priority задачи #{index + 1} "
                "должен быть числом.",
                "ERROR",
            )
            return None, 3

        if (
            not isinstance(task["status"], str)
            or not isinstance(task["title"], str)
        ):
            write_log(
                f"Ошибка структуры: title/status задачи #{index + 1} "
                "должны быть строками.",
                "ERROR",
            )
            return None, 3

        if not isinstance(task["deadline"], str):
            write_log(
                f"Ошибка структуры: deadline задачи #{index + 1} "
                "должен быть строкой YYYY-MM-DD.",
                "ERROR",
            )
            return None, 3

        try:
            date.fromisoformat(task["deadline"])
        except ValueError:
            write_log(
                f"Ошибка структуры: неверная дата у задачи #{index + 1}: "
                f"{task['deadline']}",
                "ERROR",
            )
            return None, 3

    write_log(
        f"Загружен файл: {path} "
        f"({len(content)} символов, {len(data)} задач)"
    )
    return data, 0


def save_data(path_value: str, data: list[dict[str, Any]]) -> int:
    """Сохраняет задачи в JSON."""
    path = Path(path_value)

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as output_file:
            json.dump(data, output_file, ensure_ascii=False, indent=2)
            output_file.write("\n")

    except PermissionError:
        write_log(f"Ошибка: нет прав на запись файла: {path}", "ERROR")
        return 2

    except OSError as error:
        write_log(f"Ошибка записи файла {path}: {error}", "ERROR")
        return 2

    write_log(f"Результат сохранён: {path} ({len(data)} задач)")
    return 0


def build_filters(args: argparse.Namespace) -> list:
    """Создаёт фильтры на основе переданных аргументов."""
    filters = []

    if args.min_priority is not None:
        filters.append(create_priority_filter(args.min_priority))

    if args.status is not None:
        filters.append(create_status_filter(args.status))

    if args.due_within_days is not None:
        if args.due_within_days < 0:
            raise ValueError("--due-within-days не может быть отрицательным")
        filters.append(create_deadline_filter(args.due_within_days))

    return filters


def mode_process(data: list[dict[str, Any]], args: argparse.Namespace) -> int:
    """Обрабатывает задачи конвейером и сохраняет результат."""
    filters = build_filters(args)

    if not filters:
        write_log(
            "Предупреждение: фильтры не заданы — возвращаю исходные данные.",
            "WARNING",
        )
        result = data
    else:
        pipeline = TaskPipeline(filters)
        result = pipeline.process(data, verbose=args.verbose)

    return save_data(args.output, result)


def mode_analyze(data: list[dict[str, Any]], args: argparse.Namespace) -> int:
    """Применяет фильтры через анализатор и показывает его историю."""
    filters = build_filters(args)
    board = TaskBoard(data)

    if not filters:
        write_log(
            "Предупреждение: фильтры не заданы — анализируется исходный список.",
            "WARNING",
        )

    for filter_func in filters:
        board(filter_func)
        write_log(
            f"Применён фильтр: {filter_func.__name__}; "
            f"осталось задач: {len(board)}"
        )

    write_log(str(board))
    write_log(f"История фильтров: {board.history()}")
    write_log(f"Количество задач: {len(board)}")
    write_log(
        f"Анализ завершён: {len(board)} задач, фильтров: {len(filters)}"
    )
    return 0


def mode_stats(data: list[dict[str, Any]], args: argparse.Namespace) -> int:
    """Показывает статистику по задачам."""
    del args

    priorities = [task["priority"] for task in data]
    today = date.today()

    overdue = sum(
        date.fromisoformat(task["deadline"]) < today
        and task["status"] != "done"
        for task in data
    )

    statuses: dict[str, int] = {}
    for task in data:
        statuses[task["status"]] = statuses.get(task["status"], 0) + 1

    write_log(f"Всего задач: {len(data)}")
    write_log(f"Распределение по статусам: {statuses}")

    if priorities:
        write_log(
            f"Диапазон приоритетов: {min(priorities)} – {max(priorities)}"
        )
        write_log(
            f"Средний приоритет: {sum(priorities) / len(priorities):.2f}"
        )
    else:
        write_log("Диапазон приоритетов: нет данных")
        write_log("Средний приоритет: нет данных")

    write_log(f"Просроченных незавершённых задач: {overdue}")
    write_log(f"Статистика сформирована для {len(data)} задач")
    return 0


def _run_mode(data: list[dict[str, Any]], args: argparse.Namespace) -> int:
    """Вызывает выбранный обработчик режима."""
    handlers = {
        "process": mode_process,
        "analyze": mode_analyze,
        "stats": mode_stats,
    }
    return handlers[args.mode](data, args)


def main(argv: list[str] | None = None) -> int:
    """Главная функция CLI; возвращает код завершения."""
    args = parse_args(argv)
    setup_logging(ROOT / "data" / "app.log", verbose=args.verbose)

    write_log(f"Запуск Task Tracker CLI v{__version__}")
    write_log(f"Аргументы: {vars(args)}", "DEBUG")

    try:
        data, code = load_data(args.input)

        if code != 0 or data is None:
            return code

        write_log(f"Загружено задач: {len(data)}", "DEBUG")

        runner = log_calls(_run_mode) if args.verbose else _run_mode
        code = runner(data, args)

        if code == 0:
            write_log("Работа завершена успешно")

        return code

    except ValueError as error:
        write_log(f"Ошибка аргументов: {error}", "ERROR")
        return 3


if __name__ == "__main__":
    sys.exit(main())

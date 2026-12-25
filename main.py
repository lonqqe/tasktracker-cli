"""Точка входа CLI-утилиты Task Tracker."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from tasktracker.analyzers import TaskBoard
from tasktracker.decorators import log_calls
from tasktracker.factories import (
    create_deadline_filter,
    create_priority_filter,
    create_status_filter,
)
from tasktracker.pipeline import TaskPipeline
from tasktracker import __version__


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
    """Добавляет запись в журнал; ошибки журналирования не прерывают работу."""
    log_path = ROOT / "data" / "app.log"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(f"[{timestamp}] [{level}] {message}\n")
    except OSError as error:
        print(f"Предупреждение: не удалось записать журнал: {error}", file=sys.stderr)


def load_data(path_value: str) -> tuple[list[dict[str, Any]] | None, int]:
    """Загружает и проверяет список задач из JSON; возвращает данные и код ошибки."""
    path = Path(path_value)
    try:
        if not path.exists():
            print(f"Ошибка: входной файл не найден: {path}", file=sys.stderr)
            write_log(f"Входной файл не найден: {path}", "ERROR")
            return None, 1
        if not path.is_file():
            print(f"Ошибка: путь не является файлом: {path}", file=sys.stderr)
            write_log(f"Путь не является файлом: {path}", "ERROR")
            return None, 1
        content = path.read_text(encoding="utf-8")
    except PermissionError:
        print(f"Ошибка: нет прав на чтение файла: {path}", file=sys.stderr)
        write_log(f"Нет прав на чтение: {path}", "ERROR")
        return None, 1
    except OSError as error:
        print(f"Ошибка чтения файла {path}: {error}", file=sys.stderr)
        write_log(f"Ошибка чтения {path}: {error}", "ERROR")
        return None, 1

    if not content.strip():
        print("Предупреждение: входной файл пуст, продолжаю с пустым списком.")
        write_log(f"Файл пуст: {path}", "WARNING")
        return [], 0

    try:
        data = json.loads(content)
    except json.JSONDecodeError as error:
        print(
            f"Ошибка формата JSON в {path}: {error.msg} "
            f"(строка {error.lineno})",
            file=sys.stderr,
        )
        write_log(f"Некорректный JSON в {path}: {error}", "ERROR")
        return None, 3

    if not isinstance(data, list) or any(not isinstance(item, dict) for item in data):
        print("Ошибка формата: ожидается JSON-массив объектов задач.", file=sys.stderr)
        write_log(f"Неверная структура данных в {path}", "ERROR")
        return None, 3

    required = {"id", "title", "priority", "status", "deadline"}
    for index, task in enumerate(data):
        if not required.issubset(task):
            missing = sorted(required - set(task))
            print(
                f"Ошибка структуры: задача #{index + 1}, "
                f"отсутствуют поля: {', '.join(missing)}",
                file=sys.stderr,
            )
            write_log(f"Неверная структура задачи #{index + 1}", "ERROR")
            return None, 3
        invalid_priority = not isinstance(task["priority"], (int, float))
        invalid_priority = invalid_priority or isinstance(task["priority"], bool)
        if invalid_priority:
            print(
                f"Ошибка структуры: priority задачи #{index + 1} "
                "должен быть числом.",
                file=sys.stderr,
            )
            write_log(f"Некорректный priority задачи #{index + 1}", "ERROR")
            return None, 3
        if not isinstance(task["status"], str) or not isinstance(task["title"], str):
            print(
                f"Ошибка структуры: title/status задачи #{index + 1} "
                "должны быть строками.",
                file=sys.stderr,
            )
            write_log(f"Некорректные поля задачи #{index + 1}", "ERROR")
            return None, 3
        if not isinstance(task["deadline"], str):
            print(
                f"Ошибка структуры: deadline задачи #{index + 1} "
                "должен быть строкой YYYY-MM-DD.",
                file=sys.stderr,
            )
            write_log(f"Некорректный deadline задачи #{index + 1}", "ERROR")
            return None, 3
        try:
            date.fromisoformat(task["deadline"])
        except ValueError:
            print(
                f"Ошибка структуры: неверная дата у задачи #{index + 1}: "
                f"{task['deadline']}",
                file=sys.stderr,
            )
            write_log(f"Некорректная дата задачи #{index + 1}", "ERROR")
            return None, 3

    write_log(f"Загружен файл: {path} ({len(content)} символов, {len(data)} задач)")
    return data, 0


def save_data(path_value: str, data: list[dict[str, Any]]) -> int:
    """Сохраняет задачи в JSON, создавая родительские каталоги при необходимости."""
    path = Path(path_value)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as output_file:
            json.dump(data, output_file, ensure_ascii=False, indent=2)
            output_file.write("\n")
    except PermissionError:
        print(f"Ошибка: нет прав на запись файла: {path}", file=sys.stderr)
        write_log(f"Нет прав на запись: {path}", "ERROR")
        return 2
    except OSError as error:
        print(f"Ошибка записи файла {path}: {error}", file=sys.stderr)
        write_log(f"Ошибка записи {path}: {error}", "ERROR")
        return 2
    write_log(f"Результат сохранён: {path} ({len(data)} задач)")
    return 0


def build_filters(args: argparse.Namespace) -> list:
    """Создаёт только те фильтры, параметры которых передал пользователь."""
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
        print("Предупреждение: фильтры не заданы — возвращаю исходные данные.")
        write_log("Фильтры не заданы; данные не изменены", "WARNING")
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
        print("Предупреждение: фильтры не заданы — анализируется исходный список.")
    for filter_func in filters:
        board(filter_func)
        print(f"Применён фильтр: {filter_func.__name__}; осталось задач: {len(board)}")
    print(board)
    print(f"История фильтров: {board.history()}")
    print(f"Количество задач: {len(board)}")
    write_log(f"Анализ завершён: {len(board)} задач, фильтров: {len(filters)}")
    return 0


def mode_stats(data: list[dict[str, Any]], args: argparse.Namespace) -> int:
    """Показывает предметную статистику по задачам."""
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
    print(f"Всего задач: {len(data)}")
    print(f"Распределение по статусам: {statuses}")
    if priorities:
        print(f"Диапазон приоритетов: {min(priorities)} – {max(priorities)}")
        print(f"Средний приоритет: {sum(priorities) / len(priorities):.2f}")
    else:
        print("Диапазон приоритетов: нет данных")
        print("Средний приоритет: нет данных")
    print(f"Просроченных незавершённых задач: {overdue}")
    write_log(f"Статистика сформирована для {len(data)} задач")
    return 0


def _run_mode(data: list[dict[str, Any]], args: argparse.Namespace) -> int:
    """Вызывает выбранный обработчик режима."""
    handlers = {"process": mode_process, "analyze": mode_analyze, "stats": mode_stats}
    return handlers[args.mode](data, args)


def main(argv: list[str] | None = None) -> int:
    """Главная функция CLI; возвращает код завершения."""
    args = parse_args(argv)
    write_log(f"Запуск Task Tracker CLI v{__version__}")
    write_log(f"Аргументы: {vars(args)}")
    try:
        data, code = load_data(args.input)
        if code != 0 or data is None:
            return code
        if args.verbose:
            print(f"Загружено задач: {len(data)}")
        runner = log_calls(_run_mode) if args.verbose else _run_mode
        code = runner(data, args)
        if code == 0:
            write_log("Работа завершена успешно")
        return code
    except ValueError as error:
        print(f"Ошибка аргументов: {error}", file=sys.stderr)
        write_log(str(error), "ERROR")
        return 3


if __name__ == "__main__":
    sys.exit(main())

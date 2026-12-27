# Task Tracker CLI

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Консольная утилита для загрузки, фильтрации, анализа и получения статистики по задачам из JSON-файла. Проект выполнен на основе лабораторной работы № 8, вариант **Closure_2**.

## 1. Вариант и предметная область

Вариант ЛР № 8: **Closure_2**. Предметная область — задачи (Task Tracker). Каждая задача представлена словарём с полями `id`, `title`, `priority`, `status` и `deadline`.

## 2. Формат входных данных

Используется JSON (`list[dict]`), потому что каждая задача содержит несколько именованных полей, которые удобнее хранить в структурированном формате.

Пример `data/input.json`:

```json
[
  {
    "id": 1,
    "title": "Купить продукты",
    "priority": 1,
    "status": "done",
    "deadline": "2026-12-23"
  },
  {
    "id": 2,
    "title": "Написать лабораторную",
    "priority": 3,
    "status": "open",
    "deadline": "2026-12-25"
  }
]
```

Обязательные поля задачи: `id`, `title`, `priority`, `status`, `deadline`. Приоритет должен быть числом, статус — строкой, срок — датой в формате `YYYY-MM-DD`.

## 3. Структура проекта

```text
 task-tracker-cli/
 ├── README.md
 ├── REPORT.md
 ├── LICENSE
 ├── requirements.txt
 ├── pyproject.toml
 ├── .gitignore
 ├── main.py
 ├── data/
 │   └── input.json
 ├── src/
 │   ├── tasktracker_cli.py
 │   └── tasktracker/
 │       ├── __init__.py
 │       ├── factories/
 │       │   ├── __init__.py
 │       │   └── transformers.py
 │       ├── decorators/
 │       │   ├── __init__.py
 │       │   └── tools.py
 │       ├── analyzers/
 │       │   ├── __init__.py
 │       │   └── analyzer.py
 │       └── pipeline/
 │           ├── __init__.py
 │           └── processor.py
 ├── tests/
 │   ├── __init__.py
 │   ├── test_factories.py
 │   ├── test_decorators.py
 │   ├── test_analyzers.py
 │   ├── test_cli.py
 │   └── test_pipeline.py
 └── examples/
     └── demo_usage.sh
```

## 4. Требования и установка

- Python 3.10 или новее.
- Внешние зависимости отсутствуют.

```bash
python --version
```

Для запуска из корня проекта используется `main.py`. Пакет расположен в `src/tasktracker`; точка входа добавляет каталог `src` в `sys.path`, поэтому отдельная установка не требуется.

## 5. Примеры запуска

```bash
# Справка
python main.py --help

# Конвейер: оставить задачи с приоритетом не ниже 3
python main.py -i data/input.json -o data/output.json --mode process --min-priority 3

# Фильтрация по статусу
python main.py -i data/input.json --mode process --status open -v

# Задачи со сроком в ближайшие 7 дней
python main.py -i data/input.json --mode process --due-within-days 7

# Анализатор: применить фильтры и показать историю
python main.py -i data/input.json --mode analyze --min-priority 2 --status open

# Сводная статистика
python main.py -i data/input.json --mode stats
```

Если специфичные фильтры не заданы, утилита предупреждает и возвращает исходные данные без изменений.

## 6. Аргументы CLI

| Аргумент | Тип | По умолчанию | Описание |
|---|---|---:|---|
| `-i`, `--input` | `str` | обязателен | Путь к входному JSON |
| `-o`, `--output` | `str` | `data/output.json` | Путь к выходному JSON (режим `process`) |
| `-m`, `--mode` | выбор | `process` | `process`, `analyze` или `stats` |
| `-v`, `--verbose` | флаг | выключен | Подробный вывод шагов конвейера |
| `--min-priority` | `int` | не задан | Минимальный приоритет задачи |
| `--status` | `str` | не задан | Оставить задачи с указанным статусом |
| `--due-within-days` | `int` | не задан | Оставить задачи со сроком от сегодня до указанного числа дней |

Режимы:
- `process` — применяет заданные фильтры через `TaskPipeline` и сохраняет JSON-результат.
- `analyze` — применяет фильтры через `TaskBoard`, показывает число оставшихся задач и историю операций.
- `stats` — показывает общее число задач, распределение по статусам, диапазон приоритетов и число просроченных задач.
### Проверка аргументов командной строки

Для параметра `--due-within-days` предусмотрена проверка входных данных.

Параметр принимает только целые неотрицательные числа. Это позволяет избежать ошибок при обработке задач и некорректных значений фильтрации.

Пример правильного использования:

```bash
python main.py -i data/input.json --mode process --due-within-days 7
```

Если пользователь укажет отрицательное число или текст вместо числа, программа выведет сообщение об ошибке и завершит выполнение с кодом 2.

Таким образом, проверка выполняется непосредственно на этапе разбора аргументов командной строки.
## 7. Тестирование (ЛР №12)

Установите инструменты тестирования:

```bash
pip install -r requirements.txt
```

Запуск всех тестов:

```bash
pytest tests/ -v
```

В проекте используются фикстуры `pytest.fixture`, параметризация `pytest.mark.parametrize`,
проверка исключений `pytest.raises`, а также встроенные фикстуры `caplog`.
Набор включает тесты фабрик, декораторов, `TaskBoard`, `TaskPipeline`, CLI,
логирования и граничных случаев.

## 8. Покрытие кода

Запуск измерения и просмотр отчёта:

```bash
coverage run -m pytest tests/ -v
coverage report
coverage html
```

HTML-отчёт создаётся в `htmlcov/index.html`. Конфигурация `.coveragerc` ограничивает
измерение прикладным пакетом `src/tasktracker`, чтобы отдельно оценивать покрытие
исходного кода, а не тестов и вспомогательных скриптов. Подробный результат и анализ
приведены в [REPORT_COVERAGE.md](REPORT_COVERAGE.md).

## 9. Файловые ошибки и коды возврата

| Ситуация | Код |
|---|---:|
| Успешная работа / пустой файл | `0` |
| Файл отсутствует, путь указывает на папку или нет прав на чтение | `1` |
| Нет прав на запись | `2` |
| Некорректный JSON или структура данных | `3` |

Журнал дописывается в `data/app.log` в формате `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`.

## 10. Отчёт о проверке

Подробный отчёт с результатами тестов и проверкой ошибочных сценариев находится в [REPORT.md](REPORT.md).

## 11. Git и публикация

История проекта содержит коммиты Conventional Commits и две feature-ветки, слитые в `main`.

**Репозиторий GitHub:** https://github.com/lonqqe/tasktracker-cli

Клонирование:

```bash
git clone https://github.com/lonqqe/tasktracker-cli.git
cd tasktracker-cli
```

Отправка последующих изменений:

```bash
git push origin main
```
## 12. Логирование

Логирование настроено модулем `logging` в `src/tasktracker/logger.py`. Сообщения записываются одновременно в консоль и `data/app.log`; файл открывается в режиме дозаписи (`a`). Формат: `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`. В файл попадают уровни DEBUG и выше. Без `-v` консоль показывает INFO, WARNING и ERROR; с `-v` также показываются DEBUG-сообщения. Декоратор `log_calls` и каждый шаг `TaskPipeline` используют DEBUG.

```bash
python main.py -i data/input.json --mode process --min-priority 2 --status open
python main.py -i data/input.json --mode process --min-priority 2 --status open -v
```

## 13. Отладка

Для отладки в VS Code или PyCharm установите breakpoint слева от номера строки и запустите файл через Debug (VS Code: F5; PyCharm: Shift+F9). Используйте Step Over/Step Into и окно Variables, чтобы просматривать значения переменных. Не используйте `print()` для поиска ошибок. Исходный и исправленный варианты упражнения Closure_2 находятся в `debugging/`. Таблица семи найденных дефектов, их проявлений и исправлений приведена в [REPORT_DEBUGGING.md](REPORT_DEBUGGING.md).

## 14. Профилирование

Профилирование выполняется на исправленном проекте. Команда cProfile: 

```bash
python -m cProfile -s cumulative main.py -i data/input.json --mode process --min-priority 2 --status open
```

Для сравнения режимов и измерения фильтров через `timeit` используйте: 

```bash
python tools/profile_project.py
```

Результаты Top-5, сравнение `process`/`analyze`/`stats` и рекомендации находятся в [REPORT_PROFILING.md](REPORT_PROFILING.md); исходные выводы — в `reports/`.

## 15. Автор и группа

- Автор: Васильев Константин
- Группа: ИТ-3

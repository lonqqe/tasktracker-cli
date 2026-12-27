# Task Tracker CLI

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

Консольная утилита для загрузки, фильтрации, анализа и получения статистики по задачам из JSON-файла. Проект выполнен на основе лабораторной работы № 8, вариант **Closure_2**.

## 1. Вариант и предметная область

Вариант ЛР № 8: **Closure_2**. Предметная область — задачи (Task Tracker).

Каждая задача представлена словарём с полями `id`, `title`, `priority`, `status` и `deadline`.

## 2. Формат входных данных

Используется JSON (`list[dict]`), поскольку каждая задача содержит несколько именованных полей, которые удобно хранить в структурированном формате.

Пример `data/input.json`:

```json
[
  {
    "id": 1,
    "title": "Купить продукты",
    "priority": 1,
    "status": "done",
    "deadline": "2027-01-15"
  },
  {
    "id": 2,
    "title": "Написать лабораторную",
    "priority": 3,
    "status": "open",
    "deadline": "2027-01-20"
  }
]
```

Обязательные поля задачи: `id`, `title`, `priority`, `status`, `deadline`.

Приоритет должен быть числом, статус — строкой, срок — датой в формате `YYYY-MM-DD`.

## 3. Структура проекта

```text
task-tracker-cli/
├── README.md
├── LICENSE
├── requirements.txt
├── pyproject.toml
├── .gitignore
├── .coveragerc
├── main.py
├── REPORT.md
├── REPORT_COVERAGE.md
├── REPORT_DEBUGGING.md
├── REPORT_PROFILING.md
├── data/
│   ├── input.json
│   ├── output.json
│   ├── profile-output.json
│   └── app.log
├── debugging/
│   ├── buggy_closure_2.py
│   └── fixed_closure_2.py
├── examples/
│   └── demo_usage.sh
├── reports/
│   ├── cprofile_results.txt
│   └── timeit_results.txt
├── tools/
│   └── profile_project.py
├── src/
│   ├── tasktracker_cli.py
│   └── tasktracker/
│       ├── __init__.py
│       ├── logger.py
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
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_factories.py
    ├── test_decorators.py
    ├── test_analyzers.py
    ├── test_pipeline.py
    ├── test_edge_cases.py
    ├── test_cli.py
    ├── test_logger.py
    └── test_debugging_script.py
```

Виртуальное окружение `.venv`, кэш Python и временные файлы покрытия в репозиторий не включаются.

## 4. Требования и установка

Для работы проекта необходим:

- Python 3.10 или новее.
- Для основного приложения используются средства стандартной библиотеки Python.
- `pytest` — для запуска автоматических тестов.
- `coverage` — для измерения покрытия кода тестами.

Установка зависимостей:

```bash
pip install -r requirements.txt
```

Проверка версии Python:

```bash
python --version
```

Для запуска из корня проекта используется `main.py`. Пакет расположен в `src/tasktracker`; точка входа добавляет каталог `src` в `sys.path`, поэтому отдельная установка пакета не требуется.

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
|---|---|---|---|
| `-i`, `--input` | `str` | обязателен | Путь к входному JSON |
| `-o`, `--output` | `str` | `data/output.json` | Путь к выходному JSON (режим `process`) |
| `-m`, `--mode` | выбор | `process` | `process`, `analyze` или `stats` |
| `-v`, `--verbose` | флаг | выключен | Подробный вывод шагов конвейера |
| `--min-priority` | `int` | не задан | Минимальный приоритет задачи |
| `--status` | `str` | не задан | Оставить задачи с указанным статусом |
| `--due-within-days` | `int` | не задан | Оставить задачи со сроком от сегодня до указанного числа дней |

Режимы работы:

- `process` — применяет заданные фильтры через `TaskPipeline` и сохраняет JSON-результат.
- `analyze` — применяет фильтры через `TaskBoard`, показывает число оставшихся задач и историю операций.
- `stats` — показывает общее число задач, распределение по статусам, диапазон приоритетов и число просроченных задач.

### Проверка аргументов командной строки

Для параметра `--due-within-days` предусмотрена проверка входных данных.

Параметр принимает только целые неотрицательные числа. Если пользователь укажет отрицательное число или текст вместо числа, программа выведет сообщение об ошибке и завершит выполнение с кодом 2.

## 7. Тестирование (ЛР №12)

Для тестирования используется `pytest`.

Установка инструментов:

```bash
pip install -r requirements.txt
```

Запуск всех тестов:

```bash
pytest tests/ -v
```

Запуск отдельных групп тестов:

```bash
pytest tests/test_factories.py -v
pytest tests/test_decorators.py -v
pytest tests/test_analyzers.py -v
pytest tests/test_pipeline.py -v
pytest tests/test_edge_cases.py -v
```

В проекте используются:

- фикстуры `pytest.fixture` для подготовки тестовых данных;
- параметризация `pytest.mark.parametrize` для проверки разных наборов входных данных;
- `pytest.raises` для проверки ожидаемых исключений;
- встроенные фикстуры pytest, в том числе `caplog`, для проверки логирования.

Набор тестов проверяет фабрики преобразователей, декораторы, класс-анализатор `TaskBoard`, конвейер `TaskPipeline`, CLI, логирование и граничные случаи.

**Результат последнего запуска: 46 тестов пройдены успешно.**

## 8. Покрытие кода

Для измерения покрытия используется библиотека `coverage`.

Запуск тестов с измерением покрытия:

```bash
coverage run -m pytest tests/ -v
```

Просмотр текстового отчёта:

```bash
coverage report
```

Создание HTML-отчёта:

```bash
coverage html
```

HTML-отчёт создаётся в каталоге `htmlcov/`. Для просмотра откройте файл `htmlcov/index.html` в браузере.

Конфигурация `.coveragerc` ограничивает измерение прикладным пакетом `src/tasktracker`, чтобы оценивать покрытие исходного кода приложения.

### Фактический результат

**Покрытие кода — 98%.**

Это превышает минимальное требование лабораторной работы — 70%.

По результатам последней проверки:

- Всего выполнено 46 тестов.
- Все 46 тестов завершились успешно.
- Общее покрытие исходного кода — 98%.
- Требование по покрытию лабораторной работы выполнено.

Подробный вывод `coverage report` и анализ покрытия отдельных модулей приведены в [REPORT_COVERAGE.md](REPORT_COVERAGE.md).

## 9. Файловые ошибки и коды возврата

| Ситуация | Код |
|---|---:|
| Успешная работа / пустой файл | `0` |
| Файл отсутствует, путь указывает на папку или нет прав на чтение | `1` |
| Нет прав на запись | `2` |
| Некорректный JSON или структура данных | `3` |

Журнал дописывается в `data/app.log` в формате:

```text
[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение
```

## 10. Отчёт о проверке

Подробный отчёт с результатами тестов и проверкой ошибочных сценариев находится в [REPORT.md](REPORT.md).

## 11. Git и публикация

Изменения проекта сохраняются в Git с использованием осмысленных коммитов в формате Conventional Commits.

Репозиторий GitHub:

https://github.com/lonqqe/tasktracker-cli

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

Логирование настроено с использованием стандартного модуля `logging` в `src/tasktracker/logger.py`.

Сообщения записываются одновременно в консоль и `data/app.log`. Файл открывается в режиме дозаписи (`a`).

В файл записываются сообщения уровня DEBUG и выше. Без параметра `-v` консоль показывает INFO, WARNING и ERROR; с `-v` также отображаются DEBUG-сообщения.

Декоратор `log_calls` и шаги `TaskPipeline` используют DEBUG для регистрации выполнения операций.

Примеры запуска:

```bash
# Обычный режим
python main.py -i data/input.json --mode process --min-priority 2 --status open

# Подробный режим
python main.py -i data/input.json --mode process --min-priority 2 --status open -v
```

## 13. Отладка

Для отладки в VS Code или PyCharm установите breakpoint слева от номера строки и запустите файл через Debug.

- VS Code: F5.
- PyCharm: Shift+F9.

Используйте Step Over, Step Into и окно Variables, чтобы просматривать значения переменных.

Исходный и исправленный варианты упражнения Closure_2 находятся в каталоге `debugging/`.

Таблица найденных дефектов, их проявлений и исправлений приведена в [REPORT_DEBUGGING.md](REPORT_DEBUGGING.md).

## 14. Профилирование

Профилирование выполняется на исправленном проекте.

Запуск cProfile:

```bash
python -m cProfile -s cumulative main.py -i data/input.json --mode process --min-priority 2 --status open
```

Для сравнения режимов и измерения производительности фильтров через `timeit` используйте:

```bash
python tools/profile_project.py
```

Результаты Top-5, сравнение режимов `process`, `analyze`, `stats` и рекомендации находятся в [REPORT_PROFILING.md](REPORT_PROFILING.md). Исходные результаты измерений находятся в каталоге `reports/`.

## 15. Автор и группа

- Автор: Васильев Константин
- Группа: ИТ-3

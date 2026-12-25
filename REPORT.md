# Отчёт по лабораторной работе № 10

## Вариант

Closure_2 — Task Tracker. Входные данные: JSON-массив объектов задач.

## Проверка тестов

Команда:

```bash
python -m unittest discover tests -v
```

Результат: **12 тестов пройдены успешно** (`OK`). Проверены четыре части ЛР № 8: фабрики, декораторы, анализатор и конвейер.

## Проверка CLI

| Сценарий | Команда / условие | Фактический код | Ожидаемый код |
|---|---|---:|---:|
| Справка | `python main.py --help` | 0 | 0 |
| `process` | входной JSON + фильтр приоритета | 0 | 0 |
| `analyze` | входной JSON + `--status open` | 0 | 0 |
| `stats` | входной JSON | 0 | 0 |
| Нет входного файла | `-i data/absent.json` | 1 | 1 |
| Путь — каталог | `-i data` | 1 | 1 |
| Пустой файл | пустой JSON-файл | 0 | 0 |
| Некорректный JSON | файл с `{ broken json` | 3 | 3 |
| Ошибка записи | родитель выходного пути является обычным файлом | 2 | 2 |

## Пример журнала

Фрагмент `data/app.log` (журнал создаётся при запуске и не включается в Git):

```text
[2026-12-23 17:13:40] [INFO] Запуск Task Tracker CLI v1.0.0
[2026-12-23 17:13:40] [INFO] Аргументы: {'input': 'data/input.json', 'output': 'data/output.json', 'mode': 'stats', 'verbose': False, 'min_priority': None, 'status': None, 'due_within_days': None}
[2026-12-23 17:13:40] [INFO] Загружен файл: data/input.json (510 символов, 4 задач)
[2026-12-23 17:13:40] [INFO] Статистика сформирована для 4 задач
[2026-12-23 17:13:40] [INFO] Работа завершена успешно
[2026-12-23 17:13:43] [ERROR] Ошибка записи data/not_a_directory/out.json
```

## Git и публикация

Локальная история оформлена отдельными Conventional Commits и двумя feature-ветками, обе слиты в `main`. Проверочный вывод `git log --graph --oneline --all` после финального коммита приведён ниже:

```text
* ae6dbab style: format modules and record validation results
* 2eef2ae docs: document task tracker CLI and validation
*   dce4e82 merge: integrate CLI and sample data
|\
| * c94e007 feat: add sample task data and usage demo
| * dd2ef89 feat: add argparse command line interface
|/
*   e3e65f9 merge: integrate modular task tracker package
|\
| * 604d9ee test: add smoke tests for task tracker components
| * 4ce34d6 refactor: split LR8 logic into task tracker modules
|/
* aac60aa chore: initialize project metadata
```

Репозиторий GitHub: https://github.com/lonqqe/tasktracker-cli. Команда клонирования и инструкция для отправки последующих изменений приведены в README.md.

## Автор

ФИО: Васильев Константин
Группа: ИТ-3

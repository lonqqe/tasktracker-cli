# Отчёт по лабораторной работе № 10

## Вариант

Closure_2 — Task Tracker. Входные данные: JSON-массив объектов задач.

## Проверка тестов

Команда запуска:

```bash
python3 -m unittest discover tests -v
```

Результат: успешно пройдены все 18 тестов (`OK`).

Проверены следующие компоненты:

- фабрики фильтров;
- декораторы;
- анализатор TaskBoard;
- конвейер TaskPipeline;
- проверка аргументов командной строки.

Дополнительно проверены:
- принятие положительных значений параметра `--due-within-days`;
- принятие нулевого значения;
- отклонение отрицательных значений;
- отклонение текстовых значений;
- завершение разбора аргументов с кодом 2 при отрицательном значении параметра.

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
| Отрицательный срок | `--due-within-days -1` | 2 | 2 |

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

Локальная история проекта оформлена отдельными Conventional Commits. Созданы две функциональные ветки: `feature/analyzers` и `feature/cli`. Обе ветки успешно слиты в `main`.

Итоговая история коммитов:

```text
* 9079a3c (HEAD -> main, origin/main) docs: describe CLI argument validation
*   cb320b5 merge: add CLI argument validation
|\
| * fb72a20 (feature/cli) feat(cli): validate date filter arguments
|/
*   ed0e90a merge: add analyzer improvements
|\
| * 56a6e4e (feature/analyzers) feat(analyzers): изолировать ввод данных для доски задач
|/
* 932d19d Initial commit: Task Tracker CLI
```

Репозиторий GitHub: https://github.com/lonqqe/tasktracker-cli

Команда клонирования:

```bash
git clone https://github.com/lonqqe/tasktracker-cli.git
cd tasktracker-cli
```

Отправка последующих изменений:

```bash
git push origin main
```

## Автор

ФИО: Васильев Константин

Группа: ИТ-3

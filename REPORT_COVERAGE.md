# Отчёт о модульном тестировании и покрытии кода (ЛР №12)

## Выполненные работы

- Тесты проекта расширены и переведены на стиль pytest; существующие тесты `unittest` также запускаются pytest.
- Добавлена общая фикстура `sample_tasks` в `tests/conftest.py`.
- Добавлена параметризация фабрики фильтрации по приоритету.
- Проверены `log_calls`, `count_calls`, `retry` и сохранение метаданных `functools.wraps`.
- Проверены методы `TaskBoard` и `TaskPipeline`.
- Добавлены граничные случаи: пустые данные, отсутствующий ключ, один элемент, отсутствие совпадений, отсутствующий срок и некорректный формат даты.
- Для проверки исключений используется `pytest.raises`.

## Запуск тестов

```bash
pytest tests/ -v
```

Результат проверки: **46 passed**.

## Измерение покрытия

```bash
coverage run -m pytest tests/ -v
coverage report
coverage html
```

Конфигурация `.coveragerc` задаёт `source = src/tasktracker`, поэтому процент относится к исходному прикладному пакету.

## Результат `coverage report`

```text
Name                                        Stmts   Miss Branch BrPart  Cover
-------------------------------------------------------------------------------
src/tasktracker/__init__.py                     4      0      0      0   100%
src/tasktracker/analyzers/__init__.py            2      0      0      0   100%
src/tasktracker/analyzers/analyzer.py           26      1      2      1    93%
src/tasktracker/decorators/__init__.py           2      0      0      0   100%
src/tasktracker/decorators/tools.py             40      1      6      1    96%
src/tasktracker/factories/__init__.py             2      0      0      0   100%
src/tasktracker/factories/transformers.py        36      0     10      0   100%
src/tasktracker/logger.py                       21      0      2      0   100%
src/tasktracker/pipeline/__init__.py              2      0      0      0   100%
src/tasktracker/pipeline/processor.py            23      0      2      0   100%
-------------------------------------------------------------------------------
TOTAL                                          158      2     22      2    98%
```

Итоговое покрытие исходного пакета — **98%**, что выше требуемых 70%.

## Анализ непокрытых строк

- `analyzers/analyzer.py` — 93%. Не затронута одна ветка резервного имени фильтра, которая используется только если у переданной функции отсутствует `__name__`.
- `decorators/tools.py` — 96%. Не затронут резервный `RuntimeError` после цикла повторов: при `times >= 1` обычный путь завершится возвратом результата либо повторным выбросом последнего исключения.

Остальные модули прикладного пакета покрыты на 100%.

## Рекомендуемые осмысленные коммиты

```text
test: add pytest fixtures and parametrized factory tests
test: cover decorators analyzer pipeline and edge cases
docs: add pytest instructions and coverage report
chore: add pytest and coverage dependencies
```

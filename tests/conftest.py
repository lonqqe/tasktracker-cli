"""Общие фикстуры pytest для Task Tracker CLI."""
from datetime import date, timedelta
import pytest


@pytest.fixture
def sample_tasks():
    """Свежий набор задач для каждого теста."""
    return [
        {"id": 1, "title": "Купить продукты", "priority": 1, "status": "done",
         "deadline": date.today().isoformat()},
        {"id": 2, "title": "Подготовить отчёт", "priority": 3, "status": "open",
         "deadline": (date.today() + timedelta(days=2)).isoformat()},
        {"id": 3, "title": "Сдать проект", "priority": 5, "status": "open",
         "deadline": (date.today() + timedelta(days=5)).isoformat()},
        {"id": 4, "title": "Позвонить", "priority": 8, "status": "in_progress",
         "deadline": (date.today() - timedelta(days=1)).isoformat()},
    ]

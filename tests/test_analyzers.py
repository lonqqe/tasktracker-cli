"""Тесты класса TaskBoard."""
from tasktracker.analyzers import TaskBoard
from tasktracker.factories import create_status_filter, create_priority_filter


def test_len_returns_current_task_count(sample_tasks):
    assert len(TaskBoard(sample_tasks)) == 4


def test_call_applies_filter_and_updates_history(sample_tasks):
    board = TaskBoard(sample_tasks)
    returned = board(create_status_filter("open"))
    assert returned is board
    assert len(board) == 2
    assert board.history() == ["status_filter"]


def test_str_contains_readable_board_representation(sample_tasks):
    representation = str(TaskBoard(sample_tasks))
    assert representation.startswith("TaskBoard:")
    assert "0x" not in representation


def test_str_truncates_more_than_three_tasks(sample_tasks):
    assert "и еще 1 задач" in str(TaskBoard(sample_tasks))


def test_history_returns_copy(sample_tasks):
    board = TaskBoard(sample_tasks)
    board(create_status_filter("open"))
    history = board.history()
    history.append("external_change")
    assert board.history() == ["status_filter"]


def test_multiple_filters_accumulate_history(sample_tasks):
    board = TaskBoard(sample_tasks)
    board(create_status_filter("open"))(create_priority_filter(4))
    assert board.history() == ["status_filter", "priority_filter"]
    assert len(board) == 1

"""Unit tests for tasker core functions and persistence."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import tasker  # noqa: E402


@pytest.fixture
def store(tmp_path: Path) -> Path:
    return tmp_path / "tasks.json"


def test_add_assigns_sequential_ids():
    tasks: list[tasker.Task] = []
    tasker.add_task(tasks, "first")
    tasker.add_task(tasks, "second")
    assert [t["id"] for t in tasks] == [1, 2]
    assert [t["title"] for t in tasks] == ["first", "second"]
    assert all(t["done"] is False for t in tasks)


def test_add_returns_confirmation():
    tasks: list[tasker.Task] = []
    msg = tasker.add_task(tasks, "write docs")
    assert msg == "Added task 1: write docs"


def test_list_empty_returns_friendly_message():
    assert tasker.list_tasks([]) == "No tasks."


def test_list_renders_pending_and_done_markers():
    tasks: list[tasker.Task] = [
        {"id": 1, "title": "a", "done": False},
        {"id": 2, "title": "b", "done": True},
    ]
    output = tasker.list_tasks(tasks)
    assert output == "[ ] 1. a\n[x] 2. b"


def test_complete_marks_task_done():
    tasks: list[tasker.Task] = [{"id": 1, "title": "a", "done": False}]
    msg = tasker.complete_task(tasks, 1)
    assert tasks[0]["done"] is True
    assert msg == "Completed task 1."


def test_complete_unknown_id_returns_error_message():
    tasks: list[tasker.Task] = [{"id": 1, "title": "a", "done": False}]
    msg = tasker.complete_task(tasks, 99)
    assert msg == "No task with id 99."
    assert tasks[0]["done"] is False


def test_delete_removes_task_by_id():
    tasks: list[tasker.Task] = [
        {"id": 1, "title": "a", "done": False},
        {"id": 2, "title": "b", "done": False},
    ]
    msg = tasker.delete_task(tasks, 1)
    assert [t["id"] for t in tasks] == [2]
    assert msg == "Deleted task 1."


def test_delete_unknown_id_returns_error_message():
    tasks: list[tasker.Task] = [{"id": 1, "title": "a", "done": False}]
    msg = tasker.delete_task(tasks, 99)
    assert msg == "No task with id 99."
    assert len(tasks) == 1


def test_add_after_delete_does_not_reuse_id():
    tasks: list[tasker.Task] = []
    tasker.add_task(tasks, "a")
    tasker.add_task(tasks, "b")
    tasker.delete_task(tasks, 2)
    tasker.add_task(tasks, "c")
    assert [t["id"] for t in tasks] == [1, 3]


def test_load_missing_file_returns_empty(store: Path):
    assert tasker.load_tasks(store) == []


def test_save_and_load_round_trip(store: Path):
    tasks: list[tasker.Task] = [{"id": 1, "title": "a", "done": True}]
    tasker.save_tasks(store, tasks)
    assert tasker.load_tasks(store) == tasks


def test_save_creates_parent_directory(tmp_path: Path):
    store = tmp_path / "nested" / "dir" / "tasks.json"
    tasker.save_tasks(store, [])
    assert store.exists()


def test_main_add_then_list(capsys, store: Path):
    tasker.main(["add", "hello"], store=store)
    capsys.readouterr()
    tasker.main(["list"], store=store)
    out = capsys.readouterr().out.strip()
    assert out == "[ ] 1. hello"


def test_add_without_priority_omits_field():
    tasks: list[tasker.Task] = []
    tasker.add_task(tasks, "a")
    assert "priority" not in tasks[0]


def test_add_with_priority_stores_and_echoes_it():
    tasks: list[tasker.Task] = []
    msg = tasker.add_task(tasks, "ship it", priority="high")
    assert tasks[0]["priority"] == "high"
    assert msg == "Added task 1: ship it (high)"


@pytest.mark.parametrize("priority", ["low", "medium", "high"])
def test_add_accepts_each_priority_level(priority):
    tasks: list[tasker.Task] = []
    tasker.add_task(tasks, "t", priority=priority)
    assert tasks[0]["priority"] == priority


def test_list_renders_priority_when_present():
    tasks: list[tasker.Task] = [
        {"id": 1, "title": "a", "done": False},
        {"id": 2, "title": "b", "done": False, "priority": "high"},
    ]
    assert tasker.list_tasks(tasks) == "[ ] 1. a\n[ ] 2. b (high)"


def test_main_add_with_priority_flag(capsys, store: Path):
    tasker.main(["add", "ship it", "--priority", "high"], store=store)
    capsys.readouterr()
    tasker.main(["list"], store=store)
    out = capsys.readouterr().out.strip()
    assert out == "[ ] 1. ship it (high)"


def test_main_add_with_short_priority_flag(capsys, store: Path):
    tasker.main(["add", "chore", "-p", "low"], store=store)
    out = capsys.readouterr().out.strip()
    assert out == "Added task 1: chore (low)"


def test_main_rejects_invalid_priority(store: Path):
    with pytest.raises(SystemExit):
        tasker.main(["add", "x", "--priority", "urgent"], store=store)

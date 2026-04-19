"""tasker — a small CLI to manage personal tasks."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Literal, TypedDict


DEFAULT_STORE = Path.home() / ".tasker" / "tasks.json"

Priority = Literal["low", "medium", "high"]
PRIORITIES: tuple[Priority, ...] = ("low", "medium", "high")


class _TaskBase(TypedDict):
    id: int
    title: str
    done: bool


class Task(_TaskBase, total=False):
    priority: Priority


def load_tasks(path: Path) -> list[Task]:
    """Load tasks from the JSON store. Returns [] if the file is missing."""
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_tasks(path: Path, tasks: list[Task]) -> None:
    """Persist tasks to the JSON store, creating parent dirs as needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)


_next_ids: dict[int, int] = {}


def _next_id(tasks: list[Task]) -> int:
    key = id(tasks)
    if not tasks:
        _next_ids.pop(key, None)
    high = max((t["id"] for t in tasks), default=0)
    nid = max(high, _next_ids.get(key, 0)) + 1
    _next_ids[key] = nid
    return nid


def add_task(tasks: list[Task], title: str, priority: Priority | None = None) -> str:
    """Append a new task and return a confirmation message."""
    task: Task = {"id": _next_id(tasks), "title": title, "done": False}
    if priority is not None:
        task["priority"] = priority
    tasks.append(task)
    suffix = f" ({priority})" if priority is not None else ""
    return f"Added task {task['id']}: {title}{suffix}"


def list_tasks(tasks: list[Task]) -> str:
    """Render tasks as a multi-line string."""
    if not tasks:
        return "No tasks."
    lines = []
    for t in tasks:
        marker = "x" if t["done"] else " "
        priority = t.get("priority")
        suffix = f" ({priority})" if priority else ""
        lines.append(f"[{marker}] {t['id']}. {t['title']}{suffix}")
    return "\n".join(lines)


def complete_task(tasks: list[Task], task_id: int) -> str:
    """Mark a task as done by id."""
    for t in tasks:
        if t["id"] == task_id:
            t["done"] = True
            return f"Completed task {task_id}."
    return f"No task with id {task_id}."


def delete_task(tasks: list[Task], task_id: int) -> str:
    """Remove a task by id."""
    for i, t in enumerate(tasks):
        if t["id"] == task_id:
            del tasks[i]
            return f"Deleted task {task_id}."
    return f"No task with id {task_id}."


def clear_tasks(tasks: list[Task]) -> str:
    """Remove all tasks in place."""
    tasks.clear()
    return "Cleared all tasks."


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tasker", description="Manage personal tasks.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new task")
    p_add.add_argument("title", help="Task title")
    p_add.add_argument(
        "-p",
        "--priority",
        choices=PRIORITIES,
        default=None,
        help="Task priority (low, medium, high)",
    )

    sub.add_parser("list", help="List all tasks")

    p_done = sub.add_parser("done", help="Mark a task as done")
    p_done.add_argument("id", type=int, help="Task id")

    p_del = sub.add_parser("delete", help="Delete a task")
    p_del.add_argument("id", type=int, help="Task id")

    sub.add_parser("clear", help="Remove all tasks")

    return parser


def main(argv: list[str] | None = None, store: Path = DEFAULT_STORE) -> int:
    """CLI entry point."""
    args = _build_parser().parse_args(argv)
    tasks = load_tasks(store)

    if args.command == "add":
        message = add_task(tasks, args.title, args.priority)
    elif args.command == "list":
        message = list_tasks(tasks)
    elif args.command == "done":
        message = complete_task(tasks, args.id)
    elif args.command == "delete":
        message = delete_task(tasks, args.id)
    elif args.command == "clear":
        message = clear_tasks(tasks)
    else:
        return 2

    save_tasks(store, tasks)
    print(message)
    return 0


if __name__ == "__main__":
    sys.exit(main())

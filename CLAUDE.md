# Project: tasker

A small Python CLI to manage personal tasks.

## Conventions

- Language: Python 3.11+
- Single-file script at `tasker.py`, no external dependencies
- Data stored in `~/.tasker/tasks.json`
- Commands: add, list, done, delete, clear
- Use argparse for CLI parsing
- Use type hints and docstrings

## Coding style

- Follow PEP 8
- Functions under 30 lines where reasonable
- No print statements inside core logic; return strings and print at the CLI layer

## Testing

- Tests live in `tests/` using pytest
- Aim for coverage of add, list, done, delete flows

# doc2pdf — CLAUDE.md

## Project Overview

A Python CLI tool to convert .doc/.docx files to PDF with bookmarks.
Cross-platform (Windows/macOS/Linux) via pluggable backends.

## Source Layout

```
src/doc2pdf/          # Package root (src layout)
├── __init__.py       # Package version (2.0.0)
├── __main__.py       # python -m doc2pdf entry
├── cli.py            # argparse + main dispatcher
├── core.py           # Backend resolution, file/dir conversion
├── exceptions.py     # Custom exception hierarchy
└── backend/
    ├── __init__.py   # Backend ABC
    ├── word.py       # Word COM (Windows)
    └── libreoffice.py # LibreOffice CLI (cross-platform)
tests/
├── conftest.py       # MockBackend + fixtures
├── test_core.py      # Core logic tests
└── test_cli.py       # CLI parsing tests
docs/
├── features/         # BDD feature docs
├── architecture/     # Design principles
└── principles/       # Coding conventions
```

## Key Commands

- `python3 -m doc2pdf --help` — Show CLI help
- `python3 -m pytest tests/ -v` — Run tests
- `python3 -m pip install -e .` — Install in editable mode
- `python3 -m pip install -e ".[win32]"` — Install with Windows COM support

## Architecture

- **Backend layer**: `Backend` ABC with `is_available()` / `convert()` / `name`
- **Core layer**: `resolve_backend()` / `convert_file()` / `convert_directory()`
- **CLI layer**: argparse → dispatch → exception-to-exit-code mapping

## Design Principles

- **No global state**: Each `convert()` call creates/destroys its backend instance
- **Windows-first, fallback to LibreOffice**: Auto-detect prefers Word COM on Windows
- **Optional COM dependency**: pywin32 is an optional extra (`[win32]`)
- **Exit codes**: 0=success, 1=error, 2=input error, 3=backend not found

## CodeGraph

CodeGraph is available for codebase exploration:
- `apltk codegraph status` — Check index status
- `apltk codegraph index` — Rebuild index
- `apltk codegraph query <symbol>` — Search symbols
- `apltk codegraph context <question>` — Build task-oriented context

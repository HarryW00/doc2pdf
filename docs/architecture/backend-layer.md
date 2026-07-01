# Backend Layer Design Principles

## Backend Abstract Interface

The backend layer defines a unified conversion interface through the abstract base class `Backend` (`src/doc2pdf/backend/__init__.py:6`). All backend implementations inherit from this class.

**Principle**: Conversion logic is fully separated from backend selection logic. `core.py` depends only on the `Backend` interface, never on implementation details.

## Backend Implementation Isolation

Each backend lives in its own file:

- `WordBackend` (`src/doc2pdf/backend/word.py:11`) — Windows only, uses pywin32 COM
- `LibreOfficeBackend` (`src/doc2pdf/backend/libreoffice.py:13`) — Cross-platform, uses subprocess to invoke `soffice`

**Principle**: An unavailable backend must not block package loading. `WordBackend` checks pywin32 availability inside its `is_available()` method using try/except (`src/doc2pdf/backend/word.py:17-22`), rather than importing at module top level. This allows the package to load cleanly on macOS/Linux without pywin32.

## Single-Connection Lifecycle

**Principle**: Each `convert()` call creates and destroys its own backend connection. No global state is shared across calls.

- WordBackend: Each `convert()` creates a new `Word.Application` dispatch instance. After conversion, the document is closed and the application is quit inside a `finally` block (`src/doc2pdf/backend/word.py:28-55`)
- LibreOfficeBackend: Each `convert()` spawns a new `soffice` process via subprocess (`src/doc2pdf/backend/libreoffice.py:24-72`)

## Backend Availability Detection

Backends self-report availability through `is_available()`:
- WordBackend: checks `sys.platform == "win32"` and `win32com.client` importability
- LibreOfficeBackend: checks `shutil.which("soffice")` for a valid path

**Principle**: Backend selection is handled centrally by `resolve_backend()` in `core.py`, with the priority: Word on Windows → LibreOffice → raise `BackendNotFoundError` (`src/doc2pdf/core.py:21-55`).

# Core Layer Design Principles

## Data Flow

The core layer sits between the CLI layer and the backend layer, handling three responsibilities:
1. **Backend selection** (`resolve_backend`) — determines which conversion backend to use
2. **Single file conversion** (`convert_file`) — validates input, calls the backend, reports the result
3. **Batch directory conversion** (`convert_directory`) — recursively scans, converts each file, counts results

**Principle**: Information flows in one direction — CLI → Core → Backend. The core layer does not interact with the user directly (no printing, no stdin). All output is handled by the CLI layer.

## Input Validation Boundary

The core layer performs two validations before calling a backend:

1. **File existence**: checks using `os.path.isfile()` (`src/doc2pdf/core.py:80-81`)
2. **Format support**: checks the extension against `SUPPORTED_EXTENSIONS = {".doc", ".docx"}` (`src/doc2pdf/core.py:83-84`)

**Principle**: Validation failures raise specific `InputError` exceptions — they are not silently ignored. In batch mode, a single file validation failure does not block other files from being processed.

## Directory Output Strategy

Batch conversion supports two output modes:

1. **Default mode** (no `-o`): creates a `doc2pdf/` subdirectory inside each source directory, matching the original script's behavior (`src/doc2pdf/core.py:116-117`)
2. **Custom mode** (with `-o`): mirrors the source directory structure under the specified output directory (`src/doc2pdf/core.py:112-114`)

**Principle**: The source directory structure is never modified (default mode only adds `doc2pdf/` subdirectories). Empty output directories are cleaned up after conversion (`src/doc2pdf/core.py:130-132`).

## Backend Selection Priority

`resolve_backend()` selects a backend in the following order (`src/doc2pdf/core.py:38-53`):

1. If `--backend word` is specified → force WordBackend (Windows only)
2. If `--backend libreoffice` is specified → force LibreOfficeBackend
3. Auto mode: iterates over WordBackend → LibreOfficeBackend, returning the first one where `is_available()` is true
4. If no backend is available → raises `BackendNotFoundError`

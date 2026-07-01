# Error Handling Conventions

## Custom Exception Hierarchy

All doc2pdf exceptions inherit from `Doc2PdfError` (`src/doc2pdf/exceptions.py:5`):

- `BackendNotFoundError` — no conversion backend available
- `ConversionError` — backend-level conversion failure
- `InputError` — user input error (file not found, unsupported format)

**Rationale**: A typed exception hierarchy lets the CLI layer determine exit codes based on exception type rather than string matching.

**Example** (`src/doc2pdf/cli.py:57-68`):
```python
except BackendNotFoundError:
    return 3
except InputError:
    return 2
except Doc2PdfError:
    return 1
```

## Exit Code Convention

| Code | Meaning | Exception |
|------|---------|-----------|
| 0 | Success | — |
| 1 | General error | `Doc2PdfError` / `ConversionError` / unexpected exception |
| 2 | Input error | `InputError` |
| 3 | Backend unavailable | `BackendNotFoundError` |

**Rationale**: Consistent exit codes allow shell scripts and CI pipelines to reliably interpret results.

## Backend Errors Do Not Abort Batches

In batch mode, a single file conversion failure does not terminate the entire batch. `convert_directory` catches each `convert_file` exception, logs the error, and continues processing (`src/doc2pdf/core.py:124-128`).

**Rationale**: When processing a large directory of documents, a few corrupted files should not block the entire batch.

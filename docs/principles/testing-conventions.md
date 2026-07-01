# Testing Conventions

## MockBackend Test Strategy

Backend tests use `MockBackend` (`tests/conftest.py:11-29`) to simulate real backend behavior without requiring Microsoft Word or LibreOffice to be installed.

**Example** (`tests/test_core.py:51-54`):
```python
def test_convert_file_success(self, tmp_path, mock_backend):
    doc = tmp_path / "test.doc"
    doc.write_text("dummy content")
    result = convert_file(str(doc), str(tmp_path / "test.pdf"), backend=mock_backend)
    assert result is True
```

## Test Layering

Tests are split into two files by module under test:

- `tests/test_core.py` — covers `resolve_backend`, `convert_file`, `convert_directory`
- `tests/test_cli.py` — covers `build_parser` argument parsing and `main` exit codes

## No External Dependencies

Tests use only the Python standard library and pytest. No pytest-mock or other third-party plugins are used.

Mocking uses two approaches:
1. `unittest.mock.patch` — used in `resolve_backend` tests to mock `WordBackend.is_available` [INFERRED]
2. Dependency injection — `MockBackend` is passed directly to `convert_file` and `convert_directory`

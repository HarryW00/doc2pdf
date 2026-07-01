"""Test fixtures for doc2pdf test suite."""

from pathlib import Path
from typing import Any

import pytest

from doc2pdf.backend import Backend


class MockBackend(Backend):
    """Mock backend that simulates conversion without real software.

    Attributes:
        name: Backend identifier.
        available: Whether is_available() returns True.
        convert_result: Whether convert() succeeds (True) or fails (False).
    """

    def __init__(
        self, name: str = "mock", available: bool = True, convert_result: bool = True
    ) -> None:
        self._name = name
        self._available = available
        self._convert_result = convert_result

    @property
    def name(self) -> str:
        return self._name

    def is_available(self) -> bool:
        return self._available

    def convert(self, input_path: str, output_path: str) -> bool:
        if self._convert_result:
            Path(output_path).touch()
        return self._convert_result


@pytest.fixture
def mock_backend() -> MockBackend:
    """Return a MockBackend that is available and succeeds on convert."""
    return MockBackend(available=True, convert_result=True)


@pytest.fixture
def tmp_doc(tmp_path: Path) -> Path:
    """Create a temporary .doc file (empty)."""
    p = tmp_path / "test.doc"
    p.write_text("")
    return p


@pytest.fixture
def tmp_docx(tmp_path: Path) -> Path:
    """Create a temporary .docx file (empty)."""
    p = tmp_path / "test.docx"
    p.write_text("")
    return p


@pytest.fixture
def tmp_txt(tmp_path: Path) -> Path:
    """Create a temporary .txt file (unsupported format)."""
    p = tmp_path / "test.txt"
    p.write_text("")
    return p

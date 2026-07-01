"""Tests for doc2pdf.core — backend resolution, file conversion, directory walking."""

from pathlib import Path
from unittest.mock import patch

import pytest

from doc2pdf.backend.libreoffice import LibreOfficeBackend
from doc2pdf.backend.word import WordBackend
from doc2pdf.core import convert_directory, convert_file, resolve_backend
from doc2pdf.exceptions import BackendNotFoundError, InputError

from tests.conftest import MockBackend


class TestResolveBackend:
    """Tests for resolve_backend()."""

    def test_auto_select_word_when_available(self):
        """Auto-detect picks WordBackend when Word is available."""
        with (
            patch.object(WordBackend, "is_available", return_value=True),
            patch.object(LibreOfficeBackend, "is_available", return_value=False),
        ):
            backend = resolve_backend()
            assert isinstance(backend, WordBackend)

    def test_auto_select_libreoffice_when_word_unavailable(self):
        """Auto-detect falls back to LibreOfficeBackend when Word is unavailable."""
        with (
            patch.object(WordBackend, "is_available", return_value=False),
            patch.object(LibreOfficeBackend, "is_available", return_value=True),
        ):
            backend = resolve_backend()
            assert isinstance(backend, LibreOfficeBackend)

    def test_auto_raises_when_no_backend(self):
        """Auto-detect raises BackendNotFoundError when no backend is available."""
        with (
            patch.object(WordBackend, "is_available", return_value=False),
            patch.object(LibreOfficeBackend, "is_available", return_value=False),
        ):
            with pytest.raises(BackendNotFoundError):
                resolve_backend()

    def test_force_word(self):
        """Force Word backend succeeds when Word is available."""
        with patch.object(WordBackend, "is_available", return_value=True):
            backend = resolve_backend("word")
            assert isinstance(backend, WordBackend)

    def test_force_word_fails_on_mac(self):
        """Force Word backend raises BackendNotFoundError when Word is unavailable."""
        with patch.object(WordBackend, "is_available", return_value=False):
            with pytest.raises(BackendNotFoundError):
                resolve_backend("word")

    def test_force_libreoffice(self):
        """Force LibreOffice backend succeeds when LO is available."""
        with patch.object(LibreOfficeBackend, "is_available", return_value=True):
            backend = resolve_backend("libreoffice")
            assert isinstance(backend, LibreOfficeBackend)

    def test_force_libreoffice_fails(self):
        """Force LibreOffice backend raises BackendNotFoundError when LO is unavailable."""
        with patch.object(LibreOfficeBackend, "is_available", return_value=False):
            with pytest.raises(BackendNotFoundError):
                resolve_backend("libreoffice")


class TestConvertFile:
    """Tests for convert_file()."""

    def test_convert_file_success(self, tmp_path: Path, mock_backend: MockBackend):
        """convert_file returns True when backend.convert() succeeds."""
        doc = tmp_path / "test.doc"
        doc.write_text("dummy content")
        pdf = tmp_path / "test.pdf"

        result = convert_file(str(doc), str(pdf), backend=mock_backend)

        assert result is True

    def test_convert_file_failure(self, tmp_path: Path):
        """convert_file returns False when backend.convert() fails."""
        backend = MockBackend(available=True, convert_result=False)
        doc = tmp_path / "test.doc"
        doc.write_text("dummy content")
        pdf = tmp_path / "test.pdf"

        result = convert_file(str(doc), str(pdf), backend=backend)

        assert result is False

    def test_convert_file_not_found(self):
        """convert_file raises InputError when input file does not exist."""
        with pytest.raises(InputError):
            convert_file("/nonexistent/file.doc", "/tmp/out.pdf")

    def test_convert_file_unsupported_format(self, tmp_path: Path):
        """convert_file raises InputError for unsupported file formats (e.g. .txt)."""
        txt = tmp_path / "test.txt"
        txt.write_text("dummy")

        with pytest.raises(InputError):
            convert_file(str(txt), str(tmp_path / "test.pdf"))


class TestConvertDirectory:
    """Tests for convert_directory()."""

    def test_directory_no_doc_files(self, tmp_path: Path, mock_backend: MockBackend):
        """Empty directory returns 0 and does not create doc2pdf/."""
        count = convert_directory(str(tmp_path), backend=mock_backend)

        assert count == 0
        assert not (tmp_path / "doc2pdf").exists()

    def test_directory_with_doc_files(self, tmp_path: Path, mock_backend: MockBackend):
        """Directory with .doc files converts them and creates doc2pdf/ subdirectory."""
        (tmp_path / "file1.doc").write_text("dummy")
        (tmp_path / "file2.doc").write_text("dummy")

        count = convert_directory(str(tmp_path), backend=mock_backend)

        assert count == 2
        pdf_dir = tmp_path / "doc2pdf"
        assert pdf_dir.is_dir()
        assert (pdf_dir / "file1.pdf").exists()
        assert (pdf_dir / "file2.pdf").exists()

    def test_directory_with_mixed_files(self, tmp_path: Path, mock_backend: MockBackend):
        """Only .doc and .docx files are converted; other formats are skipped."""
        (tmp_path / "a.doc").write_text("dummy")
        (tmp_path / "b.docx").write_text("dummy")
        (tmp_path / "notes.txt").write_text("dummy")

        count = convert_directory(str(tmp_path), backend=mock_backend)

        assert count == 2
        pdf_dir = tmp_path / "doc2pdf"
        assert pdf_dir.is_dir()
        assert (pdf_dir / "a.pdf").exists()
        assert (pdf_dir / "b.pdf").exists()
        # Ensure .txt was not converted
        assert not (pdf_dir / "notes.pdf").exists()

    def test_directory_with_output_dir(self, tmp_path: Path, mock_backend: MockBackend):
        """With -o, output mirrors source structure under the output directory."""
        sub = tmp_path / "sub"
        sub.mkdir()
        (sub / "doc.doc").write_text("dummy")
        out_dir = tmp_path / "output"

        count = convert_directory(
            str(tmp_path), output_dir=str(out_dir), backend=mock_backend
        )

        assert count == 1
        # Output mirrors structure under out_dir
        assert (out_dir / "sub" / "doc.pdf").exists()
        # No doc2pdf/ should appear under the source
        assert not (tmp_path / "doc2pdf").exists()
        assert not (sub / "doc2pdf").exists()

    def test_directory_not_found(self):
        """convert_directory raises InputError when directory does not exist."""
        with pytest.raises(InputError):
            convert_directory("/nonexistent/directory")

    def test_directory_nested(self, tmp_path: Path, mock_backend: MockBackend):
        """Nested subdirectories each get their own doc2pdf/ subdirectory."""
        sub1 = tmp_path / "sub1"
        sub1.mkdir()
        (sub1 / "a.doc").write_text("dummy")

        sub2 = tmp_path / "sub2"
        sub2.mkdir()
        (sub2 / "b.doc").write_text("dummy")

        count = convert_directory(str(tmp_path), backend=mock_backend)

        assert count == 2
        assert (sub1 / "doc2pdf" / "a.pdf").exists()
        assert (sub2 / "doc2pdf" / "b.pdf").exists()

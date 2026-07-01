"""Tests for doc2pdf.cli — argument parsing and main entry point."""

from pathlib import Path
from unittest.mock import patch

import pytest

from doc2pdf.cli import build_parser, main


class TestBuildParser:
    """Tests for argument parsing via build_parser()."""

    def test_help_flag(self):
        """--help exits with code 0."""
        parser = build_parser()
        with pytest.raises(SystemExit) as excinfo:
            parser.parse_args(["--help"])
        assert excinfo.value.code == 0

    def test_version_flag(self):
        """--version exits with code 0."""
        parser = build_parser()
        with pytest.raises(SystemExit) as excinfo:
            parser.parse_args(["--version"])
        assert excinfo.value.code == 0

    def test_path_argument(self):
        """Positional path argument is captured."""
        parser = build_parser()
        args = parser.parse_args(["path/to/file.doc"])
        assert args.path == "path/to/file.doc"

    def test_target_argument(self):
        """Second positional argument (target) is captured."""
        parser = build_parser()
        args = parser.parse_args(["path/to/file.doc", "target.pdf"])
        assert args.path == "path/to/file.doc"
        assert args.target == "target.pdf"

    def test_output_dir_option(self):
        """-o / --output-dir option is parsed."""
        parser = build_parser()
        args = parser.parse_args(["some/dir", "-o", "/custom/output"])
        assert args.output_dir == "/custom/output"

    def test_backend_option(self):
        """--backend option accepts 'word' and 'libreoffice'."""
        parser = build_parser()
        args = parser.parse_args(["file.doc", "--backend", "word"])
        assert args.backend == "word"

        args2 = parser.parse_args(["file.doc", "--backend", "libreoffice"])
        assert args2.backend == "libreoffice"

    def test_verbose_flag(self):
        """-v increments verbosity count."""
        parser = build_parser()
        args = parser.parse_args(["file.doc", "-v"])
        assert args.verbose == 1

        args2 = parser.parse_args(["file.doc", "-vv"])
        assert args2.verbose == 2

    def test_quiet_flag(self):
        """-q sets quiet flag."""
        parser = build_parser()
        args = parser.parse_args(["file.doc", "-q"])
        assert args.quiet is True


class TestMain:
    """Tests for main() exit codes."""

    def test_main_file_success(self, tmp_path: Path):
        """Single file conversion succeeds with exit code 0."""
        doc = tmp_path / "test.doc"
        doc.write_text("dummy")

        with patch("doc2pdf.cli.convert_file", return_value=True):
            rc = main([str(doc)])

        assert rc == 0

    def test_main_dir_success(self, tmp_path: Path):
        """Directory conversion succeeds with exit code 0."""
        (tmp_path / "a.doc").write_text("dummy")

        with patch("doc2pdf.cli.convert_directory", return_value=3):
            rc = main([str(tmp_path)])

        assert rc == 0

    def test_main_dir_empty(self, tmp_path: Path, capsys):
        """Empty directory exits with code 0 and prints 'No documents found'."""
        with patch("doc2pdf.cli.convert_directory", return_value=0):
            rc = main([str(tmp_path)])

        assert rc == 0
        captured = capsys.readouterr()
        assert "No documents found" in captured.out

    def test_main_file_not_found(self):
        """Nonexistent path exits with code 2."""
        with pytest.raises(SystemExit) as excinfo:
            main(["/nonexistent/file.doc"])
        assert excinfo.value.code == 2

    def test_main_output_dir_with_file(self, tmp_path: Path):
        """Combining -o with a file path produces a parser error (exit 2)."""
        doc = tmp_path / "sample.doc"
        doc.write_text("dummy")

        with pytest.raises(SystemExit) as excinfo:
            main([str(doc), "-o", "/tmp/out"])
        assert excinfo.value.code == 2

    def test_main_target_with_dir(self, tmp_path: Path):
        """Combining a target argument with a directory produces a parser error (exit 2)."""
        (tmp_path / "a.doc").write_text("dummy")

        with pytest.raises(SystemExit) as excinfo:
            main([str(tmp_path), "target.pdf"])
        assert excinfo.value.code == 2

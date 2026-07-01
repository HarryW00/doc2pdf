"""Command-line interface for doc2pdf.

Parses arguments with argparse, configures logging, and dispatches to core
conversion functions.
"""

from __future__ import annotations

import argparse
import logging
import os

from doc2pdf import __version__
from doc2pdf.core import convert_directory, convert_file, resolve_backend
from doc2pdf.exceptions import (
    BackendNotFoundError,
    Doc2PdfError,
    InputError,
)

logger = logging.getLogger(__name__)


def _setup_logging(verbose: int, quiet: bool) -> None:
    """Configure logging level and format based on verbosity flags.

    Args:
        verbose: Verbosity level (0=default, 1=INFO, 2+=DEBUG).
        quiet: If True, only show ERROR-level messages.
    """
    if quiet:
        level = logging.ERROR
    elif verbose == 0:
        level = logging.WARNING
    elif verbose == 1:
        level = logging.INFO
    else:
        level = logging.DEBUG

    logging.basicConfig(level=level, format="%(levelname)s: %(message)s")


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="doc2pdf",
        description="Convert .doc/.docx files to PDF with bookmarks.",
    )
    parser.add_argument(
        "path",
        help=".doc/.docx file or directory path",
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=None,
        help="Output PDF path (single file mode only)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        dest="output_dir",
        default=None,
        help="Custom output directory (batch mode only)",
    )
    parser.add_argument(
        "--backend",
        choices=["word", "libreoffice"],
        default=None,
        help="Force backend (word / libreoffice)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="Increase logging verbosity",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Only show errors",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"doc2pdf {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, configure logging, and dispatch to the appropriate converter.

    Args:
        argv: Command-line arguments (defaults to ``sys.argv[1:]``).

    Returns:
        Exit code (0=success, 1=error, 2=input error, 3=backend not found).
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    _setup_logging(args.verbose, args.quiet)

    try:
        path = args.path

        if os.path.isdir(path):
            if args.target is not None:
                parser.error("target argument is not valid with directory")

            backend = resolve_backend(args.backend) if args.backend else None
            count = convert_directory(
                path, output_dir=args.output_dir, backend=backend
            )

            if count > 0:
                print(f"Converted {count} file(s).")
            else:
                print("No documents found to convert.")

        elif os.path.isfile(path):
            if args.output_dir is not None:
                parser.error("--output-dir is only valid with a directory path")

            backend = resolve_backend(args.backend) if args.backend else None
            convert_file(path, output_path=args.target, backend=backend)

        else:
            parser.error(f"Path does not exist: {path}")

    except BackendNotFoundError as e:
        logger.error(str(e))
        return 3
    except InputError as e:
        logger.error(str(e))
        return 2
    except Doc2PdfError as e:
        logger.error(str(e))
        return 1
    except Exception as e:
        logger.error("Unexpected error: %s", e)
        return 1

    return 0

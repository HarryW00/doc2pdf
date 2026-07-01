"""Core orchestration logic for doc2pdf.

Provides backend selection, single-file conversion, and directory-walk
conversion for .doc and .docx files.
"""

from __future__ import annotations

import logging
import os

from doc2pdf.backend import Backend
from doc2pdf.backend.word import WordBackend
from doc2pdf.exceptions import BackendNotFoundError, InputError

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".doc", ".docx"}


def resolve_backend(backend_name: str | None = None) -> Backend:
    """Auto-detect or force-select a conversion backend.

    Args:
        backend_name: One of ``"word"``, ``"libreoffice"``, or ``None``
            for auto-detect.

    Returns:
        A :class:`Backend` instance ready for conversion.

    Raises:
        BackendNotFoundError: When the requested backend is unavailable,
            or no auto-detected backend can be found.
    """
    if backend_name == "word":
        b = WordBackend()
        if not b.is_available():
            raise BackendNotFoundError(
                "Word COM backend is only available on Windows "
                "with pywin32 installed."
            )
        return b

    if backend_name == "libreoffice":
        from doc2pdf.backend.libreoffice import LibreOfficeBackend

        b = LibreOfficeBackend()
        if not b.is_available():
            raise BackendNotFoundError(
                "LibreOffice not found. Please install LibreOffice and "
                "ensure 'soffice' is in your PATH."
            )
        return b

    # Auto-detect: try WordBackend first, then LibreOfficeBackend
    word_backend = WordBackend()
    if word_backend.is_available():
        return word_backend

    try:
        from doc2pdf.backend.libreoffice import LibreOfficeBackend

        libre_backend = LibreOfficeBackend()
        if libre_backend.is_available():
            return libre_backend
    except ImportError:
        logger.debug("LibreOfficeBackend not available (module not yet created).")

    raise BackendNotFoundError(
        "No conversion backend available. Install Microsoft Word (Windows) "
        "or LibreOffice (cross-platform)."
    )


def convert_file(
    input_path: str,
    output_path: str,
    backend: Backend | None = None,
) -> bool:
    """Convert a single document to PDF.

    Args:
        input_path: Path to the source ``.doc`` or ``.docx`` file.
        output_path: Path for the output ``.pdf`` file.
        backend: A pre-resolved backend instance, or ``None`` to
            auto-detect.

    Returns:
        ``True`` if the conversion succeeded, ``False`` otherwise.

    Raises:
        InputError: When the input file does not exist or its extension
            is not supported.
    """
    input_path = os.path.abspath(input_path)
    output_path = os.path.abspath(output_path)

    if not os.path.isfile(input_path):
        raise InputError(f"File not found: {input_path}")

    ext = os.path.splitext(input_path)[1].lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise InputError(
            f"Unsupported file extension: '{ext}'. "
            f"Supported extensions: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    if backend is None:
        backend = resolve_backend()

    logger.info("Converting: %s -> %s", input_path, output_path)
    try:
        result = backend.convert(input_path, output_path)
        if result:
            logger.info("Successfully converted: %s", input_path)
        else:
            logger.error("Conversion returned failure for: %s", input_path)
        return result
    except Exception:
        logger.exception("Conversion error for: %s", input_path)
        return False


def convert_directory(
    directory: str,
    output_dir: str | None = None,
    backend: Backend | None = None,
) -> int:
    """Walk a directory tree and convert all supported documents to PDF.

    Without ``output_dir`` each source subdirectory receives a
    ``doc2pdf/`` subdirectory containing the converted PDFs, mirroring
    the original ``doc2pdf.py`` behaviour.  Empty ``doc2pdf/``
    directories are removed automatically.

    With ``output_dir`` the source directory structure is mirrored under
    that root.

    Args:
        directory: Root directory to walk.
        output_dir: Optional alternative output root.
        backend: A pre-resolved backend instance, or ``None`` to
            auto-detect.

    Returns:
        Total number of successfully converted files.

    Raises:
        InputError: When ``directory`` does not exist or is not a
            directory.
    """
    directory = os.path.abspath(directory)

    if not os.path.isdir(directory):
        raise InputError(f"Directory not found: {directory}")

    if backend is None:
        backend = resolve_backend()

    total = 0
    for root, _dirs, files in os.walk(directory):
        doc_files = [
            f
            for f in files
            if os.path.splitext(f)[1].lower() in SUPPORTED_EXTENSIONS
        ]
        if not doc_files:
            continue

        # Determine the output directory for this source subdirectory
        if output_dir:
            rel_path = os.path.relpath(root, directory)
            target_root = os.path.join(os.path.abspath(output_dir), rel_path)
        else:
            target_root = os.path.join(root, "doc2pdf")

        os.makedirs(target_root, exist_ok=True)

        for doc_file in doc_files:
            input_path = os.path.join(root, doc_file)
            output_path = os.path.join(
                target_root,
                os.path.splitext(doc_file)[0] + ".pdf",
            )
            try:
                if convert_file(input_path, output_path, backend=backend):
                    total += 1
            except Exception as exc:
                logger.error("Failed to convert %s: %s", input_path, exc)

        # Clean up empty doc2pdf/ directories (default mode only)
        if not output_dir:
            try:
                os.rmdir(target_root)
            except OSError:
                pass  # Directory not empty — expected when files were converted

    return total

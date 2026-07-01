"""LibreOffice backend for document-to-PDF conversion."""

import logging
import os
import shutil
import subprocess

from doc2pdf.backend import Backend

logger = logging.getLogger(__name__)


class LibreOfficeBackend(Backend):
    """Backend that uses LibreOffice CLI (soffice) for conversion."""

    @property
    def name(self) -> str:
        return "libreoffice"

    def is_available(self) -> bool:
        """Return True if soffice binary is found on PATH."""
        return shutil.which("soffice") is not None

    def convert(self, input_path: str, output_path: str) -> bool:
        """Convert a document to PDF using LibreOffice headless mode.

        Ensures the output directory exists, runs soffice, and renames
        the result if the basename differs from output_path.
        """
        # Ensure output directory exists
        out_dir = os.path.dirname(output_path)
        try:
            os.makedirs(out_dir, exist_ok=True)
        except Exception:
            logger.error("Failed to create output directory", exc_info=True)
            return False

        cmd = [
            "soffice",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            out_dir,
            input_path,
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
            )
        except subprocess.TimeoutExpired:
            logger.error("LibreOffice conversion timed out after 120s")
            return False
        except FileNotFoundError:
            logger.error("soffice binary not found")
            return False
        except Exception:
            logger.error("LibreOffice conversion failed", exc_info=True)
            return False

        if result.returncode != 0:
            logger.error(
                "LibreOffice conversion failed (rc=%d): %s",
                result.returncode,
                result.stderr.strip(),
            )
            return False

        # LibreOffice names output by input basename
        basename_no_ext = os.path.splitext(os.path.basename(input_path))[0]
        expected_path = os.path.join(out_dir, basename_no_ext + ".pdf")

        if expected_path != output_path:
            try:
                os.rename(expected_path, output_path)
            except Exception:
                logger.error(
                    "Failed to rename %s to %s", expected_path, output_path
                )
                return False

        return True

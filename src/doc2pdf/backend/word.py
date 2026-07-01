"""Word COM backend for document-to-PDF conversion on Windows."""

import logging
import sys

from doc2pdf.backend import Backend

logger = logging.getLogger(__name__)


class WordBackend(Backend):
    """Backend that uses Microsoft Word COM automation for conversion."""

    @property
    def name(self) -> str:
        return "word"

    def is_available(self) -> bool:
        """Return True only on Windows with pywin32 available."""
        if sys.platform != "win32":
            return False
        try:
            import win32com.client  # noqa: F401
            return True
        except ImportError:
            return False

    def convert(self, input_path: str, output_path: str) -> bool:
        """Convert a document to PDF using Word COM automation.

        Creates a local Word.Application instance, converts the document,
        and cleans up in a finally block.
        """
        # Lazy imports so the module can be imported on non-Windows
        import win32com.client
        from win32com.client import constants

        app = None
        doc = None
        try:
            app = win32com.client.Dispatch("Word.Application")
            app.Visible = False
            app.DisplayAlerts = False

            doc = app.Documents.Open(input_path, ReadOnly=1)
            doc.ExportAsFixedFormat(
                output_path,
                constants.wdExportFormatPDF,
                Item=constants.wdExportDocumentWithMarkup,
                CreateBookmarks=constants.wdExportCreateHeadingBookmarks,
            )
            return True
        except Exception:
            logger.error("Word COM conversion failed", exc_info=True)
            return False
        finally:
            if doc is not None:
                try:
                    doc.Close(constants.wdDoNotSaveChanges)
                except Exception:
                    logger.error("Failed to close Word document", exc_info=True)
            if app is not None:
                try:
                    app.Quit(constants.wdDoNotSaveChanges)
                except Exception:
                    logger.error("Failed to quit Word application", exc_info=True)

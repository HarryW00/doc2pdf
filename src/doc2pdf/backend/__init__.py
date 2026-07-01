"""Backend abstraction layer for document-to-PDF conversion."""

import abc


class Backend(abc.ABC):
    """Abstract base class for document-to-PDF conversion backends."""

    @abc.abstractmethod
    def is_available(self) -> bool:
        """Check if this backend is available on the current system."""
        ...

    @abc.abstractmethod
    def convert(self, input_path: str, output_path: str) -> bool:
        """Convert a document to PDF.

        Args:
            input_path: Absolute path to source .doc/.docx file.
            output_path: Absolute path for output .pdf file.

        Returns:
            True if conversion succeeded, False otherwise.
        """
        ...

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """Human-readable backend name (e.g. 'word', 'libreoffice')."""
        ...

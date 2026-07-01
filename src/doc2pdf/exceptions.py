"""Custom exceptions for doc2pdf."""


class Doc2PdfError(Exception):
    """Base exception for all doc2pdf errors."""


class BackendNotFoundError(Doc2PdfError):
    """No suitable conversion backend is available."""


class ConversionError(Doc2PdfError):
    """Document conversion failed at the backend level."""


class InputError(Doc2PdfError):
    """Invalid input (file not found, unsupported format, etc.)."""

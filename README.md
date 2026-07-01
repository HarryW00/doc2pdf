# doc2pdf

Convert `.doc` / `.docx` files to PDF with bookmarks.

## Features

- **Cross-platform**: Uses LibreOffice on Linux / macOS, pywin32 (COM) on Windows
- **Bookmark preservation**: Retains document structure in the output PDF
- **Recursive directory support**: Convert all documents in a directory tree
- **Single file or batch**: Pass a file path or a directory path

## Installation

```bash
# Install with pip
pip install .

# Or install globally with uv
uv tool install .
```

### Dependencies

- **Linux / macOS**: Requires `LibreOffice` (installed separately)
- **Windows**: Optionally uses `pywin32` for faster Office-native conversion

  ```bash
  pip install .[win32]
  ```

## Usage

```bash
# Convert all .doc/.docx files in a directory
doc2pdf /path/to/documents

# Convert a single file
doc2pdf document.docx

# Convert a single file to a specific output path
doc2pdf document.docx output.pdf
```

## License

MIT

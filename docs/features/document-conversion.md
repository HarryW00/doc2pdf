# Document Conversion

## Single File Conversion

- **Given** a user provides a path to a .doc or .docx file
- **When** running `doc2pdf path/to/file.doc`
- **Then** a `file.pdf` is created in the same directory
- **And** the program exits with code 0 on success

- **Given** a user provides both source and target paths
- **When** running `doc2pdf source.doc custom/output.pdf`
- **Then** the PDF is written to `custom/output.pdf`

## Batch Directory Conversion

- **Given** a user provides a directory path
- **When** running `doc2pdf path/to/directory`
- **Then** the program recursively scans for all .doc and .docx files
- **And** a `doc2pdf/` subdirectory is created in each directory containing convertible files
- **And** the total conversion count is printed after completion

- **Given** a user specifies `-o /custom/output`
- **When** running `doc2pdf path/to/directory -o /custom/output`
- **Then** PDFs are written under `/custom/output/`, mirroring the source directory structure
- **And** the source directories are not modified

- **Given** a directory contains no .doc or .docx files
- **When** running `doc2pdf path/to/empty-dir`
- **Then** the message "No documents found to convert." is printed
- **And** the program exits with code 0

## Backend Selection

- **Given** the user is on Windows with Microsoft Word installed
- **When** running `doc2pdf file.doc`
- **Then** the Word COM backend is used by default, preserving heading bookmarks

- **Given** the user is on macOS / Linux, or Windows without Word
- **AND** LibreOffice is installed
- **When** running `doc2pdf file.doc`
- **Then** the LibreOffice backend is auto-selected for conversion

- **Given** a user specifies `--backend word` or `--backend libreoffice`
- **When** running `doc2pdf file.doc --backend libreoffice`
- **Then** the specified backend is used

## Error Reporting

- **Given** neither Word nor LibreOffice is available on the system
- **When** running `doc2pdf file.doc`
- **Then** the program exits with code 3, prompting the user to install Word or LibreOffice

- **Given** the specified source file does not exist
- **When** running `doc2pdf /nonexistent/file.doc`
- **Then** the program exits with code 2 with a clear error message

# CLAUDE.md

## Project Overview

This is a **Document Scan System** (書類スキャンシステム) — a Python application that extracts information from scanned documents using OCR and automatically fills form fields with the extracted data. The project is primarily documented in Japanese.

## Repository Structure

```
my-first-adventure/
├── src/                          # Core source modules
│   ├── __init__.py               # Package init, exports main classes
│   ├── document_scanner.py       # OCR and image processing (OpenCV + Tesseract)
│   ├── text_analyzer.py          # Regex-based text parsing and info extraction
│   └── form_filler.py            # Form creation, auto-fill, and export
├── examples/                     # Usage examples
│   ├── basic_usage.py            # Text-based demo (no image required)
│   └── image_scan_example.py     # Image scanning demo (requires image file)
├── requirements.txt              # Python dependencies
├── setup.py                      # Package setup (setuptools)
├── README.md                     # Project documentation (Japanese)
└── .gitignore
```

## Key Modules

### `src/document_scanner.py` — `DocumentScanner`
- Image preprocessing (grayscale, denoising, adaptive thresholding, morphology)
- OCR text extraction via `pytesseract` (default language: `jpn+eng`)
- Text extraction with bounding box positions and confidence scores
- Document region detection using edge/contour detection

### `src/text_analyzer.py` — `TextAnalyzer`
- Regex-based extraction of: dates, phone numbers, postal codes, emails, amounts, ID numbers, names, addresses
- Patterns are stored in `self.patterns` dict and can be extended at runtime
- `extract_all_info()` returns a dict with all extracted categories
- `create_structured_data()` maps extracted fields via a user-defined field mapping

### `src/form_filler.py` — `FormFiller`, `FormField`, `Form`
- `FormField`: individual field with name, type, required flag, optional validation pattern
- `Form`: collection of fields with validation and serialization
- `FormFiller`: manages multiple forms, supports manual fill (`fill_form`), auto-fill by field type (`auto_fill_form`), and JSON export

## Dependencies

- **Python >= 3.8**
- **System dependency**: Tesseract OCR (must be installed separately)
- Key Python packages: `pytesseract`, `Pillow`, `opencv-python`, `numpy`, `regex`, `PyPDF2`, `pdf2image`, `scikit-learn`

## Development Setup

```bash
pip install -r requirements.txt
# For dev tools (pytest, black, flake8):
pip install -e ".[dev]"
```

## Running Examples

```bash
# Text-based demo (no external dependencies beyond Python packages)
python examples/basic_usage.py

# Image-based demo (requires Tesseract OCR installed)
python examples/image_scan_example.py path/to/document.jpg
```

## Code Conventions

- **Language**: Code comments, docstrings, log messages, and variable names for domain concepts are in Japanese
- **Type hints**: All public methods use Python type hints (`typing` module)
- **Logging**: Each module configures its own logger via `logging.getLogger(__name__)`
- **Error handling**: Methods raise exceptions on critical failures; some return `None` or `False` for recoverable errors
- **Imports in examples**: Examples use `sys.path.insert` to add `src/` to the path rather than installing the package

## Dev Tools (from setup.py extras)

- **Testing**: `pytest` / `pytest-cov`
- **Formatting**: `black`
- **Linting**: `flake8`

## Things to Know

- No tests directory or test files exist yet — the `tests/` directory mentioned in README has not been created
- The package version is `1.0.0` (defined in both `setup.py` and `src/__init__.py`)
- Example output goes to `examples/output/` (gitignored)
- The auto-fill logic in `FormFiller.auto_fill_form` matches fields by their `field_type` attribute (email, tel, date) and by Japanese keywords in the field name (氏名, 名前, 住所)

from __future__ import annotations

from pathlib import Path


def extract_text_from_pdf(path: str | Path) -> str:
    """Extract plain text from every page of a PDF."""
    import fitz

    text_parts: list[str] = []
    with fitz.open(path) as document:
        for page in document:
            text_parts.append(page.get_text())
    return "".join(text_parts)


def collect_pdf_files(pdf_dir: str | Path) -> list[Path]:
    """Return all PDFs in a directory, sorted by filename."""
    directory = Path(pdf_dir)
    return sorted(path for path in directory.iterdir() if path.suffix.lower() == ".pdf")


def write_text(path: str | Path, content: str) -> None:
    """Write UTF-8 text and create parent folders if needed."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")

import shutil
import subprocess
from pathlib import Path
from pypdf import PdfReader, PdfWriter


def convert_docx_to_pdf(docx_path: Path, output_dir: Path) -> Path:
    """
    Uses LibreOffice CLI:
    - Install LibreOffice
    - Ensure `soffice` is available in PATH
    """
    if not shutil.which("soffice"):
        raise RuntimeError("LibreOffice 'soffice' not found in PATH.")

    output_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        "soffice",
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(output_dir),
        str(docx_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"Word->PDF conversion failed: {result.stderr}")

    out_pdf = output_dir / f"{docx_path.stem}.pdf"
    if not out_pdf.exists():
        raise RuntimeError("Conversion finished but output PDF not found.")

    return out_pdf


def split_pdf(input_pdf: Path, start_page: int, end_page: int, output_pdf: Path) -> Path:
    """
    Pages are 1-based (user-friendly): start_page=1 means first page.
    """
    reader = PdfReader(str(input_pdf))
    writer = PdfWriter()

    total = len(reader.pages)
    if start_page < 1 or end_page > total or start_page > end_page:
        raise ValueError(f"Invalid range. PDF has {total} pages.")

    for i in range(start_page - 1, end_page):
        writer.add_page(reader.pages[i])

    with output_pdf.open("wb") as f:
        writer.write(f)

    return output_pdf


def remove_pages(input_pdf: Path, pages_to_remove: list[int], output_pdf: Path) -> Path:
    """
    pages_to_remove are 1-based page numbers.
    """
    remove_set = set(pages_to_remove)
    reader = PdfReader(str(input_pdf))
    writer = PdfWriter()

    for idx, page in enumerate(reader.pages, start=1):
        if idx not in remove_set:
            writer.add_page(page)

    with output_pdf.open("wb") as f:
        writer.write(f)

    return output_pdf


def merge_pdfs(pdf_paths: list[Path], output_pdf: Path) -> Path:
    writer = PdfWriter()

    for pdf in pdf_paths:
        reader = PdfReader(str(pdf))
        for page in reader.pages:
            writer.add_page(page)

    with output_pdf.open("wb") as f:
        writer.write(f)

    return output_pdf

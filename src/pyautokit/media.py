"""Image and PDF document automation helpers."""

from __future__ import annotations

from pathlib import Path
from typing import List

from PIL import Image
from pypdf import PdfReader, PdfWriter


def batch_resize_images(
    input_dir: Path | str,
    output_dir: Path | str,
    max_width: int = 1280,
    fmt: str = "WEBP",
    quality: int = 85,
) -> List[str]:
    """Batch resize and convert images without modifying originals."""
    src, dst = Path(input_dir), Path(output_dir)
    dst.mkdir(parents=True, exist_ok=True)
    ext = {"WEBP": ".webp", "JPEG": ".jpg", "PNG": ".png"}.get(fmt.upper(), ".webp")
    written: List[str] = []
    for p in sorted(src.iterdir()):
        if not p.is_file() or p.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        with Image.open(p) as im:
            im = im.convert("RGB")
            if im.width > max_width:
                nh = max(1, int(im.height * (max_width / im.width)))
                im = im.resize((max_width, nh), Image.Resampling.LANCZOS)
            out_path = dst / f"{p.stem}{ext}"
            if fmt.upper() == "PNG":
                im.save(out_path, "PNG", optimize=True)
            else:
                im.save(out_path, fmt.upper(), quality=quality)
            written.append(out_path.name)
    return written


def merge_pdfs(pdf_paths: List[Path | str], output_pdf: Path | str) -> int:
    """Merge multiple PDF files into one output PDF; returns total pages."""
    if not pdf_paths:
        raise ValueError("Provide at least one PDF file")
    writer = PdfWriter()
    for p in pdf_paths:
        reader = PdfReader(str(p))
        for page in reader.pages:
            writer.add_page(page)
    out = Path(output_pdf)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("wb") as f:
        writer.write(f)
    return len(writer.pages)


def extract_pdf_text(pdf_path: Path | str) -> str:
    """Extract plain text from all pages of a PDF file."""
    reader = PdfReader(str(pdf_path))
    return "\n\n".join((p.extract_text() or "").strip() for p in reader.pages).strip()

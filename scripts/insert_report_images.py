"""Insert screenshots from docs/images into the Word report placeholders.

The report contains paragraphs of the form

    >>> (CHEN ANH TAI DAY: Hinh 4.3 - ...) <<<

This script replaces the placeholder paragraph content with a centered picture,
in document order, taking screenshots from docs/images in alphabetical order.
Every other paragraph, table and heading is left untouched; the script verifies
that by comparing all non-placeholder texts before and after saving.

Usage:
    python scripts/insert_report_images.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DOCX = ROOT / "docs" / "02-bao-cao" / "Bao_Cao_Hoan_Chinh.docx"
IMG_DIR = ROOT / "docs" / "images"
MARKER = "CH\u00c8N \u1ea2NH"  # "CHEN ANH" with Vietnamese diacritics

IMAGE_WIDTH = Cm(14)


def iter_paragraphs(doc):
    """Yield every paragraph in document order, including table cells."""
    for paragraph in doc.paragraphs:
        yield paragraph
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    yield paragraph


def snapshot(doc) -> list[tuple[str, str]]:
    """Style + text of every paragraph, used to prove nothing else changed.

    Placeholder paragraphs are mapped to an empty string because replacing them
    is the whole point; any other difference is a real, unexpected edit.
    """
    return [
        (p.style.name, "" if MARKER in p.text else p.text)
        for p in iter_paragraphs(doc)
    ]


def figure_label(text: str) -> str:
    """Short label for the report: the figure name inside the placeholder."""
    start = text.find("H\u00ecnh ")
    return text[start:start + 60] if start >= 0 else text[:60]


def main() -> int:
    images = sorted(p for p in IMG_DIR.glob("Screenshot *.png") if p.is_file())
    if not images:
        print("No screenshots found in", IMG_DIR)
        return 1

    doc = Document(DOCX)
    before = snapshot(doc)

    placeholders = [p for p in iter_paragraphs(doc) if MARKER in p.text]
    print(f"Placeholders : {len(placeholders)}")
    print(f"Images       : {len(images)}")
    print("-" * 70)

    inserted = 0
    for paragraph, image in zip(placeholders, images):
        label = figure_label(paragraph.text)
        for run in list(paragraph.runs):
            run._element.getparent().remove(run._element)
        run = paragraph.add_run()
        run.add_picture(str(image), width=IMAGE_WIDTH)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        inserted += 1
        print(f"{inserted:02d}. {image.name}  ->  {label}")

    doc.save(DOCX)

    check = Document(DOCX)
    after = snapshot(check)
    remaining = [p for p in iter_paragraphs(check) if MARKER in p.text]

    print("-" * 70)
    print(f"Inserted     : {inserted}")
    print(f"Remaining    : {len(remaining)} placeholder(s) without image")
    print(f"Pictures now : {len(check.inline_shapes)} inline shape(s)")

    ok = before == after
    print(f"Text intact  : {'PASS' if ok else 'FAIL'}")
    if not ok:
        for (s1, t1), (s2, t2) in zip(before, after):
            if (s1, t1) != (s2, t2):
                print("  first diff:", repr(t1[:80]), "->", repr(t2[:80]))
                break
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Remove the leftover red placeholder lines from the Word report.

Only paragraphs whose text still carries the manual placeholder markers
(">>>" and "CHEN ... TAI DAY") are deleted. Everything else - text, tables,
headings and inserted pictures - is left untouched.

Usage:
    python scripts/remove_placeholders.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DOCX = ROOT / "docs" / "02-bao-cao" / "Bao_Cao_Hoan_Chinh.docx"


def has_picture(paragraph) -> bool:
    return bool(paragraph._p.findall(".//" + qn("a:blip")))


def is_placeholder(text: str) -> bool:
    return ">>>" in text or "CH\u00c8N" in text


def paragraph_texts(doc) -> list[str]:
    return [p.text for p in doc.paragraphs]


def main() -> int:
    doc = Document(DOCX)
    before_texts = paragraph_texts(doc)
    before_shapes = len(doc.inline_shapes)
    before_tables = len(doc.tables)

    targets = []
    for paragraph in doc.paragraphs:
        if is_placeholder(paragraph.text):
            if has_picture(paragraph):
                print("Skip paragraph with picture:", repr(paragraph.text[:80]))
                continue
            targets.append(paragraph)

    print(f"Placeholder lines found: {len(targets)}")
    for paragraph in targets:
        print("   -", paragraph.text.strip()[:110])

    for paragraph in targets:
        element = paragraph._p
        element.getparent().remove(element)

    doc.save(DOCX)

    check = Document(DOCX)
    after_texts = paragraph_texts(check)

    # Every surviving paragraph must appear in the original order.
    it = iter(before_texts)
    leftovers = []
    for text in after_texts:
        for original in it:
            if original == text:
                break
        else:
            leftovers.append(text)

    print("-" * 70)
    print(f"Paragraphs : {len(before_texts)} -> {len(after_texts)}")
    print(f"Pictures   : {before_shapes} -> {len(check.inline_shapes)}")
    print(f"Tables     : {before_tables} -> {len(check.tables)}")
    print(f"Order/text : {'OK' if not leftovers else 'MISMATCH ' + repr(leftovers[:2])}")

    remaining = [p.text for p in check.paragraphs if is_placeholder(p.text)]
    print(f"Markers left: {len(remaining)}")

    return 0 if not leftovers and not remaining else 1


if __name__ == "__main__":
    raise SystemExit(main())

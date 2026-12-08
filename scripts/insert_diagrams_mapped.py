"""Insert the mapped diagrams and screenshots into the Word report.

The report had 12 screenshots pasted into the diagram slots (Hinh 3.1-3.8 and
3.11-3.14) and 7 slots (Hinh 4.14-4.20) still holding placeholder text. This
script replaces every target paragraph content with the matching image from
docs/images, keeping the paragraph style and alignment intact.

Mapping (figure -> file in docs/images):

    3.1  hinh3.1.png        3.2  hinh3.2.png        3.3  3.3.png
    3.4  3.4.png            3.5  3.5.png            3.6  3.6.png   (16 cm)
    3.7  3.7.png            3.8  3.8.png            3.9  3.9.png
    3.10 3.10.png           3.11 3.11.png           3.12 3.12.png
    3.13 3.13..png          3.14 3.14.png
    4.3  hinh4.3.png.png    4.4  hinh4.4.png.png    4.5  hinh4.5.png.png
    4.6  hinh4.6.png.png    4.7  hinh4.7.png (2).png
    4.8  hinh4.8.png.png    4.9  hinh4.9.png.png    4.10 hinh4.10.png (2).png
    4.11 hinh4.11.png.png   4.12 hinh4.12.png.png   4.13 hinh4.13.png (2).png
    4.14 hinh4.14.png.png   4.15 hinh4.15.png.png   4.16 hinh4.16.png.png
    4.17 hinh4.17.png.png   4.18 hinh4.18.png.png   4.19 hinh4.19.png.png
    4.20 hinh4.20.png.png

Target paragraphs are located by document order (image-bearing paragraphs) and
by the figure number inside the placeholder text, so the script does not depend
on hard-coded paragraph indexes.

Usage:
    python scripts/insert_diagrams_mapped.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml.ns import qn
from docx.shared import Cm
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DOCX = ROOT / "docs" / "02-bao-cao" / "Bao_Cao_Hoan_Chinh.docx"
IMG_DIR = ROOT / "docs" / "images"
MARKER = "CH\u00c8N \u1ea2NH"  # "CHEN ANH" with Vietnamese diacritics

DEFAULT_WIDTH_CM = 15.0
MAX_HEIGHT_CM = 23.5  # A4 usable height; taller pictures would be clipped

IMAGE_FILES = {
    "3.1": "hinh3.1.png",
    "3.2": "hinh3.2.png",
    "3.3": "3.3.png",
    "3.4": "3.4.png",
    "3.5": "3.5.png",
    "3.6": "3.6.png",
    "3.7": "3.7.png",
    "3.8": "3.8.png",
    "3.9": "3.9.png",
    "3.10": "3.10.png",
    "3.11": "3.11.png",
    "3.12": "3.12.png",
    "3.13": "3.13..png",
    "3.14": "3.14.png",
    "4.3": "hinh4.3.png.png",
    "4.4": "hinh4.4.png.png",
    "4.5": "hinh4.5.png.png",
    "4.6": "hinh4.6.png.png",
    "4.7": "hinh4.7.png (2).png",
    "4.8": "hinh4.8.png.png",
    "4.9": "hinh4.9.png.png",
    "4.10": "hinh4.10.png (2).png",
    "4.11": "hinh4.11.png.png",
    "4.12": "hinh4.12.png.png",
    "4.13": "hinh4.13.png (2).png",
    "4.14": "hinh4.14.png.png",
    "4.15": "hinh4.15.png.png",
    "4.16": "hinh4.16.png.png",
    "4.17": "hinh4.17.png.png",
    "4.18": "hinh4.18.png.png",
    "4.19": "hinh4.19.png.png",
    "4.20": "hinh4.20.png.png",
}

# Order of the 30 figure slots that already hold an image, skipping the two
# cover logos (paragraph 0 and the header logo).
IMAGE_SLOT_ORDER = (
    ["1.1", "2.1", "2.2"]
    + [f"3.{i}" for i in range(1, 15)]
    + [f"4.{i}" for i in range(1, 14)]
)


def has_picture(paragraph) -> bool:
    return bool(paragraph._p.findall(".//" + qn("a:blip")))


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
    """Style + text of every paragraph, used to prove nothing else changed."""
    out = []
    for p in iter_paragraphs(doc):
        text = p.text
        if MARKER in text or has_picture(p):
            text = ""
        out.append((p.style.name, text))
    return out


def put_picture(paragraph, image: Path, width_cm: float) -> tuple[float, float]:
    """Replace the paragraph content with one centered picture."""
    for run in list(paragraph.runs):
        run._element.getparent().remove(run._element)
    for child in list(paragraph._p):
        if child.tag == qn("w:r"):
            paragraph._p.remove(child)

    with Image.open(image) as im:
        px_w, px_h = im.size

    width = Cm(width_cm)
    height_cm = width_cm * px_h / px_w
    if height_cm > MAX_HEIGHT_CM:
        width_cm = MAX_HEIGHT_CM * px_w / px_h
        width = Cm(width_cm)
        height_cm = MAX_HEIGHT_CM

    run = paragraph.add_run()
    run.add_picture(str(image), width=width)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return width_cm, height_cm


def main() -> int:
    doc = Document(DOCX)
    before = snapshot(doc)

    body = [p for p in doc.paragraphs]
    picture_paragraphs = [p for p in body if has_picture(p)]
    print(f"Image paragraphs : {len(picture_paragraphs)}")
    if len(picture_paragraphs) != len(IMAGE_SLOT_ORDER) + 2:
        print("Unexpected number of image paragraphs; aborting.")
        return 1

    slots: dict[str, object] = {}
    for label, paragraph in zip(IMAGE_SLOT_ORDER, picture_paragraphs[2:]):
        slots[label] = paragraph

    for paragraph in body:
        if MARKER not in paragraph.text:
            continue
        for label in IMAGE_FILES:
            if f"H\u00ecnh {label} " in paragraph.text or f"H\u00ecnh {label})" in paragraph.text:
                slots[label] = paragraph
                break

    missing = [label for label in IMAGE_FILES if label not in slots]
    if missing:
        print("Missing target paragraphs for:", ", ".join(missing))
        return 1

    print("-" * 78)
    for label in sorted(IMAGE_FILES, key=lambda s: tuple(int(x) for x in s.split("."))):
        image = IMG_DIR / IMAGE_FILES[label]
        if not image.exists():
            print(f"Hinh {label:5s} MISSING FILE {image.name}")
            return 1
        width_cm = 16.0 if label == "3.6" else DEFAULT_WIDTH_CM
        used_w, used_h = put_picture(slots[label], image, width_cm)
        note = " (height capped)" if used_w < width_cm else ""
        print(f"Hinh {label:5s} <- {image.name:24s} {used_w:5.2f} x {used_h:5.2f} cm{note}")

    # Drop image parts that are no longer referenced anywhere in the body.
    used_rids = {
        blip.get(qn("r:embed"))
        for blip in doc.element.body.iter(qn("a:blip"))
    }
    for rid, rel in list(doc.part.rels.items()):
        if rel.reltype == RT.IMAGE and rid not in used_rids:
            doc.part.drop_rel(rid)

    doc.save(DOCX)

    check = Document(DOCX)
    after = snapshot(check)
    remaining = [p for p in iter_paragraphs(check) if MARKER in p.text]

    print("-" * 78)
    print(f"Saved            : {DOCX}")
    print(f"Inline shapes    : {len(check.inline_shapes)}")
    print(f"Placeholders left: {len(remaining)}")
    for p in remaining:
        print("   ", p.text.strip()[:100])

    ok = before == after
    print(f"Text intact      : {'PASS' if ok else 'FAIL'}")
    if not ok:
        for (s1, t1), (s2, t2) in zip(before, after):
            if (s1, t1) != (s2, t2):
                print("  first diff:", repr(t1[:90]), "->", repr(t2[:90]))
                break
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

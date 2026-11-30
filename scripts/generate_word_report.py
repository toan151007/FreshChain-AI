"""Generate the Word project report from the Markdown outline.

Usage:
    python scripts/generate_word_report.py
    python scripts/generate_word_report.py --input <file.md> --output <file.docx>

The script keeps the section hierarchy, renders Markdown tables, and replaces
every [Hinh ...] marker with a prominent placeholder for manual image pasting.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "docs" / "02-bao-cao" / "DAN-Y-BAO-CAO.md"
DEFAULT_OUTPUT = ROOT / "docs" / "02-bao-cao" / "Bao_Cao_Do_An_FreshChain.docx"

FONT_NAME = "Times New Roman"
BODY_SIZE = Pt(13)
LINE_SPACING = 1.5
BLACK = RGBColor(0, 0, 0)
RED = RGBColor(255, 0, 0)
BLUE = RGBColor(31, 56, 100)
HEADING_SIZES = {1: 16, 2: 15, 3: 14, 4: 13, 5: 13, 6: 13}

INLINE_RE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*]+\*)")
MARKER_RE = re.compile(
    r"\[(Hình|Bảng)\s+([^\]]+)\]\s*(.*?)(?=\s*·\s*\[(?:Hình|Bảng)\s|$)"
)
RULE_RE = re.compile(r"\s*-{3,}\s*")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
BULLET_RE = re.compile(r"^(\s*)[-*]\s+(.*)$")
NUMBER_RE = re.compile(r"^(\s*)(\d+)\.\s+(.*)$")
QUOTE_RE = re.compile(r"^(\s*)>\s?(.*)$")
TABLE_SEP_RE = re.compile(r"\s*\|?[\s:|-]+\|?\s*")


# ---------------------------------------------------------------------------
# Low level formatting helpers
# ---------------------------------------------------------------------------
def set_rfonts(rpr_owner, font_name: str) -> None:
    """Attach ascii/hAnsi/eastAsia/cs fonts to a run or style rPr element."""
    rpr = rpr_owner.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.insert(0, fonts)
    for key in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        fonts.set(qn(key), font_name)


def set_run_font(run, size=BODY_SIZE, bold=False, italic=False, color=BLACK) -> None:
    """Apply the report typography to a single run."""
    run.font.name = FONT_NAME
    run.font.size = size
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    set_rfonts(run._element, FONT_NAME)


def add_inline(paragraph, text: str, size=BODY_SIZE, bold=False, color=BLACK) -> None:
    """Render **bold**, `code` and *italic* Markdown spans into real runs."""
    for token in INLINE_RE.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            run = paragraph.add_run(token[2:-2])
            set_run_font(run, size=size, bold=True, color=color)
        elif token.startswith("`") and token.endswith("`") and len(token) > 2:
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, size=size, bold=bold, color=color)
        elif token.startswith("*") and token.endswith("*") and len(token) > 2:
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, size=size, bold=bold, italic=True, color=color)
        else:
            run = paragraph.add_run(token)
            set_run_font(run, size=size, bold=bold, color=color)


def setup_document(doc: Document) -> None:
    """Set A4 page margins and the global Normal/Heading styles."""
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(3)
        section.right_margin = Cm(2)

    normal = doc.styles["Normal"]
    normal.font.name = FONT_NAME
    normal.font.size = BODY_SIZE
    normal.paragraph_format.line_spacing = LINE_SPACING
    normal.paragraph_format.space_after = Pt(6)
    set_rfonts(normal.element, FONT_NAME)

    for level, size in HEADING_SIZES.items():
        style = doc.styles[f"Heading {level}"]
        style.font.name = FONT_NAME
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = BLACK
        style.paragraph_format.line_spacing = LINE_SPACING
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)
        set_rfonts(style.element, FONT_NAME)

    doc.core_properties.title = "Báo cáo đồ án - Supply Chain Spoilage Predictor"
    doc.core_properties.subject = "Generated from docs/02-bao-cao/DAN-Y-BAO-CAO.md"


def add_page_number_footer(doc: Document) -> None:
    """Add a centered PAGE field to every section footer (best effort)."""
    try:
        for section in doc.sections:
            paragraph = section.footer.paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run("Trang ")
            set_run_font(run, size=Pt(10))
            field_run = paragraph.add_run()
            set_run_font(field_run, size=Pt(10))
            begin = OxmlElement("w:fldChar")
            begin.set(qn("w:fldCharType"), "begin")
            instruction = OxmlElement("w:instrText")
            instruction.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            instruction.text = " PAGE "
            end = OxmlElement("w:fldChar")
            end.set(qn("w:fldCharType"), "end")
            field_run._r.append(begin)
            field_run._r.append(instruction)
            field_run._r.append(end)
    except Exception:  # noqa: BLE001 - footer is cosmetic only
        pass


def add_heading(doc: Document, level: int, text: str) -> None:
    """Create a real Word Heading N paragraph."""
    paragraph = doc.add_paragraph(style=f"Heading {level}")
    paragraph.paragraph_format.line_spacing = LINE_SPACING
    add_inline(paragraph, text, size=Pt(HEADING_SIZES[level]), bold=True)


def add_body_paragraph(doc: Document, text: str, kind="normal", prefix="", indent=0, quote=False) -> None:
    """Create a body paragraph, optionally bulleted, numbered or quoted."""
    paragraph = doc.add_paragraph()
    fmt = paragraph.paragraph_format
    fmt.line_spacing = LINE_SPACING
    fmt.space_after = Pt(4 if kind in ("bullet", "number") else 6)
    if indent:
        fmt.left_indent = Cm(0.6 * indent)
    if quote and kind == "normal":
        fmt.left_indent = Cm(0.6 * (indent + 1))
    if prefix:
        run = paragraph.add_run(prefix)
        set_run_font(run, bold=kind == "number", italic=quote)
    add_inline(paragraph, text)
    if quote:
        for run in paragraph.runs:
            run.font.italic = True


def add_placeholder(doc: Document, label: str, description: str) -> None:
    """Insert the highlighted manual-image-paste placeholder."""
    label = label.strip()
    description = plain_text(description)
    text = f">>> (CHÈN ẢNH TẠI ĐÂY: {label} - {description}) <<<"
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.line_spacing = LINE_SPACING
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run(text)
    set_run_font(run, size=BODY_SIZE, bold=True, color=RED)


def add_table_placeholder(doc: Document, label: str, description: str) -> None:
    """Insert a blue placeholder for a table the reader must fill in."""
    text = f">>> (CHÈN BẢNG TẠI ĐÂY: {label.strip()} - {plain_text(description)}) <<<"
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.line_spacing = LINE_SPACING
    run = paragraph.add_run(text)
    set_run_font(run, size=BODY_SIZE, bold=True, color=BLUE)


def add_horizontal_rule(doc: Document) -> None:
    """Draw a thin separator line as a paragraph bottom border."""
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.line_spacing = 1.0
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "BFBFBF")
    borders.append(bottom)
    paragraph._p.get_or_add_pPr().append(borders)


def add_markdown_table(doc: Document, rows: list[list[str]]) -> None:
    """Render a Markdown pipe table as a Word grid table."""
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    try:
        table.style = "Table Grid"
    except KeyError:
        pass
    for row_index, row in enumerate(rows):
        for col_index, value in enumerate(row):
            paragraph = table.cell(row_index, col_index).paragraphs[0]
            paragraph.paragraph_format.line_spacing = LINE_SPACING
            add_inline(paragraph, value, bold=row_index == 0)


# ---------------------------------------------------------------------------
# Markdown parsing helpers
# ---------------------------------------------------------------------------
def mask_code_spans(text: str) -> str:
    """Blank out backtick code spans so markers inside code are ignored."""
    chars = list(text)
    inside = False
    for index, char in enumerate(chars):
        if char == "`":
            inside = not inside
            chars[index] = " "
        elif inside:
            chars[index] = " "
    return "".join(chars)


def plain_text(text: str) -> str:
    """Remove inline Markdown emphasis and collapse whitespace."""
    cleaned = text.replace("**", "").replace("`", "").replace("*", "")
    return " ".join(cleaned.split())


def clean_segment(segment: str) -> str:
    """Trim list separators left between two image markers."""
    return segment.strip().strip("·").strip()


def parse_table_row(line: str) -> list[str]:
    """Split one Markdown table row into stripped cells."""
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def add_content_segments(doc: Document, content: str, kind: str, prefix: str, indent: int, quote: bool) -> None:
    """Emit text before/after [Hinh ...] / [Bang ...] markers plus placeholders."""
    matches = list(MARKER_RE.finditer(mask_code_spans(content)))
    if not matches:
        add_body_paragraph(doc, content, kind=kind, prefix=prefix, indent=indent, quote=quote)
        return

    cursor = 0
    first = True
    for match in matches:
        leading = clean_segment(content[cursor:match.start()])
        if leading:
            add_body_paragraph(
                doc, leading,
                kind=kind if first else "normal",
                prefix=prefix if first else "",
                indent=indent,
                quote=quote,
            )
        first = False
        label = f"{match.group(1)} {match.group(2)}"
        # Spans are aligned: mask_code_spans kept the original string length.
        description = content[match.start(3):match.end(3)]
        if match.group(1) == "Hình":
            add_placeholder(doc, label, description)
        else:
            add_table_placeholder(doc, label, description)
        cursor = match.end()

    tail = clean_segment(content[cursor:])
    if tail:
        add_body_paragraph(doc, tail, kind="normal", indent=indent, quote=quote)


def convert(markdown_path: Path, output_path: Path) -> dict:
    """Convert one Markdown file into a formatted Word document."""
    lines = markdown_path.read_text(encoding="utf-8").splitlines()
    doc = Document()
    setup_document(doc)
    add_page_number_footer(doc)

    index = 0
    while index < len(lines):
        line = lines[index].rstrip()

        if not line.strip():
            index += 1
            continue

        if RULE_RE.fullmatch(line):
            add_horizontal_rule(doc)
            index += 1
            continue

        if (
            line.lstrip().startswith("|")
            and index + 1 < len(lines)
            and TABLE_SEP_RE.fullmatch(lines[index + 1])
            and "-" in lines[index + 1]
        ):
            rows = [parse_table_row(line)]
            index += 2
            while index < len(lines) and lines[index].lstrip().startswith("|"):
                rows.append(parse_table_row(lines[index]))
                index += 1
            add_markdown_table(doc, rows)
            continue

        heading = HEADING_RE.match(line)
        if heading:
            add_heading(doc, len(heading.group(1)), heading.group(2))
            index += 1
            continue

        content = line
        kind, prefix, indent, quote = "normal", "", 0, False
        bullet = BULLET_RE.match(line)
        numbered = NUMBER_RE.match(line)
        quoted = QUOTE_RE.match(line)
        if bullet:
            kind, prefix, indent, content = "bullet", "• ", len(bullet.group(1)) // 2, bullet.group(2)
        elif numbered:
            kind, prefix, indent, content = "number", f"{numbered.group(2)}. ", len(numbered.group(1)) // 2, numbered.group(3)
        elif quoted:
            quote, indent, content = True, len(quoted.group(1)) // 2, quoted.group(2)

        # A bullet can itself wrap a blockquote, e.g. "- > [Hinh 1.1] ...".
        while content.startswith(">"):
            quote = True
            content = content[1:].lstrip()

        add_content_segments(doc, content.strip(), kind, prefix, indent, quote)
        index += 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output_path)

    return {
        "paragraphs": len(doc.paragraphs),
        "tables": len(doc.tables),
        "images": count_markers(lines, "Hình"),
        "tables_to_insert": count_markers(lines, "Bảng"),
    }


def count_markers(lines: list[str], label: str) -> int:
    """Count markers of one kind, ignoring those written inside code spans."""
    total = 0
    for line in lines:
        for match in MARKER_RE.finditer(mask_code_spans(line)):
            if match.group(1) == label:
                total += 1
    return total


def verify_output(path: Path, expected_images: int) -> None:
    """Re-open the generated file and assert the required formatting."""
    assert path.exists() and path.stat().st_size > 10_000, "Output file is missing or too small"

    doc = Document(path)
    placeholders = [p for p in doc.paragraphs if p.text.startswith(">>> (CHÈN ẢNH TẠI ĐÂY:")]
    assert len(placeholders) == expected_images, (
        f"Expected {expected_images} image placeholders, found {len(placeholders)}"
    )

    styles = [p.style.name for p in doc.paragraphs]
    for level in (1, 2, 3):
        assert f"Heading {level}" in styles, f"Missing Heading {level} in output"

    section = doc.sections[0]
    assert abs(section.left_margin.cm - 3) < 0.02, "Left margin is not 3 cm"
    assert abs(section.right_margin.cm - 2) < 0.02, "Right margin is not 2 cm"
    assert abs(section.top_margin.cm - 2) < 0.02, "Top margin is not 2 cm"
    assert abs(section.bottom_margin.cm - 2) < 0.02, "Bottom margin is not 2 cm"

    normal = doc.styles["Normal"]
    assert normal.font.name == FONT_NAME, "Normal font is not Times New Roman"
    assert normal.font.size == BODY_SIZE, "Normal font size is not 13 pt"
    assert abs(normal.paragraph_format.line_spacing - LINE_SPACING) < 0.01, "Line spacing is not 1.5"

    sample = placeholders[0]
    assert sample.alignment == WD_ALIGN_PARAGRAPH.CENTER, "Placeholder is not centered"
    assert sample.runs and sample.runs[0].bold is True, "Placeholder is not bold"
    assert sample.runs[0].font.color.rgb == RED, "Placeholder is not red"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the Word report from the Markdown outline")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Source Markdown file")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Target .docx file")
    args = parser.parse_args()

    if not args.input.exists():
        print(f"ERROR: input file not found: {args.input}")
        return 1

    stats = convert(args.input, args.output)
    verify_output(args.output, stats["images"])

    print(f"Input            : {args.input}")
    print(f"Output           : {args.output}")
    print(f"Size             : {args.output.stat().st_size:,} bytes")
    print(f"Paragraphs       : {stats['paragraphs']}")
    print(f"Tables           : {stats['tables']}")
    print(f"Image placeholders: {stats['images']}")
    print(f"Table placeholders: {stats['tables_to_insert']}")
    print("Verification     : PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

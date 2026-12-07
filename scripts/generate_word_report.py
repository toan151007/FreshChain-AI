"""Generate the official Word report from the Markdown chapter files.

Usage:
    python scripts/generate_word_report.py
    python scripts/generate_word_report.py --input-dir docs/02-bao-cao/noi-dung
    python scripts/generate_word_report.py --output docs/02-bao-cao/Bao_Cao_Chinh_Thuc.docx

The document starts with two cover pages, a generated list of figures, the
abbreviation table and a Word table of contents field. Every chapter then
starts on a new page and every [Hinh ...] marker becomes a red placeholder
for manual image pasting.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT_DIR = ROOT / "docs" / "02-bao-cao" / "noi-dung"
DEFAULT_OUTPUT = ROOT / "docs" / "02-bao-cao" / "Bao_Cao_Chinh_Thuc.docx"
LOGO_PATH = ROOT / "docs" / "images" / "logo_lhu.png"

FONT_NAME = "Times New Roman"
BODY_SIZE = Pt(13)
TABLE_SIZE = Pt(12)
LINE_SPACING = 1.5
BLACK = RGBColor(0, 0, 0)
RED = RGBColor(255, 0, 0)
BLUE = RGBColor(31, 56, 100)
GREY = RGBColor(90, 90, 90)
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
TABLE_CAPTION_RE = re.compile(r"^Bảng\s+([0-9A-Z]+\.\d+)\.?\s+(.+)$")

ABBREVIATIONS = [
    ("AI", "Trí tuệ nhân tạo (Artificial Intelligence)"),
    ("API", "Giao diện lập trình ứng dụng (Application Programming Interface)"),
    ("ARIMA", "Mô hình tự hồi quy tích hợp trung bình động"),
    ("CRUD", "Thêm, đọc, sửa, xóa (Create, Read, Update, Delete)"),
    ("CSDL", "Cơ sở dữ liệu"),
    ("CSV", "Định dạng tệp giá trị phân cách bằng dấu phẩy"),
    ("ĐVT", "Đơn vị tính"),
    ("ERD", "Sơ đồ thực thể kết hợp (Entity Relationship Diagram)"),
    ("FEFO", "Hàng hết hạn trước xuất trước (First Expired First Out)"),
    ("FIFO", "Hàng nhập trước xuất trước (First In First Out)"),
    ("GVHD", "Giảng viên hướng dẫn"),
    ("HTTP", "Giao thức truyền tải siêu văn bản"),
    ("JSON", "Định dạng trao đổi dữ liệu dạng văn bản"),
    ("JWT", "Thẻ xác thực dạng JSON (JSON Web Token)"),
    ("KPI", "Chỉ số đo lường hiệu quả công việc"),
    ("LLM", "Mô hình ngôn ngữ lớn (Large Language Model)"),
    ("MAE", "Sai số tuyệt đối trung bình (Mean Absolute Error)"),
    ("MAPE", "Sai số phần trăm tuyệt đối trung bình"),
    ("ODBC", "Chuẩn kết nối cơ sở dữ liệu mở"),
    ("ORM", "Ánh xạ quan hệ đối tượng (Object Relational Mapping)"),
    ("PDF", "Định dạng tài liệu di động (Portable Document Format)"),
    ("PK", "Khóa chính (Primary Key)"),
    ("FK", "Khóa ngoại (Foreign Key)"),
    ("RBAC", "Phân quyền dựa trên vai trò (Role Based Access Control)"),
    ("RMSE", "Căn bậc hai sai số bình phương trung bình"),
    ("SP", "Thủ tục lưu trữ (Stored Procedure)"),
    ("SQL", "Ngôn ngữ truy vấn có cấu trúc"),
    ("SVTH", "Sinh viên thực hiện"),
    ("UI", "Giao diện người dùng (User Interface)"),
    ("UML", "Ngôn ngữ mô hình hóa thống nhất"),
    ("XLSX", "Định dạng tệp bảng tính Microsoft Excel"),
    ("XGBoost", "Thuật toán tăng cường gradient có tối ưu hóa"),
]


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
        style.paragraph_format.keep_with_next = True
        set_rfonts(style.element, FONT_NAME)

    doc.core_properties.title = "Báo cáo tốt nghiệp - FreshChain AI"
    doc.core_properties.subject = "Nền tảng điều phối chuỗi cung ứng thông minh"
    doc.core_properties.author = "Sinh viên thực hiện"


def add_page_number_footer(section) -> None:
    """Add a centered PAGE field to one section footer."""
    try:
        section.footer.is_linked_to_previous = False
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


def start_body_section(doc: Document) -> None:
    """Start a new section with its own footer and page numbering at 1."""
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(2)
    add_page_number_footer(section)

    sect_pr = section._sectPr
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:start"), "1")
    sect_pr.append(pg_num)


def add_heading(doc: Document, level: int, text: str) -> None:
    """Create a real Word Heading N paragraph (feeds the TOC field)."""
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
    paragraph.paragraph_format.keep_together = True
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


def shade_cell(cell, hex_color: str) -> None:
    """Fill one table cell background."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:color"), "auto")
    shading.set(qn("w:fill"), hex_color)
    tc_pr.append(shading)


def add_markdown_table(doc: Document, rows: list[list[str]]) -> None:
    """Render a Markdown pipe table as a Word grid table."""
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for row_index, row in enumerate(rows):
        for col_index, value in enumerate(row):
            paragraph = table.cell(row_index, col_index).paragraphs[0]
            paragraph.paragraph_format.line_spacing = 1.15
            paragraph.paragraph_format.space_after = Pt(2)
            add_inline(paragraph, value, size=TABLE_SIZE, bold=row_index == 0)
            if row_index == 0:
                shade_cell(table.cell(row_index, col_index), "D9E2F3")
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_before = Pt(2)


def add_simple_table(doc: Document, header: list[str], rows: list[tuple], widths=None) -> None:
    """Render a pre-built table (figure list, abbreviations)."""
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, title in enumerate(header):
        cell = table.rows[0].cells[index]
        paragraph = cell.paragraphs[0]
        paragraph.paragraph_format.line_spacing = 1.15
        run = paragraph.add_run(title)
        set_run_font(run, size=TABLE_SIZE, bold=True)
        shade_cell(cell, "D9E2F3")
    for values in rows:
        cells = table.add_row().cells
        for index, value in enumerate(values):
            paragraph = cells[index].paragraphs[0]
            paragraph.paragraph_format.line_spacing = 1.15
            paragraph.paragraph_format.space_after = Pt(2)
            add_inline(paragraph, str(value), size=TABLE_SIZE)
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Cm(width)


# ---------------------------------------------------------------------------
# Front matter
# ---------------------------------------------------------------------------
def add_logo(doc: Document, width_cm: float = 3.9) -> None:
    """Place the university logo centered at the top of the cover."""
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(6)
    if LOGO_PATH.exists():
        run = paragraph.add_run()
        run.add_picture(str(LOGO_PATH), width=Cm(width_cm))
    else:
        run = paragraph.add_run("[LOGO]")
        set_run_font(run, size=Pt(12), bold=True, color=GREY)


def add_blank(doc: Document, count: int = 1, size: int = 13) -> None:
    """Insert empty spacer paragraphs."""
    for _ in range(count):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run("")
        set_run_font(run, size=Pt(size))


def add_centered_line(doc: Document, text: str, size: int, bold=True, space_after=6) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_after = Pt(space_after)
    run = paragraph.add_run(text)
    set_run_font(run, size=Pt(size), bold=bold)


def add_cover(doc: Document, primary: bool = True) -> None:
    """Build one cover page, mimicking the university template."""
    add_logo(doc, 3.9 if primary else 3.4)
    add_centered_line(doc, "TRƯỜNG ĐẠI HỌC LẠC HỒNG", 15)
    add_centered_line(doc, "KHOA CÔNG NGHỆ THÔNG TIN", 15, space_after=18)

    add_blank(doc, 2 if primary else 1)
    add_centered_line(doc, "BÁO CÁO TỐT NGHIỆP", 28 if primary else 24, space_after=18)

    add_blank(doc, 2 if primary else 1)
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(1.5)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run("ĐỀ TÀI:")
    set_run_font(run, size=Pt(16 if primary else 14), bold=True)

    add_centered_line(doc, "FRESHCHAIN AI", 26 if primary else 22, space_after=4)
    add_centered_line(
        doc,
        "NỀN TẢNG ĐIỀU PHỐI CHUỖI CUNG ỨNG THÔNG MINH",
        18 if primary else 15,
        space_after=24,
    )

    add_blank(doc, 4 if primary else 3)
    for label in (
        "GVHD: ................................................",
        "SVTH: ................................................",
        "LỚP: .................................................",
    ):
        add_centered_line(doc, label, 14 if primary else 13, space_after=6)

    add_blank(doc, 3 if primary else 2)
    add_centered_line(doc, "ĐỒNG NAI, THÁNG 12 NĂM 2026", 14 if primary else 13, space_after=0)


def add_figure_list(doc: Document, figures: list[tuple[str, str]]) -> None:
    """Generate DANH MỤC HÌNH ẢNH from the [Hinh ...] markers."""
    add_heading(doc, 1, "DANH MỤC HÌNH ẢNH")
    note = doc.add_paragraph()
    note.paragraph_format.space_after = Pt(8)
    run = note.add_run(
        "Lưu ý: Hình X.Y, trong đó X là số thứ tự chương, Y là số thứ tự hình trong chương. "
        "Danh mục được sinh tự động từ các placeholder trong nội dung."
    )
    set_run_font(run, size=Pt(11), italic=True, color=GREY)

    rows = [(index, label, description) for index, (label, description) in enumerate(figures, start=1)]
    add_simple_table(doc, ["STT", "Hình ảnh", "Mô tả"], rows, widths=[1.5, 3.0, 11.0])


def add_table_list(doc: Document, tables: list[tuple[str, str]]) -> None:
    """Generate DANH MỤC BẢNG from the 'Bang X.Y.' captions."""
    add_heading(doc, 1, "DANH MỤC BẢNG")
    note = doc.add_paragraph()
    note.paragraph_format.space_after = Pt(8)
    run = note.add_run(
        "Lưu ý: Bảng X.Y, trong đó X là số thứ tự chương, Y là số thứ tự bảng trong chương. "
        "Danh mục được sinh tự động từ chú thích bảng trong nội dung."
    )
    set_run_font(run, size=Pt(11), italic=True, color=GREY)

    rows = [(index, label, description) for index, (label, description) in enumerate(tables, start=1)]
    add_simple_table(doc, ["STT", "Bảng", "Mô tả"], rows, widths=[1.5, 3.0, 11.0])


def add_abbreviations(doc: Document) -> None:
    """Generate DANH MỤC TỪ VIẾT TẮT."""
    add_heading(doc, 1, "DANH MỤC TỪ VIẾT TẮT")
    rows = [(index, key, value) for index, (key, value) in enumerate(ABBREVIATIONS, start=1)]
    add_simple_table(doc, ["STT", "Từ viết tắt", "Giải thích"], rows, widths=[1.5, 3.5, 10.5])


def add_toc(doc: Document) -> None:
    """Insert a Word TOC field (levels 1-3) with an update-on-open flag."""
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(12)
    run = title.add_run("MỤC LỤC")
    set_run_font(run, size=Pt(16), bold=True)

    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.line_spacing = LINE_SPACING
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    begin.set(qn("w:dirty"), "true")
    instruction = OxmlElement("w:instrText")
    instruction.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    instruction.text = ' TOC \\o "1-3" \\h \\z \\u '
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "Nhấn chuột phải và chọn Update Field (hoặc F9) để cập nhật mục lục."
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instruction)
    run._r.append(separate)
    run._r.append(placeholder)
    run._r.append(end)

    note = doc.add_paragraph()
    note.paragraph_format.space_before = Pt(12)
    run = note.add_run("Mục lục và số trang sẽ được Word cập nhật khi mở tệp hoặc khi nhấn F9.")
    set_run_font(run, size=Pt(11), italic=True, color=GREY)

    # Ask Word to refresh fields as soon as the document is opened.
    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)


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


def collect_markers(lines: list[str], label: str) -> list[tuple[str, str]]:
    """Collect unique (label, description) pairs for one marker kind."""
    found: list[tuple[str, str]] = []
    seen: set[str] = set()
    for line in lines:
        for match in MARKER_RE.finditer(mask_code_spans(line)):
            if match.group(1) != label:
                continue
            key = f"{match.group(1)} {match.group(2)}"
            if key in seen:
                continue
            seen.add(key)
            found.append((key, plain_text(line[match.start(3):match.end(3)])))
    return found


def collect_tables(lines: list[str]) -> list[tuple[str, str]]:
    """Collect (label, caption) pairs from the 'Bang X.Y.' caption lines."""
    found: list[tuple[str, str]] = []
    for line in lines:
        match = TABLE_CAPTION_RE.match(line.strip())
        if not match:
            continue
        found.append((f"Bảng {match.group(1)}", plain_text(match.group(2))))
    return found


def read_inputs(inputs: list[Path]) -> list[str]:
    """Read every Markdown part in order and join them with blank lines."""
    lines: list[str] = []
    for path in inputs:
        if not path.exists():
            raise FileNotFoundError(path)
        lines.extend(path.read_text(encoding="utf-8").splitlines())
        lines.append("")
    return lines


def collect_inputs(input_dir: Path, single_input: Path | None) -> list[Path]:
    """Return the ordered list of Markdown parts to render."""
    if single_input is not None:
        return [single_input]
    parts = sorted(input_dir.glob("*.md"))
    if not parts:
        raise FileNotFoundError(f"No .md files in {input_dir}")
    return parts


def convert(inputs: list[Path], output_path: Path) -> dict:
    """Convert the Markdown parts into the formatted official Word report."""
    lines = read_inputs(inputs)
    figures = collect_markers(lines, "Hình")
    tables = collect_tables(lines)

    doc = Document()
    setup_document(doc)

    add_cover(doc, primary=True)
    doc.add_page_break()
    add_cover(doc, primary=False)
    doc.add_page_break()
    add_toc(doc)
    doc.add_page_break()
    add_figure_list(doc, figures)
    doc.add_page_break()
    add_table_list(doc, tables)
    doc.add_page_break()
    add_abbreviations(doc)

    start_body_section(doc)

    index = 0
    first_heading = True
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
            level = len(heading.group(1))
            if level == 1 and not first_heading:
                doc.add_page_break()
            first_heading = False
            add_heading(doc, level, heading.group(2))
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

    headings = [p.style.name for p in doc.paragraphs if p.style and p.style.name.startswith("Heading")]
    return {
        "parts": len(inputs),
        "paragraphs": len(doc.paragraphs),
        "tables": len(doc.tables),
        "images": len(figures),
        "tables_listed": len(tables),
        "tables_to_insert": len(collect_markers(lines, "Bảng")),
        "headings": len(headings),
        "characters": sum(len(p.text) for p in doc.paragraphs),
        "sections": len(doc.sections),
    }


def verify_output(path: Path, expected_images: int) -> None:
    """Re-open the generated file and assert the required formatting."""
    assert path.exists() and path.stat().st_size > 40_000, "Output file is missing or too small"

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

    first_texts = [p.text for p in doc.paragraphs[:20]]
    assert any("TRƯỜNG ĐẠI HỌC LẠC HỒNG" in text for text in first_texts), "Missing university name on cover"
    assert any("FRESHCHAIN AI" in text for text in first_texts), "Missing project name on cover"

    xml = doc.element.xml
    assert "TOC \\o" in xml, "Missing TOC field"
    assert "DANH MỤC HÌNH ẢNH" in styles or any(
        p.text == "DANH MỤC HÌNH ẢNH" for p in doc.paragraphs
    ), "Missing figure list heading"
    assert any(p.text == "DANH MỤC TỪ VIẾT TẮT" for p in doc.paragraphs), "Missing abbreviation heading"
    assert any(p.text == "DANH MỤC BẢNG" for p in doc.paragraphs), "Missing table list heading"
    assert len(doc.sections) >= 2, "Body section with page numbering was not created"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the official Word report from Markdown")
    parser.add_argument("--input", type=Path, default=None, help="Single Markdown file (optional)")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR, help="Folder of Markdown parts")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Target .docx file")
    args = parser.parse_args()

    try:
        inputs = collect_inputs(args.input_dir, args.input)
    except FileNotFoundError as error:
        print(f"ERROR: input not found: {error}")
        return 1

    stats = convert(inputs, args.output)
    verify_output(args.output, stats["images"])

    print(f"Input parts      : {stats['parts']}")
    for path in inputs:
        print(f"  - {path.name}")
    print(f"Output           : {args.output}")
    print(f"Size             : {args.output.stat().st_size:,} bytes")
    print(f"Paragraphs       : {stats['paragraphs']}")
    print(f"Tables           : {stats['tables']}")
    print(f"Headings         : {stats['headings']}")
    print(f"Characters       : {stats['characters']:,}")
    print(f"Sections         : {stats['sections']}")
    print(f"Image placeholders: {stats['images']}")
    print(f"Tables listed    : {stats['tables_listed']}")
    print(f"Table placeholders: {stats['tables_to_insert']}")
    print("Verification     : PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

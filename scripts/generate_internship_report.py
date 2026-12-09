# -*- coding: utf-8 -*-
"""Generate the internship report DOCX from the Markdown source.

Formatting follows the school guide (Unicode, Times New Roman 13, 1.5 line
spacing, A4, margins top 2 cm, bottom 2 cm, left 3 cm, right 2 cm).

Run from the repository root:
    python scripts/generate_internship_report.py
"""

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "docs" / "Bao_Cao_Thuc_Tap" / "BAO_CAO_THUC_TAP.md"
TARGET = ROOT / "docs" / "Bao_Cao_Thuc_Tap" / "Bao_Cao_Thuc_Tap.docx"
LOGO = ROOT / "docs" / "images" / "logo_lhu.png"

FONT = "Times New Roman"
BODY_PT = 13
TABLE_PT = 12
BLACK = RGBColor(0, 0, 0)


# --------------------------------------------------------------------------
# Low level helpers
# --------------------------------------------------------------------------

def set_run_font(run, size=BODY_PT, bold=None, italic=None):
    run.font.name = FONT
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    run.font.color.rgb = BLACK
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)


def style_font(style, size, bold=False, italic=False):
    style.font.name = FONT
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = BLACK
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)


def add_field(paragraph, instr, placeholder="1"):
    run = paragraph.add_run()
    set_run_font(run, 11)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = instr
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    text_el = OxmlElement("w:t")
    text_el.text = placeholder
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for el in (begin, instr_el, sep, text_el, end):
        run._r.append(el)


def add_toc(paragraph):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), r'TOC \o "1-3" \h \z \u')
    run = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), FONT)
    size = OxmlElement("w:sz")
    size.set(qn("w:val"), "26")
    rpr.append(rfonts)
    rpr.append(size)
    run.append(rpr)
    text_el = OxmlElement("w:t")
    text_el.text = "Mục lục sẽ hiện ra sau khi cập nhật trường (Ctrl+A rồi F9)."
    run.append(text_el)
    fld.append(run)
    paragraph._p.append(fld)


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def row_flags(row, header=False):
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    tr_pr.append(cant)
    if header:
        head = OxmlElement("w:tblHeader")
        tr_pr.append(head)


def remove_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.append(borders)


# --------------------------------------------------------------------------
# Inline formatting
# --------------------------------------------------------------------------

TOKEN = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def add_inline(paragraph, text, size=BODY_PT, base_bold=False):
    for token in TOKEN.split(text):
        if not token:
            continue
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            run = paragraph.add_run(token[2:-2])
            set_run_font(run, size, bold=True, italic=False)
        elif token.startswith("*") and token.endswith("*") and len(token) > 2:
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, size, bold=base_bold, italic=True)
        elif token.startswith("`") and token.endswith("`") and len(token) > 2:
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, size, bold=base_bold, italic=False)
        else:
            run = paragraph.add_run(token)
            set_run_font(run, size, bold=base_bold, italic=False)


# --------------------------------------------------------------------------
# Cover pages
# --------------------------------------------------------------------------

def build_cover(doc, meta, secondary=False):
    def line(text, size=13, bold=True, space_after=6, upper=False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text.upper() if upper else text)
        set_run_font(run, size, bold=bold)
        return p

    if not secondary:
        line(meta.get("school", "TRƯỜNG ĐẠI HỌC LẠC HỒNG"), 14)
        line(meta.get("faculty", "KHOA CÔNG NGHỆ THÔNG TIN"), 14, space_after=10)
        if LOGO.exists():
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.first_line_indent = Cm(0)
            p.add_run().add_picture(str(LOGO), width=Cm(4.2))
        for _ in range(2):
            line("", 12, space_after=0)
        line("BÁO CÁO THỰC TẬP TỐT NGHIỆP", 16, space_after=12)
    else:
        line(meta.get("school", "TRƯỜNG ĐẠI HỌC LẠC HỒNG"), 14)
        line(meta.get("faculty", "KHOA CÔNG NGHỆ THÔNG TIN"), 13, space_after=24)
        line("BÁO CÁO THỰC TẬP TỐT NGHIỆP", 15, space_after=18)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.3
    run = p.add_run(meta.get("title", "").upper())
    set_run_font(run, 19 if not secondary else 18, bold=True)

    line("", 12, space_after=6)
    line("Ngành: " + meta.get("major", "Công nghệ thông tin"), 14, space_after=6)
    line("", 12, space_after=6)

    info = [
        ("Sinh viên thực hiện", meta.get("student", "")),
        ("Mã số sinh viên", meta.get("student_id", "")),
        ("Lớp", meta.get("class_name", "")),
        ("Giảng viên hướng dẫn", meta.get("supervisor", "")),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    remove_table_borders(table)
    for label, value in info:
        cells = table.add_row().cells
        para = cells[0].paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        para.paragraph_format.first_line_indent = Cm(0)
        para.paragraph_format.space_after = Pt(4)
        para.paragraph_format.line_spacing = 1.15
        run = para.add_run(label + ":")
        set_run_font(run, 13, bold=False)
        para2 = cells[1].paragraphs[0]
        para2.alignment = WD_ALIGN_PARAGRAPH.LEFT
        para2.paragraph_format.first_line_indent = Cm(0)
        para2.paragraph_format.space_after = Pt(4)
        para2.paragraph_format.line_spacing = 1.15
        run2 = para2.add_run(value)
        set_run_font(run2, 13, bold=True)

    for _ in range(3):
        line("", 12, space_after=0)
    line(meta.get("place_year", "Đồng Nai, tháng 12 năm 2026"), 14, space_after=0)


# --------------------------------------------------------------------------
# Markdown parsing
# --------------------------------------------------------------------------

def split_front_matter(text):
    meta = {}
    body = text
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            block = text[3:end]
            body = text[end + 4 :].lstrip("\n")
            for raw in block.splitlines():
                if ":" not in raw:
                    continue
                key, value = raw.split(":", 1)
                value = value.strip()
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                meta[key.strip()] = value
    return meta, body


def parse_blocks(body):
    lines = body.split("\n")
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            blocks.append(("h", len(m.group(1)), m.group(2).strip()))
            i += 1
            continue
        m = re.match(r"^!\[(.*?)\]\((.+?)\)(?:\{w=([\d.]+)\})?$", line)
        if m:
            blocks.append(("figure", m.group(1).strip(), m.group(2).strip(), float(m.group(3) or 15)))
            i += 1
            continue
        if line.strip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            blocks.append(("table", rows))
            continue
        if re.match(r"^[-*]\s+", line.strip()):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            blocks.append(("bullets", items))
            continue
        buf = [line.strip()]
        i += 1
        while i < len(lines):
            nxt = lines[i]
            if not nxt.strip():
                break
            if re.match(r"^(#{1,4})\s+", nxt) or nxt.strip().startswith("|"):
                break
            if re.match(r"^[-*]\s+", nxt.strip()):
                break
            buf.append(nxt.strip())
            i += 1
        blocks.append(("p", " ".join(buf)))
    return blocks


def parse_table(rows):
    parsed = []
    for raw in rows:
        cells = [c.strip() for c in raw.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c or "") for c in cells):
            continue
        parsed.append(cells)
    return parsed


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

def column_widths(data, total_cm=17.0):
    cols = max(len(r) for r in data)
    weights = []
    for c in range(cols):
        longest = max((len(r[c]) if c < len(r) else 0) for r in data)
        weights.append(max(longest, 9) ** 0.8)
    total = sum(weights)
    widths = [max(2.0, total_cm * w / total) for w in weights]
    factor = total_cm / sum(widths)
    return [w * factor for w in widths]


def add_cell_text(paragraph, text, size=TABLE_PT, bold=False):
    """Add cell text, turning <br> into a real line break inside the cell."""
    parts = re.split(r"<br\s*/?>", text)
    for i, part in enumerate(parts):
        if i:
            br_run = paragraph.add_run()
            set_run_font(br_run, size, bold=bold)
            br_run.add_break()
        if part:
            add_inline(paragraph, part, size=size, base_bold=bold)


def render_table(doc, rows, font_size=TABLE_PT):
    data = parse_table(rows)
    if not data:
        return
    cols = max(len(r) for r in data)
    table = doc.add_table(rows=0, cols=cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    widths = column_widths(data)
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    tbl_w = OxmlElement("w:tblW")
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(int(sum(widths) * 567)))
    tbl_pr.append(tbl_w)

    for idx, row_values in enumerate(data):
        row = table.add_row()
        row_flags(row, header=(idx == 0))
        for c in range(cols):
            cell = row.cells[c]
            cell.width = Cm(widths[c])
            text = row_values[c] if c < len(row_values) else ""
            para = cell.paragraphs[0]
            para.paragraph_format.first_line_indent = Cm(0)
            para.paragraph_format.space_after = Pt(2)
            para.paragraph_format.space_before = Pt(2)
            para.paragraph_format.line_spacing = 1.15
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_cell_text(para, text, size=font_size, bold=(idx == 0))
            if idx == 0:
                shade(cell, "DCE6F1")
    # a little breathing room after the table
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)
    spacer.paragraph_format.first_line_indent = Cm(0)
    spacer.paragraph_format.line_spacing = 1.0
    run = spacer.add_run("")
    set_run_font(run, 6)


def build_document(meta, body):
    doc = Document()

    normal = doc.styles["Normal"]
    style_font(normal, BODY_PT)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.first_line_indent = Cm(1)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    h1 = doc.styles["Heading 1"]
    style_font(h1, 15, bold=True)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.space_before = Pt(12)
    h1.paragraph_format.space_after = Pt(12)
    h1.paragraph_format.line_spacing = 1.5
    h1.paragraph_format.first_line_indent = Cm(0)
    h1.paragraph_format.page_break_before = False
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    style_font(h2, 13, bold=True)
    h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.line_spacing = 1.5
    h2.paragraph_format.first_line_indent = Cm(0)
    h2.paragraph_format.keep_with_next = True

    h3 = doc.styles["Heading 3"]
    style_font(h3, 13, bold=True, italic=True)
    h3.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(4)
    h3.paragraph_format.line_spacing = 1.5
    h3.paragraph_format.first_line_indent = Cm(0)
    h3.paragraph_format.keep_with_next = True

    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(2)
    section.header_distance = Cm(1.2)
    section.footer_distance = Cm(1.0)

    # Cover pages (front cover and secondary cover) carry no header or page number.
    build_cover(doc, meta)
    cover_section = doc.add_section(WD_SECTION.NEW_PAGE)
    cover_section.header.is_linked_to_previous = False
    cover_section.footer.is_linked_to_previous = False
    build_cover(doc, meta, secondary=True)

    body_section = doc.add_section(WD_SECTION.NEW_PAGE)
    body_section.header.is_linked_to_previous = False
    body_section.footer.is_linked_to_previous = False
    body_section.header_distance = Cm(1.2)
    body_section.footer_distance = Cm(1.0)

    numbering = OxmlElement("w:pgNumType")
    numbering.set(qn("w:start"), "1")
    body_section._sectPr.append(numbering)

    header = body_section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header.paragraph_format.first_line_indent = Cm(0)
    header.paragraph_format.space_after = Pt(0)
    run = header.add_run("Báo cáo thực tập tốt nghiệp – Chi nhánh FPT Telecom")
    set_run_font(run, 10, italic=True)

    footer = body_section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.first_line_indent = Cm(0)
    footer.paragraph_format.space_before = Pt(0)
    add_field(footer, " PAGE ")

    blocks = parse_blocks(body)
    first_heading = True
    for block in blocks:
        kind = block[0]
        if kind == "h":
            level, text = block[1], block[2]
            style_name = {1: "Heading 1", 2: "Heading 2", 3: "Heading 3", 4: "Heading 4"}[level]
            heading = doc.add_paragraph(style=style_name)
            if level == 1:
                if not first_heading:
                    heading.paragraph_format.page_break_before = True
                first_heading = False
                run = heading.add_run(text)
                set_run_font(run, 15, bold=True)
            elif level == 2:
                run = heading.add_run(text)
                set_run_font(run, 13, bold=True)
            else:
                run = heading.add_run(text)
                set_run_font(run, 13, bold=True, italic=True)
            if text.strip().upper() == "MỤC LỤC":
                note = doc.add_paragraph()
                note.paragraph_format.first_line_indent = Cm(0)
                note.paragraph_format.space_after = Pt(8)
                r = note.add_run(
                    "Ghi chú: mục lục là trường tự động. Trong Word/WPS, bấm chuột phải vào "
                    "mục lục và chọn Update Field (hoặc chọn toàn bộ rồi nhấn F9) để cập nhật số trang."
                )
                set_run_font(r, 11, italic=True)
                add_toc(doc.add_paragraph())
        elif kind == "table":
            render_table(doc, block[1])
        elif kind == "figure":
            caption, rel_path, width_cm = block[1], block[2], block[3]
            image_path = (ROOT / rel_path).resolve()
            pic_para = doc.add_paragraph()
            pic_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pic_para.paragraph_format.first_line_indent = Cm(0)
            pic_para.paragraph_format.space_before = Pt(6)
            pic_para.paragraph_format.space_after = Pt(4)
            pic_para.paragraph_format.keep_with_next = True
            pic_para.add_run().add_picture(str(image_path), width=Cm(width_cm))
            cap = doc.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.first_line_indent = Cm(0)
            cap.paragraph_format.space_after = Pt(10)
            cap.paragraph_format.line_spacing = 1.15
            add_inline(cap, caption)
            for r in cap.runs:
                r.font.italic = True
                r.font.size = Pt(12)
        elif kind == "bullets":
            for item in block[1]:
                p = doc.add_paragraph(style="List Bullet")
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(3)
                add_inline(p, item)
        else:
            text = block[1]
            p = doc.add_paragraph()
            stripped = text.strip()
            is_caption = bool(re.fullmatch(r"\*\*Bảng [^*]+\*\*", stripped))
            is_ref = bool(re.match(r"^\[\d+\]", stripped))
            if is_caption:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.space_before = Pt(8)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.keep_with_next = True
                p.paragraph_format.line_spacing = 1.3
                add_inline(p, stripped)
            elif is_ref:
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.first_line_indent = Cm(-0.8)
                p.paragraph_format.left_indent = Cm(0.8)
                p.paragraph_format.space_after = Pt(6)
                add_inline(p, stripped)
            elif stripped == "*Nguyễn Hữu Toàn*":
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                p.paragraph_format.first_line_indent = Cm(0)
                p.paragraph_format.space_before = Pt(12)
                add_inline(p, stripped)
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                add_inline(p, stripped)

    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)

    props = doc.core_properties
    props.title = meta.get("title", "Báo cáo thực tập tốt nghiệp")
    props.author = meta.get("student", "")
    props.subject = "Báo cáo thực tập tốt nghiệp – Công nghệ thông tin"
    return doc


def main():
    text = SOURCE.read_text(encoding="utf-8")
    meta, body = split_front_matter(text)

    # Build the list of tables and figures, inserted before the abbreviation list.
    table_caps = re.findall(r"^\*\*(Bảng [^*]+)\*\*$", body, flags=re.M)
    figure_caps = re.findall(r"^!\[(Hình [^\]]+)\]", body, flags=re.M)
    index_lines = ["# DANH MỤC BẢNG VÀ HÌNH", ""]
    for cap in table_caps:
        index_lines.append("- " + cap)
    for cap in figure_caps:
        index_lines.append("- " + cap)
    index_lines.append("")
    body = body.replace(
        "# DANH MỤC TỪ VIẾT TẮT", "\n".join(index_lines) + "\n# DANH MỤC TỪ VIẾT TẮT", 1
    )

    doc = build_document(meta, body)
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(TARGET))
    print("Saved", TARGET)
    print("Paragraphs:", len(doc.paragraphs), "Tables:", len(doc.tables))


if __name__ == "__main__":
    main()

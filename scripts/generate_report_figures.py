# -*- coding: utf-8 -*-
"""Draw the two diagrams used in the internship report.

Outputs (PNG, 200 dpi):
    docs/images/hinh_1_1_so_do_to_chuc.png
    docs/images/hinh_1_2_luu_do_cong_viec.png

Run from the repository root:
    python scripts/generate_report_figures.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "images"

FONT_PATH = Path(r"C:\Windows\Fonts\arial.ttf")
FONT = "DejaVu Sans"
if FONT_PATH.exists():
    from matplotlib import font_manager

    font_manager.fontManager.addfont(str(FONT_PATH))
    FONT = font_manager.FontProperties(fname=str(FONT_PATH)).get_name()

plt.rcParams["font.family"] = FONT
plt.rcParams["font.size"] = 10

BLUE = "#2a5aaa"
LIGHT = "#e8effb"
GREY = "#f1f5f9"
EDGE = "#1f2937"


def box(ax, x, y, w, h, text, fill=LIGHT, dashed=False, bold=True):
    patch = FancyBboxPatch(
        (x - w / 2, y - h / 2),
        w,
        h,
        boxstyle="round,pad=0.012,rounding_size=0.02",
        linewidth=1.4,
        edgecolor=BLUE if not dashed else "#6b7280",
        facecolor=fill,
        linestyle="--" if dashed else "-",
    )
    ax.add_patch(patch)
    ax.text(
        x,
        y,
        text,
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="bold" if bold else "normal",
        color="#111827",
        linespacing=1.45,
    )
    return patch


def arrow(ax, x1, y1, x2, y2, style="-|>", color=EDGE):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle=style,
            mutation_scale=13,
            linewidth=1.3,
            color=color,
            shrinkA=0,
            shrinkB=0,
        )
    )


def org_chart():
    fig, ax = plt.subplots(figsize=(7.4, 4.1))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    box(ax, 0.5, 0.86, 0.44, 0.13, "BAN GIÁM ĐỐC CHI NHÁNH")
    box(ax, 0.5, 0.60, 0.40, 0.13, "TỔ TRƯỞNG TỔ KỸ THUẬT\n(Team Leader)")
    box(ax, 0.26, 0.30, 0.38, 0.16, "KỸ THUẬT VIÊN\n(Mentor hướng dẫn trực tiếp)", fill="#ffffff")
    box(ax, 0.72, 0.30, 0.38, 0.16, "NHÂN VIÊN\nCHĂM SÓC KHÁCH HÀNG", fill="#ffffff")
    box(ax, 0.5, 0.10, 0.34, 0.10, "SINH VIÊN THỰC TẬP", fill=GREY, dashed=True, bold=False)

    # vertical spine
    ax.plot([0.5, 0.5], [0.795, 0.665], color=EDGE, linewidth=1.3)
    ax.plot([0.26, 0.72], [0.52, 0.52], color=EDGE, linewidth=1.3)
    ax.plot([0.5, 0.5], [0.535, 0.52], color=EDGE, linewidth=1.3)
    arrow(ax, 0.26, 0.52, 0.26, 0.381)
    arrow(ax, 0.72, 0.52, 0.72, 0.381)
    arrow(ax, 0.26, 0.219, 0.44, 0.152, style="-|>", color="#6b7280")

    ax.text(
        0.5,
        -0.06,
        "Ghi chú: sơ đồ do sinh viên vẽ lại từ quan sát thực tế tại chi nhánh.",
        ha="center",
        va="bottom",
        fontsize=8,
        color="#4b5563",
        style="italic",
    )

    fig.tight_layout()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "hinh_1_1_so_do_to_chuc.png"
    fig.savefig(target, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return target


def flow_chart():
    steps = [
        "1. Nhân viên CSKH tiếp nhận yêu cầu\nvà tạo phiếu trên hệ thống",
        "2. Tổ trưởng phân công ca,\nchọn kỹ thuật viên theo khu vực",
        "3. Kỹ thuật viên chuẩn bị vật tư,\nkiểm tra dụng cụ và điều kiện an toàn",
        "4. Đến nhà khách: chào hỏi, xác nhận\nyêu cầu và kiểm tra hiện trạng",
        "5. Thực hiện lắp đặt hoặc bảo trì\ntheo đúng quy trình kỹ thuật",
        "6. Đo kiểm, nghiệm thu và hướng dẫn\nkhách hàng sử dụng dịch vụ",
        "7. Cập nhật trạng thái phiếu,\nchốt ca trên ứng dụng nội bộ",
        "8. CSKH gọi lại xác nhận\nvà đóng phiếu yêu cầu",
    ]

    fig, ax = plt.subplots(figsize=(7.0, 8.4))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    top = 0.955
    gap = 0.108
    h = 0.078
    center = 0.44
    width = 0.76

    centers = []
    for i, text in enumerate(steps):
        y = top - i * gap
        centers.append(y)
        box(ax, center, y, width, h, text, fill=LIGHT if i % 2 == 0 else "#ffffff")

    for i in range(len(steps) - 1):
        arrow(ax, center, centers[i] - h / 2, center, centers[i + 1] + h / 2)

    # feedback loop: step 6 -> step 5 when the measurement fails
    y5 = centers[4]
    y6 = centers[5]
    loop_x = center + width / 2 + 0.085
    ax.plot([center + width / 2, loop_x, loop_x], [y6, y6, y5], color="#b91c1c", linewidth=1.2)
    arrow(ax, loop_x, y5, center + width / 2 + 0.002, y5, color="#b91c1c")
    ax.text(loop_x + 0.012, (y5 + y6) / 2, "Chỉ số\nkhông đạt:\nlàm lại", fontsize=8.5,
            color="#b91c1c", va="center", ha="left", linespacing=1.3)

    ax.text(
        0.02,
        0.012,
        "Ghi chú: lưu đồ do sinh viên tổng hợp từ quy trình quan sát tại chi nhánh.",
        ha="left",
        va="bottom",
        fontsize=8,
        color="#4b5563",
        style="italic",
    )

    fig.tight_layout()
    target = OUT_DIR / "hinh_1_2_luu_do_cong_viec.png"
    fig.savefig(target, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return target


def main():
    for path in (org_chart(), flow_chart()):
        print("Saved", path, path.stat().st_size, "bytes")


if __name__ == "__main__":
    main()

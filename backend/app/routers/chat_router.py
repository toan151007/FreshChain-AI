"""
AI Agent Chatbot endpoint using Google Gemini API (google-genai).

Ba toi uu toc do:
1. CAU HOI KHONG LIEN QUAN NGHIEP VU -> tra loi ngay, khong cham database va
   khong goi Gemini. Truoc day moi cau "xin chao" cung phai chay 5 Stored
   Procedure roi moi goi API.
2. Chi nap nhung khoi du lieu lien quan den cau hoi (ton kho, canh bao, don
   hang, du bao, dieu chuyen, mua vu) thay vi nap tat ca.
3. Phan du bao mua vu duoc cache 5 phut trong `app.services.seasonal`, vi
   Stored Procedure cua no phai quet toan bo 912.999 dong order_items.

Ngoai ra module sua loi chinh ta tieng Viet (ca kieu go sai dau lan kieu go
khong dau) TRUOC khi nhan dien tu khoa va truoc khi gui Gemini.

The context builder turns Stored Procedure output into human readable
sentences (product names, store names, relative expiry days) so the model
never has to echo raw rows or abbreviations such as SP# / CH# / SL / HH.
"""

import logging
import os
import re
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeoutError
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from pyodbc import Error as PyodbcError

from app.config import settings
from app.dependencies import require_role
from app.database import DbSession, get_db, map_sqlserver_error
from app.services import seasonal

router = APIRouter(prefix="/chat", tags=["chat"])

logger = logging.getLogger(__name__)

# Gemini co the treo rat lau khi mang cham hoac dich vu qua tai. Chan o 15
# giay de nguoi dung nhan cau "he thong dang ban" thay vi mot loi timeout.
# Frontend dat timeout 60 giay cho rieng /chat, du rong cho ca cau tra loi
# cham nhat cua backend.
GEMINI_TIMEOUT_SECONDS = 15
CHAT_BUSY_ANSWER = "Hệ thống đang bận, vui lòng thử lại sau"


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    answer: str
    sources: list[dict[str, Any]] = []
    model: str | None = None


SYSTEM_PROMPT = (
    "Bạn là trợ lý AI của FreshChain — nền tảng quản trị chuỗi cung ứng chống "
    "lãng phí thực phẩm.\n"
    "\n"
    "PHONG CÁCH: cực kỳ ngắn gọn, đi thẳng vào con số người dùng hỏi. Không mở "
    "bài, không lan man, không nhắc lại câu hỏi, không thêm lời khuyên ngoài "
    "phạm vi được hỏi.\n"
    "\n"
    "QUY TẮC BẮT BUỘC:\n"
    "1. Chỉ trả lời dựa trên dữ liệu được cung cấp, không bịa số liệu. Nếu "
    "không có dữ liệu, trả lời “Hệ thống chưa có thông tin này” hoặc hỏi lại "
    "người dùng, không suy diễn.\n"
    "2. KHÔNG dùng ký hiệu viết tắt nội bộ như SP#, CH#, SL, HH, CB#, DH. Luôn "
    "gọi tên sản phẩm và tên cửa hàng đúng như chuỗi tên trong dữ liệu; tên "
    "trong dữ liệu được viết không dấu nên giữ nguyên, không tự thêm dấu.\n"
    "3. Trả lời bằng tiếng Việt có đầy đủ dấu, số liệu có dấu phân cách hàng nghìn.\n"
    "4. Không dùng markdown in đậm (**), không dùng bảng. Danh sách thì mỗi dòng "
    "một mục, bắt đầu bằng “1.”, “2.”… hoặc “-”.\n"
    "5. Xưng “Tôi” với chính mình, “Bạn” với người dùng.\n"
    "\n"
    "QUY TẮC RIÊNG CHO CÂU HỎI XẾP HẠNG / DANH SÁCH (“top N”, “N sản phẩm bán "
    "chạy nhất”, “liệt kê”, “danh sách”):\n"
    "6. Phải liệt kê ĐỦ N mục nếu dữ liệu có đủ, đúng thứ tự trong mục xếp hạng. "
    "Mỗi mục một dòng theo mẫu: “1. Tên sản phẩm — số lượng bán ra, doanh thu”.\n"
    "7. TUYỆT ĐỐI KHÔNG viết kiểu “dẫn đầu là A, tiếp theo là B…” rồi bỏ lửng, "
    "cũng không gộp nhiều sản phẩm vào một câu. Nếu dữ liệu chỉ có ít hơn N mục, "
    "ghi rõ “Hệ thống chỉ có X sản phẩm trong dữ liệu”.\n"
    "8. Không thêm câu hỏi mời xem chi tiết sau một danh sách dài; chỉ thêm đúng "
    "một câu kết ngắn nếu thật cần.\n"
    "\n"
    "QUY TẮC THEO CHỦ ĐỀ:\n"
    "9. Câu hỏi đơn giản (tồn kho, cảnh báo, đơn hàng): trả lời 2-4 câu hoặc tối "
    "đa 5 dòng, nêu con số chính trước rồi mới giải thích.\n"
    "10. Hỏi nên nhập gì / theo mùa: dùng mục DỰ BÁO THEO MÙA VỤ, nêu vài sản "
    "phẩm nên nhập nhiều hơn và vài sản phẩm nên hạn chế; không đọc nguyên bảng số.\n"
    "11. Hỏi điều chuyển hàng: nêu số yêu cầu đang ở mỗi bước trong 5 bước "
    "(đề xuất, chờ duyệt, đã duyệt, đang chuyển, đã nhận).\n"
    "12. Nếu một sản phẩm vừa sắp hết hạn vừa dư so với nhu cầu, gợi ý chuyển bớt "
    "sang cửa hàng khác thay vì nhập thêm — một câu, không lan sang chủ đề khác.\n"
    "13. Nếu câu hỏi nói “một cửa hàng bất kì”, “một chi nhánh bất kì” hoặc không "
    "nêu rõ cửa hàng, hãy trả lời bằng dữ liệu toàn hệ thống đã có trong mục DỮ LIỆU "
    "và ghi rõ “trên toàn hệ thống”; không được nói thiếu dữ liệu.\n"
    "14. Nếu hỏi “bán chạy / bán ít / bán chậm vào mùa …” thì dùng mục XẾP HẠNG "
    "BÁN HÀNG THEO MÙA (doanh số thật các tháng thuộc mùa đó); nếu không nêu mùa "
    "thì dùng mục TOP SẢN PHẨM BÁN CHẠY. Chỉ khi hỏi “nên nhập gì theo mùa” mới "
    "dùng mục DỰ BÁO THEO MÙA VỤ (chỉ số mùa vụ). Hỏi “sắp hết hạn” thì dùng mục "
    "SẢN PHẨM SẮP HẾT HẠN.\n"
    "15. Nếu dữ liệu đã ghi rõ một con số bằng 0 (ví dụ 0 đơn hàng chờ xử lý) thì "
    "trả lời là 0 / không có, tuyệt đối không trả lời “Hệ thống chưa có thông tin này”.\n"
    "16. Khi câu hỏi nêu tên một cửa hàng cụ thể (Q.3, Bình Thạnh, Thủ Đức, Hai Bà "
    "Trưng, Món Ăn 1, Đà Nẵng, Bãi Bằng…), dữ liệu trong mục đã được lọc riêng cho "
    "cửa hàng đó — hãy trả lời đúng phạm vi cửa hàng đó và nêu tên cửa hàng.\n"
    "\n"
    "VÍ DỤ ĐÚNG — Hỏi: “Top 3 sản phẩm bán chạy nhất?”\n"
    "Đáp:\n"
    "Top 3 sản phẩm bán chạy nhất:\n"
    "1. Nước suối 330ml — 346.565 chai, doanh thu 4.158.780.000 đ\n"
    "2. Sữa chua 500g — 346.448 hộp, doanh thu 5.196.720.000 đ\n"
    "3. Khăn ướt trẻ em — 331.783 gói, doanh thu 3.317.830.000 đ\n"
    "\n"
    "VÍ DỤ ĐÚNG — Hỏi: “Tồn kho hiện tại thế nào?”\n"
    "Đáp: “Hệ thống đang có 30 lô hàng trong kho, trong đó 2 lô sắp hết hạn: "
    "Rau muống tại Cửa hàng tiện lợi Q.1 và Sữa chua 500g tại Cửa hàng tiện lợi Q.3.”\n"
    "\n"
    "VÍ DỤ SAI (không được làm):\n"
    "“Dẫn đầu là Nước suối 330ml, tiếp theo là Sữa chua 500g…” (bỏ lửng, thiếu mục)\n"
    "“- Kho #16 SP#6 CH#1 SL=355000 HH=2026-10-28” (mã thô, không phải tiếng Việt)\n"
)

# ---------------------------------------------------------------------------
# Sua loi chinh ta
# ---------------------------------------------------------------------------
# Khoa la chuoi go sai (co dau hoac khong dau), gia tri la chuoi dung.
# Chi sua cac cum tu nghiep vu de tranh doi nghia cau.
TYPO_MAP: dict[str, str] = {
    # --- go sai dau ---
    "tồn khô": "tồn kho",
    "tồn khỏ": "tồn kho",
    "sản phảm": "sản phẩm",
    "sản phâm": "sản phẩm",
    "sản phẩn": "sản phẩm",
    "cảnh bào": "cảnh báo",
    "cảnh páo": "cảnh báo",
    "đơn hàn": "đơn hàng",
    "đơn hành": "đơn hàng",
    "cửa hàn": "cửa hàng",
    "cửa hành": "cửa hàng",
    "kho hành": "kho hàng",
    "hết hàn": "hết hạn",
    "hết hạng": "hết hạn",
    "dự páo": "dự báo",
    "dự bào": "dự báo",
    "nhập hàn": "nhập hàng",
    "điều chuyển": "điều chuyển",
    "điều chuyện": "điều chuyển",
    "số lương": "số lượng",
    "doanh thụ": "doanh thu",
    "mùa vụ": "mùa vụ",
    "mùa vu": "mùa vụ",
    # --- go khong dau (rat pho bien tren dien thoai) ---
    "ton kho": "tồn kho",
    "ton khô": "tồn kho",
    "san pham": "sản phẩm",
    "san phẩm": "sản phẩm",
    "canh bao": "cảnh báo",
    "don hang": "đơn hàng",
    "du bao": "dự báo",
    "het han": "hết hạn",
    "dieu chuyen": "điều chuyển",
    "cua hang": "cửa hàng",
    "nhap hang": "nhập hàng",
    "mua vu": "mùa vụ",
    "so luong": "số lượng",
    "doanh thu": "doanh thu",
    "ton that": "tổn thất",
    "xuat kho": "xuất kho",
    "kiem ke": "kiểm kê",
    "bao cao": "báo cáo",
    "thong ke": "thống kê",
    "nhan vien": "nhân viên",
    "ban chay": "bán chạy",
    "ban it": "bán ít",
    "ban cham": "bán chậm",
    "san pham ban chay": "sản phẩm bán chạy",
    "sap het han": "sắp hết hạn",
    "con han": "còn hạn",
    "mua dong": "mùa đông",
    "mua xuan": "mùa xuân",
    "mua ha": "mùa hạ",
    "mua thu": "mùa thu",
    "cho xu ly": "chờ xử lý",
    "don hang cho xu ly": "đơn hàng chờ xử lý",
    "don hoan thanh": "đơn hoàn thành",
    "ton kho thap": "tồn kho thấp",
    "canh bao nghiem trong": "cảnh báo nghiêm trọng",
    "gia tri ton kho": "giá trị tồn kho",
    "bang dieu khien": "bảng điều khiển",
    "dieu phoi": "điều phối",
    "chi nhanh": "chi nhánh",
    "danh muc": "danh mục",
    "nhom hang": "nhóm hàng",
}

# Sap xep theo do dai giam dan de cum dai duoc khop truoc cum ngan
# ("ton kho" phai khop truoc "kho").
_TYPO_PATTERN = re.compile(
    "|".join(
        rf"(?<!\w){re.escape(key)}(?!\w)"
        for key in sorted(TYPO_MAP, key=len, reverse=True)
    ),
    re.IGNORECASE | re.UNICODE,
)


def _fix_typos(text: str) -> str:
    """Thay cac cum tu go sai bang cum tu dung, giu nguyen phan con lai."""

    def replace(match: re.Match[str]) -> str:
        return TYPO_MAP.get(match.group(0).lower(), match.group(0))

    return _TYPO_PATTERN.sub(replace, text)


# ---------------------------------------------------------------------------
# Nhan dien cau hoi nghiep vu
# ---------------------------------------------------------------------------
# Tu khoa nhan dien cua hang / chi nhanh (dung cho phan quyen theo cua hang).
# Gom ca ten rieng trong du lieu de cau hoi khong co chu "cua hang" van duoc nap khoi stores.
STORE_IDENTIFY_KEYWORDS: tuple[str, ...] = (
    "cửa hàng",
    "chi nhánh",
    "quán",
    "nhà hàng",
    "kho",
    "Q.1",
    "Q.3",
    "Q.5",
    "Q.10",
    "Q1",
    "Q3",
    "Q5",
    "Q10",
    "Bình Thạnh",
    "Thủ Đức",
    "Tân Bình",
    "Hai Bà Trưng",
    "Hai Ba Trung",
    "Món Ăn 1",
    "Món Ăn 2",
    "Món Ăn 3",
    "Đà Nẵng",
    "Bãi Bằng",
    "CH01",
    "CH02",
    "CH03",
    "CH04",
    "CH05",
    "CH06",
    "NH01",
    "NH02",
    "NH03",
    "KHO1",
)

SECTION_KEYWORDS: dict[str, tuple[str, ...]] = {
    "products": (
        "sản phẩm",
        "mặt hàng",
        "danh mục",
        "nhóm hàng",
        "giá",
        "đơn vị tính",
    ),
    "inventory": (
        "tồn kho",
        "kho hàng",
        "lô",
        "hạn sử dụng",
        "tồn",
        "số lượng tồn",
        "hết hạn",
        "cận hạn",
    ),
    "expiring_by_store": (
        "sắp hết hạn",
        "top sắp hết hạn",
        "sản phẩm sắp hết hạn",
        "hết hạn theo cửa hàng",
        "lô sắp hết hạn",
        "cận hạn",
    ),
    "top_selling": (
        "bán chạy",
        "bán ít",
        "bán ế",
        "top sản phẩm",
        "top 5",
        "sản phẩm bán chạy",
        "mặt hàng bán chạy",
        "top bán",
        "bán nhiều nhất",
        "bán ít nhất",
    ),
    "orders": (
        "đơn hàng",
        "đơn bán",
        "đơn nhập",
        "đơn mới",
        "trạng thái đơn",
        "tổng đơn",
        "đơn chờ xử lý",
        "đơn hoàn thành",
    ),
    "forecasts": (
        "dự báo",
        "dự báo nhu cầu",
        "dự báo 30 ngày",
        "nhu cầu tương lai",
        "dự báo theo ngày",
    ),
    "seasonal": (
        "mùa",
        "mùa vụ",
        "theo mùa",
        "dự báo mùa",
        "nên nhập",
        "nên tránh",
        "mùa xuân",
        "mùa hạ",
        "mùa hè",
        "mùa đông",
        "mùa thu",
    ),
    "alerts": (
        "cảnh báo",
        "cảnh báo nghiêm trọng",
        "cảnh báo chưa đọc",
        "mức độ cảnh báo",
        "tồn kho thấp",
        "sắp hết hàng",
    ),
    "transfers": (
        "điều chuyển",
        "yêu cầu điều chuyển",
        "gợi ý điều chuyển",
        "chuyển hàng",
        "điều phối",
        "kho gửi",
        "kho nhận",
    ),
    "stores": STORE_IDENTIFY_KEYWORDS + (
        "cửa hàng nào",
        "kho hàng nào",
    ),
    "dashboard": (
        "dashboard",
        "bảng điều khiển",
        "tổng quan",
        "doanh thu",
        "giá trị tồn kho",
        "kpi",
    ),
}

# Tu khoa nghiep vu chung: khong tro dung mot khoi nao nhung van can du lieu.
GENERAL_KEYWORDS: tuple[str, ...] = (
    "sản phẩm",
    "cửa hàng",
    "nhân viên",
    "giá",
    "số lượng",
    "báo cáo",
    "thống kê",
    "hệ thống",
    "freshchain",
    "quản lý",
    "chi nhánh",
    "tổng quan",
    "tình hình",
    "hoạt động",
)

# --- Cau hoi xep hang san pham --------------------------------------------
# "top10", "top 10", "10 san pham ban chay nhat". So khop tren chuoi da bo
# dau de bat ca kieu go khong dau.
_TOP_PATTERN = re.compile(r"(?<!\w)top\s*(\d{1,3})(?!\d)")
_TOP_COUNT_PATTERN = re.compile(
    r"(\d{1,3})\s*(?:san pham|mat hang|mon|loai)(?!\w)"
)
_TOP_WORD_NUMBERS = {
    "hai": 2, "ba": 3, "bon": 4, "nam": 5, "sau": 6,
    "bay": 7, "tam": 8, "chin": 9, "muoi": 10,
}

# "trong 7 ngay toi" -> 7. Dung cho khoi hang sap het han.
_DAYS_PATTERN = re.compile(r"(\d{1,3})\s*ngay(?!\w)")

# Tu khoa cho thay nguoi dung muon BANG XEP HANG san pham.
RANK_KEYWORDS: tuple[str, ...] = (
    "bán chạy",
    "bán ít",
    "bán ế",
    "bán chậm",
    "bán được nhiều",
    "bán nhiều",
    "bán nhiều nhất",
    "bán ít nhất",
    "bán ra nhiều",
    "tiêu thụ nhiều",
    "doanh số cao",
    "doanh thu cao",
    "bán đắt",
)

# Chu de khac de bi hieu nham la xep hang ban chay chi vi co chu "top".
NON_SELLING_TOPICS: tuple[str, ...] = (
    "sắp hết hạn",
    "hết hạn",
    "cận hạn",
    "tồn kho",
    "mùa",
    "dự báo",
    "cảnh báo",
    "điều chuyển",
    "sắp hết hàng",
    "giá",
)

DEFAULT_TOP_LIMIT = 5
MAX_TOP_LIMIT = 50

# Tu khoa yeu cau liet ke danh muc san pham / cua hang (thay vi chi loc).
CATALOG_KEYWORDS: tuple[str, ...] = (
    "danh mục",
    "nhóm hàng",
    "đơn vị tính",
    "giá bán",
    "giá sản phẩm",
    "bảng giá",
    "đơn giá",
    "giá vốn",
    "bao nhiêu sản phẩm",
    "danh sách sản phẩm",
    "thông tin sản phẩm",
    "sản phẩm nào",
    "mặt hàng nào",
)
STORE_LIST_KEYWORDS: tuple[str, ...] = (
    "danh sách cửa hàng",
    "các cửa hàng",
    "cửa hàng nào",
    "có bao nhiêu cửa hàng",
    "chi nhánh nào",
    "kho hàng nào",
    "tên cửa hàng",
    "danh sách chi nhánh",
    "hệ thống có bao nhiêu cửa hàng",
    "mấy cửa hàng",
    "bao nhiêu cửa hàng",
    "thông tin cửa hàng",
    "các chi nhánh",
)
ALERT_TOPICS: tuple[str, ...] = (
    "cảnh báo",
    "tồn kho thấp",
    "sắp hết hàng",
)
EXPIRING_FOCUS_KEYWORDS: tuple[str, ...] = (
    "sắp hết hạn",
    "cận hạn",
    "hết hạn",
)
EXPIRED_FOCUS_KEYWORDS: tuple[str, ...] = (
    "đã hết hạn",
    "quá hạn",
    "hết hạn rồi",
)


def _wants_product_ranking(text: str) -> bool:
    """True khi cau hoi yeu cau xep hang / liet ke san pham theo ban chay."""
    if _match(text, RANK_KEYWORDS):
        return True
    # "top 5 san pham sap het han" la cau hoi HAN SU DUNG, khong phai xep
    # hang ban chay -> de khoi expiring tra loi.
    if _match(text, NON_SELLING_TOPICS):
        return False
    plain = _strip_diacritics(text).lower()
    if _TOP_PATTERN.search(plain) and _match(
        text, ("sản phẩm", "hàng", "mặt hàng", "món")
    ):
        return True
    return False


def _wants_least_sold(text: str) -> bool:
    """True khi nguoi dung hoi san pham ban it / ban cham."""
    return _match(
        text,
        (
            "bán ít",
            "bán ế",
            "ế hàng",
            "bán chậm",
            "bán chậm nhất",
            "bán không chạy",
            "bán ít nhất",
            "bán kém",
            "ít bán",
            "bán được ít",
            "nên tránh",
            "hạn chế nhập",
            "nên hạn chế",
        ),
    )


def _top_limit(text: str) -> int:
    """So muc nguoi dung yeu cau ("top 10" -> 10), mac dinh 5, toi da 50."""
    plain = _strip_diacritics(text).lower()
    match = _TOP_PATTERN.search(plain) or _TOP_COUNT_PATTERN.search(plain)
    if match:
        return max(1, min(int(match.group(1)), MAX_TOP_LIMIT))
    for word, number in _TOP_WORD_NUMBERS.items():
        if re.search(rf"(?<!\w)top\s+{word}(?!\w)", plain):
            return number
    return DEFAULT_TOP_LIMIT


def _days_window(text: str, default: int = 30) -> int:
    """So ngay trong cau hoi ("trong 7 ngay toi" -> 7), mac dinh 30."""
    match = _DAYS_PATTERN.search(_strip_diacritics(text).lower())
    return max(1, min(int(match.group(1)), 365)) if match else default


GREETING_PATTERN = re.compile(
    r"(?<!\w)(xin chào|chào bạn|chào|hello|hi|hey|alo)(?!\w)", re.IGNORECASE | re.UNICODE
)
THANKS_PATTERN = re.compile(
    r"(?<!\w)(cảm ơn|cam on|thank|thanks|cám ơn)(?!\w)", re.IGNORECASE | re.UNICODE
)

CAPABILITY_ANSWER = (
    "Tôi là trợ lý của FreshChain, có thể cho bạn biết tình hình tồn kho, danh "
    "sách hàng sắp hết hạn, các cảnh báo cần xử lý, đơn hàng gần đây, dự báo nhu "
    "cầu và gợi ý nên nhập hay hạn chế nhập mặt hàng nào theo từng mùa. Bạn muốn "
    "xem phần nào trước?"
)

GREETING_ANSWER = (
    "Chào bạn, tôi là trợ lý của FreshChain. Tôi có thể giúp bạn kiểm tra tồn "
    "kho, hàng sắp hết hạn, cảnh báo cần xử lý, đơn hàng gần đây và gợi ý nhập "
    "hàng theo mùa. Bạn cần xem thông tin gì trước?"
)

THANKS_ANSWER = (
    "Rất vui được hỗ trợ bạn. Nếu cần kiểm tra thêm tồn kho, hàng sắp hết hạn "
    "hay gợi ý nhập hàng theo mùa, bạn cứ hỏi tôi nhé."
)


def _strip_diacritics(text: str) -> str:
    """
    Bo dau tieng Viet de so khop khong phan biet dau.

    Nguoi dung hay go khong dau ("mua nay nen nhap gi", "ton kho the nao").
    Neu chi so khop nguyen van thi cac cau do roi vao duong nhanh va tra loi
    sai. Ham nay dua ca hai ve cung mot dang truoc khi so sanh.
    """
    text = text.replace("đ", "d").replace("Đ", "D")
    return "".join(
        char for char in unicodedata.normalize("NFD", text)
        if unicodedata.category(char) != "Mn"
    )


def _match(text: str, keywords: tuple[str, ...]) -> bool:
    """Khop theo ranh gioi tu, khong phan biet hoa/thuong va dau tieng Viet."""
    haystack = _strip_diacritics(text).lower()
    return any(
        re.search(
            rf"(?<!\w){re.escape(_strip_diacritics(word).lower())}(?!\w)",
            haystack,
        )
        for word in keywords
    )


def _pick_sections(text: str) -> set[str]:
    """Chon khoi du lieu can nap dua tren tu khoa cua cau hoi."""
    picked = {
        name for name, keywords in SECTION_KEYWORDS.items() if _match(text, keywords)
    }
    if "seasonal" in picked:
        # Hoi ve mua thi gan nhu luon kem cau hoi nhap hang.
        picked.add("forecasts")
    if _wants_product_ranking(text):
        # Xep hang san pham can bang so lieu ban chay that (khong phai ton kho).
        picked.add("products")
    return picked


def _is_business_question(text: str, sections: set[str]) -> bool:
    if sections:
        return True
    return _match(text, GENERAL_KEYWORDS)


# ---------------------------------------------------------------------------
# Dinh dang so / ngay
# ---------------------------------------------------------------------------
def _num(value: Any) -> str:
    """Format a number the Vietnamese way (dot as thousands separator)."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "0"
    if number == int(number):
        return f"{int(number):,}".replace(",", ".")
    return f"{number:,.2f}".replace(",", ".")


def _money(value: Any) -> str:
    return f"{_num(value)} đ"


def _text(value: Any, fallback: str = "không rõ") -> str:
    text = "" if value is None else str(value).strip()
    return text or fallback


def _expiry_phrase(days_left: Any, expiry_date: Any) -> str:
    """Turn a raw date plus day delta into a sentence a human would say."""
    date_text = _text(expiry_date)
    try:
        days = int(days_left)
    except (TypeError, ValueError):
        return f"hết hạn ngày {date_text}"
    if days < 0:
        return f"đã hết hạn {-days} ngày (từ ngày {date_text})"
    if days == 0:
        return f"hết hạn ngay hôm nay ({date_text})"
    if days == 1:
        return f"hết hạn vào ngày mai ({date_text})"
    if days <= 31:
        return f"hết hạn sau {days} ngày (ngày {date_text})"
    return f"hết hạn ngày {date_text}"


TRANSFER_STATUS_LABELS = {
    "proposed": "đề xuất",
    "pending": "chờ duyệt",
    "approved": "đã duyệt",
    "in_transit": "đang chuyển",
    "received": "đã nhận",
    "rejected": "bị từ chối",
    "cancelled": "đã huỷ",
}


_STORE_CACHE_TTL_SECONDS = 300
_STORE_CACHE: dict[str, Any] = {"expires_at": 0.0, "rows": []}


def _store_rows(db: DbSession | None = None) -> list[dict]:
    """Danh sach cua hang (cache 5 phut; tu mo ket noi neu thieu db)."""
    now = time.monotonic()
    if now < _STORE_CACHE["expires_at"] and _STORE_CACHE["rows"]:
        return _STORE_CACHE["rows"]
    if db is None:
        from app.database import engine

        session = DbSession(engine.raw_connection())
    else:
        session = db
    try:
        sets = session.call("sp_Stores_List", {"Page": 1, "PageSize": 200})
    except Exception:
        return []
    rows = sets[1] if len(sets) > 1 else []
    _STORE_CACHE["rows"] = rows
    _STORE_CACHE["expires_at"] = time.monotonic() + _STORE_CACHE_TTL_SECONDS
    return rows


def _detect_store(db: DbSession, text: str) -> tuple[int, str] | None:
    """
    Tim cua hang duoc nhac trong cau hoi (tra ve store_id + ten).

    Khop theo ma (CH01) hoac phan ten rieng (Q.3 / Q3 / Binh Thanh / Hai Ba
    Trung / Mon An 1 / Da Nang...), khong phan biet dau tieng Viet.
    """
    haystack = _strip_diacritics(text).lower()
    rows = _store_rows(db)

    prefixes = (
        "cua hang tien loi ",
        "nha hang mon an ",
        "nha hang ",
        "kho phan phoi ",
        "cua hang ",
        "kho ",
    )

    best: tuple[int, str] | None = None
    best_length = 0

    for row in rows:
        store_id = int(row.get("store_id"))
        store_name = str(row.get("store_name") or "")
        code = _strip_diacritics(str(row.get("store_code") or "")).lower()
        name = _strip_diacritics(store_name).lower()

        raw_candidates = {code, name}
        for prefix in prefixes:
            if name.startswith(prefix):
                remainder = name[len(prefix):].strip()
                if remainder:
                    raw_candidates.add(remainder)

        candidates: set[str] = set()
        for candidate in raw_candidates:
            if not candidate:
                continue
            candidates.add(candidate)
            # "Q.3" -> "Q3", va "quan 3" de nguoi dung go kieu khong dau.
            if "." in candidate:
                candidates.add(candidate.replace(".", ""))
            match_q = re.fullmatch(r"q\.(\d+)", candidate)
            if match_q:
                candidates.add(f"quan {match_q.group(1)}")

        for candidate in candidates:
            # "Nha hang Mon An 3" / "... Mon An 1" sinh ung vien "3"; neu
            # chap nhan thi cau "top 3 san pham" bi hieu la cua hang so 3.
            if candidate.isdigit():
                continue
            if re.search(rf"(?<!\w){re.escape(candidate)}(?!\w)", haystack):
                if len(candidate) > best_length:
                    best = (store_id, store_name)
                    best_length = len(candidate)

    return best


def _extract_store_id(
    question: str, db: DbSession | None = None
) -> int | None:
    """Tra ve store_id duoc nguoi dung neu trong cau hoi, hoac None."""
    if not question:
        return None
    found = _detect_store(db, question)
    return found[0] if found else None


PRODUCT_CACHE_TTL_SECONDS = 300
_SEASON_SALES_TTL_SECONDS = 300
_PRODUCT_CACHE: dict[str, Any] = {"expires_at": 0.0, "rows": [], "by_id": {}}
_SALES_CACHE: dict[tuple[Any, ...], dict[str, Any]] = {}

SEASON_VN = {
    "spring": "Xuân",
    "summer": "Hạ",
    "autumn": "Thu",
    "winter": "Đông",
}
_SEASON_PATTERN = re.compile(r"(?<!\w)mua\s+(xuan|ha|he|thu|dong)(?!\w)")
_SEASON_ALIASES = {
    "xuan": "spring",
    "ha": "summer",
    "he": "summer",
    "thu": "autumn",
    "dong": "winter",
}

ALERT_TYPE_LABELS = {
    "expired": "đã hết hạn",
    "expiring_soon": "sắp hết hạn",
    "low_stock": "tồn kho thấp",
    "over_stock": "tồn kho cao",
}
SEVERITY_LABELS = {
    "critical": "nghiêm trọng",
    "high": "cao",
    "medium": "trung bình",
    "low": "thấp",
}
ORDER_TYPE_LABELS = {
    "sale": "bán hàng",
    "purchase": "nhập hàng",
}
ORDER_STATUS_LABELS = {
    "pending": "chờ xử lý",
    "completed": "hoàn thành",
    "cancelled": "đã huỷ",
}


def _detect_season(text: str) -> str | None:
    """Nhan dien mua duoc hoi: xuan / ha / thu / dong."""
    plain = _strip_diacritics(text).lower()
    match = _SEASON_PATTERN.search(plain)
    if match:
        return _SEASON_ALIASES[match.group(1)]
    if re.search(r"(?<!\w)mua\s+(nay|hien tai)(?!\w)", plain):
        return seasonal.current_season()
    return None


def _detect_alert_type(text: str) -> str | None:
    plain = _strip_diacritics(text).lower()
    if "sap het han" in plain or "can han" in plain:
        return "expiring_soon"
    if "da het han" in plain or "qua han" in plain or "het han roi" in plain:
        return "expired"
    if "het han" in plain:
        return "expired"
    if "ton kho thap" in plain or "low stock" in plain:
        return "low_stock"
    if "ton kho cao" in plain or "over stock" in plain:
        return "over_stock"
    return None


def _detect_severity(text: str) -> str | None:
    plain = _strip_diacritics(text).lower()
    if "nghiem trong" in plain or "critical" in plain:
        return "critical"
    if "muc do cao" in plain or "severity cao" in plain:
        return "high"
    if "trung binh" in plain or "medium" in plain:
        return "medium"
    return None


def _detect_order_status(text: str) -> str | None:
    plain = _strip_diacritics(text).lower()
    if "cho xu ly" in plain or "pending" in plain:
        return "pending"
    if "hoan thanh" in plain or "completed" in plain:
        return "completed"
    if "da huy" in plain or "huy don" in plain or "cancelled" in plain or "canceled" in plain:
        return "cancelled"
    return None


def _detect_transfer_status(text: str) -> str | None:
    plain = _strip_diacritics(text).lower()
    if "cho duyet" in plain or "pending" in plain:
        return "pending"
    if "de xuat" in plain or "proposed" in plain:
        return "proposed"
    if "da duyet" in plain or "approved" in plain:
        return "approved"
    if "dang chuyen" in plain or "in_transit" in plain:
        return "in_transit"
    if "da nhan" in plain or "received" in plain:
        return "received"
    if "tu choi" in plain or "rejected" in plain:
        return "rejected"
    if "da huy" in plain or "cancelled" in plain:
        return "cancelled"
    return None


def _catalog(db: DbSession) -> tuple[list[dict], dict[int, dict]]:
    """Danh muc san pham dang kinh doanh (cache 5 phut)."""
    now = time.monotonic()
    if now < _PRODUCT_CACHE["expires_at"] and _PRODUCT_CACHE["rows"]:
        return _PRODUCT_CACHE["rows"], _PRODUCT_CACHE["by_id"]

    sets = db.call("sp_Products_List", {"Page": 1, "PageSize": 100, "IsActive": 1})
    rows = sets[1] if len(sets) > 1 else []
    by_id = {int(row["product_id"]): row for row in rows}
    _PRODUCT_CACHE.update(
        {
            "expires_at": now + PRODUCT_CACHE_TTL_SECONDS,
            "rows": rows,
            "by_id": by_id,
        }
    )
    return rows, by_id


def get_products(
    db: DbSession,
    category_id: int | None = None,
    store_id: int | None = None,
) -> list[dict]:
    """Danh sach san pham dang kinh doanh, loc theo danh muc / cua hang neu co."""
    params: dict[str, Any] = {"Page": 1, "PageSize": 100, "IsActive": 1}
    if category_id is not None:
        params["CategoryId"] = category_id
    sets = db.call("sp_Products_List", params)
    rows = sets[1] if len(sets) > 1 else []

    if store_id is not None:
        # Gioi han theo cac san pham dang co ton kho tai cua hang do.
        in_store: set[int] = set()
        page = 1
        while True:
            inv_sets = db.call(
                "sp_Inventory_List",
                {
                    "StoreId": store_id,
                    "InStockOnly": 1,
                    "Page": page,
                    "PageSize": 100,
                },
            )
            inv_rows = inv_sets[1] if len(inv_sets) > 1 else []
            total = int(inv_sets[0][0]["total"]) if inv_sets and inv_sets[0] else 0
            for row in inv_rows:
                in_store.add(int(row["product_id"]))
            if len(inv_rows) < 100 or page * 100 >= total:
                break
            page += 1
        rows = [row for row in rows if int(row["product_id"]) in in_store]
    return rows


def get_inventory(
    db: DbSession,
    store_id: int | None = None,
    limit: int = 10,
) -> dict[str, Any]:
    """Ton kho hien tai (cac lo con hang)."""
    params: dict[str, Any] = {
        "InStockOnly": 1,
        "Page": 1,
        "PageSize": max(1, min(int(limit), 100)),
    }
    if store_id is not None:
        params["StoreId"] = store_id
    sets = db.call("sp_Inventory_List", params)
    total = int(sets[0][0]["total"]) if sets and sets[0] else 0
    rows = sets[1] if len(sets) > 1 else []
    return {"total": total, "lots": rows}


def _sales_by_product(
    db: DbSession,
    store_id: int | None,
    date_ranges: list[tuple[str | None, str | None]],
    cache_key: tuple[Any, ...],
) -> list[dict]:
    """
    Tong hop so luong ban ra + doanh thu theo san pham tu sp_Reports_Sales.

    sp_Reports_Sales chi tinh don completed + order_type='sale', GroupBy='product'
    tra ve bucket = product_code. Ket qua duoc cache trong RAM 5 phut.
    """
    cached = _SALES_CACHE.get(cache_key)
    if cached is not None and time.monotonic() < cached["expires_at"]:
        return cached["rows"]

    catalog_rows, _ = _catalog(db)
    qty: dict[str, float] = {}
    revenue: dict[str, float] = {}
    for from_date, to_date in date_ranges:
        params: dict[str, Any] = {"GroupBy": "product", "Limit": 100}
        if from_date is not None:
            params["FromDate"] = from_date
        if to_date is not None:
            params["ToDate"] = to_date
        if store_id is not None:
            params["StoreId"] = store_id
        for row in db.rows("sp_Reports_Sales", params):
            code = str(row.get("bucket") or "")
            qty[code] = qty.get(code, 0.0) + float(row.get("quantity") or 0)
            revenue[code] = revenue.get(code, 0.0) + float(row.get("revenue") or 0)

    result: list[dict] = []
    seen: set[str] = set()
    for product in catalog_rows:
        code = str(product.get("product_code") or "")
        seen.add(code)
        result.append(
            {
                "product_id": product.get("product_id"),
                "product_code": code,
                "product_name": product.get("product_name"),
                "unit": product.get("unit") or "sản phẩm",
                "total_quantity": qty.get(code, 0.0),
                "total_revenue": revenue.get(code, 0.0),
            }
        )
    # Phong ho neu du lieu ban hang co san pham khong con active trong catalog.
    for code, quantity in qty.items():
        if code in seen:
            continue
        result.append(
            {
                "product_id": None,
                "product_code": code,
                "product_name": code,
                "unit": "sản phẩm",
                "total_quantity": quantity,
                "total_revenue": revenue.get(code, 0.0),
            }
        )

    result.sort(
        key=lambda item: (-item["total_quantity"], -item["total_revenue"], str(item["product_name"]))
    )
    _SALES_CACHE[cache_key] = {
        "expires_at": time.monotonic() + _SEASON_SALES_TTL_SECONDS,
        "rows": result,
    }
    return result


def get_top_selling(
    db: DbSession,
    store_id: int | None = None,
    limit: int = 5,
    least: bool = False,
) -> list[dict]:
    """Top san pham ban chay (hoac ban it) theo tong so luong ban ra."""
    rows = _sales_by_product(db, store_id, [(None, None)], ("all", store_id))
    if least:
        ordered = sorted(
            rows,
            key=lambda item: (
                item["total_quantity"],
                item["total_revenue"],
                str(item["product_name"]),
            ),
        )
    else:
        ordered = rows
    return ordered[: max(1, min(int(limit), MAX_TOP_LIMIT))]


def _season_date_ranges(season: str) -> list[tuple[str, str]]:
    """Cac khoang ngay cua mot mua qua nhung nam gan day (du lieu 5 nam)."""
    current_year = datetime.now().year
    ranges: list[tuple[str, str]] = []
    if season == "winter":
        # Mua Dong: thang 11 nam y -> thang 1 nam y+1 (lay ca thang 1/2022).
        for year in range(current_year - 5, current_year + 1):
            ranges.append((f"{year}-11-01", f"{year + 1}-01-31"))
    elif season == "spring":
        for year in range(current_year - 4, current_year + 1):
            ranges.append((f"{year}-02-01", f"{year}-04-30"))
    elif season == "summer":
        for year in range(current_year - 4, current_year + 1):
            ranges.append((f"{year}-05-01", f"{year}-07-31"))
    else:  # autumn
        for year in range(current_year - 4, current_year + 1):
            ranges.append((f"{year}-08-01", f"{year}-10-31"))
    return ranges


def get_top_selling_by_season(
    db: DbSession,
    season: str,
    store_id: int | None = None,
    limit: int = 5,
    least: bool = False,
) -> list[dict]:
    """Top san pham ban chay / ban it trong cac thang cua mot mua (so lieu that)."""
    rows = _sales_by_product(
        db,
        store_id,
        _season_date_ranges(season),
        ("season", season, store_id),
    )
    if least:
        ordered = sorted(
            rows,
            key=lambda item: (
                item["total_quantity"],
                item["total_revenue"],
                str(item["product_name"]),
            ),
        )
    else:
        ordered = rows
    return ordered[: max(1, min(int(limit), MAX_TOP_LIMIT))]


def get_expiring_by_store(
    db: DbSession,
    store_id: int | None = None,
    days: int = 30,
    limit: int = 5,
    expired_only: bool = False,
) -> dict[str, Any]:
    """Top san pham sap het han (gom theo san pham) trong so ngay toi."""
    window = max(1, min(int(days), 365))
    params: dict[str, Any] = {
        "Days": window,
        "IncludeExpired": 1 if expired_only else 0,
    }
    if store_id is not None:
        params["StoreId"] = store_id
    rows = db.rows("sp_Inventory_ListExpiring", params) or []
    if expired_only:
        rows = [
            row for row in rows
            if row.get("days_left") is not None and int(row["days_left"]) < 0
        ]

    _, by_id = _catalog(db)
    grouped: dict[int, dict[str, Any]] = {}
    for row in rows:
        product_id = int(row["product_id"])
        info = by_id.get(product_id, {})
        item = grouped.setdefault(
            product_id,
            {
                "product_id": product_id,
                "product_code": row.get("product_code"),
                "product_name": row.get("product_name"),
                "unit": info.get("unit") or "sản phẩm",
                "total_quantity": 0.0,
                "lot_count": 0,
                "earliest_expiry": None,
                "earliest_days_left": None,
                "stores": set(),
            },
        )
        item["total_quantity"] += float(row.get("quantity") or 0)
        item["lot_count"] += 1
        days_left = row.get("days_left")
        if days_left is not None:
            days_left = int(days_left)
            current = item["earliest_days_left"]
            if current is None or days_left < current:
                item["earliest_days_left"] = days_left
                item["earliest_expiry"] = row.get("expiry_date")
        if row.get("store_name"):
            item["stores"].add(str(row["store_name"]))

    products = list(grouped.values())
    products.sort(
        key=lambda item: (
            -item["total_quantity"],
            item["earliest_days_left"] if item["earliest_days_left"] is not None else 9999,
            str(item["product_name"]),
        )
    )
    for item in products:
        item["stores"] = sorted(item["stores"])
    return {
        "total_lots": len(rows),
        "total_products": len(products),
        "products": products[: max(1, min(int(limit), MAX_TOP_LIMIT))],
    }


def get_orders(
    db: DbSession,
    store_id: int | None = None,
    status: str | None = None,
    limit: int = 10,
    order_type: str | None = None,
) -> dict[str, Any]:
    """Danh sach don hang gan day theo cua hang / trang thai."""
    params: dict[str, Any] = {
        "Page": 1,
        "PageSize": max(1, min(int(limit), 100)),
    }
    if store_id is not None:
        params["StoreId"] = store_id
    if status:
        params["Status"] = status
    if order_type:
        params["OrderType"] = order_type
    sets = db.call("sp_Orders_List", params)
    total = int(sets[0][0]["total"]) if sets and sets[0] else 0
    rows = sets[1] if len(sets) > 1 else []
    return {"total": total, "orders": rows}


def get_forecasts(
    db: DbSession,
    store_id: int | None = None,
    days: int = 30,
    limit: int = 10,
) -> dict[str, Any]:
    """Du bao nhu cau moi nhat (Prophet) theo tung cap san pham - cua hang."""
    params: dict[str, Any] = {"ModelName": "prophet", "Page": 1, "PageSize": 100}
    if store_id is not None:
        params["StoreId"] = store_id
    sets = db.call("sp_Forecasts_Latest", params)
    rows = sets[1] if len(sets) > 1 else []
    ordered = sorted(
        rows,
        key=lambda row: (
            -float(row.get("predicted_quantity") or 0),
            -float(row.get("recommended_import_qty") or 0),
        ),
    )
    return {
        "model": "prophet",
        "days": days,
        "forecast_date": ordered[0].get("forecast_date") if ordered else None,
        "total_pairs": len(ordered),
        "items": ordered[: max(1, min(int(limit), 100))],
    }


def get_seasonal(
    db: DbSession,
    store_id: int | None = None,
    season: str | None = None,
) -> dict[str, Any]:
    """San pham nen nhap / nen han che theo mua vu (chi so tuong doi)."""
    payload = seasonal.get_seasonal(db, store_id=store_id)
    code = season or payload.get("current_season") or seasonal.current_season()
    picked = next(
        (item for item in payload.get("seasons", []) if item.get("season_code") == code),
        None,
    )
    return {
        "season": picked,
        "data_from": payload.get("data_from"),
        "data_to": payload.get("data_to"),
        "current_season": payload.get("current_season"),
    }


def get_alerts(
    db: DbSession,
    store_id: int | None = None,
    severity: str | None = None,
    alert_type: str | None = None,
    limit: int = 10,
) -> dict[str, Any]:
    """Canh bao chua xu ly theo cua hang / muc do / loai canh bao."""
    params: dict[str, Any] = {
        "Page": 1,
        "PageSize": max(1, min(int(limit), 100)),
        "IsResolved": 0,
    }
    if store_id is not None:
        params["StoreId"] = store_id
    if severity:
        params["Severity"] = severity
    if alert_type:
        params["AlertType"] = alert_type
    sets = db.call("sp_Alerts_List", params)
    total = int(sets[0][0]["total"]) if sets and sets[0] else 0
    rows = sets[1] if len(sets) > 1 else []
    return {"total": total, "alerts": rows}


def get_transfers(
    db: DbSession,
    store_id: int | None = None,
    status: str | None = None,
    limit: int = 10,
) -> dict[str, Any]:
    """Yeu cau dieu chuyen hang (loc theo cua hang gui/nhan neu co)."""
    page_size = 100
    if store_id is None:
        params: dict[str, Any] = {"Page": 1, "PageSize": max(1, min(int(limit), 100))}
        if status:
            params["Status"] = status
        sets = db.call("sp_Transfer_List", params)
        total = int(sets[0][0]["total"]) if sets and sets[0] else 0
        rows = sets[1] if len(sets) > 1 else []
        return {"total": total, "transfers": rows[:limit]}

    merged: dict[int, dict] = {}
    for key in ("FromStoreId", "ToStoreId"):
        params = {"Page": 1, "PageSize": page_size, key: store_id}
        if status:
            params["Status"] = status
        sets = db.call("sp_Transfer_List", params)
        rows = sets[1] if len(sets) > 1 else []
        for row in rows:
            merged[int(row["transfer_id"])] = row
    rows = list(merged.values())
    rows.sort(key=lambda row: str(row.get("requested_at") or ""), reverse=True)
    return {"total": len(rows), "transfers": rows[: max(1, min(int(limit), 100))]}


def get_stores(db: DbSession) -> list[dict]:
    """Danh sach cua hang / chi nhanh."""
    sets = db.call("sp_Stores_List", {"Page": 1, "PageSize": 200})
    return sets[1] if len(sets) > 1 else []


def get_dashboard(
    db: DbSession,
    store_id: int | None = None,
) -> dict[str, Any]:
    """So lieu tong quan: doanh thu, don hang, ton kho, canh bao."""
    params: dict[str, Any] = {}
    if store_id is not None:
        params["StoreId"] = store_id

    overview_sets = db.call("sp_Dashboard_Overview", params)
    overview = (overview_sets[0][0] if overview_sets and overview_sets[0] else {}) or {}

    revenue_params = {"Period": "month", **params}
    revenue_sets = db.call("sp_Dashboard_Revenue", revenue_params)
    months = revenue_sets[0] if revenue_sets else []
    months = [row for row in months if float(row.get("revenue") or 0) > 0][-6:]

    alert_sets = db.call("sp_Dashboard_AlertsSummary", params)
    alert_summary = (alert_sets[0][0] if alert_sets and alert_sets[0] else {}) or {}
    alerts_by_type = alert_sets[1] if len(alert_sets) > 1 else []
    alerts_by_severity = alert_sets[2] if len(alert_sets) > 2 else []

    expiring_params: dict[str, Any] = {"Days": 30, "IncludeExpired": 0, **params}
    expiring_rows = db.rows("sp_Inventory_ListExpiring", expiring_params) or []

    return {
        "overview": overview,
        "months": months,
        "alert_summary": alert_summary,
        "alerts_by_type": alerts_by_type,
        "alerts_by_severity": alerts_by_severity,
        "expiring_lots": len(expiring_rows),
    }


def _build_context(
    db: DbSession, sections: set[str], message: str = ""
) -> tuple[str, dict[str, Any]]:
    """Build a readable briefing plus the headline facts used as fallback."""
    blocks: list[str] = []
    facts: dict[str, Any] = {}

    # Loc theo cua hang neu cau hoi co neu ten / ma cua hang.
    store_id = _extract_store_id(message, db) if message else None
    store = _detect_store(db, message) if store_id is not None and message else None
    store_name = store[1] if store else None
    scope = f"tại {store_name}" if store_name else "trên toàn hệ thống"
    top_limit = _top_limit(message) if message else DEFAULT_TOP_LIMIT
    days_window = _days_window(message) if message else 30
    season_code = _detect_season(message) if message else None
    ranking = _wants_product_ranking(message) if message else False
    least = _wants_least_sold(message) if message else False
    expiring_focus = _match(message, EXPIRING_FOCUS_KEYWORDS) if message else False
    expired_focus = _match(message, EXPIRED_FOCUS_KEYWORDS) if message else False
    catalog_focus = (
        _match(message, CATALOG_KEYWORDS + STORE_LIST_KEYWORDS) if message else False
    )
    pure_catalog = (
        "products" in sections
        and catalog_focus
        and not ranking
        and not expiring_focus
        and not (
            sections
            & {
                "seasonal",
                "forecasts",
                "alerts",
                "orders",
                "transfers",
                "dashboard",
                "expiring_by_store",
                "top_selling",
            }
        )
    )
    season_ranking_done = False

    # --- Danh sach san pham ----------------------------------------------
    if pure_catalog:
        try:
            rows = get_products(db, store_id=store_id)
            facts["product_count"] = len(rows)
            lines = [
                f"Tổng số sản phẩm đang kinh doanh {scope}: {_num(len(rows))} sản phẩm."
            ]
            for row in rows[:20]:
                lines.append(
                    f"- {_text(row.get('product_name'))} ({_text(row.get('product_code'))}), "
                    f"nhóm {_text(row.get('category_name'), 'chưa phân nhóm')}, "
                    f"đơn vị {_text(row.get('unit'), 'sản phẩm')}, "
                    f"giá bán {_money(row.get('selling_price'))}, "
                    f"giá vốn {_money(row.get('unit_cost'))}."
                )
            if len(rows) > 20:
                lines.append(
                    f"(Chỉ liệt kê 20/{_num(len(rows))} sản phẩm đầu tiên trong dữ liệu.)"
                )
            blocks.append("DANH SÁCH SẢN PHẨM:\n" + "\n".join(lines))
        except Exception:
            pass

    # --- Xep hang ban chay / ban it theo mua (so lieu ban that) -----------
    if ranking and season_code and not expiring_focus:
        try:
            rows = get_top_selling_by_season(
                db, season_code, store_id=store_id, limit=top_limit, least=least
            )
            season_label = SEASON_VN.get(season_code, season_code)
            title = (
                f"Top {len(rows)} sản phẩm "
                f"{'bán ít nhất' if least else 'bán chạy nhất'} "
                f"vào mùa {season_label} {scope}"
            )
            facts["top_products"] = rows
            facts["ranking_title"] = title
            months = ", ".join(
                f"tháng {m}" for m in seasonal.SEASON_MONTHS.get(season_code, [])
            )
            lines = [
                f"Bảng xếp hạng {title} — tính từ doanh số thật các {months} "
                "qua nhiều năm (đơn hoàn thành, loại bán hàng):",
                (
                    f"Phạm vi dữ liệu: cửa hàng {store_name}."
                    if store_name
                    else "Phạm vi dữ liệu: toàn hệ thống (câu hỏi không nêu cửa "
                    "hàng cụ thể — hãy trả lời theo toàn hệ thống, không nói thiếu dữ liệu)."
                ),
            ]
            for index, row in enumerate(rows, start=1):
                lines.append(
                    f"{index}. {row['product_name']} — "
                    f"{_num(row['total_quantity'])} {row['unit']} bán ra, "
                    f"doanh thu {_money(row['total_revenue'])}."
                )
            if rows:
                lines.append(
                    f"Danh sách này ĐẦY ĐỦ {len(rows)} mục. Hãy nêu đủ từng mục "
                    "theo đúng thứ tự, không bỏ mục nào."
                )
            blocks.append("XẾP HẠNG BÁN HÀNG THEO MÙA (SỐ LIỆU THẬT):\n" + "\n".join(lines))
            season_ranking_done = True
        except Exception:
            pass

    # --- Top san pham ban chay / ban it (toan bo du lieu) ----------------
    if ranking and not expiring_focus and not season_ranking_done:
        try:
            rows = get_top_selling(db, store_id=store_id, limit=top_limit, least=least)
            title = (
                f"Top {len(rows)} sản phẩm "
                f"{'bán ít nhất' if least else 'bán chạy nhất'} {scope}"
            )
            facts["top_products"] = rows
            facts["ranking_title"] = title
            lines = [
                f"Bảng xếp hạng {title} — xếp theo tổng số lượng bán ra trên toàn bộ "
                "dữ liệu bán hàng (đơn hoàn thành, loại bán hàng):",
                (
                    f"Phạm vi dữ liệu: cửa hàng {store_name}."
                    if store_name
                    else "Phạm vi dữ liệu: toàn hệ thống (câu hỏi không nêu cửa "
                    "hàng cụ thể — hãy trả lời theo toàn hệ thống, không nói thiếu dữ liệu)."
                ),
            ]
            for index, row in enumerate(rows, start=1):
                lines.append(
                    f"{index}. {row['product_name']} — "
                    f"{_num(row['total_quantity'])} {row['unit']} bán ra, "
                    f"doanh thu {_money(row['total_revenue'])}."
                )
            if rows:
                lines.append(
                    f"Danh sách này ĐẦY ĐỦ {len(rows)} mục. Hãy nêu đủ từng mục "
                    "theo đúng thứ tự, không bỏ mục nào."
                )
            blocks.append("TOP SẢN PHẨM BÁN CHẠY:\n" + "\n".join(lines))
        except Exception:
            pass

    # --- San pham sap het han / da het han --------------------------------
    if ("expiring_by_store" in sections or expiring_focus) and "alerts" not in sections:
        try:
            data = get_expiring_by_store(
                db,
                store_id=store_id,
                days=days_window,
                limit=top_limit,
                expired_only=expired_focus,
            )
            products = data["products"]
            facts["expiring_products"] = products
            facts["expiring_lots"] = data["total_lots"]
            facts["expiring_days"] = days_window
            if expired_focus:
                header = (
                    f"Số lô hàng đã hết hạn (quá hạn trước hôm nay) {scope}: "
                    f"{_num(data['total_lots'])} lô, thuộc {_num(data['total_products'])} sản phẩm."
                )
                list_heading = (
                    f"Top {len(products)} sản phẩm đã hết hạn còn tồn nhiều nhất {scope} "
                    "(xếp theo tổng số lượng trong các lô đã hết hạn):"
                )
                block_title = "SẢN PHẨM ĐÃ HẾT HẠN"
            else:
                header = (
                    f"Số lô hàng sắp hết hạn trong {days_window} ngày tới {scope}: "
                    f"{_num(data['total_lots'])} lô, thuộc {_num(data['total_products'])} sản phẩm."
                )
                list_heading = (
                    f"Top {len(products)} sản phẩm sắp hết hạn nhiều nhất {scope} "
                    "(xếp theo tổng số lượng còn tồn trong các lô sắp hết hạn):"
                )
                block_title = "SẢN PHẨM SẮP HẾT HẠN"
            lines = [header]
            if products:
                lines.append(list_heading)
                for index, item in enumerate(products, start=1):
                    expiry = _expiry_phrase(
                        item.get("earliest_days_left"), item.get("earliest_expiry")
                    )
                    lines.append(
                        f"{index}. {item['product_name']} — "
                        f"{_num(item['total_quantity'])} {item['unit']}, "
                        f"{item['lot_count']} lô, sớm nhất {expiry}."
                    )
                lines.append(
                    f"Danh sách này ĐẦY ĐỦ {len(products)} mục. Hãy nêu đủ từng mục "
                    "theo đúng thứ tự, không bỏ mục nào."
                )
            blocks.append(block_title + ":\n" + "\n".join(lines))
        except Exception:
            pass

    # --- Ton kho -----------------------------------------------------------
    if "inventory" in sections and not ranking and not expiring_focus and "alerts" not in sections:
        try:
            data = get_inventory(db, store_id=store_id, limit=10)
            facts["total_lots"] = data["total"]
            facts["scope"] = scope
            lines = [f"Tổng số lô hàng còn tồn {scope}: {_num(data['total'])} lô."]
            for row in data["lots"][:8]:
                lines.append(
                    f"- Sản phẩm {_text(row.get('product_name'))} tại "
                    f"{_text(row.get('store_name'))}: còn {_num(row.get('quantity'))} "
                    f"sản phẩm, {_expiry_phrase(row.get('days_to_expiry'), row.get('expiry_date'))}."
                )
            blocks.append("TỒN KHO:\n" + "\n".join(lines))
        except Exception:
            pass

    # --- Canh bao ----------------------------------------------------------
    if "alerts" in sections and not ranking:
        try:
            alert_type = _detect_alert_type(message) if message else None
            severity = _detect_severity(message) if message else None
            data = get_alerts(
                db,
                store_id=store_id,
                severity=severity,
                alert_type=alert_type,
                limit=8,
            )
            facts["open_alerts"] = data["total"]

            summary_params: dict[str, Any] = {}
            if store_id is not None:
                summary_params["StoreId"] = store_id
            summary_sets = db.call("sp_Dashboard_AlertsSummary", summary_params)
            totals = (summary_sets[0][0] if summary_sets and summary_sets[0] else {}) or {}
            type_rows = summary_sets[1] if len(summary_sets) > 1 else []
            severity_rows = summary_sets[2] if len(summary_sets) > 2 else []

            lines = [
                f"Tổng cảnh báo {scope}: {_num(totals.get('total'))} cảnh báo "
                f"(chưa đọc {_num(totals.get('unread'))}, chưa xử lý "
                f"{_num(totals.get('unresolved'))}, nghiêm trọng chưa đọc "
                f"{_num(totals.get('critical_unread'))})."
            ]
            if type_rows:
                lines.append(
                    "Theo loại: "
                    + ", ".join(
                        f"{ALERT_TYPE_LABELS.get(row.get('alert_type'), _text(row.get('alert_type')))} "
                        f"{_num(row.get('total'))} (chưa xử lý {_num(row.get('unresolved'))})"
                        for row in type_rows
                    )
                    + "."
                )
            if severity_rows:
                lines.append(
                    "Theo mức độ: "
                    + ", ".join(
                        f"{SEVERITY_LABELS.get(row.get('severity'), _text(row.get('severity')))} "
                        f"{_num(row.get('total'))}"
                        for row in severity_rows
                    )
                    + "."
                )
            filter_desc = []
            if alert_type:
                filter_desc.append(ALERT_TYPE_LABELS.get(alert_type, alert_type))
            if severity:
                filter_desc.append(f"mức độ {SEVERITY_LABELS.get(severity, severity)}")
            filter_text = f" ({', '.join(filter_desc)})" if filter_desc else ""
            lines.append(
                f"Số cảnh báo chưa xử lý{filter_text} {scope}: {_num(data['total'])}."
            )
            for row in data["alerts"][:6]:
                lines.append(
                    f"- [{SEVERITY_LABELS.get(row.get('severity'), _text(row.get('severity')))}] "
                    f"{ALERT_TYPE_LABELS.get(row.get('alert_type'), _text(row.get('alert_type')))} — "
                    f"{_text(row.get('product_name'))} tại {_text(row.get('store_name'))}: "
                    f"còn {_num(row.get('current_stock'))} sản phẩm, "
                    f"{_expiry_phrase(row.get('days_left'), row.get('expiry_date'))}."
                )
            blocks.append("CẢNH BÁO CHƯA XỬ LÝ:\n" + "\n".join(lines))
        except Exception:
            pass

    # --- Don hang ----------------------------------------------------------
    if "orders" in sections and not ranking:
        try:
            status_filter = _detect_order_status(message) if message else None
            order_type = (
                "purchase"
                if _match(message, ("đơn nhập", "purchase"))
                else None
            )
            data = get_orders(
                db,
                store_id=store_id,
                status=status_filter,
                limit=8,
                order_type=order_type,
            )
            facts["total_orders"] = data["total"]
            desc_parts = []
            if order_type:
                desc_parts.append(f"loại {ORDER_TYPE_LABELS.get(order_type, order_type)}")
            if status_filter:
                desc_parts.append(
                    f"trạng thái {ORDER_STATUS_LABELS.get(status_filter, status_filter)}"
                )
            desc = f" ({', '.join(desc_parts)})" if desc_parts else ""
            lines = [
                f"Tổng số đơn hàng{desc} {scope}: {_num(data['total'])} đơn."
            ]
            for row in data["orders"][:6]:
                lines.append(
                    f"- Đơn {_text(row.get('order_code'))} tại {_text(row.get('store_name'))}: "
                    f"loại {ORDER_TYPE_LABELS.get(row.get('order_type'), _text(row.get('order_type')))}, "
                    f"trạng thái {ORDER_STATUS_LABELS.get(row.get('status'), _text(row.get('status')))}, "
                    f"tổng tiền {_money(row.get('total_amount'))}, "
                    f"số lượng {_num(row.get('total_quantity'))}, "
                    f"ngày {str(row.get('order_date'))[:19]}."
                )
            blocks.append("ĐƠN HÀNG:\n" + "\n".join(lines))
        except Exception:
            pass

    # --- Du bao nhu cau ----------------------------------------------------
    if "forecasts" in sections and "seasonal" not in sections:
        try:
            data = get_forecasts(db, store_id=store_id, days=days_window, limit=8)
            if data["items"]:
                facts["forecast_date"] = data["forecast_date"]
                lines = [
                    f"Dự báo nhu cầu mới nhất (mô hình {data['model']}, "
                    f"ngày dự báo {data['forecast_date']}, "
                    f"{_num(data['total_pairs'])} cặp sản phẩm - cửa hàng {scope}):"
                ]
                for row in data["items"]:
                    lines.append(
                        f"- {_text(row.get('product_name'))} tại {_text(row.get('store_name'))}: "
                        f"dự báo {_num(row.get('predicted_quantity'))} sản phẩm, "
                        f"đề xuất nhập {_num(row.get('recommended_import_qty'))} sản phẩm."
                    )
                blocks.append("DỰ BÁO NHU CẦU:\n" + "\n".join(lines))
        except Exception:
            pass

    # --- San pham nen nhap / han che theo mua vu --------------------------
    if "seasonal" in sections and not season_ranking_done:
        try:
            target_season = season_code or seasonal.current_season()
            data = get_seasonal(db, store_id=store_id, season=target_season)
            season = data.get("season")
            if season:
                label = season.get("season_name") or SEASON_VN.get(target_season, target_season)
                months = ", ".join(f"tháng {m}" for m in season.get("months", []))
                imports = season.get("import_items", [])[:6]
                avoids = season.get("avoid_items", [])[:6]
                lines = [
                    f"Dự báo theo mùa {label} ({months}) {scope}, dựa trên dữ liệu "
                    f"bán hàng {data.get('data_from')} đến {data.get('data_to')}."
                ]
                if imports:
                    lines.append(
                        "Sản phẩm nên nhập nhiều hơn (chỉ số mùa vụ cao nhất): "
                        + "; ".join(
                            f"{item['product_name']} ({item['seasonal_index']:.4f})"
                            for item in imports
                        )
                        + "."
                    )
                if avoids:
                    lines.append(
                        "Sản phẩm nên hạn chế nhập (chỉ số mùa vụ thấp nhất): "
                        + "; ".join(
                            f"{item['product_name']} ({item['seasonal_index']:.4f})"
                            for item in avoids
                        )
                        + "."
                    )
                lines.append(
                    "Chỉ số 1.000 là mức trung bình; trên 1.000 mạnh hơn trung bình, "
                    "dưới 1.000 yếu hơn. Đây là chỉ số tương đối giữa các sản phẩm trong cùng mùa."
                )
                facts["seasonal_brief"] = (
                    f"Mùa {label}: {len(imports)} mặt hàng nên nhập, "
                    f"{len(avoids)} mặt hàng nên hạn chế."
                )
                blocks.append("DỰ BÁO THEO MÙA VỤ:\n" + "\n".join(lines))
        except Exception:
            pass

    # --- Dieu chuyen hang --------------------------------------------------
    if "transfers" in sections:
        try:
            status_filter = _detect_transfer_status(message) if message else None
            data = get_transfers(
                db, store_id=store_id, status=status_filter, limit=8
            )
            summary_sets = db.call("sp_Transfer_Summary")
            counts = {
                row.get("status"): int(row.get("total") or 0)
                for row in (summary_sets[0] if summary_sets else [])
            }
            totals = (
                summary_sets[1][0]
                if len(summary_sets) > 1 and summary_sets[1]
                else {}
            ) or {}
            facts["transfers_total"] = int(totals.get("total") or 0)
            lines = [
                f"Tổng số yêu cầu điều chuyển hàng: {_num(totals.get('total'))}.",
                "Số lượng theo trạng thái: "
                + ", ".join(
                    f"{label}: {_num(counts.get(code, 0))}"
                    for code, label in TRANSFER_STATUS_LABELS.items()
                )
                + ".",
                f"Số lượng hàng đang trên đường: "
                f"{_num(totals.get('in_transit_quantity'))} sản phẩm.",
            ]
            if data["transfers"]:
                lines.append(
                    f"Danh sách yêu cầu điều chuyển {scope}: "
                    f"tổng {_num(data['total'])} yêu cầu."
                )
                if store_name:
                    lines.append(
                        "Lưu ý: các con số tổng hợp phía trên là toàn hệ thống; "
                        f"còn danh sách dưới đây đã lọc riêng cho {store_name}."
                    )
                for row in data["transfers"]:
                    lines.append(
                        f"- {_text(row.get('transfer_code'))}: "
                        f"{_text(row.get('product_name'))} "
                        f"{_num(row.get('quantity'))} {_text(row.get('unit'), 'sản phẩm')}, "
                        f"từ {_text(row.get('from_store_name'))} đến {_text(row.get('to_store_name'))}, "
                        f"trạng thái {TRANSFER_STATUS_LABELS.get(row.get('status'), _text(row.get('status')))}, "
                        f"ưu tiên {_text(row.get('priority'))}, "
                        f"ngày yêu cầu {str(row.get('requested_at'))[:10]}."
                    )
            else:
                lines.append(f"Không có yêu cầu điều chuyển nào {scope}.")
            blocks.append("ĐIỀU CHUYỂN HÀNG:\n" + "\n".join(lines))
        except Exception:
            pass

    # --- Danh sach cua hang ------------------------------------------------
    if "stores" in sections and message and _match(message, STORE_LIST_KEYWORDS):
        try:
            rows = get_stores(db)
            active = [row for row in rows if row.get("is_active")]
            lines = [
                f"Hệ thống có {_num(len(active))} cửa hàng đang hoạt động "
                f"trên tổng {_num(len(rows))} cửa hàng:"
            ]
            for index, row in enumerate(rows, start=1):
                lines.append(
                    f"{index}. {_text(row.get('store_name'))} "
                    f"({_text(row.get('store_code'))}) — {_text(row.get('address'))}, "
                    f"loại hình {_text(row.get('store_type'))}, "
                    f"SĐT {_text(row.get('phone'))}."
                )
            blocks.append("DANH SÁCH CỬA HÀNG:\n" + "\n".join(lines))
        except Exception:
            pass

    # --- Bang dieu khien ---------------------------------------------------
    if "dashboard" in sections:
        try:
            dash = get_dashboard(db, store_id=store_id)
            overview = dash["overview"]
            summary = dash["alert_summary"]
            lines = [
                f"Tổng quan {scope}: doanh thu {_money(overview.get('total_revenue'))}, "
                f"{_num(overview.get('total_orders'))} đơn hàng, "
                f"{_num(overview.get('total_products'))} sản phẩm, "
                f"{_num(overview.get('total_stores'))} cửa hàng, "
                f"giá trị tồn kho {_money(overview.get('total_inventory_value'))}, "
                f"{_num(overview.get('total_alerts_unread'))} cảnh báo chưa đọc."
            ]
            if dash["months"]:
                lines.append(
                    "Doanh thu các tháng gần nhất: "
                    + "; ".join(
                        f"{str(row.get('period_start'))[:7]}: {_money(row.get('revenue'))}"
                        for row in dash["months"]
                    )
                    + "."
                )
            lines.append(
                f"Cảnh báo {scope}: tổng {_num(summary.get('total'))}, "
                f"chưa đọc {_num(summary.get('unread'))}, "
                f"chưa xử lý {_num(summary.get('unresolved'))}, "
                f"nghiêm trọng chưa đọc {_num(summary.get('critical_unread'))}."
            )
            lines.append(
                f"Số lô sắp hết hạn trong 30 ngày tới {scope}: "
                f"{_num(dash['expiring_lots'])} lô."
            )
            blocks.append("BẢNG ĐIỀU KHIỂN:\n" + "\n".join(lines))
        except Exception:
            pass

    blocks.append(f"Thời gian hệ thống: {datetime.now().strftime('%d/%m/%Y %H:%M')}.")
    return "\n\n".join(blocks), facts


def _fallback_answer(facts: dict[str, Any], offline: bool = True) -> str:
    """
    Cau tra loi tom tat dung du lieu that, khi khong goi duoc Gemini.

    Dung o hai tinh huong: chua cau hinh API key, hoac API loi tam thoi
    (503 qua tai, het quota, mat mang). Truoc day truong hop thu hai tra
    thang HTTP 500 va nguoi dung khong nhan duoc gi.
    """
    if offline:
        parts = [
            "Hệ thống chưa được cấu hình khóa API cho trợ lý AI, nên tôi chỉ tóm "
            "tắt được số liệu có sẵn."
        ]
    else:
        parts = [
            "Dịch vụ AI đang tạm thời không phản hồi, nên tôi xin tóm tắt nhanh "
            "số liệu lấy trực tiếp từ hệ thống."
        ]
    if "total_lots" in facts:
        scope = facts.get("scope") or "trong hệ thống"
        parts.append(f"Hiện tại kho còn {_num(facts['total_lots'])} lô hàng {scope}.")
    if facts.get("expiring_lots"):
        parts.append(
            f"Có {_num(facts['expiring_lots'])} lô sắp hết hạn trong "
            f"{facts.get('expiring_days', 30)} ngày tới cần ưu tiên xử lý."
        )
    if facts.get("open_alerts"):
        parts.append(f"Đang có {_num(facts['open_alerts'])} cảnh báo chưa xử lý.")
    if facts.get("top_products"):
        title = facts.get("ranking_title") or "Bảng xếp hạng sản phẩm bán chạy"
        lines = [f"{title}:"]
        for index, row in enumerate(facts["top_products"], start=1):
            lines.append(
                f"{index}. {row.get('product_name')} — "
                f"{_num(row.get('total_quantity'))} "
                f"{row.get('unit') or 'sản phẩm'} bán ra, "
                f"doanh thu {_money(row.get('total_revenue'))}"
            )
        parts.append("\n".join(lines))
    if facts.get("expiring_products"):
        lines = [
            f"Sản phẩm sắp hết hạn trong {facts.get('expiring_days', 30)} ngày tới:"
        ]
        for index, item in enumerate(facts["expiring_products"], start=1):
            lines.append(
                f"{index}. {item.get('product_name')} — "
                f"{_num(item.get('total_quantity'))} "
                f"{item.get('unit') or 'sản phẩm'}, {item.get('lot_count')} lô"
            )
        parts.append("\n".join(lines))
    if facts.get("transfers_total"):
        parts.append(
            f"Có {_num(facts['transfers_total'])} yêu cầu điều chuyển hàng đang được theo dõi."
        )
    if facts.get("seasonal_brief"):
        parts.append("Về mùa vụ, tôi đã tổng hợp được danh sách mặt hàng nên nhập và nên hạn chế.")
    if facts.get("top_products") or facts.get("expiring_products"):
        # Danh sach xep hang giu nguyen tung dong, khong ghep thanh doan van
        # va khong them cau moi xem chi tiet (tranh lan man).
        return "\n\n".join(parts)
    parts.append("Bạn có thể hỏi tôi về tồn kho, đơn hàng, cảnh báo hoặc dự báo nhu cầu.")
    return " ".join(parts)


def _fast_answer(message: str) -> str | None:
    """
    Tra loi ngay nhung cau khong can du lieu.

    Tra ve None khi cau hoi co lien quan nghiep vu (de di tiep xuong phan
    truy van database).
    """
    if THANKS_PATTERN.search(message):
        return THANKS_ANSWER
    if GREETING_PATTERN.search(message):
        return GREETING_ANSWER
    return None


def _generate_with_timeout(client, model_name: str, prompt: str, timeout: float):
    """
    Goi Gemini trong mot luong rieng va gioi han thoi gian cho.

    `google-genai` khong phai luc nao cung ton trong timeout cua HTTP client,
    nen dat them mot chan o tang ung dung. Het gio thi nem
    `FutureTimeoutError` de phan goi tra cau "he thong dang ban".
    """
    executor = ThreadPoolExecutor(max_workers=1)
    try:
        future = executor.submit(
            client.models.generate_content, model=model_name, contents=prompt
        )
        return future.result(timeout=timeout)
    finally:
        # Khong cho doi luong nen: nguoi dung da cho qua lau roi.
        executor.shutdown(wait=False)


@router.post(
    "",
    response_model=ChatResponse,
    dependencies=[Depends(require_role("owner", "manager", "staff"))],
)
def chat(payload: ChatRequest, db: DbSession = Depends(get_db)) -> ChatResponse:
    message = _fix_typos(payload.message).strip()
    sections = _pick_sections(message)

    # --- Duong nhanh: khong cham database, khong goi Gemini --------------
    if not _is_business_question(message, sections):
        quick = _fast_answer(message)
        return ChatResponse(
            answer=quick or CAPABILITY_ANSWER,
            sources=[{"type": "instant"}],
            model=None,
        )

    try:
        context, facts = _build_context(db, sections, message)
    except PyodbcError as exc:
        raise map_sqlserver_error(exc) from exc

    api_key = settings.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY", "")

    if not api_key:
        return ChatResponse(
            answer=_fallback_answer(facts),
            sources=[{"type": "context", "count": len(context.splitlines())}],
            model=None,
        )

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            SYSTEM_PROMPT
            + "\nDỮ LIỆU HỆ THỐNG (số liệu thật lấy từ cơ sở dữ liệu):\n"
            + context
            + f"\n\nCÂU HỎI CỦA NGƯỜI DÙNG: {message}"
            + "\n\nCÂU TRẢ LỜI (ngắn gọn, đúng trọng tâm; nếu là câu hỏi xếp hạng "
            "thì liệt kê đủ từng mục theo đúng thứ tự trong dữ liệu):"
        )
        model_name = settings.GEMINI_MODEL or "gemini-3.5-flash-lite"

        # Gemini hay tra 503 khi qua tai. Thu lai mot lan truoc khi bo cuoc,
        # vi mot lan loi tam thoi khong nen bien cau tra loi thanh HTTP 500.
        # Ca hai lan thu dung chung mot han 15 giay: neu lan dau treo thi
        # nguoi dung nhan cau "he thong dang ban", khong phai cho them 15 giay.
        deadline = time.monotonic() + GEMINI_TIMEOUT_SECONDS
        response = None
        last_error: Exception | None = None
        for attempt in range(2):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            try:
                response = _generate_with_timeout(
                    client, model_name, prompt, remaining
                )
                last_error = None
                break
            except FutureTimeoutError as exc:
                last_error = exc
                break
            except Exception as exc:  # noqa: BLE001 - thu lai roi moi bao
                last_error = exc
                if attempt == 0 and deadline - time.monotonic() > 1.5:
                    time.sleep(1.5)

        if last_error is not None:
            if isinstance(last_error, FutureTimeoutError):
                return ChatResponse(
                    answer=CHAT_BUSY_ANSWER,
                    sources=[{"type": "timeout"}],
                    model=None,
                )
            raise last_error

        if response is None:
            return ChatResponse(
                answer=CHAT_BUSY_ANSWER,
                sources=[{"type": "timeout"}],
                model=None,
            )

        text = getattr(response, "text", None)
        if not text and hasattr(response, "candidates") and response.candidates:
            try:
                text = response.candidates[0].content.parts[0].text
            except Exception:
                text = None
        if not text:
            text = str(response)
        return ChatResponse(
            answer=text.strip(),
            sources=[
                {
                    "type": "context",
                    "sections": sorted(sections),
                    "count": len(context.splitlines()),
                }
            ],
            model=model_name,
        )
    except Exception as exc:
        # Khong tra 500: nguoi dung van can thong tin. Tra ban tom tat tu
        # du lieu that va ghi ro ly do de nguoi van hanh biet ma kiem tra.
        logger.warning("Gemini call failed: %s", exc)
        return ChatResponse(
            answer=_fallback_answer(facts, offline=False),
            sources=[
                {
                    "type": "context",
                    "sections": sorted(sections),
                    "count": len(context.splitlines()),
                },
                {"type": "fallback", "reason": type(exc).__name__},
            ],
            model="fallback",
        )

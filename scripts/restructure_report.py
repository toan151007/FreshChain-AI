"""Restructure the report chapters into the required five-chapter layout.

The script parses each Markdown part into a heading tree, then rebuilds the
chapters in the order requested by the supervisor:

    Chapter 2: 2.1 Prophet - 2.2 Greedy transfer - 2.3 Technology
    Chapter 3: 3.1 Use Case - 3.2 ERD (11 tables) - 3.3 Client-Server-DB
    Chapter 4: 4.1 Training results - 4.2 Key features - 4.3 Deployment
    Chapter 5: 5.1 RMSE/MAE/MAPE - 5.2 Pros and cons - 5.3 Roadmap

Figure and table captions are renumbered per chapter after the move so that
[Hinh 3.10] stays consistent with its chapter.

Run:  python scripts/restructure_report.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "docs" / "02-bao-cao" / "noi-dung"

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
NUMBER_PREFIX_RE = re.compile(r"^[\d.]+\s*")


class Node:
    def __init__(self, level: int, title: str):
        self.level = level
        self.title = title
        self.body: list[str] = []
        self.children: list[Node] = []


def parse(lines: list[str]) -> Node:
    root = Node(0, "")
    stack = [root]
    for line in lines:
        match = HEADING_RE.match(line)
        if match:
            level = len(match.group(1))
            node = Node(level, match.group(2).strip())
            while stack and stack[-1].level >= level:
                stack.pop()
            stack[-1].children.append(node)
            stack.append(node)
        else:
            stack[-1].body.append(line.rstrip())
    return root


def _find(root: Node, pattern: re.Pattern) -> Node | None:
    for node in root.children:
        if pattern.match(node.title):
            return node
        found = _find(node, pattern)
        if found is not None:
            return found
    return None


def find(root: Node, prefix: str) -> Node:
    """Find a section by its numeric prefix, e.g. '2.1' or '2.1.3'."""
    pattern = re.compile(r"^" + re.escape(prefix) + r"\.\s")
    node = _find(root, pattern)
    if node is None:
        raise KeyError(f"section {prefix!r} not found")
    return node


def clean_body(lines: list[str]) -> list[str]:
    body = [line for line in lines]
    while body and not body[0].strip():
        body.pop(0)
    while body and not body[-1].strip():
        body.pop()
    return body


def emit(node: Node, level: int, title: str, mode: str = "body", extra: list[str] | None = None) -> list[str]:
    """Render one node as heading + body (+ optional demoted children)."""
    out = ["#" * level + " " + title, ""]
    out += clean_body(node.body)
    if extra:
        out += [""] + extra
    if mode == "demote":
        for child in node.children:
            label = NUMBER_PREFIX_RE.sub("", child.title).strip()
            out += ["", f"**{label}.**", ""]
            out += clean_body(child.body)
    out.append("")
    return out


def emit_new(level: int, title: str, body: list[str]) -> list[str]:
    out = ["#" * level + " " + title, ""]
    out += body
    out.append("")
    return out


# ---------------------------------------------------------------------------
# New prose blocks
# ---------------------------------------------------------------------------
CH1_TITLE = "# CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI, CƠ SỞ LÝ THUYẾT CHUỖI CUNG ỨNG VÀ KHẢO SÁT HỆ THỐNG"

CH1_INTRO = [
    "Chương này trình bày bối cảnh của đề tài theo ba lớp. Lớp thứ nhất là bối cảnh kinh doanh: "
    "vì sao chuỗi cửa hàng bán lẻ thực phẩm cần một nền tảng điều phối thông minh. Lớp thứ hai là "
    "cơ sở lý thuyết về chuỗi cung ứng thực phẩm, nguyên tắc FEFO và các nguồn gây hao hụt. Lớp thứ ba "
    "là khảo sát các hệ thống đang có trên thị trường để xác định khoảng trống mà FreshChain AI "
    "hướng tới. Kết quả của chương là danh sách yêu cầu sơ bộ và kiến trúc đề xuất, làm đầu vào cho "
    "phân tích thiết kế ở Chương 3.",
]

CH1_THEORY_INTRO = [
    "Trước khi khảo sát các hệ thống hiện có, cần thống nhất cách hiểu về chuỗi cung ứng thực phẩm và "
    "cách đo hao hụt. Phần này trình bày ba nội dung nền tảng: khái niệm chuỗi cung ứng và các dòng chảy "
    "vật chất – thông tin – tài chính; nguyên tắc FEFO gắn với vòng đời của lô hàng; và bốn nguồn gây "
    "hao hụt cùng cách đo theo ba cấp số lượng – giá trị – tỷ lệ. Đây là cơ sở để thiết kế bảng tồn kho "
    "theo cấp lô và công thức rủi ro ở Chương 3.",
]

CH2_TITLE = "# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ SỬ DỤNG"

CH2_INTRO = [
    "Chương 2 tập trung vào ba trụ cột kỹ thuật của đề tài. Mục 2.1 trình bày mô hình Prophet – mô hình "
    "dự báo nhu cầu chính, bao gồm công thức phân rã, cách xử lý mùa vụ bằng chuỗi Fourier, thành phần "
    "ngày lễ và cách ước lượng tham số. Mục 2.2 trình bày thuật toán ghép cặp tham lam dùng cho điều "
    "chuyển hàng giữa cửa hàng. Mục 2.3 trình bày bộ công nghệ triển khai: FastAPI, SQL Server với "
    "100% Stored Procedure, React – Vite – Tailwind và Gemini API. Các mô hình đối chứng XGBoost và "
    "ARIMA được đặt trong mục 2.1 để thấy rõ Prophet được so sánh với ai và vì sao.",
]

CH2_PROPHET_INTRO = [
    "Mục này đi từ bài toán dự báo nhu cầu đến mô hình cụ thể. Bốn mục đầu trình bày định nghĩa bài "
    "toán, các thành phần của chuỗi thời gian, cách chia tập huấn luyện – kiểm thử và ba độ đo sai số. "
    "Các mục tiếp theo trình bày Prophet: nguồn gốc, công thức phân rã, hàm xu hướng, hàm mùa vụ, "
    "thành phần ngày lễ, ước lượng tham số và ưu nhược điểm. Cuối mục là hai mô hình đối chứng XGBoost "
    "và ARIMA, được trình bày ngắn gọn vì vai trò của chúng là làm nền so sánh.",
]

CH2_GREEDY_INTRO = [
    "Điều chuyển hàng là bài toán thứ hai của hệ thống, độc lập với dự báo nhưng dùng kết quả dự báo làm "
    "đầu vào. Mục này phát biểu bài toán, định nghĩa số ngày phủ hàng, mô tả thuật toán ghép cặp theo "
    "hạng, hàm xếp hạng ưu tiên và độ phức tạp. Cách tiếp cận tham lam được chọn vì dễ giải thích với "
    "người vận hành và đủ tốt với quy mô mười cửa hàng, năm mươi sản phẩm.",
]

CH2_TECH_INTRO = [
    "Bốn nhóm công nghệ dưới đây tương ứng bốn lớp của hệ thống: lớp giao tiếp (FastAPI, JWT), lớp trình "
    "bày (React, Vite, Tailwind), lớp dữ liệu (SQL Server, Stored Procedure) và lớp dịch vụ ngoài "
    "(WebSocket, email, Gemini API). Mỗi công nghệ được trình bày theo cùng một cấu trúc: vai trò trong "
    "hệ thống, lý do chọn và các quyết định kỹ thuật đã chốt trong quá trình phát triển.",
]

CH3_TITLE = "# CHƯƠNG 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG"

CH3_INTRO = [
    "Chương 3 chuyển từ yêu cầu sang thiết kế theo ba bước. Bước thứ nhất là mô hình Use Case: xác định "
    "tác nhân, quyền hạn và đặc tả các use case cốt lõi. Bước thứ hai là thiết kế cơ sở dữ liệu: sơ đồ "
    "thực thể kết hợp, từ điển dữ liệu của đủ mười một bảng, các ràng buộc toàn vẹn và chỉ mục. Bước thứ "
    "ba là kiến trúc hệ thống theo mô hình Client – Server – Database, kèm thiết kế API, dịch vụ xử lý và "
    "giao diện. Cuối chương là các biểu đồ hoạt động và tuần tự mô tả những luồng phức tạp nhất.",
]

CH3_ARCH = [
    "FreshChain AI được tổ chức theo kiến trúc ba lớp cổ điển nhưng có hai điểm khác biệt so với mô hình "
    "ba lớp thông thường. Thứ nhất, toàn bộ thao tác dữ liệu đi qua Stored Procedure, không có ORM và "
    "không có câu SQL nào viết trực tiếp trong router. Thứ hai, lớp dịch vụ ngoài (Gemini API, SMTP) "
    "được cô lập sau các hàm service có hạn thời gian, để lỗi của dịch vụ bên thứ ba không kéo sập "
    "request nghiệp vụ.",
    "",
    "Lớp trình bày là một ứng dụng đơn trang viết bằng React 19, build bằng Vite, tạo kiểu bằng Tailwind. "
    "Trình duyệt chỉ giữ token và trạng thái giao diện; mọi tính toán nghiệp vụ đều nằm ở máy chủ. Khi "
    "chạy phát triển, Vite phục vụ cổng 3000 và chuyển tiếp mọi request `/api` sang cổng 8000, nhờ vậy "
    "không cần cấu hình CORS. Khi build, thư mục `dist` chỉ gồm tệp tĩnh nên có thể phục vụ bằng bất kỳ "
    "web server nào.",
    "",
    "Lớp ứng dụng là FastAPI 0.143 chạy trên Uvicorn. Mỗi request đi qua bốn chốt: kiểm tra kiểu dữ liệu "
    "bằng Pydantic, xác thực JWT, kiểm tra quyền theo bảy cờ trong bảng người dùng, rồi mới vào router. "
    "Router không truy vấn bảng trực tiếp mà gọi `DbSession.call()` để thực thi Stored Procedure. Kết quả "
    "trả về là danh sách result set, mỗi result set là danh sách từ điển theo tên cột; router ánh xạ sang "
    "schema phản hồi và dịch mã lỗi nghiệp vụ sang HTTP tương ứng.",
    "",
    "Lớp dữ liệu là SQL Server 2025 Express với mười một bảng, năm view và chín mươi sáu Stored "
    "Procedure. Kết nối dùng pyodbc với ODBC Driver 18, chế độ `autocommit=True`, lấy kết nối qua "
    "`engine.raw_connection()` thay vì Session của SQLAlchemy. Lý do là procedure tự mở và kết thúc "
    "transaction, còn Session của SQLAlchemy không hỗ trợ `nextset()` để đọc nhiều result set. Cách làm "
    "này giữ được toàn bộ logic nghiệp vụ trong cơ sở dữ liệu, đúng yêu cầu của giảng viên hướng dẫn.",
    "",
    "Ba lớp giao tiếp qua hai giao thức. Trình duyệt và máy chủ nói JSON qua HTTPS, có thể nâng lên "
    "WebSocket cho kênh cảnh báo thời gian thực. Máy chủ và cơ sở dữ liệu nói TDS qua ODBC, tham số hóa "
    "hoàn toàn nên không có nguy cơ chèn SQL. Dịch vụ ngoài gồm Gemini API cho chatbot và tư vấn, SMTP "
    "của Gmail cho email thông tin tài khoản; cả hai đều là best-effort, lỗi không làm hỏng giao dịch "
    "đã ghi.",
    "",
    "> [Hình 3.20] Sơ đồ kiến trúc ba lớp Client – Server – Database của FreshChain AI",
]

CH4_TITLE = "# CHƯƠNG 4. TRIỂN KHAI ỨNG DỤNG HỆ THỐNG"

CH4_INTRO = [
    "Chương 4 trình bày kết quả triển khai thực tế. Mục 4.1 báo cáo kết quả huấn luyện và đánh giá ba mô "
    "hình dự báo, kèm việc triển khai bảng dự báo ba mươi ngày và dự báo theo mùa vụ. Mục 4.2 trình bày "
    "tám nhóm tính năng nổi bật, mỗi nhóm gắn với một quyết định thiết kế và số liệu đo được. Mục 4.3 "
    "trình bày môi trường, cấu trúc mã nguồn và quy trình khởi động. Mục 4.4 là kịch bản trình diễn mười "
    "lăm bước dùng khi bảo vệ đồ án.",
]

CH5_TITLE = "# CHƯƠNG 5. ĐÁNH GIÁ KẾT QUẢ VÀ HƯỚNG PHÁT TRIỂN"

CH5_INTRO = [
    "Chương 5 đánh giá kết quả theo hai trục. Trục thứ nhất là chất lượng mô hình dự báo, đo bằng RMSE, "
    "MAE và MAPE trên tập kiểm thử nội bộ của một trăm cặp sản phẩm – cửa hàng. Trục thứ hai là chất "
    "lượng hệ thống, đo bằng hai trăm mười hai ca kiểm thử chức năng, các phép đo hiệu năng và kiểm thử "
    "giao diện. Từ hai trục này, chương rút ra ưu điểm, nhược điểm, bài học kinh nghiệm và hướng phát "
    "triển tiếp theo.",
]

CH5_METRICS = [
    "### 5.1.1. Ba độ đo và ý nghĩa",
    "",
    "Ba độ đo được dùng thống nhất trong toàn báo cáo là RMSE, MAE và MAPE. RMSE (Root Mean Squared "
    "Error) là căn bậc hai của trung bình bình phương sai số: RMSE = căn bậc hai của (1/n) nhân tổng "
    "bình phương (y_i trừ ŷ_i). Vì bình phương trước khi lấy trung bình, RMSE phạt nặng những ngày dự "
    "báo lệch xa; chỉ số này phù hợp khi chi phí của một lần hết hàng cao hơn nhiều lần chi phí của vài "
    "lần dự báo thấp.",
    "",
    "MAE (Mean Absolute Error) là trung bình trị tuyệt đối sai số: MAE = (1/n) nhân tổng |y_i trừ ŷ_i|. "
    "MAE cùng đơn vị với dữ liệu nên dễ diễn giải: MAE bằng 7,94 nghĩa là trung bình mỗi ngày dự báo "
    "lệch 7,94 đơn vị. MAE ít bị chi phối bởi ngoại lai hơn RMSE, nhờ vậy hai chỉ số bổ sung cho nhau.",
    "",
    "MAPE (Mean Absolute Percentage Error) là trung bình tỷ lệ sai số tuyệt đối: MAPE = (100/n) nhân "
    "tổng |(y_i trừ ŷ_i) chia y_i|. MAPE không phụ thuộc đơn vị nên so sánh được giữa sản phẩm bán nghìn "
    "đơn vị mỗi ngày và sản phẩm bán vài chục đơn vị. Nhược điểm là không xác định khi y_i bằng 0 và bị "
    "phóng đại khi y_i rất nhỏ. Bộ dữ liệu Walmart đã được kiểm tra có 0 ngày bán bằng 0, nên MAPE tính "
    "được an toàn.",
    "",
    "Ngoài ba độ đo, đề tài còn dùng số cặp thắng. Với mỗi cặp sản phẩm – cửa hàng, so sánh RMSE của ba "
    "mô hình và ghi nhận mô hình nào thấp nhất. Chỉ số này bổ sung cho trung bình, vì một mô hình có thể "
    "có trung bình tốt nhưng thua ở nhiều cặp do một vài cặp sai số rất thấp kéo trung bình xuống.",
    "",
    "### 5.1.2. Quy trình chia tập và chống rò rỉ dữ liệu",
    "",
    "Dữ liệu huấn luyện gồm năm năm 2013–2017 theo lịch gốc, tương đương 2022–2026 sau khi dời lịch, với "
    "912.999 dòng bán hàng, 1.826 ngày và 100 cặp sản phẩm – cửa hàng. Tập dữ liệu được chia theo mốc "
    "ngày 01/10/2017 (tương đương 01/10/2026): 1.734 ngày đầu dùng để huấn luyện, 92 ngày cuối dùng để "
    "kiểm thử. Cách chia theo mốc thời gian phản ánh đúng tình huống thực tế là dự báo tương lai từ quá "
    "khứ, đồng thời đặt tập kiểm thử vào quý bốn – giai đoạn có mùa vụ lễ hội mạnh nhất.",
    "",
    "Ba nguyên tắc chống rò rỉ dữ liệu được áp dụng. Thứ nhất, tham số mô hình chỉ được chọn trên "
    "validation, không chọn trên test. Thứ hai, chuỗi thời gian được tái lập chỉ mục về đủ 1.826 ngày "
    "trước khi tạo đặc trưng trễ, để các hàm lag và trung bình động không lệch ngày. Thứ ba, mọi phép "
    "chuẩn hóa và tạo đặc trưng đều tính từ tập huấn luyện rồi áp dụng cho tập kiểm thử, không tính lại "
    "trên toàn bộ dữ liệu.",
    "",
    "### 5.1.3. Kết quả đánh giá ba mô hình",
    "",
    "Bảng dưới đây tổng hợp kết quả trên 100 cặp. Mỗi ô là trung bình của 100 giá trị RMSE, MAE và MAPE "
    "tương ứng; cột cuối là số cặp mà mô hình có RMSE thấp nhất.",
    "",
    "| Mô hình | RMSE | MAE | MAPE | Số cặp thắng |",
    "|---------|------|-----|------|--------------|",
    "| Prophet | 9,97 | 7,94 | 10,43% | 97/100 |",
    "| XGBoost | 10,98 | 8,77 | 11,69% | 3/100 |",
    "| ARIMA | 20,20 | 16,44 | 23,77% | 0/100 |",
    "",
    "Bảng 5.1. Kết quả đánh giá ba mô hình dự báo trên 100 cặp sản phẩm – cửa hàng",
    "",
    "> [Hình 5.1] Biểu đồ so sánh RMSE của ba mô hình dự báo",
    "",
    "### 5.1.4. Diễn giải kết quả và giới hạn kiểm chứng",
    "",
    "Prophet đạt RMSE 9,97 và thắng 97 trong 100 cặp, thấp hơn XGBoost 9,2% RMSE và thấp hơn ARIMA "
    "50,6%. Khoảng cách giữa Prophet và XGBoost không lớn: 59 cặp có chênh lệch dưới 1,0 RMSE, và ba "
    "cặp XGBoost thắng là (45,2), (13,7), (28,4). Kết quả này đảo ngược kỳ vọng ban đầu ở Chương 2 khi "
    "dự kiến XGBoost là mô hình chính. Nguyên nhân nằm ở cơ chế dự báo: XGBoost dùng đặc trưng trễ nên "
    "khi dự báo ba mươi ngày phải chạy đệ quy, sai số của ngày trước trở thành đầu vào của ngày sau và "
    "tích lũy dần; Prophet mô hình hóa trực tiếp hàm của thời gian nên không có tích lũy kiểu đó. Đây là "
    "kết quả thực nghiệm, được trình bày trung thực thay vì sửa lại giả định ở Chương 2.",
    "",
    "Cần phân biệt hai loại con số. RMSE 9,97, MAE 7,94 và MAPE 10,43% là kết quả trên tập kiểm thử nội "
    "bộ của mô hình, tức là mô hình được đo trên giai đoạn đã biết trước khi huấn luyện. Đây không phải "
    "kiểm chứng ngoài mẫu trên dữ liệu tương lai. Endpoint so sánh dự báo với thực tế hiện trả về MAPE "
    "rỗng kèm thông báo, vì bảng dự báo phủ 21/11–20/12/2026 còn dữ liệu bán hàng kết thúc ngày "
    "20/11/2026; hai khoảng chỉ giao nhau đúng một ngày nên chưa đủ để đo. Khi có dữ liệu bán hàng của "
    "tháng 12/2026, endpoint này sẽ trả về MAPE thật mà không cần sửa mã nguồn.",
]

CH5_METRICS_TITLE = "5.1. Phương pháp đánh giá mô hình dự báo"


def chapter_one(ch1: Node, ch2: Node) -> str:
    lines = [CH1_TITLE, ""] + CH1_INTRO + [""]
    lines += emit(find(ch1, "1.1"), 2, find(ch1, "1.1").title, "body")
    for prefix, title in [
        ("1.1.1", "1.1.1. Đặc thù của chuỗi cung ứng hàng tươi sống"),
        ("1.1.2", "1.1.2. Tình hình ứng dụng công nghệ trong nước"),
        ("1.1.3", "1.1.3. Tình hình ứng dụng công nghệ ngoài nước"),
        ("1.1.4", "1.1.4. Hệ quả của quản lý thủ công"),
    ]:
        lines += emit(find(ch1, prefix), 3, title)

    # Move the supply-chain theory of the old chapter 2 into chapter 1.
    lines += ["## 1.2. Cơ sở lý thuyết về chuỗi cung ứng thực phẩm và hao hụt", ""]
    lines += CH1_THEORY_INTRO + [""]
    for prefix, title in [
        ("2.1.1", "1.2.1. Khái niệm chuỗi cung ứng và dòng chảy vật chất"),
        ("2.1.2", "1.2.2. Nguyên tắc FEFO và vòng đời của lô hàng"),
        ("2.1.3", "1.2.3. Các nguồn gây hao hụt và cách đo"),
    ]:
        lines += emit(find(ch2, prefix), 3, title)

    lines += emit(find(ch1, "1.2"), 2, "1.3. Khảo sát các hệ thống liên quan", "body")
    for prefix, title in [
        ("1.2.1", "1.3.1. Nhóm hệ thống hoạch định nguồn lực doanh nghiệp"),
        ("1.2.2", "1.3.2. Nhóm nền tảng quản trị nội bộ trong nước"),
        ("1.2.3", "1.3.3. Nhóm công cụ phổ thông"),
        ("1.2.4", "1.3.4. Bảng đối chiếu các nhóm giải pháp"),
    ]:
        lines += emit(find(ch1, prefix), 3, title)

    lines += emit(find(ch1, "1.3"), 2, "1.4. Phân tích ưu và nhược điểm của các hệ thống hiện có", "body")
    for prefix, title in [
        ("1.3.1", "1.4.1. Ưu điểm"),
        ("1.3.2", "1.4.2. Khuyết điểm"),
        ("1.3.3", "1.4.3. Tổng hợp khoảng trống"),
    ]:
        lines += emit(find(ch1, prefix), 3, title)

    lines += emit(find(ch1, "1.4"), 2, "1.5. Đề xuất giải pháp và kết luận", "body")
    for prefix, title in [
        ("1.4.1", "1.5.1. Kiến trúc đề xuất"),
        ("1.4.2", "1.5.2. Luồng nghiệp vụ khép kín"),
        ("1.4.3", "1.5.3. Kết luận chương"),
    ]:
        lines += emit(find(ch1, prefix), 3, title)
    return "\n".join(lines).strip() + "\n"


def chapter_two(ch2: Node) -> str:
    lines = [CH2_TITLE, ""] + CH2_INTRO + [""]
    lines += ["## 2.1. Mô hình dự báo nhu cầu Prophet", ""] + CH2_PROPHET_INTRO + [""]
    prophet_map = [
        ("2.2.1", "2.1.1. Bài toán dự báo nhu cầu và ký hiệu"),
        ("2.2.2", "2.1.2. Các thành phần của chuỗi thời gian"),
        ("2.2.3", "2.1.3. Chia tập huấn luyện và kiểm thử"),
        ("2.2.4", "2.1.4. Các độ đo sai số"),
        ("2.3.1", "2.1.5. Nguồn gốc và triết lý thiết kế của Prophet"),
        ("2.3.2", "2.1.6. Công thức phân rã"),
        ("2.3.3", "2.1.7. Hàm xu hướng và điểm thay đổi"),
        ("2.3.4", "2.1.8. Hàm mùa vụ và chuỗi Fourier"),
        ("2.3.5", "2.1.9. Thành phần ngày lễ"),
        ("2.3.6", "2.1.10. Ước lượng tham số và khoảng tin cậy"),
        ("2.3.7", "2.1.11. Ưu điểm và nhược điểm của Prophet"),
    ]
    for prefix, title in prophet_map:
        lines += emit(find(ch2, prefix), 3, title)
    lines += emit(find(ch2, "2.4"), 3, "2.1.12. Mô hình đối chứng XGBoost", "demote")
    lines += emit(find(ch2, "2.5"), 3, "2.1.13. Mô hình đối chứng ARIMA", "demote")

    lines += ["## 2.2. Thuật toán ghép cặp tham lam trong điều chuyển hàng", ""]
    lines += CH2_GREEDY_INTRO + [""]
    for prefix, title in [
        ("2.6.1", "2.2.1. Phát biểu bài toán"),
        ("2.6.2", "2.2.2. Số ngày phủ hàng"),
        ("2.6.3", "2.2.3. Ghép cặp theo hạng"),
        ("2.6.4", "2.2.4. Hàm xếp hạng ưu tiên"),
        ("2.6.5", "2.2.5. Độ phức tạp và khả năng mở rộng"),
    ]:
        lines += emit(find(ch2, prefix), 3, title)

    lines += ["## 2.3. Công nghệ triển khai", ""] + CH2_TECH_INTRO + [""]
    for prefix, title in [
        ("2.8.1", "2.3.1. FastAPI và xác thực JWT"),
        ("2.8.2", "2.3.2. React, Vite và Tailwind"),
        ("2.8.3", "2.3.3. SQL Server và Stored Procedure"),
        ("2.8.4", "2.3.4. WebSocket và email"),
    ]:
        lines += emit(find(ch2, prefix), 3, title)
    lines += emit(find(ch2, "2.7"), 3, "2.3.5. Mô hình ngôn ngữ lớn và Gemini API", "demote")

    lines += emit(find(ch2, "2.9"), 2, "2.4. Tổng kết chương")
    return "\n".join(lines).strip() + "\n"


def chapter_three(ch3: Node, ch3b: Node) -> str:
    lines = [CH3_TITLE, ""] + CH3_INTRO + [""]
    lines += ["## 3.1. Mô hình Use Case", ""]
    lines += [
        "Mục này xác định tác nhân, quyền hạn và đặc tả các use case cốt lõi. Yêu cầu chức năng và phi "
        "chức năng được trình bày trước để làm căn cứ; sau đó là ma trận quyền theo vai trò, năm biểu đồ "
        "use case và bảng đặc tả sáu use case quan trọng nhất.",
        "",
    ]
    for prefix, title in [
        ("3.1.1", "3.1.1. Yêu cầu chức năng"),
        ("3.1.2", "3.1.2. Yêu cầu phi chức năng"),
        ("3.1.3", "3.1.3. Tác nhân và ma trận quyền"),
    ]:
        lines += emit(find(ch3, prefix), 3, title)
    for prefix, title in [
        ("3.2.1", "3.1.4. Biểu đồ Use Case tổng quát"),
        ("3.2.2", "3.1.5. Biểu đồ Use Case cho vai trò Chủ sở hữu"),
        ("3.2.3", "3.1.6. Biểu đồ Use Case cho vai trò Quản lý"),
        ("3.2.4", "3.1.7. Biểu đồ Use Case cho vai trò Nhân viên"),
        ("3.2.5", "3.1.8. Biểu đồ Use Case cho Chatbot"),
        ("3.2.6", "3.1.9. Đặc tả các Use Case cốt lõi"),
    ]:
        lines += emit(find(ch3, prefix), 3, title)

    lines += ["## 3.2. Thiết kế cơ sở dữ liệu", ""]
    lines += [
        "Cơ sở dữ liệu gồm mười một bảng, được thiết kế để vừa đủ cho nghiệp vụ hiện tại vừa mở rộng "
        "được. Mục này trình bày sơ đồ thực thể kết hợp, từ điển dữ liệu của từng bảng với đầy đủ thuộc "
        "tính, kiểu dữ liệu và ràng buộc, sau đó là các quy tắc chuẩn hóa, ràng buộc toàn vẹn và view dùng "
        "chung. Đây là phần dài nhất của chương vì mỗi bảng đều có lý do thiết kế riêng cần giải thích.",
        "",
    ]
    table_map = [
        ("3.4.1", "3.2.1. Mô hình thực thể kết hợp"),
        ("3.4.2", "3.2.2. Từ điển dữ liệu bảng Người dùng (users)"),
        ("3.4.3", "3.2.3. Từ điển dữ liệu bảng Cửa hàng (stores) và Nhóm hàng (categories)"),
        ("3.4.4", "3.2.4. Từ điển dữ liệu bảng Sản phẩm (products)"),
        ("3.4.5", "3.2.5. Từ điển dữ liệu bảng Tồn kho (inventory)"),
        ("3.4.6", "3.2.6. Từ điển dữ liệu bảng Giao dịch kho (inventory_transactions)"),
        ("3.4.7", "3.2.7. Từ điển dữ liệu bảng Đơn hàng (orders) và Dòng hàng (order_items)"),
        ("3.4.8", "3.2.8. Từ điển dữ liệu bảng Dự báo (forecasts)"),
        ("3.4.9", "3.2.9. Từ điển dữ liệu bảng Cảnh báo (alerts)"),
        ("3.4.10", "3.2.10. Từ điển dữ liệu bảng Yêu cầu điều chuyển (transfer_requests)"),
        ("3.4.11", "3.2.11. Chuẩn hóa dữ liệu"),
        ("3.4.12", "3.2.12. Ràng buộc toàn vẹn và chỉ mục"),
        ("3.4.13", "3.2.13. View và công thức dùng chung"),
    ]
    for prefix, title in table_map:
        lines += emit(find(ch3b, prefix), 3, title)

    lines += ["## 3.3. Kiến trúc hệ thống Client – Server – Database", ""]
    lines += ["### 3.3.1. Kiến trúc ba lớp và luồng xử lý một request", ""]
    lines += CH3_ARCH + [""]
    lines += emit(find(ch3b, "3.5"), 3, "3.3.2. Giao tiếp Client – Server: thiết kế API", "demote")
    lines += emit(find(ch3b, "3.6"), 3, "3.3.3. Xử lý phía máy chủ: thuật toán và dịch vụ", "demote")
    lines += emit(find(ch3b, "3.7"), 3, "3.3.4. Lớp trình bày: thiết kế giao diện", "demote")

    lines += ["## 3.4. Biểu đồ hoạt động và biểu đồ tuần tự", ""]
    lines += [
        "Bốn luồng dưới đây được chọn vì chúng bao phủ những tình huống khó nhất: một luồng có phê duyệt "
        "nhiều bước, một luồng xác thực, một luồng gọi song song nhiều API và một luồng gọi dịch vụ ngoài "
        "có giới hạn thời gian. Mỗi luồng được mô tả bằng lời trước, sau đó là biểu đồ.",
        "",
    ]
    for prefix, title in [
        ("3.3.1", "3.4.1. Luồng điều chuyển năm bước"),
        ("3.3.2", "3.4.2. Biểu đồ tuần tự đăng nhập"),
        ("3.3.3", "3.4.3. Biểu đồ tuần tự xem báo cáo hao hụt"),
        ("3.3.4", "3.4.4. Biểu đồ tuần tự chatbot"),
    ]:
        lines += emit(find(ch3, prefix), 3, title)

    lines += emit(find(ch3b, "3.8"), 2, "3.5. Tổng kết chương")
    return "\n".join(lines).strip() + "\n"


def chapter_four(ch4: Node) -> str:
    lines = [CH4_TITLE, ""] + CH4_INTRO + [""]
    lines += emit(find(ch4, "4.4"), 2, "4.1. Kết quả huấn luyện, dự báo và triển khai mô hình", "body")
    for prefix, title in [
        ("4.4.1", "4.1.1. Pipeline huấn luyện"),
        ("4.4.2", "4.1.2. Kết quả đánh giá ba mô hình"),
        ("4.4.3", "4.1.3. Triển khai bảng dự báo"),
        ("4.4.4", "4.1.4. Dự báo theo mùa vụ"),
    ]:
        lines += emit(find(ch4, prefix), 3, title)

    lines += ["## 4.2. Các tính năng nổi bật của hệ thống", ""]
    lines += [
        "Tám nhóm tính năng dưới đây là phần thể hiện rõ nhất giá trị của hệ thống. Mỗi nhóm được trình "
        "bày theo cùng một khung: vấn đề nghiệp vụ, cách giải quyết, quyết định kỹ thuật và số liệu đo "
        "được trên dữ liệu thật. Các số liệu này lấy từ lần chạy kiểm thử ngày 06–07/12/2026.",
        "",
    ]
    features = [
        ("4.5", "4.2.1. Điều chuyển hàng thông minh với quy trình năm bước"),
        ("4.11", "4.2.2. Gợi ý điều chuyển có thẻ nhãn và tiêu chí tốc độ bán"),
        ("4.6", "4.2.3. Báo cáo rủi ro hao hụt và xuất tệp Excel, PDF, CSV"),
        ("4.7", "4.2.4. Quản lý người dùng, phân quyền kế thừa và email thông báo"),
        ("4.8", "4.2.5. Chatbot tối ưu tốc độ và thông báo thời gian thực"),
        ("4.9", "4.2.6. Bộ lọc cửa hàng đồng bộ trên toàn hệ thống"),
        ("4.10", "4.2.7. Tạo đơn hàng từ tệp Excel và CSV"),
        ("4.12", "4.2.8. Chuẩn hóa định dạng tiền tệ và số liệu"),
    ]
    for prefix, title in features:
        lines += emit(find(ch4, prefix), 3, title, "demote")

    lines += ["## 4.3. Triển khai hệ thống", ""]
    lines += [
        "Phần này mô tả môi trường chạy, cấu trúc mã nguồn, cách nạp dữ liệu và cách khởi động hai máy "
        "chủ. Nội dung được viết theo trình tự một người clone kho mã nguồn sẽ làm, để có thể dùng như "
        "hướng dẫn cài đặt.",
        "",
    ]
    lines += emit(find(ch4, "4.1"), 3, "4.3.1. Môi trường triển khai và cấu trúc mã nguồn", "demote")
    lines += emit(find(ch4, "4.2"), 3, "4.3.2. Triển khai cơ sở dữ liệu", "demote")
    lines += emit(find(ch4, "4.3"), 3, "4.3.3. Triển khai máy chủ và API", "demote")

    lines += emit(find(ch4, "4.13"), 2, "4.4. Kịch bản trình diễn")
    lines += emit(find(ch4, "4.14"), 2, "4.5. Tổng kết chương")
    return "\n".join(lines).strip() + "\n"


def chapter_five(ch5: Node, tail: str) -> str:
    lines = [CH5_TITLE, ""] + CH5_INTRO + [""]
    lines += ["## " + CH5_METRICS_TITLE, ""]
    lines += [
        "Đánh giá mô hình dự báo cần ba yếu tố: độ đo phù hợp, cách chia tập trung thực và cách diễn giải "
        "không phóng đại. Mục này trình bày ba độ đo, quy trình chia tập, kết quả thật của ba mô hình và "
        "giới hạn của phép đo.",
        "",
    ]
    lines += CH5_METRICS + [""]

    lines += ["## 5.2. Đánh giá hệ thống", ""]
    lines += [
        "Song song với chất lượng mô hình, chất lượng hệ thống được đánh giá bằng kiểm thử chức năng, đo "
        "hiệu năng và kiểm thử giao diện. Mục này tổng hợp hai trăm mười hai ca kiểm thử, các phép đo thời "
        "gian phản hồi, rồi rút ra ưu điểm, nhược điểm và bài học.",
        "",
    ]
    lines += emit(find(ch5, "5.1"), 3, "5.2.1. Chiến lược kiểm thử", "demote")
    for prefix, title in [
        ("5.2.1", "5.2.2. Kết quả kiểm thử theo nhóm chức năng"),
        ("5.2.2", "5.2.3. Một số ca kiểm thử tiêu biểu"),
        ("5.2.3", "5.2.4. Kết quả đo hiệu năng"),
        ("5.2.4", "5.2.5. Kiểm thử giao diện"),
        ("5.3.1", "5.2.6. Mức độ hoàn thành mục tiêu"),
        ("5.3.2", "5.2.7. Ưu điểm của hệ thống"),
    ]:
        lines += emit(find(ch5, prefix), 3, title)
    lines += emit(find(ch5, "5.4"), 3, "5.2.8. Nhược điểm và hạn chế", "demote")
    lines += emit(find(ch5, "5.3.3"), 3, "5.2.9. Bài học kinh nghiệm")

    lines += emit(find(ch5, "5.5"), 2, "5.3. Hướng phát triển", "demote")
    lines += emit(find(ch5, "5.6"), 2, "5.4. Kết luận")

    # Keep the reference list and the appendices untouched.
    return "\n".join(lines).strip() + "\n\n" + tail.strip() + "\n"


def renumber(text: str, chapter: str) -> str:
    """Renumber figure markers and table captions sequentially per chapter."""
    counter = {"Hình": 0, "Bảng": 0}

    def figure_repl(match: re.Match) -> str:
        counter["Hình"] += 1
        return f"[Hình {chapter}.{counter['Hình']}]"

    text = re.sub(r"\[Hình\s+\d+\.\d+\]", figure_repl, text)

    def table_repl(match: re.Match) -> str:
        counter["Bảng"] += 1
        return f"Bảng {chapter}.{counter['Bảng']}."

    text = re.sub(r"^Bảng \d+\.\d+\.", table_repl, text, flags=re.M)
    return text


def main() -> int:
    ch1 = parse((DIR / "01-chuong-1.md").read_text(encoding="utf-8").splitlines())
    ch2 = parse((DIR / "02-chuong-2.md").read_text(encoding="utf-8").splitlines())
    ch3 = parse((DIR / "03-chuong-3.md").read_text(encoding="utf-8").splitlines())
    ch3b = parse((DIR / "03b-chuong-3.md").read_text(encoding="utf-8").splitlines())
    ch4 = parse((DIR / "04-chuong-4.md").read_text(encoding="utf-8").splitlines())
    ch5_text = (DIR / "05-chuong-5.md").read_text(encoding="utf-8")
    ch5 = parse(ch5_text.splitlines())
    tail_marker = "# TÀI LIỆU THAM KHẢO"
    tail = ch5_text[ch5_text.index(tail_marker):] if tail_marker in ch5_text else ""

    outputs = {
        "01-chuong-1.md": (chapter_one(ch1, ch2), "1"),
        "02-chuong-2.md": (chapter_two(ch2), "2"),
        "03-chuong-3.md": (chapter_three(ch3, ch3b), "3"),
        "04-chuong-4.md": (chapter_four(ch4), "4"),
        "05-chuong-5.md": (chapter_five(ch5, tail), "5"),
    }

    for name, (text, chapter) in outputs.items():
        text = renumber(text, chapter)
        (DIR / name).write_text(text + "\n", encoding="utf-8")
        print(f"wrote {name}: {len(text):,} chars")

    # The database part is merged into chapter 3; keep a stub so the loader does
    # not render duplicate sections.
    (DIR / "03b-chuong-3.md").write_text(
        "<!-- Noi dung da gop vao 03-chuong-3.md (muc 3.2). File giu lai de tham khao. -->\n",
        encoding="utf-8",
    )
    print("wrote 03b-chuong-3.md: stub")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

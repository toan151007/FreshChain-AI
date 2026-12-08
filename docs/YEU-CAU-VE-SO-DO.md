# YÊU CẦU VẼ SƠ ĐỒ — FRESHCHAIN AI (HÌNH 3.1 → 3.14)

> **Tài liệu này là một prompt hoàn chỉnh dành cho một AI khác** (ChatGPT, Claude,
> Gemini, …) để vẽ lại 14 sơ đồ trong Chương 3 của báo cáo tốt nghiệp. Hãy đọc hết
> tài liệu trước khi trả lời, và tuân thủ tuyệt đối các ràng buộc ở mục 3.

---

## 1. Vai trò của bạn

Bạn là **chuyên gia thiết kế sơ đồ UML và đặc tả hệ thống**. Nhiệm vụ của bạn là
sinh ra **14 sơ đồ bằng mã Mermaid**, mỗi sơ đồ nằm trong một khối mã riêng,
đúng thứ tự Hình 3.1 → Hình 3.14, phục vụ in ấn trong báo cáo Word khổ A4.

Bạn **không cần** viết lại văn bản của báo cáo. Bạn chỉ trả về: tiêu đề hình, khối mã
Mermaid, và 1–2 câu mô tả thay thế (alt text). Không thêm lời dẫn dài dòng.

---

## 2. Bối cảnh dự án

### 2.1. Tên và mục tiêu

**FreshChain AI** — hệ thống quản trị chuỗi cung ứng chống lãng phí cho chuỗi cửa hàng
bán lẻ / F&B. Hệ thống dự báo nhu cầu, phát hiện hàng sắp hết hạn, gợi ý điều chuyển
hàng giữa các cửa hàng và trả lời câu hỏi kho bằng chatbot. Đồ án tốt nghiệp, giao diện
và tài liệu bằng **tiếng Việt**.

### 2.2. Công nghệ (bắt buộc ghi đúng trong sơ đồ)

| Lớp | Công nghệ thật của dự án |
|-----|--------------------------|
| Client | **React 19 + Vite + Tailwind CSS 3.4**, React Router 7, Axios, Recharts, WebSocket |
| API | **Python FastAPI**, Pydantic v2, JWT (access 30 phút / refresh 7 ngày), bcrypt, `fastapi-mail`, Google Gemini |
| Truy cập dữ liệu | **pyodbc + ODBC Driver 18**, `autocommit=True`, 100% gọi **Stored Procedure** (`EXEC dbo.sp_...`) |
| Database | **Microsoft SQL Server 2025 Express**, instance `LAPTOP-I39E3UT2\SQLEXPRESS`, database `spoilage_predictor` |

**Quy mô dữ liệu thật:** 11 bảng · 5 view (`v_daily_sales`, `v_low_stock`,
`v_expiring_inventory`, `v_product_stock_summary`, `v_spoilage_risk`) · **96 Stored
Procedure** · 22 migration. Dữ liệu demo: 17.850 đơn, 892.499 dòng hàng, 3.000 dòng
dự báo, 275 cảnh báo.

### 2.3. Bốn tác nhân (dùng đúng tên này)

| Mã | Tên hiển thị | Vai trò thật (`users.role`) | Quyền chính |
|----|--------------|-----------------------------|-------------|
| `OWNER` | **Chủ sở hữu** | `owner` | Toàn quyền, quản lý người dùng, phân quyền, cấu hình hệ thống |
| `MANAGER` | **Quản lý** | `manager` | Quản lý danh mục, duyệt điều chuyển, xem/xuất báo cáo |
| `STAFF` | **Nhân viên** | `staff` | Nhập/xuất kho, tạo đơn, gửi – giao – nhận điều chuyển, xử lý cảnh báo |
| `BOT` | **Chatbot AI** | — (tác nhân hệ thống) | Trả lời câu hỏi tồn kho, cảnh báo, dự báo, điều chuyển |

Hệ thống có **7 cờ quyền** gắn với vai trò (manager/staff kế thừa theo vai trò):
`can_edit_product`, `can_delete_product`, `can_view_report`, `can_manage_inventory`,
`can_manage_order`, `can_manage_transfer`, `can_manage_user` (chỉ owner dùng được
endpoint `/users`).

### 2.4. Luồng điều chuyển hàng — 5 bước (dùng cho Hình 3.10 và 3.11)

Trạng thái lưu trong `transfer_requests.status`:

| Bước | Mã trạng thái | Nhãn tiếng Việt | Ai thao tác |
|------|---------------|-----------------|-------------|
| 1 | `proposed` | Đề xuất | Nhân viên tạo yêu cầu |
| 2 | `pending` | Chờ duyệt | Nhân viên gửi duyệt |
| 3 | `approved` | Đã duyệt | Quản lý/Chủ sở hữu duyệt |
| 4 | `in_transit` | Đang chuyển | Nhân viên xác nhận giao (trừ kho nguồn theo FEFO) |
| 5 | `received` | Đã nhận | Nhân viên xác nhận nhận (cộng kho đích) |

Nhánh phụ: `rejected` (Từ chối — chỉ manager/owner) và `cancelled` (Đã huỷ — người
tạo hoặc quản lý). Mỗi lần hoàn tất sinh **2 dòng** `inventory_transactions`
(`reference_type = 'transfer'`, cùng `reference_id`, khác `store_id`).

---

## 3. YÊU CẦU CHUNG (BẮT BUỘC TUÂN THỦ)

1. **Chỉ dùng mã Mermaid** (Mermaid v10+), không dùng ảnh, không dùng HTML/CSS ngoài
   khối Mermaid.
2. **Chỉ dùng SQL Server.** Tuyệt đối không nhắc tới bất kỳ hệ quản trị CSDL nào khác
   ngoài SQL Server. Không nhắc tới các hệ cache/key-value ngoài phạm vi dự án. Nếu
   cần kiểm tra, danh sách từ khoá cấm nằm trong `scripts/scan_db_residue.py`.
3. **Mọi nhãn CSDL phải là đúng chuỗi `SQL Server`** (không viết tắt, không ghi
   "Database" trơ trong sequence diagram — xem mục 5.12–5.14).
4. **Nền trắng** `#FFFFFF`, chữ tối `#0F172A`, viền `#2A5AAA`, nhấn `#3B7BDB`.
   Màu cảnh báo: đỏ `#DC2626`, vàng `#D97706`, xanh lá `#16A34A`, tím `#7C3AED`.
   Không dùng nền tối, không dùng gradient.
5. **Ngôn ngữ:** toàn bộ nhãn bằng **tiếng Việt có dấu**; giữ nguyên tên kỹ thuật
   (FastAPI, React, SQL Server, JWT, FEFO, Prophet, XGBoost, ARIMA) và tên bảng/cột.
6. **Một hình = một khối mã Mermaid độc lập**, tự render được trên mermaid.live.
7. **Kích thước mục tiêu:** 1600 × 1000 px (tỉ lệ 16:10) cho sơ đồ; wireframe
   1600 × 1100 px. Sơ đồ sẽ được chèn vào Word với bề rộng **14 cm**, nên chữ phải
   đủ lớn: tối thiểu 12 px khi render ở bề rộng 1600 px.
8. **Độ phức tạp:** tối đa ~35 node/hình. Nếu vượt, gộp node lá thay vì nhồi chữ nhỏ.
9. **Không bịa dữ liệu:** không thêm bảng, view, procedure, endpoint, màn hình không
   có trong tài liệu này.
10. **Cú pháp an toàn:** mọi nhãn có dấu ngoặc, dấu hai chấm, dấu phẩy phải đặt trong
    `["..."]` hoặc `'...'`; xuống dòng dùng `<br/>`; không dùng ký tự `<` `>` trong nhãn.
11. **Câu chú thích trong sơ đồ** không quá 12 từ; giải thích dài để ở alt text.
12. Không đánh số lại hình, không đổi tiêu đề hình. Dùng đúng tiêu đề ở mục 5.

---

## 4. Định dạng câu trả lời

Với mỗi hình, trả về đúng cấu trúc sau:

````markdown
### Hình 3.x — <tiêu đề đúng như mục 5>

```mermaid
...mã Mermaid...
```

**Alt text:** 1–2 câu mô tả sơ đồ thể hiện điều gì.
````

Sau 14 hình, thêm mục **"Tự kiểm"** nêu rõ đã đạt checklist ở mục 6.

---

## 5. CHI TIẾT 14 SƠ ĐỒ

### 5.1. Hình 3.1 — Biểu đồ Use Case tổng quát của hệ thống FreshChain AI

- **Loại:** Use Case tổng quát (Mermaid không có hình use case chuẩn → dùng
  `flowchart LR` + `subgraph` làm ranh giới hệ thống, actor là node hình thoi/stadium).
- **Tác nhân:** 4 — `STAFF` (trái), `MANAGER` (phải), `OWNER` (phải, trên manager),
  `BOT` (dưới, nét đứt).
- **Ranh giới:** subgraph tên **"FreshChain AI"**.
- **Use case bắt buộc trong ranh giới (13–15 node):**
  1. Đăng nhập / Đăng xuất
  2. Xem bảng điều khiển
  3. Tra cứu sản phẩm
  4. Quản lý kho hàng
  5. Tạo đơn hàng
  6. Tạo đơn hàng từ Excel
  7. Điều chuyển hàng
  8. Duyệt yêu cầu điều chuyển
  9. Dự báo nhu cầu
  10. Gợi ý điều chuyển từ AI
  11. Báo cáo rủi ro hao hụt
  12. Mặt hàng bán chạy
  13. Cảnh báo hàng hóa
  14. Hỏi chatbot
  15. Quản lý người dùng & phân quyền
- **Quan hệ:**
  - `STAFF` → 1, 2, 3, 4, 5, 6, 7, 13, 14
  - `MANAGER` → 1, 2, 3, 7, 8, 9, 10, 11, 12, 13, 14
  - `OWNER` → toàn bộ, **gồm 15**
  - `BOT` ⇢ 14 (nét đứt), và 14 `-.->` 10, 11, 13 (chatbot đọc dữ liệu các khối này)
- **Ghi chú:** dùng ký hiệu `(( ))` cho actor, `([ ])` cho use case; chú thích
  "«include»" chỉ dùng ở 3.5, không cần ở 3.1.

### 5.2. Hình 3.2 — Biểu đồ Use Case cho vai trò Chủ sở hữu

- **Loại:** Use Case chi tiết, một actor duy nhất `OWNER`.
- **Bố cục:** actor bên trái, ranh giới hệ thống bên phải.
- **Nhóm use case (hiển thị thành 3 cụm bằng subgraph hoặc chú thích):**
  1. **Quản trị danh mục:** Quản lý sản phẩm · Quản lý nhóm hàng · Quản lý cửa hàng
  2. **Vận hành:** Xem bảng điều khiển · Quản lý kho hàng · Tạo đơn hàng · Tạo đơn từ
     Excel · Điều chuyển hàng · Duyệt/Từ chối điều chuyển · Xử lý cảnh báo · Xoá cảnh báo
  3. **Phân tích & hệ thống:** Dự báo nhu cầu · Gợi ý điều chuyển AI · Báo cáo rủi ro
     hao hụt · Mặt hàng bán chạy · Xuất báo cáo (Excel/PDF/CSV) · Quản lý người dùng ·
     Cấp phép & phân quyền theo vai trò · Khoá/Mở khoá tài khoản
- **Quan hệ đặc biệt:** "Cấp phép & phân quyền" `-.->|«extend»|` "Quản lý người dùng";
  "Xoá cảnh báo" `-.->|«extend»|` "Xử lý cảnh báo".
- **Chú thích cuối sơ đồ:** *Chủ sở hữu không kế thừa quyền theo vai trò; mọi thay đổi
  quyền của owner chỉ áp dụng cho chính tài khoản đó.*

### 5.3. Hình 3.3 — Biểu đồ Use Case cho vai trò Quản lý

- **Loại:** Use Case chi tiết, actor `MANAGER`.
- **Use case:**
  - Nhóm **Danh mục:** Quản lý sản phẩm · Quản lý cửa hàng · Quản lý nhóm hàng
  - Nhóm **Vận hành:** Xem bảng điều khiển · Quản lý kho hàng · Tạo đơn hàng · Tạo đơn
    từ Excel · Điều chuyển hàng · Duyệt/Từ chối điều chuyển · Xử lý cảnh báo · Xoá cảnh báo
  - Nhóm **Phân tích:** Dự báo nhu cầu · Gợi ý điều chuyển AI · Báo cáo rủi ro hao hụt ·
    Mặt hàng bán chạy · Xuất báo cáo (Excel/PDF/CSV)
- **Quan hệ:** "Báo cáo rủi ro hao hụt" `-.->|«extend»|` "Xuất báo cáo"; "Duyệt/Từ chối
  điều chuyển" và "Xoá cảnh báo" là quyền quản trị.
- **Không có:** Quản lý người dùng, Cấp phép & phân quyền (ghi rõ bằng chú thích
  *"Không có quyền quản lý người dùng"* đặt dưới actor).

### 5.4. Hình 3.4 — Biểu đồ Use Case cho vai trò Nhân viên

- **Loại:** Use Case chi tiết, actor `STAFF`.
- **Use case:**
  - Xem bảng điều khiển · Tra cứu sản phẩm · Xem tồn kho
  - Nhập kho / Xuất kho / Điều chỉnh tồn kho
  - Tạo đơn hàng · Tạo đơn hàng từ Excel
  - Gửi yêu cầu điều chuyển · Huỷ yêu cầu điều chuyển · Xác nhận giao hàng ·
    Xác nhận nhận hàng
  - Xem cảnh báo · Đánh dấu cảnh báo đã đọc/đã xử lý
  - Xem dự báo nhu cầu · Hỏi chatbot
- **Không có (ghi chú dưới sơ đồ):** không duyệt điều chuyển, không xoá sản phẩm,
  không xem/xuất báo cáo phân tích, không quản lý người dùng.
- **Quan hệ:** "Gửi yêu cầu điều chuyển" `-.->|«include»|` "Kiểm tra tồn kho khả dụng";
  "Tạo đơn hàng" `-.->|«extend»|` "Tạo đơn hàng từ Excel".

### 5.5. Hình 3.5 — Biểu đồ Use Case cho Chatbot

- **Loại:** Use Case chi tiết cho tác nhân AI, có quan hệ «include»/«extend».
- **Actor:** `BOT` (Chatbot AI). Thêm actor phụ `USER` (Người dùng) bên trái.
- **Use case trong ranh giới "FreshChain AI":**
  1. Trò chuyện với người dùng
  2. Nhận diện câu hỏi nghiệp vụ
  3. Tra cứu tồn kho
  4. Tóm tắt cảnh báo
  5. Tra cứu đơn hàng gần đây
  6. Xem dự báo nhu cầu
  7. Tóm tắt điều chuyển hàng
  8. Tư vấn mùa vụ
  9. Tổng hợp ngữ cảnh và sinh câu trả lời
  10. Trả lời câu hỏi ngoài nghiệp vụ (đường nhanh)
- **Quan hệ:**
  - `USER` → 1
  - 1 `..>` 2 (`«include»`)
  - 2 `..>` 3, 4, 5, 6, 7, 8 (`«include»`) — vẽ mũi tên gộp từ 2 hoặc nét đứt tới cụm
  - 1 `..>` 9 (`«include»`); 9 `-.->|«extend»|` "Gọi mô hình Gemini"
  - 2 `-.->|«extend»|` 10 khi không có từ khoá nghiệp vụ
- **Chú thích:** *Chatbot chỉ nạp các khối dữ liệu liên quan câu hỏi; câu ngoài nghiệp
  vụ trả lời ngay, không gọi mô hình.*

### 5.6. Hình 3.6 — Sơ đồ ERD của hệ thống với 11 thực thể và các quan hệ

- **Loại:** `erDiagram`.
- **11 thực thể, đúng tên bảng (chữ thường trong CSDL, được phép viết hoa trong ERD):**

| Bảng | Khoá & cột chính (hiển thị 6–9 cột quan trọng) |
|------|-----------------------------------------------|
| `users` | PK `user_id`, `username`, `email`, `password_hash`, `full_name`, `role`, FK `store_id`, `is_active`, 7 cờ quyền `BIT` |
| `stores` | PK `store_id`, `store_code`, `store_name`, `address`, `phone`, `store_type`, `is_active` |
| `categories` | PK `category_id`, `category_name`, FK `parent_category_id` (tự tham chiếu) |
| `products` | PK `product_id`, `product_code`, `product_name`, FK `category_id`, `unit`, `unit_cost`, `selling_price`, `shelf_life_days`, `min_stock`, `max_stock`, `reorder_point` |
| `inventory` | PK `inventory_id`, FK `store_id`, FK `product_id`, `expiry_date`, `quantity`, `received_date`, `batch_code` |
| `inventory_transactions` | PK `transaction_id`, FK `store_id`, FK `product_id`, `expiry_date`, `transaction_type`, `quantity`, `reference_type`, `reference_id`, FK `user_id` |
| `orders` | PK `order_id`, `order_code`, FK `store_id`, `order_type`, `order_date`, `total_amount`, `total_quantity`, `status`, `payment_method`, FK `user_id` |
| `order_items` | PK `order_item_id`, FK `order_id`, FK `product_id`, `quantity`, `unit_price`, `unit_cost`, `discount_percent`, `line_total` (computed persisted) |
| `forecasts` | PK `forecast_id`, FK `store_id`, FK `product_id`, `model_name`, `forecast_date`, `horizon_days`, `predicted_quantity`, `lower_bound`, `upper_bound`, `recommended_import_qty`, `rmse`, `mae`, `mape` |
| `alerts` | PK `alert_id`, FK `store_id`, FK `product_id`, `alert_type`, `severity`, `title`, `message`, `expiry_date`, `current_stock`, `is_read`, `is_resolved`, `resolved_at` |
| `transfer_requests` | PK `transfer_id`, `transfer_code`, FK `from_store_id`, FK `to_store_id`, FK `product_id`, `quantity`, `expiry_date`, `status`, `priority`, FK `requested_by`, FK `approved_by`, FK `rejected_by`, FK `shipped_by`, FK `received_by`, `requested_at`, `completed_at` |

- **Quan hệ bắt buộc (cardinality đúng):**
  - `categories ||--o{ products : "phân loại"`
  - `categories ||--o{ categories : "cha – con"` (tự tham chiếu, ghi chú)
  - `stores ||--o{ users : "thuộc"`
  - `stores ||--o{ inventory : "lưu kho"`
  - `products ||--o{ inventory : "có lô"`
  - `stores ||--o{ inventory_transactions : "phát sinh"`
  - `products ||--o{ inventory_transactions : "liên quan"`
  - `users ||--o{ inventory_transactions : "ghi nhận bởi"`
  - `stores ||--o{ orders : "bán tại"`
  - `users ||--o{ orders : "tạo bởi"`
  - `orders ||--o{ order_items : "gồm"`
  - `products ||--o{ order_items : "xuất hiện trong"`
  - `stores ||--o{ forecasts : "dự báo cho"`
  - `products ||--o{ forecasts : "dự báo của"`
  - `stores ||--o{ alerts : "cảnh báo tại"`
  - `products ||--o{ alerts : "cảnh báo về"`
  - `stores ||--o{ transfer_requests : "gửi đi (from_store_id)"`
  - `stores ||--o{ transfer_requests : "nhận về (to_store_id)"`
  - `products ||--o{ transfer_requests : "điều chuyển"`
  - `users ||--o{ transfer_requests : "yêu cầu / duyệt / giao / nhận"`
- **Ràng buộc ghi chú (dùng `%%` comment hoặc note nếu công cụ hỗ trợ):**
  - `inventory` UNIQUE (`store_id`, `product_id`, `expiry_date`).
  - `order_items` UNIQUE (`order_id`, `product_id`).
  - `transfer_requests.transfer_code` UNIQUE; CHECK `from_store_id <> to_store_id`.
  - Enum: `users.role` ∈ {owner, manager, staff}; `orders.order_type` ∈ {sale, purchase};
    `orders.status` ∈ {pending, completed, cancelled};
    `alerts.alert_type` ∈ {expiring_soon, expired, low_stock, over_stock, forecast_anomaly};
    `alerts.severity` ∈ {low, medium, high, critical};
    `transfer_requests.status` ∈ {proposed, pending, approved, in_transit, received, rejected, cancelled}.
  - Mermaid `erDiagram` **không cho phép dấu ngoặc trong kiểu dữ liệu**: dùng `decimal`,
    `nvarchar`, `datetime2`, `int`, `bigint`, `bit`, `date` — không ghi `decimal(15,3)`.
  - `transfer_requests` có **5 khoá ngoại tới `users`**; để sơ đồ đọc được, vẽ 1 đường
    `users ||--o{ transfer_requests` và ghi nhãn "5 vai trò kiểm toán (yêu cầu/duyệt/từ
    chối/giao/nhận)" thay vì 5 đường chồng chéo.
- **Bố cục gợi ý:** `users` và `stores` góc trên trái; `products`/`categories` giữa;
  `inventory`, `inventory_transactions` dưới `products`; `orders`/`order_items` góc phải;
  `forecasts`/`alerts`/`transfer_requests` hàng dưới cùng.

### 5.7. Hình 3.7 — Sơ đồ kiến trúc ba lớp Client – Server – Database

- **Loại:** `flowchart TB` (hoặc `LR`) với 3 `subgraph` lồng theo tầng, viền đậm.
- **Lớp 1 — "Tầng trình bày (Client)" — React 19 + Vite + Tailwind:**
  - Các trang: Đăng nhập · Bảng điều khiển · Sản phẩm · Kho hàng · Đơn hàng · Điều
    chuyển · Cảnh báo · Dự báo · Báo cáo hao hụt · Mặt hàng bán chạy · Người dùng
  - Thành phần dùng chung: `AuthContext` (JWT + 7 cờ quyền) · `StoreFilter` · Axios
    (`/api/v1`, timeout 20 s, riêng `/chat` 60 s) · WebSocket cảnh báo realtime
- **Lớp 2 — "Tầng ứng dụng (API)" — FastAPI:**
  - Router: auth · users · products · categories · stores · inventory · orders ·
    order_items · transfers · forecasts · alerts · reports · chat · dashboard · health
  - Dịch vụ: `security.py` (JWT/bcrypt) · `dependencies.py` (require_role /
    require_permission) · `services/seasonal.py` (cache RAM 300 s) · `email_service.py`
    (Gmail SMTP) · `chat_router` (Gemini trong thread, hạn chung 15 s)
- **Lớp 3 — "Tầng dữ liệu (Database)" — SQL Server 2025 Express:**
  - 11 bảng · 5 view · **96 Stored Procedure** · trigger · computed column
  - Database `spoilage_predictor`, instance `LAPTOP-I39E3UT2\SQLEXPRESS`
- **Đường nối có nhãn:**
  - Client → API: `HTTPS · JSON · /api/v1` và `WebSocket /ws/alerts`
  - API → DB: `pyodbc + ODBC Driver 18` · `EXEC dbo.sp_...` · `autocommit=True`
  - Ngoài hệ thống (nét đứt, tuỳ chọn): `Google Gemini API`, `Gmail SMTP`
- **Chú thích bắt buộc:** *Toàn bộ thao tác dữ liệu đi qua Stored Procedure; không dùng
  ORM/Session để đọc ghi nghiệp vụ; không có máy chủ cache trung gian — chỉ cache RAM
  theo tiến trình cho chỉ số mùa vụ.*

### 5.8. Hình 3.8 — Sơ đồ điều hướng và cấu trúc menu của hệ thống

- **Loại:** `flowchart TD` hình cây (Sidebar → nhóm → trang), mỗi node ghi nhãn + route.
- **Cây menu đúng thực tế (5 nhóm, có ghi chú hiển thị theo vai trò):**
  1. **Tổng quan**
     - Bảng điều khiển — `/`
     - Sản phẩm — `/products`
  2. **Vận hành**
     - Kho hàng — `/inventory`
     - Đơn hàng — `/orders`
     - Điều chuyển hàng — `/transfers` (2 tab: Danh sách yêu cầu · Gợi ý từ AI)
     - Cảnh báo — `/alerts`
     - Dự báo nhu cầu — `/forecasts` (2 tab: Dự báo mới nhất · Dự báo theo mùa)
  3. **Danh mục**
     - Cửa hàng — `/stores`
     - *(Nhóm hàng — ẩn khỏi menu từ 24/11/2026, quản lý gián tiếp qua form Sản phẩm;
       route/API/bảng vẫn tồn tại — ghi chú bằng nét đứt, không vẽ như menu thường)*
  4. **Phân tích** *(chỉ admin và có `can_view_report`)*
     - Báo cáo Hàng hóa — `/reports/spoilage` (tab Rủi ro hao hụt)
     - Mặt hàng bán chạy — `/reports/top-selling` (tab thứ hai, dùng chung thanh tab)
  5. **Hệ thống** *(chỉ owner)*
     - Người dùng — `/users` (2 tab: Danh sách tài khoản · Cấp phép & Phân quyền)
- **Khung bao ngoài (Header/Sidebar):** logo + "FreshChain" · nút Sáng/Tối · tên
  người dùng + ảnh đại diện + nhãn vai trò · Đăng xuất · nút đóng menu trên mobile.
- **Ghi chú quyền:** ẩn nhóm "Phân tích" khi thiếu `can_view_report`; ẩn nhóm "Hệ thống"
  với manager/staff; nhóm rỗng thì không hiển thị.

### 5.9. Hình 3.9 — Wireframe màn hình bảng điều khiển

- **Loại:** `flowchart TB` mô phỏng wireframe (các khối chữ nhật, không dùng ảnh);
  dùng `classDef` cho khung, thẻ KPI, vùng biểu đồ.
- **Bố cục bắt buộc:**
  1. **Sidebar trái** (thu gọn): 5 nhóm menu của Hình 3.8; mục "Bảng điều khiển" đang
     active (nền xanh đậm, chữ trắng).
  2. **Header trên:** logo + "FreshChain" · ô tìm kiếm · nút Sáng/Tối · avatar + "Toàn"
     + "Chủ sở hữu" · Đăng xuất.
  3. **Tiêu đề trang:** "Bảng điều khiển" + phụ đề "Tổng quan chuỗi cung ứng"; bên phải
     là dropdown **"Tất cả chi nhánh"** (bộ lọc cửa hàng dùng chung).
  4. **Hàng 4 thẻ KPI** (mỗi thẻ: nhãn nhỏ + số lớn + dòng so sánh):
     - Doanh thu — `1.746.973.089.000 đ`
     - Đơn hàng — `17.850`
     - Tồn kho — `8.877.108.500 đ`
     - Cảnh báo chưa đọc — `275`
  5. **Biểu đồ doanh thu 12 tháng** (cột): trục X = tháng 1…12, trục Y = giá trị; chú
     thích "Dữ liệu mô phỏng".
  6. **Hai khối cạnh nhau:**
     - "Top 5 sản phẩm bán chạy": danh sách tên + số lượng + doanh thu.
     - "Cảnh báo theo loại": 4 loại Hết hạn / Sắp hết hạn / Tồn kho thấp / Tồn kho cao
       với số lượng.
  7. **Bảng "Lô hàng sắp hết hạn"**: cột Sản phẩm · Cửa hàng · Hạn dùng · Còn lại ·
     Số lượng; 3–5 dòng mẫu.
  8. **Thẻ "Độ chính xác dự báo 30 ngày"** (góc dưới): RMSE 9,97 · MAE 7,94 ·
     MAPE 10,43% kèm ghi chú *"Số liệu huấn luyện, không lọc theo cửa hàng"*.
- **Chú thích:** *Bố cục responsive: dưới breakpoint `lg`, sidebar thành drawer có nút
  hamburger và lớp phủ.*

### 5.10. Hình 3.10 — Wireframe màn hình điều chuyển với hai tab

- **Loại:** wireframe `flowchart TB`, chia 2 khối tab rõ ràng.
- **Khung chung:** tiêu đề "Điều chuyển hàng" + phụ đề; nút **"Tạo yêu cầu"** (chỉ hiện
  khi có `can_manage_transfer`); thanh 2 tab: **"Danh sách yêu cầu"** (active) và
  **"Gợi ý từ AI"**.
- **Tab 1 — Danh sách yêu cầu:**
  1. **Thanh 5 bước bấm được:** Đề xuất (3) · Chờ duyệt (2) · Đã duyệt (5) ·
     Đang chuyển (1) · Đã nhận (40) — mỗi bước là pill, bước đang lọc đổi màu.
  2. **3 thẻ tổng hợp:** Tổng yêu cầu · Đang chuyển · Hoàn tất trong tháng.
  3. **Hàng lọc:** ô tìm kiếm · dropdown trạng thái · dropdown cửa hàng · chọn số dòng.
  4. **Bảng:** Mã yêu cầu · Sản phẩm · Từ → Đến · Số lượng · Ưu tiên · Trạng thái ·
     Ngày tạo · Thao tác. Thao tác thay đổi theo trạng thái **và** vai trò:
     Gửi duyệt / Huỷ (staff) · Duyệt / Từ chối (manager, owner) · Xác nhận giao /
     Xác nhận nhận (staff).
  5. **Phân trang:** "Trang 1 / 3 · Tổng 51 yêu cầu".
- **Tab 2 — Gợi ý từ AI:**
  1. Hàng điều khiển: "Mục tiêu phủ hàng" chọn 7 / **14** / 21 / 30 ngày + nút Làm mới.
  2. Danh sách thẻ gợi ý (3 thẻ mẫu), mỗi thẻ gồm: mã sản phẩm + tên, cặp
     **cửa hàng gửi → cửa hàng nhận**, số lượng gợi ý, số ngày phủ, khoảng cách km,
     hàng badge màu (Khẩn cấp · Cảnh báo · Tồn kho cao · Bán rất chạy tại CH03 ·
     Bán chậm tại NH02), nút **"Tạo yêu cầu"**.
  3. Ghi chú: *Badge nhiều màu; câu giải thích đầy đủ nằm ở tooltip, không in dài trên thẻ.*
- **Modal (vẽ 1 modal nhỏ chồng góc):** "Tạo yêu cầu điều chuyển" với các ô Cửa hàng
  gửi · Cửa hàng nhận · Sản phẩm · Số lượng · Mức ưu tiên · Lý do · Ghi chú và 2 nút
  Huỷ / Gửi yêu cầu.

### 5.11. Hình 3.11 — Biểu đồ hoạt động phân làn của luồng điều chuyển hàng

- **Loại:** Activity Diagram có **3 làn bơi** (swimlane) bằng `subgraph`:
  **Nhân viên** · **Quản lý** · **Hệ thống (FastAPI + SQL Server)**.
- **Luồng chuẩn (happy path):**
  1. [Nhân viên] Bắt đầu → Chọn sản phẩm, cửa hàng gửi/nhận, số lượng → **Tạo đề xuất**
     (trạng thái `proposed`, gọi `sp_Transfer_Create`).
  2. [Nhân viên] **Gửi duyệt** (`sp_Transfer_Submit`) → `pending`.
  3. [Hệ thống] Ghi nhận yêu cầu, gửi thông báo cho quản lý.
  4. [Quản lý] **Xem xét yêu cầu** → hình thoi quyết định **"Duyệt?"**
     - **Không** → `rejected` (`sp_Transfer_Reject`, bắt buộc ghi chú) → kết thúc nhánh.
     - **Có** → `approved` (`sp_Transfer_Approve`).
  5. [Nhân viên] **Xác nhận giao hàng** (`sp_Transfer_Ship`) → `in_transit`.
  6. [Hệ thống] **Trừ kho nguồn theo FEFO** (lô hết hạn trước) + ghi
     `inventory_transactions` loại `transfer`.
  7. [Nhân viên] **Xác nhận nhận hàng** (`sp_Transfer_Complete`) → `received`.
  8. [Hệ thống] **Cộng kho đích** (gộp lô cùng hạn nếu có) + ghi dòng giao dịch thứ hai
     → cập nhật `completed_at` → kết thúc.
- **Nhánh phụ (nét đứt):**
  - Từ bước 1–2: **Huỷ yêu cầu** (`sp_Transfer_Cancel`) → `cancelled`.
  - Từ bước 4 "Không": `rejected`.
- **Ghi chú trong sơ đồ:** *Toàn bộ bước 6 và 8 chạy trong một transaction; hai dòng
  `inventory_transactions` dùng chung `reference_id`, khác `store_id`.*
- **Yêu cầu kỹ thuật:** dùng `([Bắt đầu])` và `([Kết thúc])`, hình thoi `{...}` cho quyết
  định; mũi tên có nhãn "Có"/"Không"; mỗi làn là một `subgraph`.

### 5.12. Hình 3.12 — Biểu đồ tuần tự luồng đăng nhập và cấp token

- **Loại:** `sequenceDiagram`.
- **Participants (đúng thứ tự):**
  `NguoiDung as Người dùng` · `Login as Trang Đăng nhập (React)` ·
  `API as FastAPI` · `DB as SQL Server` · `Auth as AuthContext`
- **Luồng chính:**
  1. Người dùng → Login: nhập `username` / `password`, bấm Đăng nhập.
  2. Login → API: `POST /api/v1/auth/login` (JSON).
  3. API → DB: `EXEC dbo.sp_Users_GetByUsername @Username`.
  4. DB --> API: dòng người dùng (`password_hash`, `role`, `is_active`, 7 cờ quyền,
     `avatar_url`).
  5. API → API: xác thực **bcrypt**; nếu sai → trả **401**; nếu `is_active = 0` → **403**.
  6. API → API: tạo **access token 30 phút** + **refresh token 7 ngày**, mỗi token có
     claim `type` = `access` / `refresh`.
  7. API --> Login: `200 TokenResponse {access_token, refresh_token, token_type}`.
  8. Login → Auth: lưu token, gọi `GET /api/v1/auth/me`.
  9. Auth → API: `GET /auth/me` kèm `Authorization: Bearer <access_token>`.
  10. API → DB: `EXEC dbo.sp_Users_Get` (theo `user_id` trong token).
  11. DB --> API --> Auth: `UserRead` (họ tên, vai trò, 7 cờ quyền, avatar).
  12. Auth --> Login: hiển thị Header/Sidebar theo vai trò, chuyển trang `/`.
- **Khối `alt` bắt buộc:**
  - `alt Sai mật khẩu` → API --> Login: **401** "Tên đăng nhập hoặc mật khẩu không đúng".
  - `else Tài khoản bị khoá` → **403**.
- **Khối `opt` làm mới token:** Login → API: `POST /auth/refresh`; API kiểm claim
  `type=refresh` + denylist `jti`; trả cặp token mới.
- **Khối `opt` đăng xuất:** `POST /auth/logout`; API ghi `jti` vào denylist trong RAM.
- **BẮT BUỘC:** participant database phải đặt tên hiển thị **`SQL Server`** — tuyệt đối
  không dùng tên hệ quản trị CSDL nào khác. Mọi lời gọi DB ghi rõ `EXEC dbo.sp_...`.

### 5.13. Hình 3.13 — Biểu đồ tuần tự luồng xem báo cáo rủi ro hao hụt

- **Loại:** `sequenceDiagram`.
- **Participants:**
  `NguoiDung as Người dùng` · `Page as Trang Báo cáo (React)` ·
  `API as FastAPI` · `DB as SQL Server` · `AI as Gemini` · `File as Bộ xuất tệp`
- **Luồng chính:**
  1. Người dùng → Page: chọn bộ lọc **Hôm nay / 7 ngày / 30 ngày**, Danh mục,
     Chi nhánh, Mức rủi ro.
  2. Page → API: `GET /api/v1/reports/spoilage/summary?days=30&store_id=...`
     `Authorization: Bearer ...`.
  3. API → API: kiểm tra quyền **`can_view_report`**; thiếu quyền → **403**.
  4. API → DB: `EXEC dbo.sp_Reports_SpoilageSummary`.
  5. DB → DB: đọc view **`v_spoilage_risk`** (tốc độ bán lấy Prophet; chưa có dự báo thì
     fallback bán thực tế 30 ngày; `risk_score`, `loss_value`, `days_left`).
  6. DB --> API --> Page: 4 KPI (Tổng tồn kho · Giá trị nguy cơ · Tỷ lệ hao hụt · Số lô
     cần xử lý) + dữ liệu biểu đồ cột chồng và biểu đồ đường.
  7. Page → API: `GET /reports/spoilage?days=30&...&limit=500`.
  8. API → DB: `EXEC dbo.sp_Reports_SpoilageRisk` → DB --> API --> Page: 500 lô chi tiết
     (sắp theo `risk_score DESC`, `loss_value DESC`, `days_left ASC`).
  9. Page → API: `GET /reports/spoilage/advice` (tải độc lập).
  10. API → AI: gửi tóm tắt số liệu; chờ tối đa **10 giây**.
  11. AI --> API --> Page: 3–5 khuyến nghị tiếng Việt; nếu lỗi/timeout → trả
      `model = "fallback"` theo luật tiếng Việt.
  12. Người dùng → Page: bấm **Xuất Excel**.
  13. Page → API: `GET /reports/spoilage/export?format=xlsx&...`.
  14. API → File: dựng workbook `openpyxl` (tiêu đề, dòng ngữ cảnh, freeze, auto-filter)
      → API --> Page: `200` blob + `Content-Disposition`.
- **Khối `alt` bắt buộc:** `alt Gemini phản hồi trong 10 giây` … `else Quá hạn / lỗi`
  → API --> Page: khuyến nghị theo luật, `model="fallback"`.
- **Ghi chú trong sơ đồ:** *`v_spoilage_risk` là nơi duy nhất chứa công thức rủi ro;
  hai procedure chỉ lọc. Báo cáo không phân trang, mặc định 500 lô.*
- **BẮT BUỘC:** database trong sơ đồ ghi **`SQL Server`**; mọi lời gọi ghi
  `EXEC dbo.sp_Reports_...`.

### 5.14. Hình 3.14 — Biểu đồ tuần tự luồng xử lý câu hỏi chatbot

- **Loại:** `sequenceDiagram`.
- **Participants:**
  `NguoiDung as Người dùng` · `Widget as Khung Chat (React)` ·
  `API as FastAPI` · `DB as SQL Server` · `AI as Gemini`
- **Luồng chính:**
  1. Người dùng → Widget: nhập câu hỏi (vd "Tồn kho sữa chua còn bao nhiêu?").
  2. Widget → API: `POST /api/v1/chat` kèm JWT (timeout phía client **60 giây**).
  3. API → API: chuẩn hoá lỗi gõ dấu/không dấu (`TYPO_MAP`), phát hiện khối nghiệp vụ
     (`inventory` / `alerts` / `orders` / `forecasts` / `transfers` / `seasonal`).
  4. **Khối `alt` câu ngoài nghiệp vụ:** API --> Widget: trả lời ngay (10–144 ms) với
     `sources=[{"type":"instant"}]` — không chạm database, không gọi Gemini.
  5. **`else` câu nghiệp vụ:** API → DB: chỉ gọi procedure của khối liên quan —
     `sp_Inventory_List`, `sp_Inventory_ListExpiring`, `sp_Alerts_List`,
     `sp_Orders_List`, `sp_Forecasts_Latest`, `sp_Transfer_Summary`,
     `sp_Dashboard_TopProducts` (chọn đúng khối, không nạp tất cả).
  6. DB --> API: dữ liệu thô; API dựng ngữ cảnh tiếng Việt (tên sản phẩm/cửa hàng thay
     cho mã `SP#`/`CH#`).
  7. API → AI: gửi System Prompt (3–5 câu trả lời, xưng "Tôi"/"Bạn") + ngữ cảnh, chạy
     trong `ThreadPoolExecutor` với **hạn chung 15 giây cho cả 2 lần thử**.
  8. **`alt` Gemini trả lời kịp:** AI --> API --> Widget: câu trả lời + `sources`.
  9. **`else` quá hạn / lỗi:** API --> Widget: **"Hệ thống đang bận, vui lòng thử lại
     sau"** + `sources=[{"type":"timeout"}]`.
  10. Widget --> Người dùng: hiển thị bong bóng chat, nút gợi ý câu hỏi.
- **BẮT BUỘC:** database ghi **`SQL Server`**; không nhắc tới hệ quản trị khác; ghi rõ
  "chỉ nạp khối dữ liệu liên quan".

---

## 6. Checklist tự kiểm trước khi trả kết quả

- [ ] Đủ **14** khối Mermaid, đánh số 3.1 → 3.14, đúng tiêu đề ở mục 5.
- [ ] Mỗi khối render được trên mermaid.live (không lỗi cú pháp, không có ký tự lạ).
- [ ] Nền trắng, chữ tối, viền xanh `#2A5AAA`; không dùng theme tối.
- [ ] Có đúng **4 tác nhân** ở các hình Use Case: Chủ sở hữu, Quản lý, Nhân viên, Chatbot.
- [ ] Hình 3.5 có quan hệ «include» / «extend».
- [ ] ERD có đúng **11 bảng**, đủ khoá chính, khoá ngoại, quan hệ nhiều–một đúng chiều.
- [ ] Kiến trúc 3 lớp ghi rõ **React → FastAPI → SQL Server**, có `pyodbc` và
      `EXEC dbo.sp_...`.
- [ ] Menu có đúng 5 nhóm và ghi chú ẩn/hiện theo vai trò; có ghi chú "Nhóm hàng" bị ẩn.
- [ ] Hai wireframe mô tả đúng thẻ KPI, thanh 5 bước, 2 tab, modal.
- [ ] Activity có **3 làn**, 5 bước, 2 nhánh phụ, có FEFO và 2 dòng giao dịch kho.
- [ ] Cả 3 sequence đều đặt tên database là **`SQL Server`** (không tên khác).
- [ ] Không xuất hiện bất kỳ hệ quản trị CSDL/cache nào ngoài SQL Server (đối chiếu
      danh sách từ khoá trong `scripts/scan_db_residue.py`).
- [ ] Không bịa thêm bảng, view, procedure, endpoint hay màn hình.
- [ ] Có đủ alt text 1–2 câu cho từng hình.
- [ ] Toàn bộ nhãn tiếng Việt có dấu, giữ nguyên thuật ngữ kỹ thuật.

---

## 7. Ghi chú cuối cho AI thực thi

- Nếu công cụ bạn dùng hỗ trợ **PlantUML** tốt hơn Mermaid, vẫn phải nộp **Mermaid**
  làm bản chính; có thể kèm PlantUML ở phụ lục nếu muốn, nhưng không thay thế.
- Nếu một sơ đồ quá rộng, ưu tiên **giảm chữ trong node** và tăng nhóm, không thu nhỏ
  cỡ chữ dưới 12 px.
- Xuất ảnh ở **1600 px chiều rộng**, định dạng PNG nền trắng (hoặc SVG), để chèn Word
  với bề rộng 14 cm mà không vỡ nét.
- Tuyệt đối **không** chèn logo, watermark, hay ảnh chụp màn hình vào sơ đồ kỹ thuật.

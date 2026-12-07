# Dàn ý báo cáo đồ án — FreshChain AI

> **Mục đích:** Dàn ý chi tiết để soạn báo cáo Word, bám sát cấu trúc 5 chương của form mẫu `docs/EMS-Final.docx`.
> **Cập nhật:** 07/12/2026 · dữ liệu bán hàng **2022-01-01 → 20/11/2026** (Kaggle gốc 2013–2017 dời +3.287 ngày).
> **Quy ước chèn vào Word:** dòng `> [Hình ...]` là chỗ chèn ảnh/biểu đồ; dòng `Bảng X.Y.` là chú thích bảng. Số liệu trong ngoặc đã đối chiếu CSDL và API.
> **Nguồn sinh Word:** `docs/02-bao-cao/noi-dung/*.md` → `python scripts/generate_word_report.py --output docs/02-bao-cao/Bao_Cao_Hoan_Chinh.docx`.

---

## Mục lục (đề xuất)

- LỜI MỞ ĐẦU
- Chương 1. TỔNG QUAN ĐỀ TÀI, CƠ SỞ LÝ THUYẾT CHUỖI CUNG ỨNG VÀ KHẢO SÁT HỆ THỐNG
- Chương 2. CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ SỬ DỤNG
- Chương 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG
- Chương 4. TRIỂN KHAI ỨNG DỤNG HỆ THỐNG
- Chương 5. ĐÁNH GIÁ KẾT QUẢ VÀ HƯỚNG PHÁT TRIỂN
- TÀI LIỆU THAM KHẢO
- PHỤ LỤC

Trang đầu gồm **Mục lục (Word field, tự cập nhật F9)**, **Danh mục hình ảnh (38 hình)**, **Danh mục bảng (30 bảng)** và **Danh mục từ viết tắt (33 mục: API, JWT, RBAC, SP, FEFO, RMSE, MAE, MAPE…)**.

---

## LỜI MỞ ĐẦU

### Lý do chọn đề tài

- Hao hụt thực phẩm là vấn đề toàn cầu: hàng bị bỏ do quá hạn, tồn kho phân bổ sai giữa các cửa hàng, thiếu dự báo nhu cầu theo mùa vụ.
- Chuỗi bán lẻ/F&B quy mô vừa thường quản lý bằng Excel + Zalo/Email → không có số liệu thời gian thực, không truy xuất được lô sắp hết hạn, không đề xuất điều chuyển giữa chi nhánh.
- Hệ thống thương mại sẵn có tập trung bán hàng/bán vé, thiếu module **dự báo nhu cầu + kiểm soát hạn sử dụng + điều phối tồn kho nội bộ**.
- Đề tài xây dựng **FreshChain AI** – nền tảng điều phối chuỗi cung ứng thông minh: dự báo Prophet, cảnh báo FEFO, điều chuyển 5 bước có duyệt, gợi ý điều chuyển bằng AI, báo cáo rủi ro hao hụt và trợ lý hỏi đáp kho.

### Mục tiêu nghiên cứu

- **Lý thuyết:** ứng dụng chuỗi thời gian (Prophet chính; XGBoost, ARIMA đối chứng) vào dự báo nhu cầu; so sánh ba mô hình trên 100 cặp sản phẩm – cửa hàng.
- **Thực tiễn:** xây dựng Web App gồm Dashboard, Sản phẩm/Kho/Cửa hàng, Đơn hàng, Cảnh báo hạn dùng, Dự báo & mùa vụ, Điều chuyển + gợi ý AI, Báo cáo hao hụt & bán chạy, Quản lý người dùng/phân quyền, Chatbot AI, xuất CSV/XLSX/PDF.
- **Định lượng:** 912.999 dòng giao dịch gốc; 100 cặp huấn luyện; MAPE 10,43% trên tập test nội bộ; 11 bảng · 5 view · 96 Stored Procedure; 100% thao tác nghiệp vụ qua SP.

### Đối tượng và phạm vi nghiên cứu

- **Đối tượng:** quy trình nhập – tồn – bán – điều chuyển – hết hạn trong chuỗi 10 cửa hàng, 50 sản phẩm, 8 nhóm hàng.
- **Phạm vi:** hệ thống nội bộ cho 3 vai trò `owner` / `manager` / `staff`; không gồm B2C, cổng thanh toán, GPS thật, hóa đơn điện tử.
- Khoảng cách điều chuyển là **số mô phỏng deterministic** (`fn_StoreDistanceKm`), chỉ dùng để xếp ưu tiên.

### Phương pháp nghiên cứu

- Khảo sát thực tế + phân tích dữ liệu Kaggle; mô hình hóa theo Agile/Sprint; UML (Use Case, Activity, Sequence) và ERD.
- Thực nghiệm: chia tập theo **mốc ngày**, tune trên validation, backtest 100 cặp; kiểm thử hộp đen qua HTTP + smoke test + trình duyệt.

---

## Chương 1. TỔNG QUAN ĐỀ TÀI, CƠ SỞ LÝ THUYẾT CHUỖI CUNG ỨNG VÀ KHẢO SÁT HỆ THỐNG

### 1.1 Đặt vấn đề và tình hình ứng dụng công nghệ

- **Trong nước:** chuỗi F&B nhỏ lẻ dùng Excel/Google Sheet, cảnh báo hạn dùng thủ công, điều chuyển qua điện thoại → trễ, dễ chuyển nhầm lô hết hạn.
- **Ngoài nước:** ERP/SaaS (SAP, Oracle NetSuite, Blue Yonder) mạnh về dự báo nhưng chi phí cao; hệ thống B2C tập trung bán hàng, không giải quyết điều phối nội bộ.
- **Hệ quả quản lý thủ công:** không có một nguồn số liệu duy nhất, không truy vết lô, không đo được thiệt hại bằng tiền.
- > [Hình 1.1] Biểu đồ dòng hao hụt từ nhập hàng đến bán/loại bỏ.

### 1.2 Cơ sở lý thuyết về chuỗi cung ứng thực phẩm và hao hụt

- **1.2.1 Khái niệm và dòng chảy:** ba dòng chảy song song (vật chất, thông tin, tài chính); bốn thực thể mô hình hóa: cửa hàng, sản phẩm, lô hàng, giao dịch.
- **1.2.2 FEFO và vòng đời lô:** First Expired First Out khác FIFO; lô là đơn vị nhỏ nhất quản lý hạn dùng; năm trạng thái lô (mới nhập → đang bán → cận hạn → đã xử lý → hết hạn); mọi chuyển trạng thái phải ghi giao dịch.
- **1.2.3 Nguồn hao hụt và cách đo:** bốn nguồn (hết hạn, hư hỏng vật lý, sai lệch tồn kho, tồn quá mức); đo theo ba cấp **số lượng – giá trị – tỷ lệ**; phân biệt "hàng sẽ hỏng" và "hàng có thể cứu" → công thức ước lượng phần bán được (trình bày ở 3.3.3).

### 1.3 Khảo sát các hệ thống liên quan

- Nhóm ERP quốc tế: **Blue Yonder**, **Oracle Retail** – dự báo mạnh, triển khai nặng.
- Nhóm nền tảng nội bộ Việt Nam: **Base.vn**, **1Office** – mạnh luồng phê duyệt, thiếu dự báo và FEFO.
- Nhóm công cụ phổ thông: **Excel**, **Google Sheets** – linh hoạt nhưng không RBAC, không real-time, không truy vết.
- Bảng 1.1. Đối chiếu bốn nhóm giải pháp theo tám tiêu chí (thang 0–3).

### 1.4 Phân tích ưu và nhược điểm của các hệ thống hiện có

- **Ưu điểm:** tự động hóa luồng duyệt, báo cáo có sẵn, dễ dùng.
- **Khuyết điểm:** thiếu (1) dự báo theo ngày cho từng cặp sản phẩm–cửa hàng, (2) cảnh báo hạn dùng theo lô, (3) điều chuyển có duyệt kèm gợi ý, (4) đo rủi ro hao hụt bằng giá trị tiền.
- **Khoảng trống:** chưa có công cụ nào gộp cả bốn năng lực trên trong một nền tảng nội bộ quy mô vừa.

### 1.5 Đề xuất giải pháp và kết luận

- Nền tảng tích hợp: **FastAPI + React + SQL Server 2025 Express + Gemini API + WebSocket**, dữ liệu làm mới tới 2026.
- Luồng khép kín: dự báo → đề xuất nhập/điều chuyển → cảnh báo hạn dùng → xử lý (khuyến mãi / điều chuyển / kiểm kê) → báo cáo rủi ro.
- > [Hình 1.2] Sơ đồ luồng nghiệp vụ tổng quát.

---

## Chương 2. CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ SỬ DỤNG

### 2.1 Mô hình dự báo nhu cầu Prophet

- **2.1.1 Bài toán và ký hiệu:** chuỗi y₁…y_T của một cặp sản phẩm – cửa hàng; dự báo H = 30 ngày; dự báo trực tiếp (Prophet) so với đệ quy (XGBoost).
- **2.1.2 Thành phần chuỗi thời gian:** xu hướng, mùa vụ, ngày lễ, nhiễu; hệ quả thực tiễn khi phân rã.
- **2.1.3 Chia tập:** mốc ngày 01/10 (1.734 ngày train · 92 ngày test); tái lập chỉ mục đủ 1.826 ngày, điền 0; không dùng 80/20.
- **2.1.4 Ba độ đo:** RMSE (phạt sai số lớn), MAE (cùng đơn vị dữ liệu), MAPE (không phụ thuộc đơn vị, y_i ≠ 0); thêm số cặp thắng.
- **2.1.5 Nguồn gốc Prophet:** Facebook 2017; mô hình cộng có cấu trúc, không yêu cầu chuỗi dừng.
- **2.1.6 Công thức phân rã:** **y(t) = g(t) + s(t) + h(t) + ε_t**; giải thích vai trò từng thành phần.
- **2.1.7 Xu hướng và changepoint:** **g(t) = (k + a(t)ᵀδ)·t + (m + a(t)ᵀγ)**; chọn `changepoint_prior_scale = 0,01` để hạn chế overfit.
- **2.1.8 Mùa vụ và chuỗi Fourier:** **s(t) = Σ [aₙ·cos(2πnt/P) + bₙ·sin(2πnt/P)]**; `yearly_seasonality = 20` tương đương Fourier bậc 10; `seasonality_mode = 'multiplicative'` phù hợp biên độ tăng theo mức bán.
- **2.1.9 Ngày lễ:** bộ ngày lễ Hoa Kỳ dùng chung cho cả ba mô hình để so sánh công bằng.
- **2.1.10 Ước lượng tham số:** MAP estimation, khoảng tin cậy `lower_bound`/`upper_bound` lưu vào bảng `forecasts`.
- **2.1.11 Ưu/nhược điểm:** mạnh ở đa bước và mùa vụ; yếu khi dữ liệu ngắn (< 2 năm) hoặc có biến động doanh nghiệp đột ngột không có biến giả.
- **2.1.12 XGBoost (đối chứng):** gradient boosting; đặc trưng `lag_1..7, lag_14, lag_28, roll_mean_7/28, dow, month, is_weekend, trend, is_holiday`; suy giảm khi dự báo 30 ngày vì phải đệ quy.
- **2.1.13 ARIMA (đối chứng):** AR(p) + I(d) + MA(q); cần chuỗi dừng; không bắt được mùa vụ năm với cấu hình đơn giản.

### 2.2 Thuật toán ghép cặp tham lam trong điều chuyển hàng

- **2.2.1 Phát biểu:** biến thể bài toán vận tải; mục tiêu phi tuyến (ưu tiên khẩn cấp, khoảng cách, tránh chuyến nhỏ) → tham lam dễ giải thích hơn quy hoạch tuyến tính.
- **2.2.2 Số ngày phủ:** **days_cover = current_stock / (predicted_qty / horizon_days)**; dư khi > `@TargetDays`, thiếu khi <.
- **2.2.3 Ghép theo hạng:** xếp cửa hàng dư theo `surplus_qty DESC`, thiếu theo `shortage_qty DESC`, ghép cùng hạng `rn`; **suggested_qty = MIN(surplus, shortage)**.
- **2.2.4 Hàm xếp hạng ưu tiên:** urgency → `shortage_qty DESC` → `distance_km ASC`; nhóm `LOW → HIGH` được đẩy CRITICAL.
- **2.2.5 Độ phức tạp:** O(S·log S) mỗi sản phẩm với S cửa hàng; mở rộng được sang nhiều kho.

### 2.3 Công nghệ triển khai

- **2.3.1 FastAPI + JWT:** Pydantic 2.14 kiểm tra đầu vào; access/refresh có claim `type`; bcrypt trực tiếp (không passlib); phân quyền theo 7 cờ.
- **2.3.2 React + Vite + Tailwind:** React 19, Vite 8, Tailwind 3.4 (`darkMode: 'class'`), Router 7, Axios, Recharts; dev cổng 3000 proxy `/api` → 8000; màu LHU `#2a5aaa`.
- **2.3.3 SQL Server + Stored Procedure:** ODBC Driver 18 + pyodbc; `DbSession` bọc raw connection, `autocommit=True`, `nextset()`; 100% thao tác qua `EXEC dbo.sp_...`; mọi SP có TRY/CATCH + TRANSACTION; mã lỗi 50001–50005 map 404/409/422.
- **2.3.4 WebSocket + email:** `/ws/alerts` đẩy cảnh báo; `fastapi-mail` + Gmail App Password gửi thông tin tài khoản (best-effort).
- **2.3.5 LLM và Gemini API:** kiến trúc Transformer, prompt, hiện tượng ảo giác; timeout 15 giây chung cho 2 lần thử, chạy trong thread; fallback luật tiếng Việt.

### 2.4 Tổng kết chương

- Ba trụ cột: Prophet (dự báo), tham lam (điều phối), bộ công nghệ (triển khai); chuyển sang phân tích thiết kế ở Chương 3.

---

## Chương 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG

### 3.1 Mô hình Use Case

- **3.1.1 Yêu cầu chức năng:** 9 nhóm — Dashboard; Sản phẩm/Nhóm/Cửa hàng/Kho; Đơn hàng + import Excel; Cảnh báo; Dự báo + mùa vụ; Điều chuyển + gợi ý AI; Báo cáo hao hụt + bán chạy; Người dùng & phân quyền; Chatbot + realtime.
- **3.1.2 Yêu cầu phi chức năng:** nhất quán transaction, mã lỗi HTTP, responsive 360 px, dark mode, thông báo tiếng Việt.
- **3.1.3 Tác nhân và ma trận quyền:** `owner` (Chủ sở hữu), `manager` (Quản lý), `staff` (Nhân viên); 7 cờ `can_edit_product`, `can_delete_product`, `can_view_report`, `can_manage_inventory`, `can_manage_order`, `can_manage_transfer`, `can_manage_user`; bảng 3.2.
- **3.1.4–3.1.8 Biểu đồ Use Case:** tổng quát + riêng cho Owner, Manager, Staff, Chatbot (5 hình).
- **3.1.9 Đặc tả Use Case cốt lõi** (bảng 7 thuộc tính: mã, tên, tác nhân, tiền điều kiện, luồng chính, luồng ngoại lệ, hậu điều kiện):

| Use Case | Tác nhân | Trọng tâm luồng |
|----------|----------|-----------------|
| Đăng nhập & nhận JWT | Tất cả | `POST /auth/login` → access/refresh → `/auth/me` trả role + 7 cờ |
| Tạo yêu cầu điều chuyển | staff/manager | Chọn kho gửi/nhận, SP, SL; kiểm tồn; trạng thái `pending` |
| Duyệt điều chuyển | owner/manager | `pending → approved` hoặc `rejected`; từ chối bắt buộc ghi chú |
| Hoàn tất điều chuyển | staff | `shipping → completed`; trừ FEFO nguồn, cộng đích trong 1 transaction |
| Xem báo cáo rủi ro | có `can_view_report` | Lọc 7/30 ngày → KPI + biểu đồ + 500 lô → Drawer xử lý |
| Cấp phép & phân quyền | owner | 7 công tắc → xác nhận → áp dụng cho toàn vai trò |

### 3.2 Thiết kế cơ sở dữ liệu (ERD)

- **3.2.1 Mô hình thực thể kết hợp:** 11 thực thể; quan hệ 1–N chính; khóa chính `IDENTITY`; mã nghiệp vụ đặt trong unique index.
- > [Hình 3.1] Sơ đồ ERD 11 thực thể.

**Từ điển dữ liệu đủ 11 bảng (mỗi bảng trình bày STT · thuộc tính · kiểu dữ liệu · ràng buộc · mô tả):**

| # | Bảng | Thuộc tính chính | Quan hệ / ràng buộc |
|---|------|------------------|---------------------|
| 1 | `users` | `user_id` PK; `username` UNIQUE; `email` UNIQUE filtered; `password_hash`; `full_name`; `role` CHECK; `store_id` FK; `is_active`; `avatar_url`; 7 cờ `can_*` BIT; `created_at`; `updated_at` | FK → `stores` (SET NULL); CHECK role ∈ owner/manager/staff |
| 2 | `stores` | `store_id` PK; `store_code` UNIQUE; `store_name`; `address`; `phone`; `store_type` CHECK; `opening_date`; `is_active`; timestamps | Bảng gốc của chuỗi |
| 3 | `categories` | `category_id` PK; `category_name` UNIQUE; `description`; `parent_category_id` FK tự thân; timestamps | Không cascade trên khóa tự tham chiếu (lỗi 1785) |
| 4 | `products` | `product_id` PK; `product_code` UNIQUE; `product_name`; `category_id` FK; `unit`; `unit_cost`; `selling_price`; `shelf_life_days`; `min_stock`; `max_stock`; `reorder_point`; `is_perishable`; `supplier`; `is_active`; timestamps | CHECK giá ≥ 0, shelf_life > 0, min ≤ max |
| 5 | `inventory` | `inventory_id` PK; `store_id` FK; `product_id` FK; `expiry_date`; `quantity`; `received_date`; `batch_code`; timestamps | Filtered UNIQUE `(store_id, product_id, expiry_date)`; CHECK quantity ≥ 0 |
| 6 | `inventory_transactions` | `transaction_id` PK; `store_id`; `product_id`; `expiry_date`; `transaction_type` CHECK; `quantity`; `unit_cost`; `reference_type`; `reference_id`; `transaction_date`; `user_id`; `note` | Filtered UNIQUE `(reference_type, reference_id, product_id, expiry_date)`; CHECK quantity > 0 |
| 7 | `orders` | `order_id` PK; `order_code` UNIQUE; `store_id` FK; `order_type` CHECK; `order_date`; `total_amount`; `total_quantity`; `status` CHECK; `payment_method`; `customer_name`; `user_id`; `note`; timestamps | FK → `stores`, `users`; CHECK type ∈ sale/purchase, status ∈ pending/completed/cancelled |
| 8 | `order_items` | `order_item_id` PK; `order_id` FK; `product_id` FK; `quantity`; `unit_price`; `unit_cost`; `discount_percent`; **`line_total` computed persisted**; `created_at` | UNIQUE `(order_id, product_id)`; CHECK 0 ≤ discount ≤ 100 |
| 9 | `forecasts` | `forecast_id` PK; `store_id`; `product_id`; `model_name` CHECK; `forecast_date`; `horizon_days`; `predicted_quantity`; `lower_bound`; `upper_bound`; `recommended_import_qty`; `rmse`; `mae`; `mape`; `trained_at` | UNIQUE `(store_id, product_id, model_name, forecast_date)` |
| 10 | `alerts` | `alert_id` PK; `store_id`; `product_id`; `alert_type` CHECK; `severity` CHECK; `title`; `message`; `expiry_date`; `current_stock`; `threshold_value`; `is_read`; `is_resolved`; `resolved_at` | CHECK `resolved_at` ≠ NULL ⇔ `is_resolved = 1` |
| 11 | `transfer_requests` | `transfer_id` PK; `transfer_code`; `from_store_id`; `to_store_id`; `product_id`; `quantity`; `expiry_date`; `status` CHECK; `priority` CHECK; `reason`; `note`; 5 cặp người/thời điểm (requested, approved, rejected, shipped, received) | 5 FK → `users` đều NO ACTION; CHECK `from_store_id <> to_store_id`, quantity > 0 |

- **3.2.11 Chuẩn hóa:** mọi bảng đạt 1NF/2NF/3NF; khóa đơn `IDENTITY`; thông tin danh mục/cửa hàng tách riêng; `line_total` là cột sinh để tránh lệch công thức.
- **3.2.12 Ràng buộc và chỉ mục:** PK/FK, CHECK trạng thái, UNIQUE mã, DEFAULT `SYSDATETIME()`, filtered index cho cột NULL, chỉ mục theo `store_id`, `product_id`, `expiry_date`, `status`.
- **3.2.13 View dùng chung:** `v_daily_sales`, `v_expiring_inventory`, `v_inventory_summary`, `v_spoilage_risk` (công thức rủi ro duy nhất), `v_top_selling`.
- > [Hình 3.2] Lược đồ quan hệ sau chuẩn hóa.

### 3.3 Kiến trúc hệ thống Client – Server – Database

- **3.3.1 Kiến trúc ba lớp:** React SPA → FastAPI (4 chốt: Pydantic, JWT, quyền, router) → `DbSession.call()` → Stored Procedure → SQL Server; dịch vụ ngoài Gemini/SMTP cô lập sau service có timeout.
- Lý do 100% Stored Procedure: logic nghiệp vụ một chỗ, tham số hóa chống chèn SQL, tái sử dụng execution plan, đúng yêu cầu GVHD.
- Triển khai: dev Vite 3000 proxy sang 8000; build `dist` tĩnh; kết nối ODBC 18, `autocommit=True`, `raw_connection()`.
- > [Hình 3.3] Sơ đồ kiến trúc ba lớp Client – Server – Database.

- **3.3.2 Thiết kế API:** prefix `/api/v1/`; hơn 100 endpoint; thứ tự khai báo route đặc biệt trước route có tham số; lỗi nghiệp vụ map 50001–50005 → 404/409/422.
- **3.3.3 Thuật toán và dịch vụ:**
  - Rủi ro hao hụt: `sellable_qty = MIN(quantity, daily_demand × days_left)`; `loss_value = unsold_qty × unit_cost`; `risk_score = 100 × (0,7 × unsold/quantity + 0,3 × (1 − days_left/30))`; ngưỡng ≥70 high, ≥40 warning.
  - Gợi ý điều chuyển: `days_cover`; `@TargetDays = 14`; ghép hạng; urgency → shortage → distance.
  - Tốc độ bán tương đối: `demand_category` so với trung bình cùng sản phẩm (≥115% HIGH, ≤85% LOW); `LOW → HIGH` → CRITICAL; router trả `tags`.
  - ĐVT thông minh: `330ml → lon`, nước → `chai`, thịt → `kg`, Dairy → `hộp`, bánh/kẹo → `gói`.
  - RBAC kế thừa: `sp_Users_UpdatePermissionsByRole` lan cho mọi tài khoản `is_active = 1` cùng vai trò; owner không kế thừa.
  - Cache mùa vụ 300 giây theo `store_id`.
- **3.3.4 Thiết kế giao diện:** nguyên tắc LHU Blue, dark mode, responsive; sơ đồ điều hướng; wireframe các màn hình chính.
- > [Hình 3.4] Sơ đồ điều hướng · [Hình 3.5] Wireframe Dashboard.

### 3.4 Biểu đồ hoạt động và biểu đồ tuần tự

- Luồng điều chuyển 5 bước (phân làn staff / owner-manager / hệ thống) + ba nhánh ngoại lệ.
- Biểu đồ tuần tự: đăng nhập, xem báo cáo hao hụt (3 API song song), chatbot (đường nhanh vs đường đầy đủ, timeout 15 giây).
- > [Hình 3.6] Activity điều chuyển · [Hình 3.7] Sequence đăng nhập · [Hình 3.8] Sequence báo cáo · [Hình 3.9] Sequence chatbot.

### 3.5 Tổng kết chương

- Chốt 3 tầng thiết kế: use case → dữ liệu → kiến trúc; làm cơ sở triển khai ở Chương 4.

---

## Chương 4. TRIỂN KHAI ỨNG DỤNG HỆ THỐNG

### 4.1 Kết quả huấn luyện, dự báo và triển khai mô hình

- **4.1.1 Pipeline:** import Kaggle 912.999 dòng → reindex 1.826 ngày → train 100 cặp → backtest mốc 01/10 → dự báo 3.000 dòng/30 ngày.
- **4.1.2 Kết quả ba mô hình** (bảng 4.1):

| Mô hình | RMSE | MAE | MAPE | Số cặp thắng |
|---------|------|-----|------|--------------|
| Prophet | 9,97 | 7,94 | 10,43% | 97/100 |
| XGBoost | 10,98 | 8,77 | 11,69% | 3/100 |
| ARIMA | 20,20 | 16,44 | 23,77% | 0/100 |

- Nhận xét: Prophet thắng 97/100; 59 cặp chênh < 1,0 RMSE; 3 cặp XGBoost thắng là (45,2), (13,7), (28,4) — **kết quả thực nghiệm đảo ngược kỳ vọng Chương 2**.
- **4.1.3 Triển khai bảng dự báo:** 3.000 dòng (2.970 Prophet + 30 XGBoost), khung 21/11–20/12/2026; mỗi ngày một giá trị, không chia đều tháng.
- **4.1.4 Dự báo mùa vụ:** 200 dòng = 50 SP × 4 mùa; chỉ số tương đối + xếp hạng top/bottom 20%; cache 300 giây; tự làm mới 5 phút.
- > [Hình 4.1] Biểu đồ Prophet 30 ngày · [Hình 4.2] Tab dự báo mùa vụ.

### 4.2 Các tính năng nổi bật của hệ thống

- **4.2.1 Điều chuyển hàng 5 bước:** Đề xuất → Chờ duyệt → Đã duyệt → Đang chuyển → Đã nhận; trừ/cộng kho FEFO trong 1 transaction; nút theo trạng thái **và** vai trò.
- **4.2.2 Gợi ý điều chuyển có thẻ nhãn:** 20 gợi ý = **8 CRITICAL / 9 WARNING / 3 NORMAL**; 8/8 CRITICAL là `LOW → HIGH`; dòng đầu SP0025 NH02 → CH03, 9,9 km, phủ 1,08 ngày, 122,667 → 123; tags `["Khẩn cấp","Bán rất chạy tại CH03","Bán chậm tại NH02"]`.
- **4.2.3 Báo cáo rủi ro hao hụt:** khung 30 ngày **331.239 đơn vị · 8.877.108.500 đ tồn · 834.809.519 đ nguy cơ (9,4%) · 648 lô · 290 lô cần xử lý**; Drawer xử lý; XLSX/PDF/CSV.
- **4.2.4 Người dùng, RBAC kế thừa, email:** 2 tab; lan quyền 3/3 staff, 2/2 manager; 3 chốt chống tự khoá mình; email best-effort.
- **4.2.5 Chatbot & realtime:** đường nhanh 10–144 ms thay vì ~4.500 ms; timeout 15 giây; WebSocket `/ws/alerts`.
- **4.2.6 Bộ lọc cửa hàng đồng bộ:** `StoreFilter.jsx` dùng chung 6 nơi; 5 endpoint dashboard cùng `scope`; dự báo 97 → **10 cặp**; bán chạy 21.165 → **1.893**; hao hụt 331.239 → **36.142**.
- **4.2.7 Tạo đơn từ Excel/CSV:** 3 cột; tối đa 5 MB/500 dòng; giá lấy từ `products`; `total_amount = 196.500 đ` khớp `SUM(line_total)`; 7 nhóm lỗi 400 tiếng Việt; Toast sau 208 ms.
- **4.2.8 Chuẩn hóa tiền tệ:** `1.420.000.000 đ`; compact `2,16 tỷ đ` / `842 triệu đ`; một nguồn `utils/format.js`; build 986,91 kB.
- > [Hình 4.3] Trang điều chuyển · [Hình 4.4] Thẻ nhãn gợi ý AI · [Hình 4.5] Báo cáo hao hụt · [Hình 4.6] Modal tạo đơn từ Excel.

### 4.3 Triển khai hệ thống

- **4.3.1 Môi trường và mã nguồn:** Python 3.14.7, Node 24, SQL Server 2025 Express; cấu trúc `backend/app`, `frontend/src`, `database/03-migrations` (010–022), `ai-model/scripts`.
- **4.3.2 Cơ sở dữ liệu:** 11 bảng · 5 view · 96 SP · 22 migration; dữ liệu hiện tại 17.850 đơn, 892.499 dòng hàng, 3.000 dự báo, 275 cảnh báo.
- **4.3.3 Máy chủ và API:** `DbSession` + pyodbc; xử lý lỗi tiếng Việt; smoke test 48/48 đọc + 29/29 ghi.

### 4.4 Kịch bản trình diễn

- 15 bước: đăng nhập 3 vai trò → dashboard lọc chi nhánh → sản phẩm/kho → cảnh báo → dự báo + mùa vụ → điều chuyển 5 bước → gợi ý AI → tạo đơn tay → tạo đơn Excel → báo cáo hao hụt + xuất XLSX → bán chạy → người dùng/phân quyền → chatbot → dark mode/responsive.

### 4.5 Tổng kết chương

- Hệ thống chạy được end-to-end với dữ liệu thật; các số liệu đo được dùng làm căn cứ đánh giá ở Chương 5.

---

## Chương 5. ĐÁNH GIÁ KẾT QUẢ VÀ HƯỚNG PHÁT TRIỂN

### 5.1 Phương pháp đánh giá mô hình dự báo

- **5.1.1 Ba độ đo và ý nghĩa:**
  - **RMSE = √[(1/n)·Σ(y_i − ŷ_i)²]** — phạt nặng sai số lớn, phù hợp khi hết hàng đắt hơn dự báo thấp.
  - **MAE = (1/n)·Σ|y_i − ŷ_i|** — cùng đơn vị dữ liệu; MAE 7,94 nghĩa là lệch trung bình 7,94 đơn vị/ngày.
  - **MAPE = (100/n)·Σ|(y_i − ŷ_i)/y_i|** — không phụ thuộc đơn vị; không xác định khi y_i = 0 (dữ liệu đã kiểm tra có 0 ngày bán = 0).
  - Bổ sung **số cặp thắng** theo RMSE để tránh trung bình bị kéo bởi vài cặp sai số rất thấp.
- **5.1.2 Quy trình chia tập:** mốc 01/10 (1.734 train / 92 test), tune trên validation, reindex 1.826 ngày, chuẩn hóa tính từ train — ba nguyên tắc chống rò rỉ dữ liệu.
- **5.1.3 Kết quả:** bảng 5.1 (Prophet 9,97 / 7,94 / 10,43% / 97; XGBoost 10,98 / 8,77 / 11,69% / 3; ARIMA 20,20 / 16,44 / 23,77% / 0).
- **5.1.4 Diễn giải và giới hạn:** Prophet thấp hơn XGBoost 9,2% RMSE, thấp hơn ARIMA 50,6%; giải thích đệ quy vs trực tiếp; **phân biệt rõ** chỉ số tập test nội bộ với kiểm chứng ngoài mẫu (bảng dự báo 21/11–20/12/2026, bán hàng kết thúc 20/11/2026 → `mape: null`).
- > [Hình 5.1] Biểu đồ so sánh RMSE ba mô hình.

### 5.2 Đánh giá hệ thống

- **5.2.1 Chiến lược kiểm thử:** ba tầng (đơn vị/API, tích hợp, giao diện) + kiểm thử hồi quy.
- **5.2.2 Kết quả theo nhóm chức năng:** **212 ca**, phân bố theo 9 nhóm; bảng 5.2.
- **5.2.3 Ca tiêu biểu:** 12 ca (TC01–TC12) — đăng nhập, phân quyền, điều chuyển, gợi ý AI, Excel, định dạng tiền… bảng 5.3.
- **5.2.4 Hiệu năng:** bảng 5.4 — dashboard ~350 ms, dự báo mùa vụ 3.086 ms lần đầu / 45 ms cache, chatbot 10–144 ms đường nhanh, 1,7 s đường đầy đủ.
- **5.2.5 Giao diện:** build PASS 986,91 kB, lint 0 error; dark mode; responsive 360 px; tìm kiếm bỏ dấu.
- **5.2.6 Mức độ hoàn thành mục tiêu:** đủ 9 module; 100% SP; dữ liệu tới 20/11/2026.
- **5.2.7 Ưu điểm:** Prophet 97/100; gợi ý điều chuyển đa tiêu chí + tags; bộ lọc cửa hàng đồng bộ; tạo đơn từ tệp dùng lại `sp_Orders_Create`; RBAC kế thừa; Excel chuyên nghiệp; định dạng tiền thống nhất; chatbot nhanh.
- **5.2.8 Nhược điểm và hạn chế:** chưa kiểm chứng ngoài mẫu 2026; censored demand không xảy ra; giá mô phỏng; `max_stock` bị cap 100/100 cặp; khoảng cách giả lập; denylist logout trong RAM; PDF giới hạn 1.000 dòng.
- **5.2.9 Bài học kinh nghiệm:** độ dài chuỗi quyết định Prophet từ hạng 3 lên hạng 1; chọn tham số trên validation; đọc cảnh báo thư viện; giữ SQL ASCII + i18n.

### 5.3 Hướng phát triển

- Huấn luyện lại Prophet trên dữ liệu 2026, lịch backtest định kỳ, đo MAPE ngoài mẫu khi có dữ liệu tháng 12/2026.
- Thay khoảng cách giả lập bằng GPS thật; tối ưu lịch trình nhiều điểm.
- PWA/offline cho kiểm kê; 2FA + rate limiting; denylist sang bảng CSDL dùng chung.
- Client Portal, hóa đơn điện tử, dữ liệu thời tiết cho mùa vụ.

### 5.4 Kết luận

- Tóm tắt kết quả đạt được, khẳng định mục tiêu, nêu hướng tiếp tục.

---

## TÀI LIỆU THAM KHẢO (IEEE)

[1] Kaggle, "Walmart Store Sales – Time Series Forecasting", 2017.
[2] S. J. Taylor and B. Letham, "Forecasting at scale", *The American Statistician*, 2018.
[3] T. Chen and C. Guestrin, "XGBoost: A Scalable Tree Boosting System", *KDD*, 2016.
[4] G. E. P. Box et al., *Time Series Analysis: Forecasting and Control*, 5th ed., Wiley, 2015.
[5] Microsoft, "SQL Server 2025 / ODBC Driver 18 Documentation", learn.microsoft.com.
[6] FastAPI, "FastAPI Documentation", fastapi.tiangolo.com.
[7] React Team, "React 19 Documentation", react.dev; Vite, "Vite 8 Documentation", vitejs.dev.
[8] Tailwind Labs, "Tailwind CSS 3.4 Documentation", tailwindcss.com/docs.
[9] Google, "Gemini API Documentation", ai.google.dev.
[10] M. Fowler, *UML Distilled*, 3rd ed., Addison-Wesley, 2003; A. Silberschatz et al., *Database System Concepts*, 7th ed., 2019.

## PHỤ LỤC

- Phụ lục A: Danh sách migration `010`–`022`.
- Phụ lục B: Nhóm 96 Stored Procedure.
- Phụ lục C: Bảng mã lỗi nghiệp vụ 50001–50005.
- Phụ lục D: Hướng dẫn chạy hệ thống (`start_all.bat`, `sqlcmd`, `uvicorn`, `npm run dev`).
- Phụ lục E: Bảng đối chiếu số liệu chính.

# Dàn ý báo cáo đồ án — Supply Chain Spoilage Predictor

> **Mục đích:** Dàn ý chi tiết để soạn báo cáo Word, giữ nguyên cấu trúc chương/mục của form mẫu `docs/EMS-Final.docx` nhưng thay toàn bộ nội dung bằng đề tài thực tế.
> **Cập nhật:** 07/12/2026 · dữ liệu bán hàng hiện tại **2022-01-01 → 20/11/2026** (nguồn Kaggle gốc 2013–2017 dời +3.287 ngày).
> **Quy ước chèn vào Word:** các dòng `> [Hình ...]` là chỗ chèn ảnh/biểu đồ; các dòng `> [Bảng ...]` là chỗ chèn bảng. Số liệu trong ngoặc đã đối chiếu với CSDL và API, có thể dùng trực tiếp.

---

## Mục lục (đề xuất)

- LỜI MỞ ĐẦU
- Chương 1. TỔNG QUAN ĐỀ TÀI VÀ KHẢO SÁT HỆ THỐNG
- Chương 2. CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ SỬ DỤNG
- Chương 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG
- Chương 4. TRIỂN KHAI ỨNG DỤNG HỆ THỐNG
- Chương 5. KIỂM THỬ, ĐÁNH GIÁ VÀ HƯỚNG PHÁT TRIỂN
- TÀI LIỆU THAM KHẢO
- PHỤ LỤC

Danh mục hình · Danh mục bảng · Danh mục từ viết tắt (API, JWT, RBAC, SP, FEFO, ĐVT).

---

## LỜI MỞ ĐẦU

### Lý do chọn đề tài

- Hao hụt thực phẩm là vấn đề toàn cầu: hàng thực phẩm bị bỏ đi do quá hạn, tồn kho phân bổ sai giữa các cửa hàng, thiếu dự báo nhu cầu theo mùa vụ.
- Các chuỗi cửa hàng bán lẻ/F&B quy mô vừa thường quản lý bằng Excel + trao đổi qua Zalo/Email → không có cái nhìn theo thời gian thực, không truy xuất được lô hàng sắp hết hạn, không đề xuất được điều chuyển giữa chi nhánh.
- Hệ thống thương mại sẵn có tập trung vào bán hàng/bán vé, thiếu module chuyên sâu cho **dự báo nhu cầu + kiểm soát hạn sử dụng + điều phối tồn kho nội bộ**.
- Đề tài xây dựng nền tảng quản trị chuỗi cung ứng chống lãng phí: dự báo bằng Prophet, cảnh báo theo FEFO, điều chuyển hàng có duyệt, báo cáo rủi ro hao hụt và trợ lý AI hỏi đáp kho.

### Mục tiêu nghiên cứu

- **Lý thuyết:** ứng dụng chuỗi thời gian (Prophet, XGBoost, ARIMA đối chứng) vào bài toán dự báo nhu cầu; phân tích ưu/nhược điểm của từng mô hình trên tập dữ liệu 5 năm.
- **Thực tiễn:** xây dựng Web App với các module: Dashboard, Sản phẩm/Kho/Cửa hàng, Đơn hàng, Cảnh báo hạn dùng, Dự báo & mùa vụ, Điều chuyển 5 bước + gợi ý AI, Báo cáo hao hụt & mặt hàng bán chạy, Quản lý người dùng/phân quyền, Chatbot AI, xuất báo cáo CSV/XLSX/PDF.
- Số liệu định hướng: **912.999 dòng giao dịch gốc**, **100 cặp (sản phẩm × cửa hàng)** huấn luyện, **MAPE 10,43%** trên tập test nội bộ, **11 bảng / 5 view / 96 Stored Procedure**, mọi thao tác nghiệp vụ đi qua SP.

### Đối tượng và phạm vi nghiên cứu

- **Đối tượng:** quy trình nhập – tồn – bán – điều chuyển – hết hạn trong chuỗi 10 cửa hàng, 50 sản phẩm, 8 nhóm hàng; dữ liệu Walmart Store Sales (Kaggle) gốc 2013–2017, hiện được dời lịch thành **2022–2026**.
- **Phạm vi:** hệ thống nội bộ phục vụ 3 vai trò `owner` / `manager` / `staff`. Không bao gồm bán lẻ trực tuyến B2C, cổng thanh toán, GPS/GPS thực, hóa đơn điện tử.
- Khoảng cách giữa các cửa hàng trong gợi ý điều chuyển là **số mô phỏng deterministic** (`fn_StoreDistanceKm`), chỉ dùng để xếp ưu tiên.

### Phương pháp nghiên cứu

- Khảo sát thực tế + phân tích dữ liệu Kaggle; mô hình hóa theo Agile/Sprint; phân tích thiết kế UML (Use Case, Activity Diagram) và ERD.
- Thực nghiệm: chia tập theo **mốc ngày** (không 80/20, không chia ngẫu nhiên), tune tham số trên validation, backtest 100 cặp.
- Kiểm thử hộp đen qua HTTP/Postman + smoke test đọc/ghi + kiểm thử trình duyệt; đối chiếu số liệu với CSDL bằng `sqlcmd`/pyodbc.

---

## Chương 1. TỔNG QUAN ĐỀ TÀI VÀ KHẢO SÁT HỆ THỐNG

### 1.1 Đặt vấn đề và tình hình ứng dụng công nghệ

- **Trong nước:** chuỗi F&B nhỏ lẻ dùng Excel/Google Sheet, cảnh báo hạn dùng thủ công, điều chuyển qua điện thoại → dễ trễ, dễ chuyển nhầm lô hết hạn.
- **Ngoài nước:** các nền tảng ERP/SaaS (SAP, Oracle NetSuite, Blue Yonder) mạnh về dự báo nhưng chi phí cao, không phù hợp quy mô vừa; hệ thống B2C (Walmart, Instacart) tập trung bán hàng, không giải quyết điều phối nội bộ.
- > [Hình 1.1] Biểu đồ dòng hao hụt từ nhập hàng đến bán/loại bỏ.

### 1.2 Khảo sát các hệ thống/phần mềm liên quan

- Nhóm thương mại quốc tế: **Blue Yonder**, **Oracle Retail** — dự báo mạnh, triển khai nặng.
- Nhóm nền tảng nội bộ Việt Nam: **Base.vn**, **1Office** — mạnh luồng phê duyệt, nhưng không có mô hình dự báo hay quản lý lô hạn dùng theo FEFO.
- Nhóm công cụ phổ thông: **Excel**, **Google Sheets** — linh hoạt nhưng không có RBAC, không real-time, không truy vết.

### 1.3 Phân tích ưu/nhược điểm

- Ưu điểm: tự động hóa luồng duyệt, báo cáo có sẵn, dễ dùng.
- Khuyết điểm: thiếu **(1)** dự báo nhu cầu theo ngày cho từng cặp sản phẩm–cửa hàng, **(2)** cảnh báo hạn dùng theo lô, **(3)** điều chuyển có duyệt kèm gợi ý AI, **(4)** đo rủi ro hao hụt bằng giá trị tiền.
- > [Bảng 1.1] Bảng khảo sát đối chiếu 4 tiêu chí trên các nhóm phần mềm.

### 1.4 Đề xuất giải pháp và kết luận

- Xây dựng nền tảng tích hợp: **FastAPI + React + SQL Server 2025 Express + Gemini API + WebSocket**, dữ liệu demo được làm mới tới năm 2026.
- Luồng khép kín: dự báo → đề xuất nhập/điều chuyển → cảnh báo hạn dùng → xử lý (khuyến mãi / điều chuyển / kiểm kê) → báo cáo rủi ro.
- > [Hình 1.2] Sơ đồ luồng nghiệp vụ tổng quát.

---

## Chương 2. CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ SỬ DỤNG

> Giữ nguyên các mục lý thuyết của `chuong-2-co-so-ly-thuyet.md` (không sửa chương này). Bổ sung/cập nhật các mục công nghệ thực tế bên dưới; phần dự báo đối chiếu với `docs/05-tham-khao/ket-qua-danh-gia-model.md`.

### 2.1 Phương pháp luận Agile/Scrum

- Backlog theo module (D1–D4 dữ liệu, M0–M3 mô hình, B1–B12 backend, F1–F3 frontend, I1 AI), mỗi Sprint 1–2 tuần, kiểm thử cuối Sprint.

### 2.2 Kiến trúc phân lớp

- Không dùng Clean Architecture/NestJS như form mẫu. Thực tế: **Router (FastAPI) → Service → DbSession(pyodbc) → Stored Procedure (SQL Server)**; Frontend React tách `pages/`, `components/`, `services/`, `utils/`.
- **100% thao tác dữ liệu nghiệp vụ qua `EXEC dbo.sp_...`**; router không viết SELECT/INSERT/UPDATE/DELETE trực tiếp, không dùng ORM cho nghiệp vụ.

### 2.3 Các mô hình dự báo

- **Prophet** (mô hình chính): `changepoint_prior_scale=0,01`, `seasonality_mode='multiplicative'`, `yearly_seasonality=20`, ngày lễ Hoa Kỳ.
- **XGBoost** (đối chứng): `lag_1..7, lag_14, lag_28, roll_mean_7/28, dow, month, is_weekend, trend, is_holiday`; yếu khi dự báo 30 ngày liên tục do đệ quy.
- **ARIMA** (đối chứng thống kê): cấu hình đơn giản, không bắt được mùa vụ năm.
- Kết quả 100 cặp: Prophet **RMSE 9,97 · MAE 7,94 · MAPE 10,43% · thắng 97/100**; XGBoost 10,98 / 8,77 / 11,69% / 3; ARIMA 20,20 / 16,44 / 23,77% / 0.
- Chương 2 giữ nguyên dự đoán "XGBoost là mô hình chính"; Chương 4 trình bày đây là **kết quả thực nghiệm đảo ngược kỳ vọng ban đầu** — giá trị của quá trình nghiên cứu.

### 2.4 Cơ sở dữ liệu SQL Server 2025 Express

- ODBC Driver 18 + `pyodbc`; `DbSession` bọc raw connection, engine `autocommit=True`, `nextset()` để đọc nhiều result set.
- Ràng buộc: `IDENTITY(1,1)`, `DATETIME2(7)`, `NVARCHAR`, `BIT`, `DECIMAL`; filtered unique index cho cột cho phép NULL (`expiry_date`, `email`); `CHECK` thay ENUM.
- Mọi SP có `BEGIN TRY … BEGIN CATCH` + `TRANSACTION`; mã lỗi `50001` NOT_FOUND → 404, `50002` DUPLICATE → 409, `50003` REFERENCED → 409, `50004` INVALID_STATE → 409, `50005` INVALID_INPUT → 422.
- Hiện có **11 bảng · 5 view · 96 Stored Procedure** (đếm thực tế 30/11/2026).

### 2.5 Backend FastAPI · Frontend React · AI & Real-time

- FastAPI 0.143 + Pydantic 2 + JWT (`access`/`refresh` có claim `type`) + `bcrypt` trực tiếp (không dùng passlib) + `fastapi-mail` (Gmail App Password).
- React 19 + Vite 8 + Tailwind 3.4 (`darkMode: 'class'`) + React Router 7 + Axios + Recharts; dev cổng 3000, proxy `/api` → 8000; màu chủ đạo xanh dương LHU `#2a5aaa`.
- Gemini API cho chatbot và tóm tắt khuyến nghị; timeout 15 giây chung cho 2 lần thử, chạy trong thread; WebSocket `/ws/alerts` đẩy cảnh báo realtime.

---

## Chương 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG

### 3.1 Xác định yêu cầu hệ thống

- **Actors:** `owner` (Chủ sở hữu), `manager` (Quản lý), `staff` (Nhân viên). Không có vai trò `admin`.
- **7 cờ quyền:** `can_edit_product`, `can_delete_product`, `can_view_report`, `can_manage_inventory`, `can_manage_order`, `can_manage_transfer`, `can_manage_user`.
- **Modules chức năng (9 nhóm):**
  1. Dashboard & KPI; 2. Sản phẩm/Nhóm hàng/Cửa hàng/Kho hàng; 3. Đơn hàng + import Excel/CSV; 4. Cảnh báo hạn dùng + lọc nhanh; 5. Dự báo 30 ngày + mùa vụ 4 quý; 6. Điều chuyển 5 bước + gợi ý AI; 7. Báo cáo hao hụt + bán chạy theo ngày; 8. Người dùng & phân quyền; 9. Chatbot + WebSocket + email.

### 3.2 Mô hình Use Case

- **Use Case Cấp 0:** bức tranh toàn cảnh 3 actor × 9 module.
  > [Hình 3.1] Biểu đồ Use Case tổng quát.
- **Đặc tả Use Case cốt lõi** (khuyến nghị 5–6 cái, theo đúng form mẫu bảng 7 dòng "Thuộc tính | Nội dung"):

| Use Case | Tác nhân | Trọng tâm luồng |
|----------|----------|-----------------|
| Đăng nhập & nhận JWT | Tất cả | `POST /auth/login` → access/refresh → `/auth/me` trả role + 7 cờ |
| Tạo yêu cầu điều chuyển | staff/manager | Chọn kho gửi/nhận, SP, SL; kiểm tồn kho; trạng thái `pending` |
| Duyệt điều chuyển | owner/manager | `pending → approved` hoặc `rejected`, ghi chú bắt buộc khi từ chối |
| Hoàn tất điều chuyển | staff | `shipping → completed`, trừ kho FEFO ở nguồn, cộng kho đích cùng transaction |
| Xem báo cáo rủi ro | có `can_view_report` | Lọc 7/30 ngày → KPI + biểu đồ + bảng 500 lô → Drawer xử lý |
| Cấp phép & phân quyền | owner | Chọn user → 7 công tắc → xác nhận → áp dụng cho toàn vai trò |

- > [Bảng 3.1] Đặc tả chi tiết từng Use Case (theo mẫu `EMS-Final.docx`).

### 3.3 Biểu đồ hoạt động — luồng điều chuyển 5 bước

1. **Đề xuất** (tạo yêu cầu, có thể điền sẵn từ gợi ý AI) →
2. **Chờ duyệt** (owner/manager duyệt hoặc từ chối) →
3. **Đã duyệt** →
4. **Đang chuyển** (staff xác nhận giao) →
5. **Đã nhận** (staff xác nhận nhận; SP trừ/cộng kho FEFO trong 1 transaction).

- Nhánh ngoại lệ: huỷ ở bước 1–2; từ chối có ghi chú; lỗi vượt tồn kho → HTTP 409 kèm thông báo tiếng Việt.
- > [Hình 3.2] Activity Diagram phân làn: staff · owner/manager · hệ thống.

### 3.4 Thiết kế CSDL

- **11 bảng:** `users`, `stores`, `categories`, `products`, `inventory`, `inventory_transactions`, `orders`, `order_items`, `forecasts`, `alerts`, `transfer_requests`.
- **5 view:** `v_daily_sales`, `v_expiring_inventory`, `v_inventory_summary` (và các view bổ trợ khác) + **`v_spoilage_risk`** (công thức rủi ro đặt duy nhất tại đây).
- **Từ điển dữ liệu:** trình bày theo mẫu `STT | Tên bảng | Tên thuộc tính | Giải thích | Kiểu dữ liệu | Ghi chú`. Nhấn mạnh:
  - `order_items.line_total` là **generated column** `quantity * unit_price * (1 - discount_percent/100)`, không được gán khi INSERT/UPDATE.
  - `inventory.expiry_date` + filtered unique index; `users.email` filtered unique index.
  - `transfer_requests` có 5 FK tới `users` đều `NO ACTION` (tránh lỗi 1785).
  - `uq_transactions_reference` gồm `store_id` vì một lần điều chuyển sinh 2 dòng giao dịch.
- **ERD** + chuyển sang lược đồ quan hệ + chứng minh 1NF/2NF/3NF (mọi bảng dùng khoá đơn `IDENTITY`, không có phụ thuộc một phần; thông tin danh mục/cửa hàng tách riêng).
  > [Hình 3.3] ERD · [Hình 3.4] Lược đồ quan hệ.
- **Ràng buộc toàn vẹn:** PK/FK, CHECK trạng thái (`pending/approved/rejected/shipping/completed/cancelled`), UNIQUE mã sản phẩm/đơn, DEFAULT `GETDATE()`, semantic integrity cho mã giao dịch.

### 3.5 Thiết kế thuật toán & dịch vụ

- **Vòng đời rủi ro hao hụt (`v_spoilage_risk`):** `daily_demand` ưu tiên Prophet, fallback trung bình 30 ngày quanh ngày bán cuối; `sellable_qty = MIN(quantity, daily_demand × days_left)`; `loss_value = unsold_qty × unit_cost`; `risk_score = 100 × (0,7 × unsold/quantity + 0,3 × (1 − days_left/30))`; ngưỡng `≥70 high`, `≥40 warning`.
- **Gợi ý điều chuyển (`sp_Transfer_SuggestAI`):** `days_cover = tồn /(dự báo/30)`; `@TargetDays = 14` (mặc định); dư/thiếu ghép theo hạng; ưu tiên sắp xếp **urgency → shortage_qty → distance_km**; `transfer_urgency` CRITICAL < 3 ngày, WARNING 3–7, NORMAL > 7.
- **Tốc độ bán tương đối (migration 022):** `demand_category_from/to` so nhu cầu/ngày của từng cửa hàng với trung bình của **chính sản phẩm đó** trên toàn chuỗi (`≥115%` HIGH · `≤85%` LOW); cặp `to=HIGH & from=LOW` bị đẩy **CRITICAL** bất kể số ngày phủ — tiêu chí thương mại, không chỉ cứu kho thiếu. Router trả thêm mảng `tags` để giao diện hiển thị badge.
- **Bộ lọc cửa hàng (migration 020/021):** `@StoreId INT = NULL` đặt **cuối** danh sách tham số của `sp_Dashboard_Overview`, `sp_Dashboard_Revenue`, `sp_Reports_TopSelling`, `sp_Forecasts_Seasonal`; filter của `TopSelling` áp cả câu fallback ngày; filter của `Seasonal` đặt ở bảng tạm `#tagged` để chỉ số mùa vụ tính lại trong phạm vi cửa hàng.
- **ĐVT thông minh:** ánh xạ tại router Python (không đổi SP/bảng) — `330ml → lon`, nước khác → `chai`, thịt/heo/bò → `kg`, sữa chua/kem ngành Dairy → `hộp`, bánh/kẹo/mì → `gói`, còn lại lấy `products.unit` chuẩn hoá (`hop → hộp`, `goi → gói`, `tube → tuýp`) hoặc `sản phẩm`.
- **RBAC kế thừa:** quyền thuộc về vai trò; `sp_Users_UpdatePermissionsByRole` lan tỏa cho mọi tài khoản `is_active=1` cùng role (`owner` không kế thừa); `sp_Users_Create` lấy bộ quyền đang dùng của vai trò.

---

## Chương 4. TRIỂN KHAI ỨNG DỤNG HỆ THỐNG

> Toàn bộ phần này có thể copy trực tiếp từ `docs/02-bao-cao/TOM-TAT-TINH-NANG.md` (đã viết sẵn dạng đoạn văn + bảng số liệu).

### 4.1 Cấu trúc mã nguồn

- `backend/app/` — `routers/`, `services/`, `schemas/`, `models/`, `database.py` (DbSession/pyodbc), `config.py`, `security.py`, `i18n/vi.json`.
- `frontend/src/` — `pages/`, `components/`, `services/api.js`, `utils/format.js`, `context/AuthContext`.
- `database/03-migrations/` — `010` analytics, `011` điều chuyển + mùa vụ, `012` làm mới cảnh báo, `013` users/email, `014` gợi ý AI, `015` báo cáo hao hụt, `016` bán chạy, `017` urgency/khoảng cách, `018` RBAC kế thừa, `019` tìm kiếm cảnh báo, `020` lọc cửa hàng cho dashboard/báo cáo, `021` lọc cửa hàng cho dự báo mùa vụ, `022` thẻ nhãn + tốc độ bán.
- `ai-model/scripts/` — huấn luyện, tune, dự báo 30 ngày; `scripts/shift_and_generate_2026.py` — làm mới lịch dữ liệu.
  > [Hình 4.1] Cây thư mục dự án.

### 4.2 Triển khai cơ sở dữ liệu và API

- 96 SP, 11 bảng, 5 view; mọi endpoint có prefix `/api/v1/`; lỗi nghiệp vụ map 50001–50005 sang HTTP 404/409/422.
- > [Hình 4.2] Screenshot `/docs` (FastAPI Swagger) · [Bảng 4.1] Danh sách endpoint theo module.

### 4.3 Triển khai dự báo & dữ liệu 2026

- Pipeline: import Kaggle **912.999 dòng** → reindex 1.826 ngày → train 100 cặp → backtest mốc `2017-10-01` (nay `2026-10-01`) → dự báo 3.000 dòng/30 ngày.
- Dời lịch 20/11/2026: +3.287 ngày, khối 2017 thay bằng 3.240 đơn/162.000 dòng của 2026 → **892.499 dòng** hiện tại; khung dự báo **21/11 → 20/12/2026**.
- Mô hình **chưa huấn luyện lại** trên 2026; chỉ số 9,97 / 7,94 / 10,43% là của lần chạy gốc; `forecast-vs-actual` trả `mape: null` do không giao khoảng.
- Tab mùa vụ: 200 dòng (50 SP × 4 mùa), cache 300 giây, tự làm mới mỗi 5 phút.
  > [Hình 4.3] Biểu đồ dự báo Prophet · [Hình 4.4] Tab dự báo mùa vụ.

### 4.4 Triển khai điều chuyển hàng & ĐVT thông minh

- Giao diện 2 tab: "Danh sách yêu cầu" (5 bước) và "Gợi ý từ AI" (hàng **badge nhãn màu**: Khẩn cấp · Cảnh báo · Tồn kho cao · Bán rất chạy · Bán chậm, chip km, câu giải thích trong tooltip, nút "Tạo yêu cầu" điền sẵn).
- Kết quả thực tế (target 14 ngày, limit 20): **8 CRITICAL / 9 WARNING / 3 NORMAL**; **8/8 CRITICAL đều là `LOW → HIGH`** (phủ 1,08–11,62 ngày); dòng đầu Rượu dừa cơ NH02 → CH03, 9,9 km, phủ 1,08 ngày, đề xuất 122,667 → làm tròn **123 lon**, tags `["Khẩn cấp","Bán rất chạy tại CH03","Bán chậm tại NH02"]`.
- ĐVT hiển thị đúng theo sản phẩm: `Nuoc sui 330ml → lon`, `Nuoc loc 500ml → chai`, `Thit bo → kg`, `Sua chua 500g → hộp`, `Keo mut → gói`; `reason` rút còn **161–165 ký tự** (trước đây 389–407), đủ để lưu ghi chú yêu cầu.
  > [Hình 4.5] Tab gợi ý AI với hàng nhãn màu · [Hình 4.6] Modal tạo yêu cầu điền sẵn.

### 4.5 Triển khai báo cáo & xuất Excel

- Báo cáo rủi ro hao hụt: 4 KPI, biểu đồ cột chồng, xu hướng, panel Gemini/fallback, bảng 500 lô, Drawer xử lý (Khuyến mãi 50/30/15% · Điều chuyển · Kiểm kê).
- Số liệu khung 30 ngày thực đo: **331.239 đơn vị · 8.877.108.500 đ tồn · 834.809.519 đ nguy cơ (9,4%) · 648 lô · 290 lô cần xử lý · 183 lô hết hạn · 261 lô nguy cơ cao**.
- Xuất XLSX riêng `_spoilage_xlsx()`: header `1F3864`, zebra, freeze `A4`, auto-filter, cột số thật, `Hạn sử dụng` dạng datetime, độ rộng tự co có chặn; tên file `Bao_Cao_Hao_Hut_YYYYMMDD_HHMM.xlsx`. CSV/PDF dùng tiêu đề ASCII để tránh lỗi font; PDF giới hạn 1.000 dòng.
- Bán chạy theo ngày: 16/11/2026 → **50 sản phẩm · 26.441 đơn vị · 1.016.451.000 đ** (Kẹo mút 888); 19/11 → 31.741 / 1.223.421.000 đ; 20/11 → 21.165 / 817.332.500 đ.
  > [Hình 4.7] Báo cáo hao hụt · [Hình 4.8] Trang bán chạy · [Hình 4.9] File Excel mẫu.

### 4.6 Triển khai người dùng, phân quyền & email

- `/users` có 2 tab: Danh sách (Thêm / Sửa tên+email / Khoá–Mở khoá, cột Ngày giờ tạo) và Cấp phép & Phân quyền (7 công tắc, xác nhận trước khi lưu, banner cảnh báo áp dụng cả vai trò).
- Chốt chống tự khoá mình ở router (403) + UI (disable/ẩn) + SP (luôn còn một owner hoạt động). Lan quyền thật: bật `can_view_report` cho 1 staff → **3/3 staff** nhận; manager **2/2**.
- Tạo tài khoản gửi email best-effort (không rollback nếu SMTP lỗi); `MAIL_PASSWORD` là App Password 16 ký tự.
  > [Hình 4.10] Tab phân quyền · [Hình 4.11] Hộp xác nhận "Áp dụng cho toàn vai trò".

### 4.7 Triển khai chatbot & realtime

- Đường nhanh cho câu ngoài nghiệp vụ: 4.500 ms → **10–144 ms**; chỉ nạp khối dữ liệu liên quan; `TYPO_MAP` ~45 mục; timeout 15 giây chung → câu "Hệ thống đang bận, vui lòng thử lại sau".
- WebSocket `/ws/alerts` đẩy cảnh báo mới; frontend có lọc nhanh 4 pill: Tất cả · Đã hết hạn · Sắp hết hạn · Tồn kho thấp.
  > [Hình 4.12] Chatbot · [Hình 4.13] Trang cảnh báo.

### 4.8 Triển khai bộ lọc cửa hàng đồng bộ

- Component dùng chung `components/common/StoreFilter.jsx` gắn vào 6 nơi: Dashboard, Mặt hàng bán chạy, Báo cáo hao hụt, Cảnh báo, Dự báo (tab mới nhất) và tab mùa vụ; tải `/stores` **một lần cho cả app** bằng promise ở module level.
- Backend: thêm `store_id` cho `/dashboard/overview`, `/dashboard/revenue`, `/reports/top-selling` (migration 020) và `/forecasts/seasonal` (migration 021); Dashboard gửi **cùng một `scope`** cho cả 5 endpoint.
- Đổi cửa hàng ở Dự báo phải `setPage(1)`; Mặt hàng bán chạy `setDate(null)`; cache mùa vụ `_CACHE` là **dict theo `store_id`** (300 giây).
- Số đo: dự báo 97 → **10 cặp**; bán chạy 21.165 → **1.893 đơn vị**; dashboard 17.850 → **1.785 đơn**; hao hụt 331.239 → **36.142 đơn vị**; top mùa Đông đổi từ "Bong bóng sáng" sang "Nước tăng lực".
  > [Hình 4.14] Dashboard lọc theo chi nhánh · [Hình 4.15] Tab mùa vụ giữ cùng phạm vi.

### 4.9 Triển khai tạo đơn hàng từ tệp Excel/CSV

- `POST /api/v1/orders/import-excel` (multipart) + `GET /api/v1/orders/import-template` (CSV UTF-8 BOM, 69 byte); modal `OrderImportModal.jsx` với dropdown cửa hàng, vùng kéo thả, nút tải tệp mẫu, bảng mô tả cấu trúc.
- Tệp 3 cột `product_code | quantity | discount_percent`, nhận `.xlsx/.xls/.csv`, tối đa **5 MB / 500 dòng**; kiểm **magic bytes** (`PK\x03\x04`, `D0 CF 11 E0`); CSV `utf-8-sig` → fallback `cp1258`.
- Giá bán và giá vốn lấy từ `products`; **không thêm procedure, không đổi schema** — dựng `ItemsJson` rồi gọi lại `sp_Orders_Create`.
- Đo thật: 201 với `total_amount = 196.500 đ` khớp `SUM(line_total)`; 7 nhóm lỗi trả **400** tiếng Việt; Toast xanh sau **208 ms**.
  > [Hình 4.16] Hộp thoại tạo đơn từ tệp · [Hình 4.17] Thông báo tạo đơn thành công.

### 4.10 Triển khai chuẩn hóa định dạng tiền tệ

- Một nguồn duy nhất `frontend/src/utils/format.js`: `formatCurrency` → `1.420.000.000 đ`; `formatCompactCurrency` tự chia đơn vị `nghìn tỷ → tỷ → triệu → nghìn`, giữ 2 chữ số thập phân → `2,16 tỷ đ`, `842 triệu đ`; `formatNumber(134377)` → `134.377`.
- Bỏ `formatDateTime` cục bộ ở `TransfersPage` (dùng helper chung) và `toFixed(3)` ở `SeasonalPanel` (dùng `formatNumber(v, 3)` → `1,015`); `formatNumber` mở rộng nhận số chữ số thập phân nhưng **giữ tương thích ngược**.
- Quét toàn bộ `frontend/src`: `Intl.NumberFormat` chỉ còn trong `format.js` (đều `vi-VN`), không còn `toLocaleString` trong code hiển thị; `toFixed` còn lại chỉ ở kích thước tệp (đơn vị kỹ thuật).
- `npm run build` PASS (**986,91 kB**), `npm run lint` 0 error.
  > [Hình 4.20] Bốn thẻ KPI Dashboard với định dạng tiền tệ chuẩn Việt Nam.

---

## Chương 5. KIỂM THỬ, ĐÁNH GIÁ VÀ HƯỚNG PHÁT TRIỂN

### 5.1 Kiểm thử hệ thống

- Smoke test: **48/48** check đọc + **29/29** check ghi; API điều chuyển **30/30**; API users/phân quyền **30/30**; skill kiểm thử AI riêng tại `KiemThu_AI_Cho_GVHD.md`.
- Test RBAC: staff gọi endpoint owner-only → 403; quyền mới có hiệu lực ngay với token đang dùng; tự khoá mình → 403; tài khoản bị khoá không đăng nhập được.
- Test điều chuyển: lỗi vượt tồn kho → 409 + thông báo tiếng Việt; 5 bước chuyển trạng thái đúng; tồn kho 489 → 484 / 1.179 → 1.184.
- Test tạo đơn từ tệp: xlsx và csv 2 dòng → 201, `total_amount = 196.500 đ` khớp `SUM(line_total)`; 7 nhóm lỗi (thiếu cột, mã lạ, trùng SP, số lượng âm, `.txt`, tệp rỗng, cửa hàng lạ) → **400** tiếng Việt; chưa đăng nhập → 401.
- Test bộ lọc cửa hàng: 5 endpoint dashboard cùng nhận `store_id`; dự báo 97 → **10 cặp**; bán chạy 21.165 → **1.893**; tab mùa vụ giữ đúng phạm vi và top sản phẩm đổi theo chi nhánh.
- Test định dạng: `2.160.000.000 → 2,16 tỷ đ`, `842.000.000 → 842 triệu đ`, `134377 → 134.377`, `1.420.000.000 → 1.420.000.000 đ`.
- Test giao diện: `npm run build` PASS (**986,91 kB**), `npm run lint` 0 error; Dark Mode, responsive 360 px; tìm kiếm bỏ dấu (`sua` → "Sữa chua 500g").
- > [Bảng 5.1] Bảng testcase theo mẫu `Mã TC | Tên kịch bản | Steps/Input | Expected | Thực tế | Trạng thái` (tối thiểu 8 ca như trên).

### 5.2 Đánh giá kết quả đạt được

- **So sánh với mục tiêu:** đầy đủ 9 module; 100% thao tác nghiệp vụ qua SP; dữ liệu hiện tại đến 20/11/2026 nên mọi widget "30 ngày gần nhất" đều có số.
- **Ưu điểm:** Prophet thắng 97/100 cặp; gợi ý điều chuyển xét cả mức khẩn cấp, khoảng cách, ĐVT và **tốc độ bán tương đối** (8/8 cặp CRITICAL là bán chậm → bán chạy); bộ lọc cửa hàng đồng bộ toàn hệ thống; tạo đơn từ tệp dùng lại đúng procedure tạo đơn; RBAC kế thừa giảm công cấu hình; báo cáo Excel chuyên nghiệp; định dạng tiền tệ thống nhất toàn giao diện; chatbot phản hồi nhanh.
- **Bài học nghiên cứu:** độ dài chuỗi (không phải tham số) quyết định Prophet từ hạng 3 lên hạng 1; chọn tham số trên validation, không trên test; MJ đọc cảnh báo của thư viện.

### 5.3 Hạn chế của hệ thống (phải nêu rõ)

1. **Chưa kiểm chứng ngoài mẫu trên 2026:** `forecast-vs-actual` trả `mape: null` (bán tới 20/11, dự báo từ 21/11); MAPE 10,43% là tập test nội bộ.
2. **Censored demand không xảy ra** trong Kaggle (0 ngày bán = 0) — khác thực tế bán lẻ.
3. **Giá trong DB là mô phỏng** theo nhóm hàng (Kaggle không có cột giá); mô hình chỉ dùng `quantity`.
4. **`max_stock` trong seed không cùng thang đo** với nhu cầu Kaggle → 100/100 cặp bị cap; cột `raw_need` trong `forecast_summary_30d.csv` giữ nhu cầu chưa cap.
5. **Khoảng cách 9,9 km là giả lập deterministic**, không phải GPS thật.
6. **Denylist logout nằm trong RAM** → restart server thì token cũ sống lại; chưa có 2FA/WAF/rate limiting.
7. **Xuất PDF giới hạn 1.000 dòng** do hiệu năng vẽ `Paragraph`; dùng CSV/XLSX cho tập lớn.

### 5.4 Định hướng phát triển tương lai

- Huấn luyện lại Prophet trên dữ liệu 2026 đã làm mới, thiết lập lịch backtest định kỳ và đo MAPE ngoài mẫu khi có dữ liệu tháng 12/2026.
- Thay khoảng cách giả lập bằng tọa độ GPS thực; tối ưu lịch trình điều chuyển nhiều điểm.
- Bổ sung PWA/offline cho kiểm kê tại kho; 2FA + rate limiting; đẩy denylist sang Redis/CSDL.
- Mở rộng Client Portal, hóa đơn điện tử, tích hợp dữ liệu thời tiết cho mùa vụ.

---

## TÀI LIỆU THAM KHẢO (IEEE, đề xuất)

[1] S. Kaggle, "Walmart Store Sales - Time Series Forecasting", 2017.  
[2] S. J. Taylor and B. Letham, "Forecasting at scale", *The American Statistician*, 2018.  
[3] T. Chen and C. Guestrin, "XGBoost: A Scalable Tree Boosting System", *KDD*, 2016.  
[4] G. E. P. Box et al., *Time Series Analysis: Forecasting and Control*, 5th ed., Wiley, 2015.  
[5] Microsoft, "SQL Server 2025 / ODBC Driver 18 Documentation", learn.microsoft.com.  
[6] FastAPI, "FastAPI Documentation — Security, Dependencies, Background Tasks", fastapi.tiangolo.com.  
[7] React Team, "React 19 Documentation", react.dev; Vite, "Vite 8 Documentation", vitejs.dev.  
[8] Tailwind Labs, "Tailwind CSS 3.4 Documentation", tailwindcss.com/docs.  
[9] Google, "Gemini API Documentation", ai.google.dev.  
[10] M. Fowler, *UML Distilled*, 3rd ed., Addison-Wesley, 2003; A. Silberschatz et al., *Database System Concepts*, 7th ed., 2019.

## PHỤ LỤC

- Phụ lục A: Script SQL tạo schema + migration `010`–`022` (tóm tắt, không chép toàn bộ).
- Phụ lục B: Danh sách 96 Stored Procedure theo nhóm.
- Phụ lục C: Kết quả backtest 100 cặp (`ai-model/outputs/model_metrics_all.csv`).
- Phụ lục D: Hướng dẫn chạy hệ thống (`start_all.bat`, `sqlcmd`, `uvicorn`, `npm run dev`).
- Phụ lục E: Bảng mã lỗi nghiệp vụ 50001–50005 và thông điệp tiếng Việt tương ứng.

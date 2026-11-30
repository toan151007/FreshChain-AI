# Tóm tắt tính năng hệ thống — Supply Chain Spoilage Predictor

> **Cập nhật:** 30/11/2026 · Dùng làm nguồn viết Chương 4 (Triển khai ứng dụng) cho báo cáo Word.
> **Quy ước số liệu:** mọi con số dưới đây đã đối chiếu với CSDL SQL Server (`spoilage_predictor`) hoặc gọi thật qua API. Số sai số mô hình là kết quả backtest gốc 03/10/2026, **chưa tính lại** sau khi dời lịch dữ liệu 20/11/2026.
> **Mốc dữ liệu hiện tại:** `orders` 17.850 đơn (2022-01-01 → 20/11/2026) · `order_items` **892.499** dòng (nguồn Kaggle gốc 912.999, sau khi thay khối 2017 bằng 162.000 dòng sinh lại của 2026) · `forecasts` 3.000 dòng (21/11 → 20/12/2026) · **11 bảng · 5 view · 96 Stored Procedure**.

---

## 1. Tổng quan kiến trúc và phân quyền nền tảng

- **Stack:** FastAPI 0.143 + React 19/Vite 8/Tailwind 3.4 + SQL Server 2025 Express (ODBC Driver 18, `pyodbc`) + Prophet/XGBoost/ARIMA + Gemini API + WebSocket.
- **Nguyên tắc cứng:** mọi thao tác dữ liệu nghiệp vụ đều gọi `EXEC dbo.sp_...`; router không viết raw SELECT/INSERT/UPDATE/DELETE, không dùng ORM cho nghiệp vụ; mọi API có prefix `/api/v1/`.
- **Mã lỗi nghiệp vụ** do `THROW` trong SP: `50001` → 404 · `50002`/`50003`/`50004` → 409 · `50005` → 422.
- **Phân quyền 3 vai trò:** `owner` / `manager` / `staff` (không có `admin`). 7 cờ quyền: `can_edit_product`, `can_delete_product`, `can_view_report`, `can_manage_inventory`, `can_manage_order`, `can_manage_transfer`, `can_manage_user`. `/auth/me` trả role + 7 cờ; router đọc lại `users` mỗi request nên quyền sửa có hiệu lực ngay với token đang dùng.

---

## 2. Kế thừa quyền theo vai trò (RBAC Inheritance) — 27/11/2026

### Vấn đề trước đây
Mỗi tài khoản lưu 7 cột `BIT` riêng. Cấp quyền cho một nhân viên thì nhân viên khác cùng vai trò không được hưởng; tạo tài khoản mới lại rơi về bộ mặc định. Muốn đồng bộ phải sửa từng người — dễ sót.

### Giải pháp
- Migration `018-rbac-inheritance.sql` thêm **`sp_Users_UpdatePermissionsByRole`**: ghi dòng đích rồi `UPDATE` mọi tài khoản `is_active = 1` cùng `role` (chỉ `manager` / `staff`), trả thêm result set `{affected_users, affected_role}`.
- Viết lại **`sp_Users_Create`**: bỏ qua 7 tham số quyền từ client, lấy **bộ quyền đang dùng** của một thành viên đang hoạt động đầu tiên cùng vai trò; chỉ dùng bộ mặc định cứng khi vai trò chưa có ai.
- **`owner` không kế thừa** — tránh một owner khoá quyền của owner còn lại. `affected_users = 1` khi sửa owner.

### Giao diện
- Tab "Cấp phép & Phân quyền" hiện **banner vàng** cảnh báo thay đổi sẽ áp dụng cho **tất cả** tài khoản cùng vai trò (kèm số người); riêng `owner` có chú thích "không dùng kế thừa quyền".
- Nút "Lưu thay đổi quyền" mở `ConfirmDialog` (`tone="warning"`, `icon="shield"`) trước khi gọi `PUT /users/{id}/permissions`; Toast báo *"Đã cập nhật quyền cho X tài khoản Nhân viên thành công."*
- Modal "Thêm tài khoản mới" **ẩn toàn bộ công tắc quyền**, chỉ ghi chú *"Quyền hạn sẽ được tự động thiết lập theo Vai trò"*.
- Đổi Vai trò trong tab Phân quyền tự nạp bộ quyền của vai trò mới (`changeDraftRole`), không ghi đè bằng cờ cũ.

### Chốt an toàn
- 3 chốt chống tự khoá mình vẫn giữ (403): tự đổi vai trò, tự tắt quyền đang bật, tự `is_active = false`.
- `PUT /users/{id}/permissions` trả `UserPermissionsResult` = `UserRead` + `affected_users` + `affected_role`.
- **Đo thật:** bật `can_view_report` cho 1 staff → **3/3 staff** nhận (manager **2/2**); tạo staff sau đó kế thừa đúng quyền; tự sửa role → **403**.

---

## 3. Điều chuyển hàng thông minh (Smart Transfer)

### 3.1 Luồng 5 bước có duyệt
`Đề xuất` → `Chờ duyệt` → `Đã duyệt` → `Đang chuyển` → `Đã nhận`. Nút thao tác đổi theo trạng thái **và** vai trò: `staff` thấy Gửi duyệt / Huỷ / Xác nhận giao / Xác nhận nhận; Duyệt & Từ chối chỉ cho owner/manager. `sp_Transfer_Complete` trừ kho nguồn theo **FEFO** và cộng kho đích cùng lô hạn trong **một transaction**.

### 3.2 Gợi ý AI (`sp_Transfer_SuggestAI`, migration 014 + 017)
- Chỉ số chính là **số ngày phủ** `days_cover = tồn /(dự báo/horizon)`, không so tồn tuyệt đối — chịu được nhu cầu khác nhau giữa các sản phẩm.
- `@TargetDays` mặc định **14** (không phải 30 — với 30 ngày thì 100/100 cặp đều thiếu, không có gợi ý). Giao diện cho chọn 7/14/21/30.
- Ghép cặp greedy theo hạng: cửa hàng dư xếp `surplus_qty DESC`, thiếu xếp `shortage_qty DESC`, ghép cùng `rn`; số lượng = `MIN(surplus, shortage)` → không vượt tồn nguồn.
- Chỉ dùng **Prophet** (`@ModelName = 'prophet'`) để đồng nhất với trang Dự báo; `NULL` cho phép trộn mô hình (không dùng trên web).

### 3.3 Mức khẩn cấp + khoảng cách (mới 27/11)
- `transfer_urgency` tính theo **cửa hàng nhận**: `days_cover < 3` → `CRITICAL`; `3..7` → `WARNING`; còn lại `NORMAL`. Đây là cột riêng với `priority` cũ (`urgent/high/normal/low` theo mốc 7/14/21) — `priority` vẫn giữ để prefill đúng form.
- `distance_km` từ hàm `dbo.fn_StoreDistanceKm` — **khoảng cách giả lập deterministic** (lưới 5 cột × 6 km, hàng × 9 km + offset theo `store_id`), không phải GPS thật. Mục đích: xếp ưu tiên, ghi rõ trong Chương 4.
- Thứ tự sắp xếp: **urgency → `shortage_qty DESC` → `distance_km ASC`** (bản cũ xếp theo số lượng, làm CRITICAL thiếu 5 đơn bị đẩy xuống dưới NORMAL thiếu 900).
- `urgency_label` tiếng Việt do router trả (`Khẩn cấp`/`Cảnh báo`/`Bình thường`); SQL chỉ trả mã ASCII.

### 3.4 Lý do gợi ý chi tiết
Router Python viết **4 câu**: (1) tình trạng kho nhận → (2) kho gửi → (3) khuyến nghị kèm km và mức phủ sau chuyển → (4) câu kết theo urgency. Tiền tố `[Gợi ý AI · <mức>]`. Đo thực tế **389–407 ký tự** + tiền tố, vẫn dưới `max_length = 500` của `TransferCreate.reason`.

### 3.5 Đơn vị tính (ĐVT) thông minh (mới 27/11)
- Backend `_display_unit()` (trong `transfer_router.py`) suy ra đơn vị từ **tên sản phẩm → danh mục → mã `unit` lưu trong DB** (chuẩn hoá bỏ dấu, chuyển `đ → d`). **Không đổi SP/bảng.**
- Ánh xạ thực tế: `Nuoc sui 330ml` → **lon**; `Nuoc loc 500ml` / nước, suối → **chai**; `Thit bo` / thịt/heo/bò → **kg**; `Sua chua 500g`, kem ngành Dairy → **hộp**; `Keo mut`, bánh, mì, hạt → **gói**; mã lưu `cai → cái`, `thung → thùng`, `tube → tuýp`, `bo → bó`; không xác định được → **"sản phẩm"**.
- ĐVT được dùng ở **mọi chỗ**: thẻ gợi ý, lý do 4 câu, ô "Có thể xuất"/"Cần nhập", form tạo yêu cầu. Số lượng làm tròn ở cả UI (`Math.round`) lẫn `_vi_num(..., 0)` → cùng hiển thị **123**, không còn "122,7 lon".

### 3.6 Kết quả thực đo
Target 14 ngày, limit 20: **1 CRITICAL / 15 WARNING / 4 NORMAL**. Dòng đầu: *Rượu dừa cơ* NH02 → CH03, **9,9 km**, phủ **1,08 ngày**, đề xuất 122,667 → **123 lon**. Form prefill đúng 123 / `urgent` / ghi chú đầy đủ.

---

## 4. Dự báo nhu cầu & mùa vụ

- **100 cặp** (10 sản phẩm × 10 cửa hàng, đủ 7 nhóm hàng) · **912.999 dòng gốc** · reindex đủ **1.826 ngày**, thiếu điền 0.
- Chia tập theo mốc ngày `2017-10-01` (nay `2026-10-01`), **không 80/20**; tune trên validation, không trên test.
- **Kết quả:** Prophet **RMSE 9,97 · MAE 7,94 · MAPE 10,43% · thắng 97/100**; XGBoost 10,98 / 8,77 / 11,69% / 3; ARIMA 20,20 / 16,44 / 23,77% / 0.
- **Prophet là mô hình chính** — đảo ngược dự kiến Chương 2 (XGBoost). Nguyên nhân: XGBoost đệ quy 30 ngày tích luỹ sai số; Prophet vốn đa bước + có yearly seasonality. Đây là điểm nhấn khoa học của Chương 4.
- Bài học: 1 năm dữ liệu → Prophet RMSE 23,20; 5 năm → 9,97 (−57%, từ hạng 3 lên hạng 1). `yearly_seasonality=True` tương đương `fourier_order=10`.
- Dự báo 30 ngày: **3.000 dòng**, mỗi cặp **30 giá trị khác nhau** (không phải trung bình tháng chia đều). Ngày 20/11/2026 dời khung sang **21/11 → 20/12/2026**.
- **Mùa vụ:** `sp_Forecasts_Seasonal` trả 200 dòng (50 SP × 4 mùa), nhãn tiếng Việt do `services/seasonal.py` dịch; cache RAM 300 giây (lần đầu 3.086 ms → 45 ms); frontend tự gọi lại mỗi **5 phút** kèm đồng hồ đếm ngược.
- **Trung thực số liệu:** mô hình **chưa được huấn luyện lại** trên dữ liệu 2026; `forecast-vs-actual` trả `mape: null` vì bán tới 20/11 còn dự báo từ 21/11 (không giao khoảng).

---

## 5. Báo cáo rủi ro hao hụt & xuất Excel

- Migration `015-spoilage-risk-report.sql`: **view `v_spoilage_risk`** chứa **duy nhất** công thức rủi ro, 2 SP chỉ lọc. Một dòng cho mỗi lô còn tồn (`quantity > 0` và có `expiry_date`).
- Công thức: `daily_demand` ưu tiên Prophet, fallback doanh số 30 ngày quanh **ngày bán cuối** (không `GETDATE()`); `sellable_qty = MIN(quantity, daily_demand × days_left)`; `loss_value = unsold × unit_cost`; `risk_score = 100 × (0,7 × unsold/quantity + 0,3 × (1 − days_left/30))`; ngưỡng `≥70 high`, `≥40 warning`, còn lại `safe`.
- `@Days` là cửa sổ hạn **tính tới tương lai**: `0` = lô hết hạn hôm nay + mọi lô đã hết hạn; `7`/`30` mở rộng. `handled_rate` là tỷ lệ **giá trị còn cứu được** (`1 − loss/total`), không phải lịch sử thao tác thủ công.
- Trang `/reports/spoilage`: lọc Hôm nay/7/30 ngày + Danh mục + Chi nhánh + Mức rủi ro; 4 KPI; biểu đồ cột chồng & đường xu hướng; panel **"Tóm tắt & Khuyến nghị thông minh"** (Gemini 10 giây, fallback luật tiếng Việt); bảng **500 lô**; Drawer xử lý **Khuyến mãi** (≤2 ngày: 50% · ≤7: 30% · còn lại 15%) / **Điều chuyển** → `/transfers` / **Kiểm kê** → `/inventory`.
- **Đo thực tế khung 30 ngày:** **331.239 đơn vị · 8.877.108.500 đ tồn kho · 834.809.519 đ nguy cơ (9,4%) · 648 lô · 290 lô cần xử lý · 183 lô hết hạn · 261 lô nguy cơ cao**.
- **Xuất tệp:** XLSX dùng đường riêng `_spoilage_xlsx()` (header `1F3864`, zebra `F8FAFC`, freeze `A4`, auto-filter, khổ ngang `fitToWidth=1`, cột số thật, `Hạn sử dụng` dạng datetime, tự co độ rộng có chặn); tên file `Bao_Cao_Hao_Hut_YYYYMMDD_HHMM.xlsx`. CSV/PDF dùng tiêu đề ASCII để reportlab không lỗi font; PDF tối đa 1.000 dòng.

---

## 6. Mặt hàng bán chạy theo ngày

- Migration `016-top-selling.sql`: `sp_Reports_TopSelling @Date`, `@Date = NULL` → **ngày bán gần nhất** (không `GETDATE()`); doanh thu lấy `SUM(line_total)` (generated column đã trừ discount), chỉ đơn `completed` + `sale`; chỉ lấy **ngày có dữ liệu thật**.
- Trang `/reports/top-selling` dùng chung thanh tab `ReportTabs.jsx` với báo cáo hao hụt; kiểu app điện thoại: nút quay lại · kính lúp · phễu lọc · hàng ngày `‹ Thứ Sáu, 20/11/2026 ›` (bấm mở date picker ẩn) · 3 ô tổng hợp · danh sách dọc chấm màu + tên + nhóm/mã + doanh thu + SL.
- Tìm kiếm **bỏ dấu tiếng Việt** (`sua` → "Sữa chua 500g"); lọc sắp xếp số lượng/doanh thu/tên; giới hạn 10/20/50/tất cả — chạy client, không gọi lại API.
- Ngày parse theo **giờ địa phương** (`parseISO` tách chuỗi) tránh lệch ngày do ISOUTC. Ngày không có đơn hiện khung riêng + nút "Về ngày có dữ liệu gần nhất".
- **Đo thực tế:** 16/11/2026 → **50 sản phẩm · 26.441 đơn vị · 1.016.451.000 đ** (Kẹo mút 888); 19/11 → **31.741 / 1.223.421.000 đ** (Cà phê sữa 1.104); 20/11 → **21.165 / 817.332.500 đ**.

---

## 7. Quản trị người dùng, email & chống tự khoá mình

- `/users` **2 tab**: *Danh sách tài khoản* (Thêm / Sửa **chỉ tên + email** / Khoá–Mở khoá; cột **Ngày giờ tạo** `dd/mm/yyyy HH:mm`; nút Xoá nằm trong modal Sửa) và *Cấp phép & Phân quyền*.
- Tạo tài khoản gửi email chào + thông tin đăng nhập qua `fastapi-mail` (Gmail **App Password 16 ký tự**); gửi **best-effort sau khi ghi DB**, SMTP lỗi không rollback; response `UserCreated` có `email_sent`/`email_message`.
- Giá trị mẫu trong `.env` bị coi là *chưa cấu hình* → API báo "Tạo thành công nhưng chưa gửi được mail"; test đường gửi dùng `MAIL_SUPPRESS_SEND=1`.
- Form Thêm dùng `noValidate` để thông báo lỗi tiếng Việt thống nhất; Email **bắt buộc lúc tạo**, không bắt buộc lúc sửa.
- Chống tự khoá: UI disable ô Vai trò + 7 công tắc + công tắc hoạt động, ẩn nút Xoá; payload tự sửa bỏ `role`/`is_active`/cờ quyền; router trả **403** nếu giá trị **thực sự đổi** (gửi nguyên trạng vẫn sửa được tên).

---

## 8. Cảnh báo, chatbot & realtime

- `AlertsPage`: 4 pill lọc nhanh **Tất cả · Đã hết hạn · Sắp hết hạn · Tồn kho thấp** (bấm gọi API ngay `?alert_type=`); bảng rút từ 7 → 4 cột; mức độ bằng chấm màu + chữ.
- Seed cũ sinh ngày 24/10/2026 → migration `012` + `scripts/refresh_alert_demo_data.py` làm mới ngày theo hôm nay, xoá cảnh báo `over_stock` rác (492 dòng), dàn `created_at` hai chiều (expired sau hạn, sắp hết trước hạn), hạ 8 cặp xuống dưới `min_stock` (≥1 đơn vị) để pill "Tồn kho thấp" có dữ liệu.
- Chatbot: **đường nhanh** cho câu ngoài nghiệp vụ **10–144 ms** (thay vì ~4.500 ms); chia từ khoá theo 6 khối, chỉ nạp khối liên quan; `TYPO_MAP` ~45 mục (cụm dài trước, ranh giới từ); gọi Gemini trong `ThreadPoolExecutor` với **hạn chung 15 giây cho 2 lần thử** → câu "Hệ thống đang bận, vui lòng thử lại sau"; frontend timeout 60 giây riêng URL `/chat`.
- WebSocket `/ws/alerts` đẩy cảnh báo realtime; đăng nhập yêu cầu JWT.

---

## 9. Kiểm thử & chất lượng

| Hạng mục | Kết quả |
|-----------|---------|
| Smoke test đọc / ghi | **48/48** · **29/29** |
| API điều chuyển | **30/30** |
| API users & phân quyền | **30/30** |
| RBAC lan quyền | staff **3/3** · manager **2/2** |
| Gợi ý AI (target 14) | **1 CRITICAL · 15 WARNING · 4 NORMAL** |
| Backtest 100 cặp | Prophet thắng **97/100** · MAPE **10,43%** |
| `npm run build` | PASS (≈957–963 kB) |
| `npm run lint` | **0 error** |
| CSDL | **11 bảng · 5 view · 96 SP** · 0 lỗi FK sau dời lịch 2026 |

### Hạn chế phải nêu trong Chương 4/5
1. MAPE 10,43% là **tập test nội bộ**, chưa kiểm chứng ngoài mẫu trên 2026 (`forecast-vs-actual` → `mape: null`).
2. **Censored demand không xảy ra** trong Kaggle (0 ngày bán = 0) — khác thực tế bán lẻ.
3. **Giá là mô phỏng** theo nhóm hàng; mô hình chỉ dùng `quantity`.
4. `max_stock` seed không cùng thang đo → 100/100 cặp bị cap; `raw_need` trong `forecast_summary_30d.csv` giữ nhu cầu chưa cap.
5. Khoảng cách điều chuyển là **số giả lập deterministic**, không phải GPS.
6. Denylist logout nằm trong RAM → restart server token cũ sống lại; chưa 2FA/rate limiting.
7. PDF giới hạn 1.000 dòng do hiệu năng vẽ `Paragraph`.

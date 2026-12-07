# Tóm tắt tính năng hệ thống — Supply Chain Spoilage Predictor

> **Cập nhật:** 07/12/2026 · Dùng làm nguồn viết Chương 4 (Triển khai ứng dụng) cho báo cáo Word.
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

### 3.4 Lý do ngắn + thẻ nhãn lý do (07/12/2026)
- Router Python rút `reason` từ **~400 ký tự xuống còn 161–165 ký tự**, ví dụ *"CH03 đang bán rất chạy mặt hàng này (76,1 lon/ngày), trong khi NH02 bán rất chậm (46,2 lon/ngày). Nên điều chuyển để tối ưu doanh thu."* Câu ngắn này là nội dung **lưu vào ghi chú** khi tạo yêu cầu, vẫn dưới `max_length = 500`.
- Thêm mảng **`tags`** (`list[str]` trong `TransferSuggestion`) do router dựng, **không dựng trong SQL** để tệp SQL giữ ASCII. Thứ tự cố định: mức khẩn cấp → `Tồn kho cao` → `Bán rất chạy tại <mã>` → `Bán chậm tại <mã>`.
- `Tồn kho cao` **chỉ thêm khi kho gửi dư ≥ 2 lần mức phục vụ mục tiêu** — mọi gợi ý đều dư ít nhất `@TargetDays` nên gắn cho tất cả thì nhãn vô nghĩa.
- Giao diện thay khối "Lý do gợi ý" dài bằng **hàng badge màu** (Khẩn cấp đỏ · Cảnh báo vàng · Tồn kho cao xanh dương · Bán rất chạy xanh lá · Bán chậm tím); câu giải thích đầy đủ nằm ở **tooltip** `title`. Màu chọn theo **tiền tố** nhãn (`startsWith`) vì nhãn có kèm mã cửa hàng.
- FE có **fallback tự dựng `tags` từ các cột số** (`suggestionTags`) cho payload cache cũ chưa có mảng `tags`.

### 3.5 Tiêu chí tốc độ bán tương đối (migration 022)
- `sp_Transfer_SuggestAI` trả thêm **`demand_category_from` / `demand_category_to`** (`HIGH` / `MEDIUM` / `LOW`): so nhu cầu/ngày của từng cửa hàng với **mức trung bình của chính sản phẩm đó trên toàn chuỗi**.
- Ngưỡng: `>= 115%` → `HIGH`, `<= 85%` → `LOW`, còn lại `MEDIUM`. **Không dùng ngưỡng tuyệt đối** — sản phẩm bán 800/ngày sẽ "HIGH" ở mọi chi nhánh và nhãn mất ý nghĩa (cùng bài học với chỉ số mùa vụ).
- **Đẩy `transfer_urgency` lên `CRITICAL`** khi `to = HIGH` và `from = LOW`, **bất kể số ngày phủ** — tiêu chí thương mại: hàng nằm nơi khó bán thì chuyển sang nơi bán tốt để tối ưu doanh thu, không chỉ cứu kho thiếu.
- `ORDER BY`: nhóm `LOW → HIGH` lên đầu, rồi `< 3 ngày` → `<= 7 ngày` → còn lại, sau đó `shortage_qty DESC`, `distance_km ASC`. Lặp lại đúng biểu thức `CASE` (câu có `TOP` không dùng alias trong `ORDER BY`).

### 3.6 Đơn vị tính (ĐVT) thông minh (mới 27/11)
- Backend `_display_unit()` (trong `transfer_router.py`) suy ra đơn vị từ **tên sản phẩm → danh mục → mã `unit` lưu trong DB** (chuẩn hoá bỏ dấu, chuyển `đ → d`). **Không đổi SP/bảng.**
- Ánh xạ thực tế: `Nuoc sui 330ml` → **lon**; `Nuoc loc 500ml` / nước, suối → **chai**; `Thit bo` / thịt/heo/bò → **kg**; `Sua chua 500g`, kem ngành Dairy → **hộp**; `Keo mut`, bánh, mì, hạt → **gói**; mã lưu `cai → cái`, `thung → thùng`, `tube → tuýp`, `bo → bó`; không xác định được → **"sản phẩm"**.
- ĐVT được dùng ở **mọi chỗ**: thẻ gợi ý, lý do 4 câu, ô "Có thể xuất"/"Cần nhập", form tạo yêu cầu. Số lượng làm tròn ở cả UI (`Math.round`) lẫn `_vi_num(..., 0)` → cùng hiển thị **123**, không còn "122,7 lon".

### 3.7 Kết quả thực đo
Target 14 ngày, limit 20, model Prophet: **20 gợi ý = 8 CRITICAL + 9 WARNING + 3 NORMAL**. **Cả 8 cặp CRITICAL đều là `LOW → HIGH`** (phủ 1,08–11,62 ngày, tức có cặp vượt 7 ngày vẫn CRITICAL đúng thiết kế). Dòng đầu: `SP0025` (Rượu dừa cơ) NH02 → CH03, **9,9 km**, phủ **1,08 ngày**, thiếu 983, đề xuất 122,667 → **123 lon**, tags `["Khẩn cấp","Bán rất chạy tại CH03","Bán chậm tại NH02"]`. Form prefill đúng 123 / `urgent` / ghi chú đầy đủ.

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

## 9. Bộ lọc cửa hàng đồng bộ toàn hệ thống (06/12/2026)

### 9.1 Vấn đề
- Trước khi đồng bộ, mỗi trang xử lý phạm vi một kiểu: Cảnh báo & Báo cáo hao hụt đã có lọc chi nhánh; **Dashboard và Mặt hàng bán chạy chỉ có số toàn chuỗi**; Dự báo có lọc nhưng **tab mùa vụ không nhận cùng lựa chọn** → chuyển tab là đổi phạm vi mà người dùng không biết.
- Mỗi trang tự gọi `/stores` riêng → chuyển qua 5 trang phát sinh 5 request giống nhau.

### 9.2 Đưa phạm vi xuống tầng dữ liệu
- Migration `020-store-filters.sql` `CREATE OR ALTER` **3 procedure** thêm `@StoreId INT = NULL`: `sp_Dashboard_Overview`, `sp_Dashboard_Revenue`, `sp_Reports_TopSelling`. Migration `021-forecast-store-filter.sql` thêm `@StoreId` cho `sp_Forecasts_Seasonal`. `sp_Reports_SpoilageRisk/SpoilageSummary`, `sp_Forecasts_Latest`, `sp_Dashboard_TopProducts/Expiring/AlertsSummary/LowStock` **đã có từ trước**.
- **Tham số có default luôn đặt CUỐI** danh sách tham số — chèn vào giữa làm lời gọi đặt vị trí lệch nghĩa mà SQL Server không báo lỗi.
- `sp_Reports_TopSelling`: filter áp vào **cả câu fallback `MAX(order_date)`** lẫn câu SELECT. Nếu chỉ lọc câu SELECT, chọn chi nhánh không bán trong ngày bán gần nhất của toàn chuỗi sẽ ra bảng rỗng.
- `sp_Dashboard_Overview`: `total_products` đổi nghĩa thành "số sản phẩm đang có tồn kho ở cửa hàng đó", `total_stores` = 1 (0 nếu id không tồn tại) — đúng phạm vi một cửa hàng.
- `sp_Dashboard_Revenue`: filter đặt ở `WHERE`, **ngoài `CROSS APPLY` dựng bucket** → ranh giới ngày/tuần/tháng/năm không đổi.
- `sp_Forecasts_Seasonal`: filter ở bước dựng `#tagged`, mọi bảng tạm phía sau thu hẹp theo; **chỉ số mùa vụ tính lại trong phạm vi cửa hàng** (mẫu số là tỷ trọng của chính cửa hàng đó).

### 9.3 Giao diện & cache
- Component dùng chung **`frontend/src/components/common/StoreFilter.jsx`**: dropdown "Tất cả cửa hàng" + danh sách, tải `/stores?page_size=100` **một lần cho cả app** bằng promise ở module level (lỗi thì reset để lần sau thử lại); nhận `value`/`onChange` dạng **chuỗi** (`''` = toàn chuỗi).
- Gắn vào `DashboardPage`, `TopSellingPage`, `SpoilageReportPage`, `AlertsPage`, `ForecastsPage` (tab mới nhất) và `SeasonalPanel` (tab mùa vụ). Hai tab Dự báo dùng **chung một `storeId`** ở trang cha.
- Đổi cửa hàng ở Dự báo phải `setPage(1)` (một chi nhánh chỉ có 10 cặp, đang ở trang 5 sẽ ra bảng rỗng); `SeasonalPanel` reset `seasonCode`; Mặt hàng bán chạy `setDate(null)` để lấy ngày bán gần nhất **của chi nhánh đó**.
- `services/seasonal.py`: `_CACHE` đổi từ 1 ô sang **dict theo `store_id`** (cache 300 giây) — payload mỗi cửa hàng khác nhau, dùng chung sẽ trả nhầm dữ liệu toàn chuỗi.
- `DashboardPage` gửi **cùng một object `scope`** cho cả 5 endpoint (`overview`, `revenue`, `top-products`, `expiring`, `alerts-summary`).

### 9.4 Kết quả đo
| Phép đo | Toàn chuỗi | `store_id=1` |
|---------|-----------|--------------|
| `/forecasts/latest` | 97 cặp | **10 cặp** (đều `store_id=1`) |
| `/reports/top-selling` ngày 20/11 | 21.165 đơn vị · 817.332.500 đ | **1.893 · 73.852.000 đ** |
| `/dashboard/overview` | 17.850 đơn · 552 lô | **1.785 đơn · 62 lô** |
| `/reports/spoilage/summary` (30 ngày) | 331.239 đơn vị · 834.809.519 đ nguy cơ | **36.142 · 179.692.169 đ** |
| Top mùa Đông `/forecasts/seasonal` | "Bong bóng sáng" 1,0065 | **"Nước tăng lực" 1,0147** |

---

## 10. Tạo đơn hàng từ tệp Excel/CSV (05/12/2026)

- Trang `/orders` thêm nút **"Tạo từ Excel"** (`components/orders/OrderImportModal.jsx`) cạnh "Tạo đơn hàng": dropdown cửa hàng, ô tên khách hàng, vùng kéo thả tệp, nút **"Tải tệp mẫu"**, bảng mô tả cấu trúc, lỗi đỏ tiếng Việt **ngay trong modal**.
- Tệp chỉ cần 3 cột: `product_code` (hoặc `product_id`), `quantity`, `discount_percent` (tuỳ chọn). Nhận `.xlsx`, `.xls`, `.csv`; tối đa **5 MB / 500 dòng**.
- **Đơn giá và giá vốn lấy từ `products`**, không lấy từ tệp — một bảng tính sai giá không thể tạo hoá đơn sai. Nhờ vậy đơn nhập tệp và đơn gõ tay ra cùng một số tiền.
- **Không thêm procedure, không đổi schema:** backend dựng `ItemsJson` rồi gọi lại `sp_Orders_Create`. Endpoint: `POST /api/v1/orders/import-excel` (multipart) + `GET /api/v1/orders/import-template` (CSV mã sản phẩm thật, UTF-8 BOM, 69 byte).
- Kiểm **magic bytes** trước khi đọc: `.xlsx` phải bắt đầu `PK\x03\x04` (xlsx là gói ZIP), `.xls` phải bắt đầu `D0 CF 11 E0`; sai → **400 kèm hướng dẫn** thay vì lỗi giải mã khó hiểu. CSV đọc `utf-8-sig` rồi fallback `cp1258` (Excel Windows lưu ANSI).
- Chặn **trùng sản phẩm trong tệp** bằng câu tiếng Việt yêu cầu gộp dòng (vì `order_items` UNIQUE `(order_id, product_id)`). Số dòng trong thông báo là **dòng Excel thật** (`offset + 2`).
- Route `/import-template` và `/import-excel` khai báo **TRƯỚC `GET /{order_id}`** — nếu không `"import-template"` bị parse thành `int` → 422.
- `api.js` mặc định gắn `Content-Type: application/json` → axios biến `FormData` thành JSON. Vì vậy hai thao tác tải tệp dùng `fetch` trực tiếp để trình duyệt tự viết `multipart/form-data; boundary=...`.
- **Đo thật:** xlsx + csv 2 dòng → 201, `total_amount = 196.500 đ` khớp `SUM(line_total)`; 400 tiếng Việt cho thiếu cột `quantity`, mã `SP9999`, trùng sản phẩm, số lượng âm, `.txt`, tệp rỗng, cửa hàng không tồn tại; 401 khi chưa đăng nhập. Trình duyệt: Toast xanh sau **208 ms**; đơn #18276 đúng 2 dòng (84.000 + 112.500).

---

## 11. Chuẩn hoá định dạng tiền tệ và số liệu (07/12/2026)

- **Một nguồn duy nhất:** `frontend/src/utils/format.js` — quét toàn bộ `frontend/src` xác nhận `Intl.NumberFormat` chỉ còn trong tệp này (đều `vi-VN`), không còn `toLocaleString` trong code hiển thị.
- `formatCurrency(1420000000)` → **`1.420.000.000 đ`** (dấu chấm hàng nghìn, hậu tố `đ` thay ký hiệu `₫`).
- `formatCompactCurrency` **không dùng `Intl notation:'compact'`** (bản `vi-VN` trả `1,42 T` / `842 Tr`, không phải tiếng Việt) mà tự chia đơn vị `nghìn tỷ → tỷ → triệu → nghìn`, giữ **2 chữ số thập phân**: `2,16 tỷ đ`, `842 triệu đ`, `1,85 triệu đ`.
- `formatNumber(134377)` → **`134.377`**; mở rộng nhận `options` (số chữ số thập phân) và **giữ tương thích ngược** (không truyền → 1 chữ số như cũ).
- `formatDateTime` dùng chung: `TransfersPage.jsx` bỏ hàm cục bộ, dùng helper chung nên khớp định dạng các trang khác.
- `SeasonalPanel.jsx` bỏ `toFixed(3)` (luôn in dấu chấm thập phân kiểu Mỹ, `1,0147` → `1.015` lẫn với hàng nghìn) và gọi `formatNumber(v, 3)` → **`1,015`** đúng quy ước.
- `toFixed` còn lại ở `OrderImportModal.jsx` (kích thước tệp KB/MB) là **đơn vị kỹ thuật, ngoài phạm vi tiền tệ** — giữ nguyên có chủ ý.
- **Đo thật:** `2.160.000.000` → `2,16 tỷ đ`; `8.880.000.000` → `8,88 tỷ đ`; `842.000.000` → `842 triệu đ`; `134377` → `134.377`; `1.420.000.000` → `1.420.000.000 đ`. Bốn thẻ KPI Dashboard, bốn thẻ báo cáo hao hụt, bảng đơn hàng/sản phẩm/kho/bán chạy đều đồng bộ. `npm run build` PASS (**986,91 kB**), `npm run lint` 0 error.

---

## 12. Kiểm thử & chất lượng

| Hạng mục | Kết quả |
|-----------|---------|
| Smoke test đọc / ghi | **48/48** · **29/29** |
| API điều chuyển | **30/30** |
| API users & phân quyền | **30/30** |
| RBAC lan quyền | staff **3/3** · manager **2/2** |
| Gợi ý AI (target 14, limit 20) | **8 CRITICAL · 9 WARNING · 3 NORMAL** (8/8 CRITICAL là `LOW → HIGH`) |
| Tạo đơn từ Excel/CSV | 201 + `total_amount` khớp `SUM(line_total)`; 7 nhóm lỗi trả **400** tiếng Việt |
| Bộ lọc cửa hàng | 5 endpoint dashboard cùng `store_id`; dự báo 97 → **10 cặp** |
| Định dạng tiền tệ | `2,16 tỷ đ` · `842 triệu đ` · `134.377` · `1.420.000.000 đ` |
| Backtest 100 cặp | Prophet thắng **97/100** · MAPE **10,43%** |
| `npm run build` | PASS (**986,91 kB**) |
| `npm run lint` | **0 error** |
| CSDL | **11 bảng · 5 view · 96 SP** · 22 migration · 0 lỗi FK sau dời lịch 2026 |

### Hạn chế phải nêu trong Chương 4/5
1. MAPE 10,43% là **tập test nội bộ**, chưa kiểm chứng ngoài mẫu trên 2026 (`forecast-vs-actual` → `mape: null`).
2. **Censored demand không xảy ra** trong Kaggle (0 ngày bán = 0) — khác thực tế bán lẻ.
3. **Giá là mô phỏng** theo nhóm hàng; mô hình chỉ dùng `quantity`.
4. `max_stock` seed không cùng thang đo → 100/100 cặp bị cap; `raw_need` trong `forecast_summary_30d.csv` giữ nhu cầu chưa cap.
5. Khoảng cách điều chuyển là **số giả lập deterministic**, không phải GPS.
6. Denylist logout nằm trong RAM → restart server token cũ sống lại; chưa 2FA/rate limiting.
7. PDF giới hạn 1.000 dòng do hiệu năng vẽ `Paragraph`.

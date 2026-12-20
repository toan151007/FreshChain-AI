# AGENTS.md — Supply Chain Spoilage Predictor

## Project Overview

Nền tảng Quản trị Chuỗi cung ứng Chống lãng phí cho chuỗi cửa hàng bán lẻ/F&B.
Mục tiêu: Dự báo nhu cầu, tối ưu nhập hàng, giảm lãng phí thực phẩm.

Từ 31/10/2026 hệ thống được nâng thành **nền tảng điều phối chuỗi cung ứng thông minh**:
ngoài dự báo nhu cầu còn có **điều chuyển hàng giữa cửa hàng** (5 bước có duyệt),
**dự báo theo mùa vụ** (tự động làm mới 5 phút) và **chatbot tối ưu tốc độ**.

## Tech Stack

- Frontend: React.js + Vite + Tailwind CSS
- Backend: Python FastAPI (hoặc Node.js/Express)
- Database: **Microsoft SQL Server 2025 Express** — instance `LAPTOP-I39E3UT2\SQLEXPRESS`, database `spoilage_predictor` (**bắt buộc theo yêu cầu GVHD**)
- Truy cập DB: `pyodbc` + ODBC Driver 18 for SQL Server, **100% Stored Procedure**
- AI/ML: Prophet, XGBoost, ARIMA (Python)
- Real-time: WebSocket
- AI Agent: Gemini API (chatbot hỏi đáp kho)
- Email: `fastapi-mail` + Gmail SMTP (App Password) — gửi thông tin tài khoản mới

## Commands

- Cài đặt backend: `pip install -r backend/requirements.txt`
- Chạy backend: `cd backend; uvicorn app.main:app --reload --port 8000`
- Test backend: mở `http://localhost:8000/docs`
- Cài đặt frontend: `cd frontend && npm install`
- Chạy frontend: `npm run dev` (cổng 3000)
- Kết nối database (SSMS): server `LAPTOP-I39E3UT2\SQLEXPRESS`, login `sa`, database `spoilage_predictor`
- Chạy SQL bằng dòng lệnh: `sqlcmd -S "LAPTOP-I39E3UT2\SQLEXPRESS" -U sa -P <mat_khau> -C -d spoilage_predictor -i <file.sql>`
- Tạo schema + Stored Procedure: xem `database/HUONG-DAN-CHAY-SSMS.md` (copy/paste trên SSMS), sau đó chạy `database/03-migrations/010-sqlserver-analytics-procedures.sql` và `database/03-migrations/011-transfers-seasonal.sql`
- Chạy migration 011 bằng dòng lệnh: `sqlcmd -S "<host>" -U sa -P <mat_khau> -C -d spoilage_predictor -I -b -i database\03-migrations\011-transfers-seasonal.sql`
- Chạy migration 012 (làm mới dữ liệu cảnh báo) rồi nạp lại: `sqlcmd ... -i database\03-migrations\012-refresh-alert-demo-data.sql` sau đó `python scripts\refresh_alert_demo_data.py`
- Chạy migration 013 (quyền người dùng + email): `sqlcmd ... -I -b -i database\03-migrations\013-users-permissions.sql`
- Cấu hình gửi mail: điền `MAIL_USERNAME`, `MAIL_PASSWORD` (**App Password 16 ký tự**, không phải mật khẩu Gmail), `MAIL_FROM` trong `.env` — xem `backend/.env.example`
- Chạy AI model: `cd ai-model && jupyter notebook`

> ⚠️ **Dữ liệu của giai đoạn đầu KHÔNG tự chuyển sang SQL Server.** File T-SQL trong
> `HUONG-DAN-CHAY-SSMS.md` chỉ tạo cấu trúc (10 bảng + trigger + view + procedure).
> Việc nạp lại dữ liệu (912.999 `order_items`, 3.000 `forecasts`…) sẽ làm ở bước sau.

> ⚠️ `cd backend` là **bắt buộc** khi chạy uvicorn — các module import
> theo đường dẫn tuyệt đối `from app.config import settings`.
> Nếu chạy từ thư mục gốc sẽ báo `ModuleNotFoundError: No module named 'app'`.

## Project Structure

- /backend/ FastAPI server (models, routers, services)
- /frontend/ React app (components, pages, services)
- /ai-model/ Jupyter notebooks + Python models
- /database/ SQL schema, seed, queries
- /docs/ Tài liệu đồ án (báo cáo, thiết kế, timeline)
- /datasets/ Dữ liệu mẫu (raw, processed)
- /tests/ Unit tests

## Frontend (đã triển khai F1 — 24/10/2026)

1. **Công nghệ:** Vite 8 + React 19 + Tailwind CSS 3.4 (`darkMode: 'class'`) +
   React Router 7 + Axios + Recharts. Dev server cổng **3000**, proxy `/api` →
   `http://localhost:8000` (không cần CORS khi dev). Màu chủ đạo được thiết kế theo tông Trắng - Xanh dương LHU (`#2a5aaa`, `#3b7bdb`, `#f8fafc`), thay đổi tại redesign LoginPage (31/10/2026).
2. **Phân quyền Admin và User thường**
   - `owner` / `manager` → quyền quản trị (master data, import, dự báo, xoá cảnh báo)
   - `staff` → chỉ thao tác tồn kho, đơn hàng, trạng thái cảnh báo
   - Ẩn/hiện menu và nút theo role; backend vẫn là nơi quyết định cuối cùng.
   - Frontend dùng `isAdmin` từ `AuthContext` (owner/manager); role lấy từ `/auth/me`.
3. **Dark Mode (Sáng / Tối)** — lưu `scsp_theme` trong `localStorage`, mặc định theo
   `prefers-color-scheme`; script trong `index.html` áp dụng class `dark` trước khi React mount.
4. **Responsive Design** — sidebar cố định từ breakpoint `lg`, dưới `lg` là drawer +
   backdrop + hamburger; nội dung dùng grid/flex và bảng cuộn ngang.
5. **Trang đã có:** Login (JWT thật), Layout (Header/Sidebar/Content),
   Dashboard (mockup số liệu minh hoạ), Sản phẩm (gọi API thật, tìm kiếm/lọc/phân trang).
6. **CRUD đã hoàn thiện (27/10/2026):** Sản phẩm, Nhóm hàng, Cửa hàng, Kho hàng đều có
   Thêm / Sửa / Xoá thật, gọi `POST` · `PUT` · `DELETE` qua `/api/v1/...`.
   Dùng chung 4 component: `Modal` (hộp thoại), `ConfirmDialog` (xác nhận xoá),
   `Toast` (thông báo xanh/đỏ) và `Field` (label + ô nhập).
   - Modal Sửa điền sẵn dữ liệu cũ; lỗi validate hiển thị **chữ đỏ ngay trong modal**.
   - Xoá luôn hỏi xác nhận; lỗi 409 (trùng mã / đang được tham chiếu) hiện toast đỏ.
   - Nút thêm/sửa/xoá chỉ render khi `isAdmin` (owner/manager); `staff` chỉ xem.
8. **Điều chuyển hàng (31/10/2026):** trang `/transfers` (`TransfersPage.jsx`) — thanh 5
   bước bấm được để lọc (Đề xuất → Chờ duyệt → Đã duyệt → Đang chuyển → Đã nhận),
   3 thẻ tổng hợp, bảng có tìm kiếm + lọc + phân trang, modal tạo yêu cầu, modal xác
   nhận thao tác (có ghi chú) và modal chi tiết hiển thị tiến trình theo mốc thời gian.
   Nút thao tác đổi theo trạng thái **và** theo vai trò: `staff` chỉ thấy Gửi duyệt /
   Huỷ / Xác nhận giao / Xác nhận nhận; Duyệt và Từ chối chỉ hiện với owner/manager.
9. **Dự báo theo mùa vụ:** `ForecastsPage` có 2 tab — "Dự báo mới nhất" (giữ nguyên) và
   "Dự báo theo mùa" (`components/forecasts/SeasonalPanel.jsx`). Tab mùa vụ **tự động
   gọi lại API mỗi 5 phút** (`REFRESH_MS = 5 * 60 * 1000`) và hiện đồng hồ đếm ngược,
   giờ cập nhật, nút "Làm mới ngay". Không cần F5.
10. **Việc còn lại:** tạo đơn hàng mới (đã xong 05/12/2026) và hoàn thiện các mẫu
    báo cáo CSV/XLSX/PDF còn lại. Dashboard **đã nối API thật** từ 06/12/2026 (mục 22). Mục "Đề xuất nhập hàng" **đã bỏ khỏi Sidebar** và thay
    bằng trang Báo cáo Hàng hóa (xem mục 17); các endpoint đề xuất nhập hàng ở backend
    vẫn giữ nguyên.
11. **Tinh giản giao diện + Lọc nhanh cảnh báo (10/11/2026):**
    - `AlertsPage` có 4 nút lọc nhanh dạng pill: **Tất cả · Đã hết hạn · Sắp hết hạn ·
      Tồn kho thấp** — bấm là gọi API ngay (`?alert_type=...`), không cần nút "Áp dụng".
    - Bảng cảnh báo rút từ 7 cột xuống 4 (Cảnh báo · Mức độ · Ngày tạo · Thao tác):
      bỏ cột "Loại" trùng với pill, bỏ badge "Đã đọc/Chưa đọc" (thay bằng chấm xanh
      nhỏ), mức độ hiển thị bằng **chấm màu + chữ** thay vì pill nền đặc.
    - `InventoryPage`: tình trạng hạn dùng của lô còn mới là **chữ xám thường**, chỉ lô
      hết hạn / còn ≤ 7 ngày mới có màu + chấm. Bỏ `title` tooltip ở các nút icon
      (đã có `aria-label`) ở Sản phẩm, Kho hàng, Nhóm hàng, Cửa hàng, Điều chuyển.
    - Biểu đồ (Dashboard, Dự báo) đổi màu chuỗi từ xanh lá sang dải LHU Blue.
12. **Chuẩn hoá định dạng tiền tệ (10/11/2026):**
    - `utils/format.js`: `formatCurrency(1420000000)` → **`1.420.000.000 đ`** (dấu chấm
      phân cách hàng nghìn, đơn vị `đ` ở cuối thay cho ký hiệu `₫`).
    - `formatCompactCurrency` **không dùng `Intl notation:'compact'`** nữa (bản `vi-VN`
      trả `1,42 T` / `842 Tr`, không phải tiếng Việt) mà tự chia đơn vị
      `nghìn tỷ → tỷ → triệu → nghìn`, giữ **2 chữ số thập phân**: `1,42 tỷ đ`,
      `842 triệu đ`, `1,85 triệu đ`.
    - `DashboardPage`: mảng `KPIS` lưu **số thật** (`1420000000`, `842000000`),
      `KpiCard` render qua `formatCurrency` cho `typeof value === 'number'`;
      thêm `tabular-nums` + `whitespace-nowrap` để số dài không ngắt dòng.
    - Đo thật: `1.420.000.000 đ` rộng **170 px** ở 24 px bold, thẻ hẹp nhất còn **191 px**
      nội dung → không tràn ở breakpoint 4 cột (1280 px).
    - **Hệ quả toàn cục:** mọi bảng dùng `formatCurrency` (Đơn hàng…) cũng đổi từ `₫`
      sang `đ` — cố ý, để cả hệ thống cùng một kiểu.
13. **Tinh gọn trang Đăng nhập + Ghi nhớ đăng nhập (12/12/2026, thay mục 19/11/2026):**
    - **Đã xoá toàn bộ khối "Tài khoản dùng thử"** (`DEMO_ACCOUNTS` + 3 nút điền sẵn
      `owner` / `manager` / `staff` + mật khẩu). Trang chỉ còn logo LHU, tiêu đề, 2 ô
      nhập, checkbox ghi nhớ, nút Đăng nhập và dòng "Chưa có tài khoản? Liên hệ quản
      trị viên để được cấp." + chân trang "FreshChain AI · Nền tảng quản trị chuỗi
      cung ứng" để thẻ không bị trống.
    - Thêm checkbox **"Ghi nhớ đăng nhập"**: chỉ lưu **username** vào
      `localStorage['scsp_remember_username']`, **không lưu mật khẩu**. Lần mở sau
      tự điền sẵn tên đăng nhập và tick sẵn checkbox; bỏ tick xoá ngay giá trị đã lưu.
    - Token vẫn nằm trong `localStorage` (`scsp_access_token` / `scsp_refresh_token` /
      `scsp_user`) như cũ — checkbox không thay đổi cách `tokenStore` hoạt động.
    - `users.full_name` của `owner` là **"Toàn"** (migration 013), nên Header sau khi
      đăng nhập hiện đúng "Toàn" + "Chủ sở hữu" + ảnh đại diện.
14. **Khoá tự sửa quyền của chính mình (19/11/2026):** trong modal Sửa tài khoản,
    `UsersPage.jsx` tự nhận biết `editing.user_id === currentUser.user_id` rồi
    - hiện banner vàng "Đây là tài khoản của bạn…",
    - **disable** ô Vai trò (kèm ghi chú "Bạn không thể tự thay đổi vai trò của mình."),
    - **disable** cả 7 công tắc quyền + công tắc "Tài khoản đang hoạt động" + hai nút
      "Chọn tất cả"/"Bỏ chọn",
    - **ẩn** nút xoá ở dòng của chính mình (dòng khác vẫn có).
    Khi submit, payload **bỏ** `role`, `is_active` và các cờ quyền — chỉ gửi họ tên,
    username, email, avatar (+ mật khẩu nếu có). Nhờ vậy sửa tên chính mình vẫn lưu được
    dù backend chặn đổi quyền.
15. **Tách tab Danh sách / Phân quyền (21/11/2026):** trang `/users` có **2 tab**:
    - **"Danh sách tài khoản"** — bảng Họ tên · Username · Email · Vai trò ·
      **Ngày giờ tạo** (`formatDateTime` → `dd/mm/yyyy HH:mm`) · Trạng thái · Thao tác.
      Chỉ 3 thao tác: Thêm tài khoản mới (`POST /users`), Sửa thông tin cơ bản
      (`PUT /users/{id}` — **chỉ họ tên + email**, username là khoá đăng nhập),
      Khoá/Mở khoá (`PUT /users/{id}/status`). Không có công tắc quyền ở tab này.
      Nút Xoá nằm trong modal Sửa (footer bên trái) để bảng không có thao tác thứ tư.
    - **"Cấp phép & Phân quyền"** — danh sách dọc bên trái (kèm `x/7 quyền`), khung bên
      phải có ô Vai trò + 7 công tắc + "Chọn tất cả / Bỏ chọn / Mặc định theo vai trò"
      + **"Lưu thay đổi quyền"** (chỉ bật khi `draftDirty`) + "Hoàn tác". Tự chọn tài
      khoản của mình thì khoá hết kèm banner.
    - Backend: thêm `PUT /users/{id}/permissions` (7 cờ tuỳ chọn + `role` tuỳ chọn,
      `None` = giữ nguyên) và `PUT /users/{id}/status` (`{is_active}`). Cả hai đọc dòng
      bằng `sp_Users_GetById`, merge rồi gọi `sp_Users_Update` với `PasswordHash = NULL`
      qua helper `_save_row` — **không thêm procedure, không đổi schema**. Vẫn owner-only
      và vẫn giữ 3 chốt chống tự khoá mình (403).
    - `ConfirmDialog` có thêm prop `tone` / `icon` / `busyLabel` (mặc định giữ nguyên đỏ +
      thùng rác) để dùng cho hộp "Khoá tài khoản" mà không hiện chữ "Đang xoá…".

16. **Gợi ý điều chuyển từ AI + tinh gọn mô hình + chặn timeout chatbot (22/11/2026):**
    - Trang `/transfers` có **2 tab**: "Danh sách yêu cầu" (giữ nguyên toàn bộ quy trình
      5 bước) và **"Gợi ý từ AI"** (`components/transfers/AISuggestionsPanel.jsx`).
      Tab AI gọi `GET /api/v1/transfers/suggestions` → `sp_Transfer_SuggestAI`, hiển thị
      cặp **cửa hàng dư → cửa hàng thiếu** kèm số lượng gợi ý, lý do, mức ưu tiên và
      nút "Tạo yêu cầu" (chỉ hiện khi có `can_manage_transfer`).
    - Nút "Tạo yêu cầu" trong tab AI **điền sẵn** form tạo yêu cầu (cửa hàng gửi/nhận,
      sản phẩm, số lượng làm tròn, mức ưu tiên, lý do), người dùng chỉ cần xác nhận.
      Tạo xong tự chuyển về tab danh sách, xoá lọc và về trang 1 để thấy yêu cầu mới.
    - **Chỉ dùng Prophet** cho cả tab AI và trang Dự báo: `model_name=prophet` được
      truyền từ frontend; `@ModelName` ở procedure vẫn là tham số nên có thể truyền
      `xgboost` khi cần đối chứng. Trang `/forecasts` **bỏ cột "Mô hình"** (còn 6 cột)
      vì mọi dòng đều là Prophet.
    - Chatbot: `api.js` đặt **timeout 60 giây riêng cho URL chứa `/chat`** (các API khác
      vẫn 20 giây). `chat_router.py` gọi Gemini trong `ThreadPoolExecutor` và **dùng
      chung một hạn 15 giây cho cả 2 lần thử**; hết hạn trả
      `"Hệ thống đang bận, vui lòng thử lại sau"` với `sources=[{"type":"timeout"}]`
      thay vì lỗi timeout.

17. **Báo cáo Hàng hóa & Rủi ro Hao hụt (23/11/2026):** mục "Đề xuất nhập hàng" (nhãn
    "SẮP RA MẮT") **bị xoá khỏi Sidebar**; nhóm "PHÂN TÍCH" chỉ còn **Báo cáo Hàng hóa**
    (`chart` icon) → route `/reports/spoilage`.
    - Trang `frontend/src/pages/SpoilageReportPage.jsx` gồm: header lọc **Hôm nay / 7 ngày /
      30 ngày**, Danh mục, Chi nhánh, Mức độ rủi ro + nút **Làm mới / Xuất Excel / Xuất
      PDF**; 4 thẻ KPI (Tổng tồn kho, Giá trị nguy cơ hao hụt, Tỷ lệ hao hụt, Số lô cần
      xử lý); biểu đồ cột chồng An toàn/Cảnh báo/Nguy cơ cao theo danh mục; biểu đồ đường
      xu hướng thất thoát + tỷ lệ xử lý; khung **"Tóm tắt & Khuyến nghị thông minh"**
      (Gemini, có fallback luật tiếng Việt); bảng chi tiết 500 lô và **Drawer "Xử lý"**
      bên phải với 3 thao tác **Khuyến mãi · Điều chuyển · Kiểm kê**.
    - Backend: `GET /api/v1/reports/spoilage` (chi tiết), `/spoilage/summary` (4 KPI + dữ
      liệu biểu đồ), `/spoilage/advice` (AI) và `/spoilage/export?format=xlsx|pdf|csv`;
      tất cả nằm trong `report_router.py` nên kế thừa `can_view_report`.
    - CSDL: migration `015-spoilage-risk-report.sql` thêm **view `v_spoilage_risk`** (một
      nơi duy nhất chứa công thức rủi ro) + **`sp_Reports_SpoilageRisk`** và
      **`sp_Reports_SpoilageSummary`**.
    - Drawer: "Khuyến mãi" tạo kế hoạch giảm giá theo số ngày còn lại (≤2 ngày: 50%,
      ≤7 ngày: 30%, còn lại 15%) và hiện ngay trong Drawer; "Điều chuyển" mở
      `/transfers`, "Kiểm kê" mở `/inventory`.

18. **Mặt hàng bán chạy theo ngày (24/11/2026):** tab thứ hai của nhóm báo cáo.
    - **Thanh tab dùng chung** `frontend/src/components/reports/ReportTabs.jsx` gắn ở
      đầu cả `SpoilageReportPage` (`/reports/spoilage`) lẫn `TopSellingPage`
      (`/reports/top-selling`); Sidebar vẫn chỉ có một mục "Báo cáo Hàng hóa".
    - Trang `frontend/src/pages/TopSellingPage.jsx` thiết kế như app bán hàng trên
      điện thoại: header có **nút quay lại · tiêu đề · kính lúp · phễu lọc**; hàng ngày
      `‹ Thứ Sáu, 20/11/2026 ›` (bấm vào chữ ngày mở `showPicker()` của
      `<input type="date">` ẩn); dải 3 ô tổng hợp **Sản phẩm · Bán ra · Doanh thu**;
      danh sách dọc **chấm màu + tên + nhóm/mã + doanh thu + ô SL**, sắp theo số lượng
      bán giảm dần.
    - Ô tìm kiếm **bỏ dấu tiếng Việt** (`normalize('NFD')` + xoá dấu + `đ→d`) nên gõ
      `sua` vẫn ra "Sữa chua 500g"; lọc theo tên, mã sản phẩm hoặc nhóm hàng.
    - Bộ lọc cho chọn **sắp xếp** (số lượng / doanh thu / tên A→Z) và **số dòng hiển thị**
      (10 / 20 / 50 / tất cả). Lọc và sắp xếp chạy ở client trên dữ liệu của một ngày,
      không gọi lại API.
    - Backend `GET /api/v1/reports/top-selling?date=YYYY-MM-DD` (`date` bỏ trống = ngày
      bán gần nhất) → `sp_Reports_TopSelling` (migration `016-top-selling.sql`), schema
      `top_selling_schema.py`. Nằm trong `report_router.py` nên kế thừa `can_view_report`.
    - **Ngày mặc định lấy từ dữ liệu, không lấy `GETDATE()`:** hôm nay là 24/11/2026
      nhưng bán hàng dừng ở 20/11/2026, nên mở trang phải thấy dữ liệu thật. Ngày được
      suy ra từ `sale_date` của dòng đầu tiên API trả về, rồi các mũi tên `‹ ›` mới dùng
      ngày tường minh. Ngày không có đơn hiện khung "Không có dữ liệu bán hàng cho ngày
      này" + nút "Về ngày có dữ liệu gần nhất" (đặt `date = null` để API tự chọn lại).
    - Ngày được parse theo **giờ địa phương** (`parseISO` tách chuỗi) chứ không dùng
      `new Date('2026-11-16')` — chuỗi ISO trần bị hiểu là UTC và lệch một ngày ở một số
      múi giờ.

19. **Ẩn trang Nhóm hàng khỏi giao diện (24/11/2026):** mục menu "Nhóm hàng"
    (`/categories`) **bị comment trong `Sidebar.jsx`** và route bị bỏ khỏi `App.jsx`
    (import `CategoriesPage` cũng bỏ) để giảm menu thừa — nhóm hàng đã quản lý gián tiếp
    qua form Sản phẩm. **Không xoá gì ở backend/DB:** bảng `categories`, API
    `/api/v1/categories` và các Stored Procedure vẫn nguyên; file `CategoriesPage.jsx`
    vẫn giữ trong repo để tham khảo. Dropdown chọn nhóm hàng ở trang Sản phẩm và bộ lọc
    danh mục ở Dashboard / Báo cáo Hàng hóa **không bị ảnh hưởng** vì chúng gọi thẳng API,
    không đi qua route này. Nếu cần bật lại: bỏ comment dòng menu và thêm lại route.

20. **Kế thừa quyền theo vai trò (27/11/2026):** quyền của `manager` và `staff` thuộc về
    VAI TRÒ, không thuộc từng tài khoản.
    - Tab "Cấp phép & Phân quyền" hiện **banner vàng** "*Lưu ý: Thay đổi quyền của tài
      khoản này sẽ được áp dụng cho TẤT CẢ tài khoản có cùng vai trò … Bạn có chắc chắn
      muốn tiếp tục?*" (kèm số tài khoản đang dùng vai trò đó); vai trò `owner` hiện ghi
      chú xám "không dùng kế thừa quyền".
    - Bấm "Lưu thay đổi quyền" **mở `ConfirmDialog`** (`tone="warning"`, `icon="shield"`)
      rồi mới gọi `PUT /users/{id}/permissions`; thành công hiện Toast
      "*Đã cập nhật quyền cho X tài khoản [Vai trò] thành công.*"
    - Modal "Thêm tài khoản mới" **ẩn toàn bộ công tắc quyền**, chỉ còn ghi chú "Quyền hạn
      sẽ được tự động thiết lập theo Vai trò"; payload `POST /users` không gửi cờ quyền.
    - Đổi Vai trò trong tab Phân quyền tự nạp bộ quyền của vai trò mới (`changeDraftRole`)
      để không ghi đè vai trò mới bằng cờ cũ.

21. **Tạo đơn hàng từ file Excel/CSV (05/12/2026):** trang `/orders` có thêm nút
    **"Tạo từ Excel"** (`OrderImportModal.jsx`) bên cạnh "Tạo đơn hàng".
    - File chỉ cần 3 cột: `product_code` (hoặc `product_id`), `quantity`,
      `discount_percent` (tuỳ chọn). Nhận `.xlsx`, `.xls`, `.csv`, tối đa 5 MB / 500 dòng.
    - **Đơn giá và giá vốn lấy từ `products`**, không lấy từ file — nhờ vậy đơn nhập
      từ Excel và đơn gõ tay ra cùng một số tiền.
    - Modal có dropdown Cửa hàng, ô Tên khách hàng, vùng kéo thả file, nút
      **"Tải file mẫu"** (CSV mã sản phẩm thật) và bảng mô tả cấu trúc file.
    - Thành công → Toast xanh + tải lại danh sách + xoá lọc `purchase`/trạng thái khác
      `pending` để đơn mới hiện ngay; lỗi → chữ đỏ ngay trong modal bằng tiếng Việt.
    - Backend: `POST /api/v1/orders/import-excel` (multipart) và
      `GET /api/v1/orders/import-template`, **dùng lại `sp_Orders_Create`** — không thêm
      procedure, không đổi schema.

22. **Bộ lọc Cửa hàng đồng bộ cho Báo cáo & Phân tích (06/12/2026):** cùng một dropdown
    "Tất cả chi nhánh" ở góc trên bên phải cho Dashboard, Rủi ro hao hụt và Mặt hàng bán
    chạy (trang Cảnh báo đã có từ 04/12). Không đổi cấu trúc bảng, không thêm procedure —
    migration `020-store-filters.sql` chỉ `CREATE OR ALTER` lại 3 procedure đã có.
    - `sp_Reports_TopSelling` + `@StoreId`: filter áp vào **cả câu fallback
      `MAX(order_date)`** lẫn câu SELECT, nếu không chọn một cửa hàng không bán được gì
      trong ngày bán gần nhất của toàn hệ thống sẽ ra bảng rỗng vô lý.
    - `sp_Dashboard_Overview` + `@StoreId`: doanh thu · đơn hàng · tồn kho · cảnh báo chưa
      đọc tính lại theo cửa hàng; `total_products` đổi nghĩa thành "số sản phẩm đang có tồn
      kho ở cửa hàng đó", `total_stores` = 1 (0 nếu id không tồn tại) thay vì đếm cả chuỗi.
    - `sp_Dashboard_Revenue` + `@StoreId`: filter đặt ở `WHERE`, ngoài `CROSS APPLY` dựng
      bucket, nên ranh giới ngày/tuần/tháng/năm không đổi — chỉ số bên trong đổi.
    - `sp_Reports_SpoilageRisk` / `SpoilageSummary`, `sp_Dashboard_TopProducts` /
      `Expiring` / `AlertsSummary` / `LowStock` **đã có `@StoreId` từ trước**, không sửa.
    - Router: `store_id: int | None = Query(None, gt=0)` cho `/dashboard/overview`,
      `/dashboard/revenue`, `/reports/top-selling`; Dashboard gửi **cùng một `scope`** cho
      cả 5 endpoint (`overview`, `revenue`, `top-products`, `expiring`, `alerts-summary`).
    - `DashboardPage.jsx` **thôi dùng số mockup**: lần đầu nối API thật (4 thẻ KPI, biểu đồ
      doanh thu 12 tháng, top sản phẩm, cảnh báo theo loại, bảng lô sắp hết hạn). Khối "Độ
      chính xác dự báo 30 ngày" vẫn là hằng số của lần huấn luyện nên **không** lọc theo
      cửa hàng — đã ghi chú ngay trên thẻ.
    - Đổi cửa hàng ở trang Mặt hàng bán chạy phải `setDate(null)` để API tự chọn ngày bán
      gần nhất **của cửa hàng đó**; giữ ngày của toàn chuỗi có thể rơi đúng ngày chi nhánh
      không có đơn.
    - **Cập nhật 20/12/2026 — thẻ KPI cảnh báo:** đổi nhãn "Cảnh báo chưa đọc" thành
      **"Tổng cảnh báo"**, số liệu lấy `alertSummary.total` từ `/dashboard/alerts-summary`
      (tổng cảnh báo hiện có, không phải `overview.total_alerts_unread`), giữ nguyên dòng
      phụ `alertSummary.critical_unread` → "578 cảnh báo nghiêm trọng". Vẫn truyền chuỗi đã
      `formatNumber` để `KpiCard` không áp `formatCurrency`. Đo thật toàn chuỗi: 899 cảnh
      báo / 578 nghiêm trọng (trước đây 895 chưa đọc); lọc `store_id=1`: 117 / 63. Các thẻ
      KPI khác không đổi.

23. **Bộ lọc Cửa hàng cho Dự báo + component dùng chung (06/12/2026):** hoàn tất việc
    đồng bộ bộ lọc cho **toàn bộ** trang phân tích. Không đổi cấu trúc bảng — migration
    `021-forecast-store-filter.sql` chỉ `CREATE OR ALTER` **1 procedure**.
    - `sp_Forecasts_Seasonal` + `@StoreId INT = NULL`: filter đặt ngay ở bước dựng
      `#tagged`, nên mọi bảng tạm phía sau đều thu hẹp theo cửa hàng. Chỉ số mùa vụ được
      **tính lại trong phạm vi cửa hàng** (tỷ trọng sản phẩm ÷ tỷ trọng của chính cửa
      hàng đó), nên top "nên nhập / nên tránh" phản ánh đúng chi nhánh đang xem. Đo thật:
      mùa Đông toàn chuỗi top 1 là "Bong bien sang" (1,0065) còn CH Q.3 top 1 là
      "Nuoc tang rut" (1,0147).
    - `sp_Forecasts_Latest` đã có `@StoreId` từ migration `014`, `sp_Reports_TopSelling`
      có từ `020` — file `021` chỉ ghi chú lại, không viết lại.
    - `services/seasonal.py`: `_CACHE` đổi từ 1 ô sang **dict theo `store_id`**
      (`{None: {...}, 1: {...}}`) vì payload của mỗi cửa hàng khác nhau; cache vẫn 300
      giây. `get_seasonal(db, force=..., store_id=...)`; `method` được nối thêm câu
      `STORE_METHOD_NOTE` khi có lọc cửa hàng.
    - `forecast_router.py`: `GET /forecasts/seasonal?store_id=` (mới) và
      `/forecasts/latest?store_id=` (đã có từ trước).
    - **Component dùng chung `frontend/src/components/common/StoreFilter.jsx`**: dropdown
      "Tất cả cửa hàng" + danh sách, tự tải `/stores?page_size=100` **một lần cho cả app**
      (promise ở module level, chuyển trang không gọi lại). Nhận `value`/`onChange` dạng
      chuỗi (`''` = toàn chuỗi), nhận thêm `stores` nếu trang đã có danh sách sẵn.
    - Trang dùng `StoreFilter`: `DashboardPage`, `TopSellingPage`, `SpoilageReportPage`,
      `AlertsPage`, `ForecastsPage` (tab mới nhất) và `SeasonalPanel` (tab mùa vụ).
      `SpoilageReportPage`/`AlertsPage` bỏ state + effect tải `/stores` riêng.
    - `ForecastsPage`: đổi cửa hàng phải `setPage(1)` (10 cặp của một cửa hàng ít hơn một
      trang, đang ở trang 5 sẽ ra bảng rỗng); `SeasonalPanel` nhận `storeId`/
      `onStoreChange` từ cha để hai tab dùng chung một lựa chọn, và reset `seasonCode` +
      khung tải khi đổi cửa hàng.
    - Đo thật qua API: `/forecasts/latest?store_id=1` → **10 cặp** toàn bộ `store_id=1`
      (toàn chuỗi 97); `/forecasts/seasonal?store_id=1` → 50 SP × 4 mùa, import/avoid
      10/10 mỗi mùa, danh sách khác toàn chuỗi; `/reports/top-selling?store_id=1` →
      **1.893 đơn vị · 73.852.000 đ** (toàn chuỗi 21.165 · 817.332.500 đ);
      `/dashboard/overview?store_id=1` → 1.785 đơn / 62 lô tồn kho (toàn chuỗi 17.850 /
      552 lô).
    - Trình duyệt: dropdown Dự báo 11 lựa chọn → chọn Q.3 thì bảng còn **10 cặp**, biểu
      đồ còn **10 cột**, tab mùa vụ gọi `/forecasts/seasonal?store_id=1`; Mặt hàng bán
      chạy 21.165 → 1.893; Dashboard 1.785 đơn + 893.767.500 đ tồn kho + 6 cột biểu đồ,
      cả 5 endpoint dashboard đều có `store_id=1`; Rủi ro hao hụt và Cảnh báo vẫn hiện
      đủ 11 lựa chọn.

24. **Gợi ý điều chuyển: Thẻ lý do + tiêu chí tốc độ bán (06/12/2026):** migration
    `022-smart-transfer-insights.sql` chỉ `CREATE OR ALTER` **`sp_Transfer_SuggestAI`**
    (không đổi bảng, không thêm procedure).
    - Thêm **`demand_category_from` / `demand_category_to`** (`HIGH` / `MEDIUM` / `LOW`):
      so nhu cầu/ngày của từng cửa hàng với **mức trung bình của chính sản phẩm đó trên
      toàn chuỗi**. `>= 115%` là `HIGH`, `<= 85%` là `LOW`, còn lại `MEDIUM` — nhờ vậy
      "bán chạy / bán chậm" là tương đối giữa các chi nhánh, không phụ thuộc sản phẩm bán
      nhiều hay ít tuyệt đối.
    - **Đẩy `transfer_urgency` lên `CRITICAL`** khi `to = HIGH` và `from = LOW` (nơi nhận
      bán rất chạy, nơi gửi bán rất chậm) — tiêu chí thương mại, tối ưu doanh thu chứ
      không chỉ cứu kho thiếu. `ORDER BY` đặt nhóm này lên đầu, rồi mới tới
      `< 3 ngày` / `<= 7 ngày` / còn lại, sau đó `shortage_qty DESC`, `distance_km ASC`.
    - Router `transfer_router.py`: `reason` rút từ **~400 ký tự xuống 161–165 ký tự**, ví
      dụ *"CH03 đang bán rất chạy mặt hàng này (76,1 chai/ngày), trong khi NH02 bán rất
      chậm (46,2 chai/ngày). Nên điều chuyển để tối ưu doanh thu."*; trường hợp thường
      dùng câu ngắn *"CH05 chỉ còn đủ bán 4,3 ngày; CH01 dư 673 chai so với mức 14 ngày.
      Nên chuyển 673 chai (cách 10,5 km)."*.
    - Thêm mảng **`tags`** (`list[str]` trong `TransferSuggestion`), thứ tự cố định: mức
      khẩn cấp → `Tồn kho cao` (chỉ khi kho gửi đủ từ **2 lần** mức phục vụ mục tiêu, nếu
      không nhãn này vô nghĩa vì gợi ý nào cũng dư ít nhất `@TargetDays`) → `Bán rất chạy
      tại <mã>` / `Bán chậm tại <mã>`. FE có fallback tự dựng `tags` từ các cột số nếu
      gặp payload cache cũ.
    - `AISuggestionsPanel.jsx`: bỏ khối "Lý do gợi ý" dài, thay bằng hàng badge nhỏ
      (Khẩn cấp đỏ · Cảnh báo vàng · Tồn kho cao xanh dương · Bán rất chạy xanh lá · Bán
      chậm tím), câu giải thích đầy đủ nằm ở **tooltip** `title` của hàng badge. Bỏ hàm
      `ReasonText` và biến thể badge mức khẩn cấp riêng ở đầu thẻ (đã nằm trong `tags`).
    - Đo thật `GET /api/v1/transfers/suggestions?target_days=14&limit=20&model_name=prophet`:
      **20 gợi ý = 8 CRITICAL + 9 WARNING + 3 NORMAL**, cả 8 CRITICAL đều là cặp
      `LOW → HIGH` (phủ 1,08–11,62 ngày, tức có cặp vượt 7 ngày vẫn CRITICAL đúng thiết
      kế); dòng đầu `SP0025` NH02 → CH03 · 1,08 ngày phủ · thiếu 983 · chuyển 122,667
      (hiển thị 123) · 9,9 km · tags `["Khẩn cấp","Bán rất chạy tại CH03","Bán chậm tại
      NH02"]`.
    - `npm run lint` exit 0 (chỉ còn warning `set-state-in-effect` có sẵn), `npm run build`
      PASS (986,91 kB).

25. **Lối tắt Điều chuyển từ Kho hàng (15/12/2026):**
    - `InventoryPage`: chip **"Điều chuyển hàng"** hiện cho lô còn **≤ 30 ngày**
      (`days_to_expiry` / `days_left`) hoặc **tồn kho thấp** (`quantity <= products.min_stock`);
      bấm vào dòng hoặc chip đều đi tới `/transfers?product_id=<product_id>`.
    - **Lô đã hết hạn (`days_left < 0`) bị ẩn hoàn toàn lối tắt**: không hiện chip, dòng
      cũng không còn bấm được (tooltip "Lô đã hết hạn, không thể điều chuyển"), vì hàng quá
      hạn không thể điều chuyển — kể cả khi lô đó đồng thời tồn kho thấp. Lô hết hạn **hôm
      nay** (`days_left = 0`) vẫn giữ nút vì còn bán được trong ngày.
    - Số ngày còn lại đọc qua `lotDaysLeft(item)`: ưu tiên `days_to_expiry`/`days_left` của
      API, thiếu thì tự tính từ `expiry_date` (`daysUntilDate`, so mốc nửa đêm giờ địa
      phương) nên quy tắc hết hạn không phụ thuộc việc server có trả trường đó hay không.
      Màu theo mức: **đỏ** hết hạn / ≤ 3 ngày, **hổ phách** 4–7 ngày, **vàng** 8–30 ngày.
      Đo thật 1.339 lô: **562 lô đã hết hạn (ẩn nút)**, 42 lô đỏ + 32 lô hổ phách + 234 lô
      vàng, 16 lô còn xa hạn nhưng tồn kho thấp → **324 dòng hiện nút**.
    - **Bộ lọc hạn dùng dạng dropdown (15/12/2026 — đã được thay bằng mục 26 cùng ngày)**:
      thay 2 tab cũ bằng **một** ô `<select id="expiry-filter">` kiểu dropdown trạng thái của trang Đơn hàng
      (`className="input w-auto min-w-[220px]"`, có `sr-only` label "Hạn sử dụng") với
      **7 lựa chọn** — Tất cả (mặc định) · Đã hết hạn · Sắp hết hạn ≤ 3 ngày · ≤ 5 · ≤ 7 ·
      ≤ 14 · ≤ 30 ngày. **Không còn mục "Còn hạn > 30 ngày"** (đã bỏ khỏi giao diện, backend
      vẫn nhận `expiry_status=fresh`). Mỗi lựa chọn gọi `GET /inventory` với
      `expiry_status=expired|expiring` (+ `days=N`), backend tự quy ra `@ExpiryAfter` /
      `@ExpiryBefore`; phân trang và cột Cửa hàng dùng chung một nguồn dữ liệu nên không còn
      cảnh tab "sắp hết hạn" hiện `CH #id`. Đổi lựa chọn thì `setPage(1)` (effect phụ thuộc
      `[expiryFilter]`) nên không rơi vào trang rỗng.
    - Đo thật qua API (1.339 lô): expired **562** · ≤ 3 ngày **42** · ≤ 5 **64** · ≤ 7 **74** ·
      ≤ 14 **152** · ≤ 30 **308** · > 30 ngày **463** (6 lô không có `expiry_date` chỉ nằm
      trong "Tất cả"), `expiry_status=bogus` trả **422**. Kiểm trên trình duyệt: 7 option
      đúng thứ tự, chọn Đã hết hạn → 562 · ≤ 5 → 64 · ≤ 7 → 74 · ≤ 30 → 308 · Tất cả →
      1.339 lô; mỗi lần đổi chỉ bắn **một** request `/inventory`, không còn nút pill nào;
      Dark Mode giữ nguyên màu `input` (nền `slate-800`, chữ `slate-100`).
    - Nút Sửa / Xoá trong dòng gọi `event.stopPropagation()` để không kích hoạt điều hướng.
    - Danh sách `products` được tải cho **mọi tài khoản** (không chỉ `can_manage_inventory`)
      vì cần `min_stock`; danh sách `stores` vẫn chỉ tải khi có quyền sửa kho.
    - `TransfersPage` đọc `product_id` bằng `useSearchParams`, khởi tạo `tab='ai'` ngay từ
      đầu (reload vẫn giữ) và nhận cả **id số** lẫn **mã sản phẩm** (`SP0008`).
    - `AISuggestionsPanel` không có bộ lọc phía API nên khi lọc theo sản phẩm sẽ gọi
      `/transfers/suggestions?limit=200` rồi tự lọc `product_id` ở client; banner
      "Đang lọc gợi ý cho sản phẩm: …" + nút **Xóa bộ lọc** (`setSearchParams` bỏ query).
    - **Không có gợi ý thì mở đường thủ công**: thay vì "Chưa có gợi ý", panel hiện
      *"Sản phẩm này chưa có gợi ý tự động từ AI. Bạn có thể tạo yêu cầu điều chuyển thủ
      công."* + nút **Tạo yêu cầu điều chuyển** gọi `openCreate` của trang cha (form điền
      sẵn `product_id`). Đo thật: `?product_id=8` → 1 gợi ý AI; `?product_id=24` (Sirap
      dau, không có dự báo Prophet) → đúng câu trên, bấm nút mở form với ô Sản phẩm =
      "Sirap dau (SP0024)", reload vẫn giữ tab AI + banner.
    - Nút "Tạo yêu cầu" ở header cũng điền sẵn sản phẩm đang lọc vào form.

26. **Tách hạn sử dụng giữa Kho hàng và Cảnh báo + nhập kho từ Excel (15/12/2026):**
    - **`InventoryPage` chỉ còn lô lành > 30 ngày**: luôn gọi `GET /inventory?fresh=true`
      (backend map sang `@FreshOnly = 1`, lọc `expiry_date > today + 30`), sắp theo
      `expiry_date ASC` (gần hạn lên trước, NULL cuối). Bỏ hẳn 7 lựa chọn lọc cũ; dropdown
      `<select id="expiry-filter">` giờ **chỉ để hiển thị** một dòng
      "Tất cả lô còn hạn > 30 ngày". Hàng ≤ 30 ngày và đã hết hạn chuyển sang trang Cảnh báo.
    - **`AlertsPage` hiển thị toàn bộ lô ≤ 30 ngày + đã hết hạn**, thanh lọc tinh gọn chỉ còn
      **3 pill chính cùng hàng**: **Tất cả · Đã hết hạn · Sắp hết hạn** (gọi `GET /alerts` với
      `alert_type=expired|expiring_soon`, bỏ trống = tất cả), giữ ô tìm kiếm + dropdown cửa hàng.
      Đã bỏ khỏi giao diện nhóm lọc "Sắp hết hạn trong" / "Đã hết hạn quá", pill "Tồn kho thấp",
      dropdown "Tất cả mức độ", nút "Chỉ hiện chưa đọc" và nút "Xoá lọc"/"Xoá bộ lọc"; backend và
      `sp_Alerts_List` **vẫn hỗ trợ** `expiry_status=expiring|expired&days=N` nếu cần gọi lại.
      Bảng vẫn có cột **Hạn sử dụng** kèm chữ "Còn N ngày" / "Hết hạn hôm nay" /
      "Đã hết hạn N ngày" theo `days_left` trả từ procedure.
    - **CSDL — migration `024-inventory-alerts-expiry-split.sql`** (không đổi bảng/view/index):
      - `sp_Inventory_List` thêm `@FreshOnly BIT = 0` (cuối danh sách), áp cho cả COUNT và
        SELECT, `ORDER BY expiry_date ASC` NULL cuối.
      - `sp_Alerts_List` thêm `@ExpiryStatus VARCHAR(10)` + `@ExpiryDays INT` (cuối danh sách),
        trả thêm `days_left = DATEDIFF(DAY, today, expiry_date)`; COUNT/SELECT dùng chung bộ lọc;
        `expiring` sắp `expiry_date ASC` (0,1,2… ngày), `expired` sắp `expiry_date DESC`
        (quá hạn ít → nhiều).
      - **`sp_Inventory_ReceiveFromOrder`** (mới): nhận các dòng đơn nhập, `MERGE` vào
        `inventory` theo `(store_id, product_id, expiry_date)` (lô cùng hạn thì **cộng dồn**
        số lượng, chưa có thì tạo lô mới) rồi ghi `inventory_transactions` với
        `transaction_type='import'`, `reference_type='import_excel'`, `reference_id=order_id`.
      - **`sp_Alerts_SyncExpiry`** (mới): tạo/đồng bộ cảnh báo hạn dùng cho mọi lô còn hàng
        có `expiry_date <= today + @WarningDays` (mặc định 30), xoá cảnh báo hạn dùng mồ côi
        (lô không còn hàng), không sinh `over_stock`. Chạy backfill `@WarningDays = 30` ngay
        cuối file 024: **601 cảnh báo mới**, xoá 1 cảnh báo mồ côi → DB còn **875 cảnh báo**
        (560 expired + 307 expiring_soon + 8 low_stock), phủ đúng **867 lô** ≤ 30 ngày /
        hết hạn. `scripts/refresh_alert_demo_data.py` đổi `WARNING_DAYS` từ 7 → 30.
    - **Nhập đơn từ Excel/CSV (`POST /orders/import-excel`) giờ là đơn NHẬP HÀNG**:
      `OrderType='purchase'`, sau `sp_Orders_Create` gọi `sp_Inventory_ReceiveFromOrder`
      (nếu lỗi thì xoá đơn vừa tạo) rồi `sp_Alerts_SyncExpiry` best-effort. File nhận thêm cột
      tuỳ chọn **`expiry_date`** (`yyyy-mm-dd`, `dd/mm/yyyy`, `Excel` date/serial…);
      **bỏ trống = hôm nay + 30 ngày** (nên lô mặc định vào Cảnh báo, không vào Kho hàng).
      File mẫu CSV có 4 cột: `product_code,quantity,discount_percent,expiry_date`.
      `OrderImportModal` mô tả cột mới; `OrdersPage` chỉ xoá lọc loại đơn khi bộ lọc khác
      `order_type` của đơn vừa tạo.
    - **Đo thật**: `/inventory?fresh=true` → **463** lô (toàn bộ **1.339**); phân trang 93;
      `/alerts` → **875**; `expiring≤3` → **42** lô (`days_left` 0,0,0…); `expiring≤30` → 307;
      `expired>3` → **532** lô (`days_left` −10, −10… tức quá hạn ít nhất 10 ngày, tăng dần);
      `expired>30` → 41;
      `expiry_status=bogus` → **422**. Import CSV 2 dòng (SP0001 hạn `2028-12-31` +
      SP0002 bỏ trống hạn): tạo đơn `purchase` #18280 (tổng 405.000 đ / 15 đơn vị), 2 lô mới
      (`2028-12-31` SL 10 hiện ở Kho hàng; `2027-01-14` SL 5 hiện ở Cảnh báo `days_left=30`),
      2 dòng `inventory_transactions`; import lại cùng hạn **cộng dồn** 10 → 17; file hạn sai
      bị chặn **400** tiếng Việt; file mẫu có `expiry_date`. Đã dọn sạch dữ liệu test.
      `npm run lint` 0 error (chỉ còn warning cũ), `npm run build` PASS (994,76 kB).

27. **Lọc chéo từ Báo cáo hao hụt + tinh gọn Cảnh báo/Kho hàng (16/12/2026):**
    - **`AlertsPage`**: thanh lọc còn **một hàng**: 3 pill **Tất cả · Đã hết hạn · Sắp hết hạn** + dropdown thời gian chỉ hiện khi chọn pill hết hạn (`Sắp hết hạn`: `≤ 3/5/7/14/30 ngày`; `Đã hết hạn`: `> 3/5/7/14/30 ngày`) + `StoreFilter`. **Bỏ nút "Đã đọc"** và toàn bộ logic đọc (`markRead`, `actioning`, `PUT /alerts/{id}/read`); bảng còn 4 cột **Cảnh báo · Hạn sử dụng · Mức độ · Ngày tạo**. Đọc `product_id`/`category_id`/`store_id` từ URL, gọi API lọc theo các tham số này, hiện banner **"Đang lọc theo: <Tên SP> - <Danh mục> - <Cửa hàng>"** + nút "Xóa bộ lọc" (`QueryFilterBanner` dùng chung). Đổi cửa hàng khi đang lọc chéo thì cập nhật luôn `store_id` trên URL.
    - **`InventoryPage`**: giữ `fresh=true` (chỉ lô > 30 ngày) + dropdown hiển thị "Tất cả lô còn hạn > 30 ngày"; nhận `product_id`/`category_id`/`store_id` từ URL, truyền vào `GET /inventory` cùng `fresh=true`, hiện cùng banner + "Xóa bộ lọc". Lối tắt Điều chuyển từ lô gửi thêm `store_id` (và `mode=ai`).
    - **`SpoilageReportPage` drawer**: phân loại **đỏ** khi `risk_level` là `high`/`warning` (warning cũng coi là đỏ), `risk_score >= 70`, hoặc đã hết hạn (`days_left <= 0`); còn lại là **xanh** (`safe`, điểm < 40). Lô đỏ: hiện đủ 3 nút **Khuyến mãi · Điều chuyển · Kiểm kê**; "Điều chuyển" → `/transfers?product_id=&store_id=&mode=ai`; "Kiểm kê" → `/alerts?product_id=&store_id=&category_id=`. Lô xanh: **ẩn "Điều chuyển"**, "Kiểm kê" → `/inventory?product_id=&store_id=&category_id=`. Tham số dựng bằng `URLSearchParams`.
    - **`TransfersPage` + `AISuggestionsPanel`**: đọc `product_id`, `store_id`, `mode=ai`; tự mở tab **"Gợi ý từ AI"**; banner "Đang lọc gợi ý cho sản phẩm: <Tên SP> (<mã>) - <Danh mục> - <Cửa hàng>"; nút "Xóa bộ lọc" xoá cả `product_id`/`store_id`/`mode`. Không có gợi ý → hiện *"Sản phẩm này chưa có gợi ý tự động. Bạn có thể tạo yêu cầu điều chuyển thủ công."* + nút **Tạo yêu cầu** mở form đã điền sản phẩm, số lượng 1, để trống 2 cửa hàng. Bấm "Tạo yêu cầu" trên thẻ gợi ý vẫn điền đủ cửa hàng gửi/nhận, số lượng, ưu tiên, lý do.
    - **Backend + CSDL**: migration **`025-category-filters.sql`** chỉ `CREATE OR ALTER` **`sp_Inventory_List`** và **`sp_Alerts_List`** (không thêm procedure, không đổi bảng) để thêm `@CategoryId INT = NULL` ở cuối danh sách tham số; JOIN `products` ở **cả câu COUNT lẫn SELECT** để phân trang đúng khi lọc danh mục. `alert_router.py` thêm `category_id` cho `/alerts` và `/alerts/unread`; `inventory_router.py` thêm `category_id` cho `/inventory`.
    - **Đo thật**: `/alerts` 875 · `expiring<=30` 297 · `expired>3` 538 · `/inventory?fresh=true` 450; `category_id=2` → alerts 146, inventory 97; lọc chéo `product_id=2&store_id=1&category_id=2` → 3 cảnh báo (khớp 100%); `category_id=abc`/`0` → **422**. Trình duyệt: banner + "Xóa bộ lọc" hoạt động trên Cảnh báo/Kho hàng; thanh lọc 1 hàng đổi đúng option `≤`/`>`; bảng Cảnh báo còn 4 cột, không còn "Đã đọc"; drawer lô đỏ 3 nút → Kiểm kê mở `/alerts?product_id=46&store_id=9&category_id=7` (2 cảnh báo), Điều chuyển mở tab AI + 2 gợi ý; lô xanh chỉ 2 nút → Kiểm kê mở `/inventory?product_id=26&store_id=6&category_id=4`; sản phẩm không có gợi ý (Sirap dau) hiện đúng thông báo + form thủ công. `npm run lint` 0 error, `npm run build` PASS (995,90 kB).

28. **Gợi ý điều chuyển bao gồm cảnh báo vàng (16/12/2026):**
    - **CSDL — migration `027-alert-yellow-suggestions.sql`** chỉ `CREATE OR ALTER` **`sp_Transfer_SuggestAI`** (không đổi bảng/view, không thêm procedure): giữ nguyên nhánh cặp dư → thiếu và trả thêm 3 cột `suggestion_type` (`surplus_shortage` | `yellow_alert`), `alert_level` (`medium` | `warning`) và `supply_mode` (`store_surplus` | `central_warehouse` | `import_required`).
    - **Nhánh cảnh báo vàng**: gom mọi cảnh báo chưa xử lý có `severity IN ('medium','warning')` theo cặp (sản phẩm, cửa hàng nhận). Tìm cửa hàng khác đang dư sản phẩm đó (tồn kho > trung bình của chính sản phẩm trên các cửa hàng) làm kho gửi; không có → lấy **kho trung tâm** (`store_code LIKE 'KHO%'`); nếu cảnh báo đã ở kho trung tâm / không có kho trung tâm → `import_required` (`from = to`, `distance_km = NULL`, thông điệp **"Cần nhập thêm"**). Gợi ý vàng **xếp sau** cặp dư → thiếu và **không bị `@Limit` cắt** để mọi sản phẩm cảnh báo vàng đều xuất hiện; `transfer_urgency` mặc định `WARNING` (chỉ lên `CRITICAL` khi nơi nhận `HIGH` và nơi gửi `LOW` theo luật cũ).
    - **Backend**: `transfer_schema.py` thêm `suggestion_type`, `alert_level`, `supply_mode`; `transfer_router.py` viết `reason`/`tags` riêng cho gợi ý vàng (`Cảnh báo vàng`, `Kho trung tâm`, `Cần nhập thêm`, kèm tag tốc độ bán nếu có), `priority` theo mức khẩn cấp (`WARNING` → `high`), câu lý do nêu rõ "Cần điều chuyển từ kho trung tâm" / "Cần nhập thêm".
    - **Frontend**: `AISuggestionsPanel.jsx` thêm tone badge vàng `Cảnh báo vàng` (amber) cùng tone `Kho trung tâm` / `Cần nhập thêm`; đếm riêng "X cảnh báo vàng"; fallback `suggestionTags` dựng badge cho payload cache cũ; thẻ `import_required` hiển thị "Cần nhập thêm cho <cửa hàng>" và một khung thông tin thay cho 2 khung gửi/nhận. `TransfersPage.openCreateFromSuggestion` để trống cửa hàng gửi khi `import_required` (người dùng tự chọn) để form không bị 422 do trùng cửa hàng.
    - **Đo thật**: DB có **288 cảnh báo vàng medium** phủ **30 sản phẩm / 117 cặp (sản phẩm, cửa hàng)**; `GET /transfers/suggestions?limit=20&model_name=prophet` trả **134** gợi ý = 17 cặp dư → thiếu + **117 gợi ý cảnh báo vàng**, phủ đủ **30/30** sản phẩm cảnh báo vàng, không sản phẩm nào bị sót. Gọi `min_qty=1000000` để ép fallback → **100** `central_warehouse` + **17** `import_required`, tags/reason tiếng Việt đúng. Trình duyệt: tab AI hiện 134 gợi ý + badge `Cảnh báo vàng` màu amber; bấm "Tạo yêu cầu" trên thẻ vàng điền đủ kho gửi/nhận, sản phẩm, số lượng 551, ưu tiên `high`, lý do bắt đầu `[Gợi ý AI · Cảnh báo]`. `npm run lint` 0 error, `npm run build` PASS (999,06 kB).

29. **Lọc theo Cửa hàng cho Kho hàng + Đơn hàng (16/12/2026):** hai trang vận hành còn lại
    được gắn `StoreFilter` dùng chung, hoàn tất bộ lọc cửa hàng cho mọi trang có danh sách.
    - **Không cần sửa CSDL, không cần migration.** `sp_Inventory_List` đã có `@StoreId` từ
      `023`, `sp_Orders_List` có `@StoreId` ngay trong `HUONG-DAN-CHAY-SSMS.md`; router
      `inventory_router.py` và `order_router.py` cũng đã khai báo `store_id: int | None =
      Query(None, gt=0)` và truyền xuống procedure. Chỉ thiếu giao diện.
    - **`InventoryPage`**: `StoreFilter` (`id="inventory-store-filter"`) đặt cùng hàng với
      dropdown hiển thị "Tất cả lô còn hạn > 30 ngày". Chọn cửa hàng **ghi `store_id` vào
      URL** (`setSearchParams(..., { replace: true })`) thay vì state riêng, nên dropdown,
      banner "Đang lọc theo", nút "Xóa bộ lọc", `page` và request `/inventory?fresh=true`
      cùng đọc một nguồn. Nhờ vậy lọc chéo từ Báo cáo hao hụt vào Kho hàng cũng hiện đúng
      cửa hàng trên dropdown.
    - **`OrdersPage`**: `StoreFilter` (`id="order-store-filter"`) đặt **trước** 2 dropdown
      loại đơn / trạng thái; `storeId` là state của trang, gửi thành
      `store_id` trong `GET /orders`. `storeId` nằm trong mảng phụ thuộc effect nên
      `setPage(1)` tự chạy khi đổi cửa hàng (đang ở trang 90 mà không reset sẽ ra bảng rỗng).
    - **Bảng Đơn hàng thêm cột "Cửa hàng"** (tên + mã, lấy từ `order.store` mà
      `sp_Orders_List` đã JOIN sẵn — `OrderRead` vốn có `store: StoreBrief | None`): lọc theo
      cửa hàng mà không thấy đơn thuộc chi nhánh nào thì rất khó đối chiếu. Bảng còn 8 cột,
      `min-w-[980px]`, skeleton/`colSpan` = 8.
    - **Tạo đơn/ nhập Excel khi đang lọc cửa hàng khác:** `applyCreatedOrder` xoá `storeId`
      nếu chi nhánh của đơn mới khác bộ lọc, để đơn vừa lưu không bị ẩn.
    - **Đo thật qua API:** `/inventory?fresh=true` **452** lô → `store_id=1` **38** lô (100%
      `store_id=1`); `/orders` **17.852** đơn → `store_id=1` **1.786**, `store_id=2`
      **1.785**, mọi dòng đúng một cửa hàng; `store_id=abc` và `store_id=0` trả **422**.
      Trình duyệt: Kho hàng 11 lựa chọn, chọn Q.3 → "38 lô hàng" + banner + "Xóa bộ lọc"
      trả về 452; Đơn hàng chọn Q.3 → "1.786 đơn hàng", đang ở trang 2 đổi cửa hàng tự về
      trang 1, cột Cửa hàng hiện "Cua hang tien loi Binh Thanh / CH02"; console 0 error.
      `npm run lint` 0 error (warning `set-state-in-effect` có sẵn), `npm run build` PASS
      (999,73 kB).

30. **Cập nhật trạng thái đơn hàng ngay trong modal Chi tiết (17/12/2026):** `OrdersPage` đã
    có `PUT /orders/{id}/status` từ trước; phần mới là nút thao tác trong modal và quy tắc
    cộng tồn kho khi hoàn thành đơn nhập hàng.
    - **Modal `DetailModal` nằm ngay trong `OrdersPage.jsx`** (không có file
      `OrderDetailModal.jsx` riêng):
      - `pending` + có `can_manage_order`: nút **"Hủy đơn"** (đỏ) và **"Xác nhận hoàn thành"**
        (xanh lá) + dòng gợi ý (đơn nhập hàng: cộng tồn kho; đơn bán hàng: chốt đơn).
      - `completed`: chỉ còn nút **"Đã hoàn thành"** (disabled).
      - `cancelled`: chỉ còn nút **"Đã hủy"** (disabled).
      - `pending` nhưng thiếu quyền: dòng "Bạn không có quyền đổi trạng thái đơn hàng."
    - **Luồng gọi API:** `changeStatus(order, next)` → `PUT /api/v1/orders/{id}/status` body
      `{status}`; thành công → đóng modal, `reloadKey + 1` tải lại danh sách, Toast xanh
      ("Đã hoàn thành đơn hàng …" / "Đã hủy đơn hàng …"); lỗi → Toast đỏ, modal giữ nguyên để
      thử lại. `statusBusy` khoá cả 2 nút trong lúc chờ.
    - **Backend (`order_router.py`):** `update_order_status` nhận thêm `current` từ
      `get_current_user`, truyền `UserId` xuống `sp_Orders_UpdateStatus` (trước đây để NULL), và
      sau khi đơn `purchase` chuyển `completed` gọi `sp_Alerts_SyncExpiry @WarningDays=30`
      best-effort (lô mới hạn 30 ngày phải lên trang Cảnh báo; lỗi sync không làm hỏng việc đổi
      trạng thái).
    - **CSDL — migration `028-order-complete-purchase.sql`** chỉ `CREATE OR ALTER`
      **`sp_Orders_UpdateStatus`** (thêm tham số `@UserId INT = NULL` ở cuối; không đổi bảng/
      view/index): khi `@Status = 'completed'` và `order_type = 'purchase'` và đơn **chưa có
      giao dịch nhập nào** (`NOT EXISTS` trong `inventory_transactions` theo
      `reference_id=@OrderId AND transaction_type='import'`), gộp từng dòng `order_items` vào
      `inventory` (MERGE theo `store_id, product_id, expiry_date`, hạn mặc định **hôm nay +
      30 ngày** vì `order_items` không lưu hạn sử dụng) và ghi `inventory_transactions` với
      `reference_type='order'`, `transaction_type='import'`, `reference_id=order_id`,
      `user_id=@UserId`. Tất cả trong **một transaction** của procedure (không gọi procedure ghi
      khác bên trong).
    - **Chống cộng tồn kho 2 lần:** đơn nhập từ Excel/CSV đã cộng tồn kho lúc tạo
      (`reference_type='import_excel'`); điều kiện `NOT EXISTS` ở trên bỏ qua chúng nên hoàn
      thành đơn import không cộng thêm. Gọi `completed` lần nữa cũng là no-op.
    - **Chưa làm (ghi chú):** hủy một đơn nhập hàng **đã** cộng tồn kho (đơn import Excel) hiện
      không trừ kho; đơn vừa `completed` thì không hủy được (`completed -> *` bị chặn). Muốn
      hoàn tác cần bút toán bù trừ riêng.
    - **Đo thật qua API** (`owner`): tạo đơn `purchase` 2 dòng (SP 1 × 10, SP 2 × 4) →
      `PUT status=completed` → 2 lô mới hạn `today+30`, đúng +10/+4, 2 dòng
      `inventory_transactions` (`reference_type='order'`, `user_id=1`); `completed` lần nữa
      không cộng thêm; `completed → pending` **409**; đơn `sale` hoàn thành không đổi tồn kho;
      hủy đơn `purchase` đang chờ không đổi tồn kho; đơn import Excel (7 SP0001) hoàn thành
      giữ nguyên 7 (không cộng đôi); đơn lạ **404**, status lạ **422**, thiếu token **401**.
    - **Trình duyệt:** modal đơn `purchase` đang chờ hiện đủ 2 nút + gợi ý; bấm "Xác nhận hoàn
      thành" → Toast xanh "Đã hoàn thành đơn hàng …", modal đóng, dòng đổi badge "Hoàn thành",
      DB cộng +6/+3 và 2 dòng `inventory_transactions` (`order`, `user_id=1`); mở lại chỉ còn
      nút disabled "Đã hoàn thành". Đơn khác bấm "Hủy đơn" → Toast "Đã hủy đơn hàng …", badge
      "Đã huỷ", mở lại chỉ còn nút disabled "Đã hủy". Console 0 error. Đã dọn sạch dữ liệu test
      (đơn 17.852, tồn kho & cảnh báo trở lại như trước). `npm run lint` 0 error (warning
      `set-state-in-effect` có sẵn), `npm run build` PASS (978,41 kB).

31. **Sửa logic nút thao tác trong Drawer "Xử lý" cho lô hết hạn (17/12/2026):** thay thế
    cách xếp nút cũ dựa trên `isRedRiskLot` (mục 27) bằng phân loại theo số ngày còn lại.
    - **Helper mới trong `SpoilageReportPage.jsx`:** `lotDaysLeft(row)` đọc `days_left` (nếu
      thiếu thì tự tính từ `expiry_date` theo mốc nửa đêm giờ địa phương, trả `null` nếu
      không có cả hai); `isExpiredLot(row)` = `days_left <= 0` (đã quá hạn **hoặc** hết hạn
      hôm nay).
    - **Lô đã hết hạn (`days_left <= 0`):** **ẩn hoàn toàn** nút "Khuyến mãi" và "Điều
      chuyển" (kể cả với lô `risk_level = high/warning`), **chỉ còn nút "Kiểm kê"**, kèm ô
      cảnh báo đỏ: *"Lô đã hết hạn, không thể khuyến mãi hoặc điều chuyển. Vui lòng kiểm kê
      và tiêu hủy."* Dòng gợi ý cuối đổi thành "Kiểm kê và tiêu hủy." `handlePromotion` có
      thêm chốt `if (!selected || isExpiredLot(selected)) return` để không tạo khuyến mãi
      qua đường khác.
    - **Lô sắp hết hạn (`0 < days_left <= 30`):** đủ 3 nút **Khuyến mãi · Điều chuyển ·
      Kiểm kê** (lưới `sm:grid-cols-3`). **Lô còn hạn dài (`days_left > 30`):** chỉ **Điều
      chuyển · Kiểm kê** (ẩn Khuyến mãi, lưới `sm:grid-cols-2`). Lưu ý báo cáo hiện chỉ có
      khung Hôm nay / 7 / 30 ngày (`sp_Reports_SpoilageRisk` lọc `days_left <= @Days`) nên
      giao diện thực tế chưa xuất hiện lô > 30 ngày — nhánh này giữ sẵn cho tương lai.
    - **Nút "Kiểm kê" giữ nguyên logic cũ:** lô đỏ (high/warning, điểm ≥ 70 hoặc hết hạn)
      → `/alerts?product_id=&store_id=&category_id=`, lô xanh → `/inventory?...` (không đổi
      `isRedRiskLot`).
    - **Kiểm chứng trên trình duyệt:** lô *Que doi* (`BATCH-2026-000149`, hết hạn 30 ngày)
      và lô hết hạn 5 ngày chỉ hiện đúng 1 nút **Kiểm kê** + ô cảnh báo, không còn chữ nút
      Khuyến mãi/Điều chuyển; lô *Sua tam the tre em* (`BATCH-2026-001031`, còn 2 ngày) hiện
      đủ 3 nút, Khuyến mãi báo giảm 50%, Kiểm kê mở `/alerts?product_id=44&store_id=7&category_id=7`;
      Kiểm kê lô hết hạn mở `/alerts?product_id=46&store_id=9&category_id=7`; console 0 error.
      `npm run lint` 0 error (chỉ còn warning `set-state-in-effect` có sẵn), `npm run build`
      PASS (979,32 kB).

32. **Đổi ảnh đại diện (17/12/2026):** người dùng bấm vào khối avatar/tên trên Header để mở
    modal đổi ảnh; không đổi cấu trúc bảng `users` (dùng cột `avatar_url` đã có).
    - **Backend — router mới `backend/app/routers/avatar_router.py`** (`/api/v1/avatars`, chỉ
      yêu cầu đăng nhập, KHÔNG owner-only vì `user_router` bị `require_role("owner")` chặn cả
      router): `POST /avatars/me` (tự đổi ảnh của mình), `POST /avatars/{user_id}` (owner/manager
      đổi cho người khác; user thường đổi người khác → **403**), `GET /avatars/file/{filename}`
      (trả ảnh, không cần token vì `<img>` không gửi được Authorization; tên file phải khớp
      regex `^u\d+-[a-f0-9]{12}\.(jpg|png|webp)$` để chặn path traversal).
    - **Lưu file:** `backend/static/avatars/` (thư mục tự tạo khi import router, đã thêm vào
      `.gitignore`: `backend/static/avatars/*`), tên `u{user_id}-{12 hex}.{jpg|png|webp}`;
      `.jpeg` chuẩn hoá thành `.jpg`. Ảnh cũ (nếu là file upload) bị xoá sau khi DB ghi thành
      công. DB lưu KEY `upload:<filename>`, không lưu URL build — `utils/avatar.js` map
      `upload:` → `/api/v1/avatars/file/<filename>` (Vite proxy sẵn `/api`). Ghi DB qua
      `sp_Users_Update` (dùng lại `_save_row` của `user_router`, `PasswordHash = NULL`).
    - **Validate:** extension `.jpg/.jpeg/.png/.webp`; đọc theo từng chunk 64 KB và chặn ngay
      khi vượt **2 MB** → **413**; kiểm magic bytes (`FF D8 FF` / `89 50 4E 47` / `RIFF....WEBP`)
      → file lạ hoặc sai phần mở rộng so với nội dung → **400**; file rỗng → 400; user lạ → 404;
      thiếu token → 401.
    - **Frontend:** `components/users/AvatarUploadModal.jsx` (kéo thả / chọn file, preview
      `URL.createObjectURL` — revoke khi đổi/đóng, validate client cùng ngưỡng với server, lỗi
      tiếng Việt trong modal); upload bằng `fetch` trực tiếp (không dùng axios vì mặc định
      `Content-Type: application/json` làm hỏng FormData). `Header.jsx` đổi khối avatar/tên
      thành `<button>` mở modal; `AuthContext` thêm `updateUser(patch)` cập nhật user + localStorage
      nên Header đổi ảnh ngay không cần F5; Toast xanh "Đã cập nhật ảnh đại diện.".
    - **Kiểm chứng API:** 16/16 check PASS (staff tự upload PNG → `upload:` key + tải lại đúng
      bytes; staff đổi avatar owner → 403; manager đổi avatar staff (JPG) → 200 và file cũ bị
      xoá; owner upload WEBP; `.gif`/`.txt`/sai nội dung/rỗng → 400; >2 MB → 413; thiếu token →
      401; user lạ → 404; tên file xấu/traversal → 404). Trình duyệt (staff): modal mở, `.gif`
      báo "Chỉ nhận ảnh JPG, PNG hoặc WEBP.", file 2 MB báo "Ảnh quá lớn…", PNG hợp lệ hiện
      preview → bấm lưu → Toast xanh, modal đóng, `<img>` trên Header tải được ngay (không F5),
      console 0 error. Đã dọn file/khôi phục `avatar_url` gốc. `npm run lint` 0 error (chỉ còn
      warning cũ), `npm run build` PASS (1.008,79 kB).

33. **Hồ sơ cá nhân cho Manager/Staff (17/12/2026):** trang mới `/profile`
    (`frontend/src/pages/ProfilePage.jsx`) chỉ đọc, dành cho tài khoản không phải chủ sở hữu.
    - **Route + chặn `/users`:** `OwnerRoute.jsx` (bọc route `/users` trong `App.jsx`) kiểm
      `isOwner`; manager/staff gõ `/users` bị `Navigate` về `/profile`. Backend `/users` vốn
      đã owner-only (403) nên không cần sửa router. `/profile` dùng chung cho mọi vai trò đã
      đăng nhập (owner cũng xem được nhưng vẫn vào `/users` quản lý như cũ).
    - **Dữ liệu:** gọi lại `GET /api/v1/auth/me` khi mount rồi `updateUser(response.data)` để
      quyền vừa được owner thay đổi có hiệu lực ngay; `/auth/me` đã trả đủ `full_name`,
      `username`, `email`, `role`, `is_active`, `avatar_url`, `created_at` và 7 cờ
      `can_*` — **không thêm API mới, không đổi backend/schema**.
    - **Giao diện:** card trái gồm avatar lớn (`resolveAvatar`), họ tên, `@username`, badge vai
      trò + trạng thái, nút **"Đổi ảnh đại diện"** (mở `AvatarUploadModal`, cập nhật Header qua
      `updateUser`, Toast xanh) và nút **"Đăng xuất"**; card phải là thông tin cá nhân (họ tên,
      username, email, vai trò, trạng thái, ngày tạo); khối "Quyền hạn của tôi" liệt kê 7 quyền
      **chỉ các quyền đang bật** (màu xanh, badge "Được phép") kèm `x/7 quyền`; quyền tắt bị
      ẩn hoàn toàn (17/12/2026). Nếu cả 7 quyền đều tắt → hiện thông báo *"Tài khoản của bạn
      hiện chưa được cấp quyền nào. Vui lòng liên hệ Quản trị viên."*. **Không có công tắc,
      checkbox hay nút sửa nào**, không gọi `/users`.
    - **Sidebar:** thêm nhóm "Tài khoản" → **"Hồ sơ cá nhân"** (`icon: 'user'`) cho mọi vai trò;
      nhóm "Hệ thống" → "Người dùng" vẫn `ownerOnly: true` (chỉ owner thấy). `Header.jsx` thêm
      tiêu đề `/profile` = "Hồ sơ cá nhân".
    - **Kiểm chứng:** `/auth/me` cho cả 3 vai trò trả đủ 16 trường; `/users` trả 403 với
      manager/staff. Trình duyệt: staff → `/profile` hiện đúng tên/username/email/vai trò/ngày
      tạo + 4/7 quyền, không có menu "Người dùng", không có switch, mở modal đổi ảnh OK, bấm
      Đăng xuất về `/login`; gõ thẳng `/users` bị chuyển về `/profile`; manager → 5/7 quyền,
      không thấy "Người dùng", `/users` chuyển về `/profile`; owner → vẫn thấy "Người dùng" và
      `/users` đầy đủ bảng + nút "Thêm tài khoản mới" + 2 tab. Console 0 error, `npm run lint`
      0 error (chỉ còn warning cũ), `npm run build` PASS (1.016,78 kB).
    - **Ẩn quyền không có (17/12/2026):** `ProfilePage.jsx` lọc `PERMISSIONS` theo cờ `true`,
      chỉ render quyền được cấp (xanh); badge `x/7 quyền` giữ nguyên (owner 7 mục, manager 5
      mục, không còn chữ "Không có"); khi `grantedPermissions.length === 0` hiện khung cảnh
      báo. Kiểm chứng trình duyệt owner 7/7 + manager 5/7, console 0 error; lint 0 error,
      build PASS (1.017,13 kB).
    - **Sửa modal đổi avatar bị lệch lên trên (17/12/2026):** nguyên nhân là `Modal` dùng
      `position: fixed` nằm trong `Header` có `backdrop-filter` — header trở thành containing
      block nên overlay bị neo theo header thay vì viewport. `Modal.jsx` giờ render qua
      `createPortal(..., document.body)`; overlay `fixed inset-0 z-50 flex items-center
      justify-center overflow-y-auto p-4`; modal box `max-h-[calc(100vh-32px)] w-full
      overflow-y-auto rounded-xl`; header/body/footer `shrink-0` để cả hộp cuộn bên trong khi
      nội dung dài. `AvatarUploadModal` dùng `size="avatar"` (`max-w-[480px]` = `max-width:
      480px`). Không đổi logic upload. Kiểm chứng bằng iframe viewport 1366×768 và 1920×1080:
      modal rộng 480 px, căn giữa dọc, tiêu đề + vùng kéo thả + 2 nút Hủy/Lưu đều hiển thị đủ;
      stress nội dung cao 1600 px → hộp chặn ở `100vh-32px`, top 16 px, cuộn trong hộp, vẫn
      căn giữa; Escape đóng modal; console 0 error.

34. **Mở rộng Chatbot AI trả lời đủ 11 khối nghiệp vụ (20/12/2026):**
    - `backend/app/routers/chat_router.py`: mở rộng `TYPO_MAP`, thay `SECTION_KEYWORDS` đủ
      11 khối (`products`, `inventory`, `expiring_by_store`, `top_selling`, `orders`,
      `forecasts`, `seasonal`, `alerts`, `transfers`, `stores`, `dashboard`) và thêm mở rộng
      `RANK_KEYWORDS`/`NON_SELLING_TOPICS`/`CATALOG_KEYWORDS`/`STORE_LIST_KEYWORDS`/
      `ALERT_TOPICS`/`EXPIRING_FOCUS_KEYWORDS`/`EXPIRED_FOCUS_KEYWORDS`.
    - Thêm bộ hàm `get_products`, `get_inventory`, `get_top_selling`, `get_top_selling_by_season`,
      `get_expiring_by_store`, `get_orders`, `get_forecasts`, `get_seasonal`, `get_alerts`,
      `get_transfers`, `get_stores`, `get_dashboard` — tất cả đọc qua Stored Procedure hiện có
      (không thêm procedure/schema). `_build_context` chỉ nạp khối liên quan câu hỏi, bọc
      từng khối try/except, trả kèm `facts` cho `_fallback_answer`.
    - **Xếp hạng bán chạy/bán ít theo mùa tính từ doanh số thật:** gọi `sp_Reports_Sales`
      (`GroupBy='product'`, `Limit=100`) cho từng khoảng tháng của mùa qua các năm (Xuân
      2–4, Hạ 5–7, Thu 8–10, Đông 11–1; cache RAM 300 giây theo `(season, store_id)`), cộng dồn
      `quantity`/`revenue` theo `product_code`, map tên/đơn vị qua `sp_Products_List`. Chỉ số
      mùa vụ (`sp_Forecasts_Seasonal`) chỉ dùng khi hỏi "nên nhập gì theo mùa".
    - Câu hỏi nêu "một cửa hàng bất kì"/không nêu cửa hàng → trả lời phạm vi "trên toàn hệ
      thống"; nhận diện đúng tên cửa hàng không dấu ("Hai Ba Trưng" → CH05). Câu hỏi mơ hồ
      được trả lời rõ phạm vi; dữ liệu bằng 0 (vd 0 đơn chờ xử lý) trả lời "0", không nói thiếu.
    - Kiểm chứng `POST /api/v1/chat` (owner) 4 câu bắt buộc: (1) "top 5 sản phẩm bán chạy của
      1 cửa hàng bất kì" → Ca phe sua dinh huong 1.533.141 hộp / 39,86 tỷ đ…; (2) "top 5 sản
      phẩm bán chạy vào mùa đông" → Keo mut 297.068 gói…; (3) "top 5 sản phẩm sắp hết hạn của
      1 cửa hàng bất kì" → 311 lô/30 SP, top Sirap dau 3.488 chai (12 lô)…; (4) "top sản phẩm
      bán ít của cửa hàng tiện lợi Hai Ba Trưng vào mùa đông" → Buoi Long An 4.614 kg… tại
      CH05. Kiểm thêm: tồn kho, cảnh báo Q.3, đơn chờ xử lý (0 đơn), đơn đã hủy (1 đơn),
      danh sách 10 cửa hàng, dashboard, mùa đông nên nhập gì, dự báo 30 ngày, điều chuyển,
      "sản phẩm nào đã hết hạn" (614 lô). Không sửa frontend/DB.

35. **Chatbot lọc dữ liệu theo từng cửa hàng + `_extract_store_id` (21/12/2026):**
    - `backend/app/routers/chat_router.py`: thêm hằng `STORE_IDENTIFY_KEYWORDS` (tên 10 cửa hàng
      có/không dấu, mã `CH01`–`CH06`, `NH01`–`NH03`, `KHO1`, `"cửa hàng"`, `"chi nhánh"`,
      `"quán"`, `"nhà hàng"`, `"kho"`, `Q.1/Q.3/Q.5/Q.10/Q1/Q3/Q5/Q10`), dùng cho
      `SECTION_KEYWORDS["stores"]`; bổ sung từ khoá khối: `"top 5"` / `"bán ế"` cho
      `top_selling`, `"mùa hè"` cho `seasonal`, `"cận hạn"` cho `expiring_by_store`;
      `RANK_KEYWORDS` + `_wants_least_sold` nhận thêm `"bán ế"`, `"ế hàng"`, `"bán chậm nhất"`,
      `"bán không chạy"`.
    - `_store_rows(db)` cache RAM danh sách cửa hàng 300 giây (tự mở kết nối nếu thiếu `db`);
      `_detect_store(db, text)` refactor: bỏ dấu + lowercase rồi khớp theo mã, tên đầy đủ, tên
      bỏ tiền tố và biến thể `Q.3`→`Q3`, `Q3`→`quan 3`; bỏ ứng viên toàn số để câu "top 3"
      không bị hiểu thành cửa hàng. Thêm **`_extract_store_id(question, db=None) -> int | None`**
      (bọc `_detect_store`) dùng trong `_build_context`; câu không nêu tên cửa hàng (kể cả
      "lấy đại 1 cửa hàng"/"một cửa hàng bất kì") trả `None` → trả lời phạm vi toàn hệ thống.
    - `_build_context` truyền `store_id` vào các hàm `get_top_selling`, `get_top_selling_by_season`,
      `get_expiring_by_store`, `get_seasonal`, `get_forecasts`, `get_inventory`, `get_orders`,
      `get_alerts`, `get_transfers` (lọc Python theo cửa hàng gửi/nhận), `get_dashboard`;
      `pure_catalog` không kích hoạt khi câu hỏi thuộc khối khác (vd "sản phẩm nào nên nhập…");
      bảng xếp hạng ghi rõ "Phạm vi dữ liệu: cửa hàng …" hoặc "toàn hệ thống"; khối điều chuyển
      ghi chú các con số tổng hợp là toàn hệ thống còn danh sách đã lọc theo cửa hàng.
      `SYSTEM_PROMPT`: quy tắc 1 sửa thành "Chỉ trả lời dựa trên dữ liệu được cung cấp…", quy tắc 2
      giữ nguyên tên không dấu trong dữ liệu, thêm quy tắc 16 yêu cầu trả lời đúng phạm vi cửa hàng.
    - **Kiểm chứng `POST /api/v1/chat` (owner) — 5 câu bắt buộc khớp số liệu SP:**
      (1) "top 5 sản phẩm bán chạy của cửa hàng Q.3" → `store_id=1`: Ca phe sua dinh huong 138.595
      hộp / 3.603.470.000 đ, Keo mut 138.568, Sua chua 500g 133.133, Nuoc sui 330ml 132.675,
      Sua tam the 127.469; (2) "top 5 sản phẩm sắp hết hạn của cửa hàng Bình Thạnh" →
      `store_id=2`: 24 lô/8 SP, top Khan uot tre em 1.179 chai (3 lô, còn 14 ngày), Thuc pham an
      dam 996, Sua tam the tre em 882 (còn 7 ngày), Bot loc nuoc 813, Pho mai vi t 792;
      (3) "sản phẩm nào nên nhập vào mùa đông tại cửa hàng Hai Ba Trưng" → `store_id=5`: nên nhập
      Dau goi, Rau cai thuong, Dieu hoa khong moi, Sua tam the tre em, Bong bien sang, Rau muong
      toi; nên hạn chế Bot loc nuoc, Sua tuoi tu 1 lit, Giat xa tang, Ban cuon mat, Xa phong, Kem
      danh rang, Chuoi hoc, Pho mai vi t, Banh snack, Buoi Long An; (4) "doanh thu của cửa hàng
      Q.3" → `store_id=1`: 157.945.428.000 đ (khớp `sp_Dashboard_Overview @StoreId=1`);
      (5) "cảnh báo nghiêm trọng của cửa hàng Thủ Đức" → `store_id=3`: 69 cảnh báo nghiêm trọng
      chưa xử lý (khớp `sp_Alerts_List @StoreId=3, Severity='critical', IsResolved=0`).
    - **Hai câu mẫu trong yêu cầu:** "lấy đại 1 cửa hàng và cho biết top 5 sản phẩm bán ế vào mùa
      đông" → `store_id=None`, trả lời rõ toàn hệ thống: Buoi Long An 61.745 kg, Rau muong toi
      73.923 kg, Cam suoi 74.009 kg, Banh snack 74.030 gói, Bot loc nuoc 74.076 bộ; "Ở cửa hàng
      tiện lợi Q3 hãy cho biết sản phẩm bán chạy nhất trong top 5 vào mùa đông" → nhận diện
      `Q3`→`store_id=1`: Keo mut 26.982 gói, Ca phe sua dinh huong 26.639 hộp, Nuoc sui 330ml
      25.816 lon, Sua chua 500g 25.731 hộp, Sua tam the 24.751 chai.
    - Kiểm thêm: tồn kho Q.3 (152 lô), đơn hàng Bình Thạnh (1.785 đơn, ORD-20261120-S02…),
      dự báo Món Ăn 1 (8 dòng, Cà phê sữa định hướng 49,77), điều chuyển Q.3 (1 yêu cầu TR000005),
      top bán ít Hai Ba Trưng mùa đông (Buoi Long An 4.614 kg), danh sách 10 cửa hàng, top 5 toàn
      hệ thống (Ca phe sua dinh huong 1.533.141 hộp). `_extract_store_id`: Q.3/Q3→1, Bình
      Thạnh→2, Thủ Đức→3, Hai Ba Trưng→5, Món Ăn 2→7, KHO1→9, Đà Nẵng→10; "lấy đại 1 cửa
      hàng"/"Q.10"/"top 5 sản phẩm bán chạy"→None. Không sửa frontend/DB/procedure; `py_compile`
      OK, `npm run build` PASS.

## Rules (BẮT BUỘC TUÂN THỦ)

- KHÔNG dùng PHP, ASP.NET, hay bất kỳ framework nào ngoài danh sách trên.
- KHÔNG sửa file cấu hình (config.py, .env) mà không hỏi trước.
- Mọi API phải có prefix `/api/v1/`.
- **Mọi thao tác dữ liệu phải gọi Stored Procedure** (`EXEC dbo.sp_...`). KHÔNG viết `SELECT/INSERT/UPDATE/DELETE` trực tiếp trong router, KHÔNG dùng ORM để đọc/ghi nghiệp vụ.
- **Mỗi Stored Procedure bắt buộc có `BEGIN TRY ... BEGIN CATCH` và `TRANSACTION`** (mẫu: `IF @@TRANCOUNT = 0 BEGIN TRANSACTION; ... IF @@TRANCOUNT > 0 COMMIT;` / `CATCH: IF @@TRANCOUNT > 0 ROLLBACK; THROW;`).
- Đặt tên file Python: snake_case. Tên React component: PascalCase.
- **Comment trong code Python dùng tiếng Anh KHÔNG DẤU** (tương thích console Windows cp1252). Tài liệu `.md` và file SQL vẫn dùng tiếng Việt / ASCII theo quy tắc riêng.
- Trước khi commit, chạy `git status` để kiểm tra.

## SQL Rules (BẮT BUỘC TUÂN THỦ)

- **SQL Server / T-SQL**, không dùng cú pháp của hệ quản trị khác (`SERIAL`, `RETURNING`, `::`, `ILIKE`, `ON CONFLICT`…).
- Kiểu dữ liệu: `IDENTITY(1,1)`, `DATETIME2(7)`, `NVARCHAR`/`NVARCHAR(MAX)`, `BIT`, `DECIMAL`.
- Trước khi viết INDEX / VIEW / PROCEDURE, phải kiểm tra cột đã tồn tại trong CREATE TABLE chưa.
- KHÔNG tham chiếu cột không tồn tại. Chỉ dùng cột của bảng trong đúng JOIN đó.
- Sau khi viết file SQL, PHẢI tự test thật bằng `sqlcmd -i file.sql` (hoặc SSMS) trước khi commit.
- Nếu có lỗi, sửa ngay, không để lỗi sang task khác.
- File SQL giữ ASCII (comment tiếng Anh) để chạy được trên Windows PowerShell.
- Muốn thêm tiếng Việt vào SQL thì dùng cơ chế i18n: lưu KEY, dịch ở `backend/app/i18n/vi.json`.
- **UNIQUE + NULL:** SQL Server coi nhiều `NULL` là trùng nhau. Với cột cho phép NULL (vd `inventory.expiry_date`), dùng **filtered unique index** `WHERE expiry_date IS NOT NULL`.
- **Không có `ON DELETE` ghép nhiều đường cascade** và **không cascade trên khoá tự tham chiếu** (`categories.parent_category_id`) — SQL Server báo lỗi 1785. Xử lý bằng Stored Procedure (set NULL cho con trước khi xoá).
- **Mã lỗi nghiệp vụ** do `THROW` trong procedure (router map sang HTTP):
  `50001` NOT_FOUND → 404 · `50002` DUPLICATE → 409 · `50003` REFERENCED → 409 · `50004` INVALID_STATE → 409 · `50005` INVALID_INPUT → 422.
- **Partial update:** Stored Procedure `Update` nhận **toàn bộ dòng đích**; router phải merge thay đổi vào dòng hiện tại trước khi gọi, để phân biệt "không đổi" và "xoá về NULL".
- **Không gọi procedure ghi khác bên trong một transaction đang mở** nếu procedure đó cũng `COMMIT` — sẽ commit sớm transaction ngoài. Các procedure đọc không được gọi trong transaction ghi.
- **`GO` là lệnh của SSMS/sqlcmd, KHÔNG gửi được qua pyodbc.** Khi gọi từ Python chỉ gửi một câu `EXEC dbo.sp_...`.
- **Bắt buộc bật `SET QUOTED_IDENTIFIER ON` + `SET ANSI_NULLS ON`** khi tạo bảng có filtered index / computed column (SSMS bật sẵn, sqlcmd thì không).

## Môi trường phát triển (đã kiểm chứng 02/10/2026)

| Thành phần | Phiên bản / thông tin |
|-----------|----------------------|
| Python | 3.14.7 (pip 26.2.1) |
| pandas | 3.0.6 |
| numpy | 2.5.3 |
| SQLAlchemy | 2.1.2 (chỉ giữ connection pool cho pyodbc — không dùng ORM) |
| pyodbc | 5.3.0 |
| ODBC Driver | 18 for SQL Server |
| FastAPI | 0.143.0 |
| uvicorn | 0.54.0 (`[standard]` — kèm websockets cho realtime) |
| pydantic | 2.14.1 |
| pydantic-settings | 2.15.0 |
| Node.js | v24.15.0 (npm 11.12.1) |
| SQL Server | 2025 Express (17.0.1000.7) · instance `LAPTOP-I39E3UT2\SQLEXPRESS` · port 1433 |
| Database | `spoilage_predictor` · 11 bảng · **dữ liệu sẽ nạp lại** (dữ liệu giai đoạn đầu không tự chuyển) |
| Xác thực | SQL Server Authentication (`sa`) · mật khẩu nằm trong `.env` cục bộ, KHÔNG commit |

| statsmodels | 0.15.0 (ARIMA) |
| scikit-learn | 1.9.1 |
| XGBoost | 3.4.1 |
| Prophet | 1.4.0 (kèm CmdStan 2.37.0) |

✅ **Python 3.14.7 chạy được đủ 3 mô hình — KHÔNG cần lùi phiên bản.**
✅ Backend B1 đã cài đủ `fastapi`, `uvicorn`, `pydantic` (12/10/2026).

Kiểm tra lại môi trường ML: `python scripts/check_ml_env.py`

## Dataset Kaggle

- **Nguồn:** Walmart Store Sales - Time Series Forecasting
- **Link:** https://www.kaggle.com/competitions/demand-forecasting-kernels-only
- **File:** `datasets/raw/train.csv` (913.000 dòng dữ liệu), `test.csv`, `sample_submission.csv`
- **Cột:** `date, store, item, sales` — KHÔNG có cột giá
- **Phạm vi:** 50 items (id 1–50), 10 stores (id 1–10), giai đoạn 2013-01-01 → 2017-12-31
- **KHÔNG commit CSV** (17MB vượt ngân sách repo). Đã thêm vào `.gitignore`

## Quyết định thiết kế đã chốt

- **10 bảng:** users, stores, categories, products, inventory, inventory_transactions, orders, order_items, forecasts, alerts
- **SQL giữ ASCII**, tiếng Việt dùng i18n key → `backend/app/i18n/vi.json`
- **Dữ liệu Kaggle nạp vào `orders` + `order_items`**, KHÔNG tạo bảng `sales` riêng
- **Giá trong DB là MÔ PHỎNG theo nhóm hàng** — Kaggle không có cột giá. Chỉ dùng để demo dashboard doanh thu. **Không trình bày như số liệu thật.** Mô hình dự báo chỉ dùng `quantity` nên không ảnh hưởng kết quả.
- **Nguồn dữ liệu dự báo:** `v_daily_sales` (view, dựng từ `orders` + `order_items`). `inventory_transactions` CHỈ dùng cho phân tích tồn kho, cảnh báo hết hạn, FIFO — **KHÔNG** phải đầu vào dự báo.
- **Thuật ngữ:** bảng "sales" trong tài liệu = `orders` + `order_items` trong schema
- **KHÔNG chạy lại phần tạo bảng trong `database/HUONG-DAN-CHAY-SSMS.md` khi DB đã có dữ liệu** — phần đó có `DROP TABLE` cho cả 11 bảng. Chỉ chạy các file trong `database/03-migrations/` khi cần nâng cấp.
- **Prophet** = mô hình cơ sở, **XGBoost** = mô hình chính, **ARIMA + trung bình động** = đối chứng
- **KHÔNG dùng LSTM** trong hệ thống (chỉ trình bày lý thuyết — dữ liệu quá nhỏ)
- **`expiry_date`** đặt ở `inventory` + `inventory_transactions`, không đặt ở `products`
- **CHECK constraint** thay vì ENUM (dễ migrate, tương thích cả SQL Server)
- **Chuyển sang SQL Server (24/10/2026):** toàn bộ schema + Stored Procedure nằm trong `database/HUONG-DAN-CHAY-SSMS.md` và các migration `010` → `023`. Đây là **nguồn sự thật duy nhất**; không còn file `.sql` của hệ quản trị cũ trong repo.
- **100% thao tác dữ liệu qua Stored Procedure** — không ORM, không raw SQL trong router.

## Cấu hình mô hình dự báo (đã chốt 03/10/2026)

| Mục | Giá trị |
|-----|---------|
| Dữ liệu | **5 năm 2013–2017** · 912.999 dòng · 1.826 ngày · 10 cửa hàng · 50 sản phẩm |
| Chia tập | Theo **mốc ngày `2017-10-01`** (không dùng 80/20) — train 1.734 ngày · test 92 ngày |
| Chuỗi thời gian | Reindex đủ 1.826 ngày, ngày thiếu điền **0** |
| Prophet | `changepoint_prior_scale=0.01`, `seasonality_mode='multiplicative'`, `yearly_seasonality=20` |
| Ngày lễ | Bộ ngày lễ **Hoa Kỳ** (dùng chung Prophet + XGBoost để so sánh công bằng) |
| Đặc trưng XGBoost | `lag_1..7`, `lag_14`, `lag_28`, `roll_mean_7/28`, `dow`, `month`, `is_weekend`, `trend`, `is_holiday` |
| Chọn tham số | **Theo validation**, không theo test (tránh rò rỉ dữ liệu) |

### Kết quả đánh giá 100 cặp (đã chạy đầy đủ 03/10/2026)

| Mô hình | RMSE | MAE | MAPE | Số cặp thắng |
|---------|------|-----|------|--------------|
| **Prophet** | **9,97** | **7,94** | **10,43%** | **97 / 100** |
| XGBoost | 10,98 | 8,77 | 11,69% | 3 / 100 |
| ARIMA | 20,20 | 16,44 | 23,77% | 0 / 100 |

**Prophet là mô hình chính** (không phải XGBoost như Chương 2 dự kiến).
XGBoost chỉ thắng 3 cặp: (45,2), (13,7), (28,4) — ở 59 cặp chênh lệch < 1,0 RMSE.
Chi tiết: `docs/05-tham-khao/ket-qua-danh-gia-model.md`

## ⚠️ Bài học quan trọng (nhớ khi làm tiếp)

1. **Prophet cần ≥ 2 năm dữ liệu để ước lượng mùa vụ năm.** Với 1 năm, Prophet báo *"Yearly seasonality is enabled with less than 730 days"* và RMSE 23,20. Thêm 4 năm dữ liệu → RMSE **9,97** (−57%), và đi từ **hạng 3 lên hạng 1** (đã xác nhận trên 100 cặp). Nguyên nhân khiến Prophet kém là **thiếu dữ liệu**, không phải tham số.
2. **Dữ liệu dài làm mô hình bám đảo hơn.** Biến động RMSE giữa các bộ tham số giảm từ **10,5 lần** (1 năm) xuống **8%** (5 năm).
3. **Chọn tham số theo validation, không theo test.** Tune trên test cho RMSE thấp hơn 0,47 nhưng đó là rò rỉ dữ liệu — con số báo cáo sẽ không còn trung thực.
4. **`yearly_seasonality=True` chính là `fourier_order=10`.** 18 lần chạy chỉ cho 12 kết quả khác nhau (đã xác nhận bằng dữ liệu).
5. **Bảo vệ toàn vẹn dữ liệu thay vì nới ràng buộc.** 1 dòng `sales = 0` vi phạm `CHECK (quantity > 0)` → bỏ dòng, **không** sửa schema.
6. **Reindex chuỗi thời gian trước khi train.** View `v_daily_sales` chỉ có dòng cho ngày **có phát sinh giao dịch**. Cặp (product 4, store 6) thiếu ngày 15/01/2014 vì dòng `sales = 0` đã bị bỏ. Phải `reindex` về đủ 1.826 ngày và điền **0** — nếu không, các hàm lag/rolling sẽ lệch ngày và mô hình học sai. Đây cũng là nơi hiện tượng **censored demand** xuất hiện trong thực tế.
7. **Tách tập theo mốc ngày, không dùng 80/20 cố định.** Với dữ liệu nhiều năm, 80/20 không bảo đảm test rơi vào một mùa cụ thể. Mốc `2017-10-01` giúp test rơi vào Q4 — dễ giải thích và đúng nghiệp vụ.

## 10 sản phẩm dùng để huấn luyện mô hình (đã chốt 02/10/2026)

`product_id`: **[45, 8, 15, 13, 25, 11, 28, 48, 38, 18]**

| # | product_id | Sản phẩm | Nhóm | Doanh số 2017 | BQ/ngày |
|---|-----------|----------|------|---------------|---------|
| 1 | 45 | Khan uot tre em | Baby Care | 331.783 | 909,0 |
| 2 | 8 | Thit bo | Fresh Food | 316.911 | 868,2 |
| 3 | 15 | Ca phe sua dinh huong | Beverages | 361.586 | 990,6 |
| 4 | 13 | Nuoc sui 330ml | Beverages | 346.565 | 949,5 |
| 5 | 25 | Ruou dua co | Beverages | 330.786 | 906,3 |
| 6 | 11 | Nuoc loc 500ml | Beverages | 286.882 | 785,7 |
| 7 | 28 | Keo mut | Snacks | 360.768 | 988,4 |
| 8 | 48 | Kem danh rang | Personal Care | 211.365 | 579,1 |
| 9 | 38 | Sua tam the | Household | 331.005 | 906,9 |
| 10 | 18 | Sua chua 500g | Dairy | 346.448 | 949,2 |

**Đủ 7/7 nhóm hàng · 100 cặp (sản phẩm × cửa hàng) · mỗi cặp đủ 365 ngày.**

> **Nguồn số liệu:** cột "Doanh số 2017" lấy từ `SUM(order_items.quantity)` trong DB
> (điều kiện `order_date` từ 2017-01-01 đến trước 2018-01-01), đã đối chiếu khớp
> **từng dòng** với `SUM(sales)` trong `datasets/raw/train.csv`.
> Cột "BQ/ngày" là doanh số chia 365, làm tròn 1 chữ số thập phân — nên nhân ngược
> có thể lệch vài đơn vị so với doanh số gốc, đó là sai số làm tròn, không phải sai số liệu.
>
> Đã kiểm chứng lại toàn bộ 10 dòng ngày 12/10/2026 — **10/10 khớp tuyệt đối** giữa CSV và DB.

### ⚠️ Về hiện tượng censored demand

Chương 1 và Chương 2 trình bày censored demand như một vấn đề **lý thuyết**. **Dữ liệu Kaggle không có hiện tượng này** — đã kiểm tra, có **0 ngày** bán bằng 0 sản phẩm.

Khi viết Chương 4 phải ghi rõ: *"Trong dữ liệu thực tế, không xảy ra censored demand. Đây là hạn chế của dataset Kaggle so với dữ liệu bán lẻ thực tế, nơi hiện tượng này có thể xảy ra."*

Không sửa Chương 1, 2 — đó là nội dung lý thuyết chung, đúng và cần giữ.

### ⚠️ Về mùa vụ

Mua vụ của Walmart **tác động đồng đều lên mọi mặt hàng**:

| Mức | Hệ số biến động | Nhận xét |
|------|------------------|----------|
| Theo tháng (cả 50 sản phẩm) | 1,85 – 1,95 (rộng 0,098) | **Không phân biệt được sản phẩm nào** |
| Theo tuần | 1,88 – 2,03 (rộng 0,153) | Phân biệt rất yếu |
| Theo ngày trong tuần | 1,52 | Yếu hơn mùa vụ tháng |
| Theo tháng (toàn hệ thống) | 1,90 · tháng 7 cao nhất, tháng 1 thấp nhất | |

Vì vậy **không dùng được** tiêu chí "hệ số biến động mùa vụ" để chọn sản phẩm. Đã chọn theo **doanh số năm + đa dạng 7 nhóm hàng**.

## Known Issues & Gotchas

> **Lưu ý rà soát (07/12/2026):** toàn bộ dự án (code, script, tài liệu, sơ đồ) đã được
> rà soát và **loại bỏ hoàn toàn dấu vết của các hệ quản trị CSDL và cache không dùng nữa**;
> hệ thống chỉ dùng **SQL Server + pyodbc + Stored Procedure**. Các mục bên dưới chỉ còn
> ghi lại bài học kỹ thuật đã áp dụng cho T-SQL.

### SQL Server (24/10/2026) — mới

- **Bước 3 dùng `DbSession` bọc `pyodbc` raw connection, KHÔNG dùng SQLAlchemy Session.** `Session` không có `nextset()`, và procedure tự `COMMIT` transaction ngầm của pyodbc gây lỗi `266 Transaction count after EXECUTE...`. Engine tạo với `autocommit=True`, lấy connection bằng `engine.raw_connection()`. Router gọi `db.call("sp_Ten", {TenThamSo: value})` → `list[list[dict]]` (mỗi result set là list dict theo TÊN cột).
- **Chuỗi kết nối phải dựng qua `mssql+pyodbc:///?odbc_connect=<quote_plus(...)>`** vì host chứa dấu `\` bị URL-encode sai nếu viết dạng `user:pass@host`.
- **Có 97 Stored Procedure**: 49 trong `database/HUONG-DAN-CHAY-SSMS.md` + 25 trong `database/03-migrations/010-sqlserver-analytics-procedures.sql` (dashboard, dashboard nâng cao, đề xuất nhập hàng, báo cáo, import dùng `OPENJSON`) + **10 điều chuyển + 1 dự báo mùa vụ** trong `database/03-migrations/011-transfers-seasonal.sql` + **2 bảo trì cảnh báo** (`012-refresh-alert-demo-data.sql`) + **4 quản lý người dùng** (`sp_Users_List/Create/Update/Delete`) trong `013-users-permissions.sql` + **1 gợi ý điều chuyển AI** (`014-smart-transfer.sql`) + **2 báo cáo rủi ro hao hụt** (`015-spoilage-risk-report.sql`) + **1 mặt hàng bán chạy** (`016-top-selling.sql`) + **1 hàm khoảng cách + viết lại `sp_Transfer_SuggestAI`** (`017-smart-transfer-urgency.sql`, thêm cột chứ không thêm procedure) + **1 procedure kế thừa quyền** (`018-rbac-inheritance.sql`) + **thêm `@Search` cho `sp_Alerts_List`** (`019-alerts-search-filter.sql`) + **thêm `@StoreId` cho 3 procedure** (`020-store-filters.sql`, không thêm procedure) + **thêm `@StoreId` cho `sp_Forecasts_Seasonal`** (`021-forecast-store-filter.sql`, không thêm procedure) + **thêm 2 cột tốc độ bán + đẩy CRITICAL cho cặp `LOW → HIGH`** (`022-smart-transfer-insights.sql`, không thêm procedure) + **thêm `@ExpiryAfter` cho `sp_Inventory_List`** (`023-inventory-expiry-filter.sql`, không thêm procedure) + **`@FreshOnly` cho `sp_Inventory_List`, lọc hạn cho `sp_Alerts_List`, 2 procedure mới `sp_Inventory_ReceiveFromOrder` + `sp_Alerts_SyncExpiry`** (`024-inventory-alerts-expiry-split.sql`) + **thêm `@CategoryId` cho `sp_Inventory_List` và `sp_Alerts_List`** (`025-category-filters.sql`, không thêm procedure) + **thêm `@SortDir` cho `sp_Alerts_List`** (`026-alerts-sort-direction.sql`, mặc định `asc`, không thêm procedure) + **viết lại `sp_Transfer_SuggestAI` thêm gợi ý cảnh báo vàng + `supply_mode`** (`027-alert-yellow-suggestions.sql`, không thêm procedure) + **viết lại `sp_Orders_UpdateStatus` (thêm `@UserId` + cộng tồn kho khi hoàn thành đơn `purchase`)** (`028-order-complete-purchase.sql`, không thêm procedure). Chạy migration 010 → 011 → 012 → 013 → 014 → 015 → 016 → 017 → 018 → 019 → 020 → 021 → 022 → 023 → 024 → 025 → 026 → 027 → 028 sau file hướng dẫn.
- **Có 11 bảng** (10 bảng gốc + `transfer_requests`) và **5 view** (thêm `v_spoilage_risk`).
- **Nạp dữ liệu dev**: `python scripts/load_sqlserver_data.py` đọc `database/02-seed/seed-sqlserver.sql` + `datasets/raw/train.csv` và ghi qua Stored Procedure. Script nạp **bỏ các dòng `sales = 0`** để không vi phạm `CHECK (quantity > 0)` — đúng bài học cũ.
- **`sp_Orders_Delete` xoá dòng hàng trước rồi xoá đơn** trong cùng transaction (thay cho cơ chế xoá dây chuyền tự động của khoá ngoại). Xoá đơn `completed` vẫn bị chặn ở tầng trạng thái.
- **Bảng `forecasts` hiện có 3.000 dòng = 100 cặp × 30 ngày** (97 cặp `prophet` + 3 cặp `xgboost`, đúng mô hình thắng cuộc của từng cặp). Số cũ 2.820 (94 cặp) là do loader lọc `model == 'prophet'` rồi bỏ thêm 3 cặp — đã sửa 05/11/2026.
- **`forecasts` PHẢI chứa dự báo TỪNG NGÀY, không phải trung bình tháng chia đều.** Bản cũ trong `scripts/load_sqlserver_data.py` làm `daily = total_predicted / 30`, bịa biên độ ±10% và ghi cứng `rmse/mae/mape = 9,97/7,94/10,43` cho mọi dòng → 30 ngày của một cặp giống hệt nhau, không thể đối chiếu theo ngày. Đã thay bằng `ai-model/scripts/forecast_next_month_sqlserver.py` (sinh `ai-model/outputs/forecasts_30d.csv`). Kiểm tra nhanh: `SELECT COUNT(DISTINCT predicted_quantity) FROM forecasts WHERE product_id=45 AND store_id=1` phải bằng **30**, không phải 1.
- **`forecast_summary_30d.csv` là snapshot của lần chạy M2 gốc**, giữ nguyên để đối chiếu `total_predicted`; script dự báo mới **không ghi đè** file này. Cột `forecasts.recommended_import_qty` lấy từ snapshot đó — API `/recommendations/import` không đọc cột này mà tự tính lại từ `SUM(predicted_quantity)` + tồn kho.
- **Smoke test API**: `python scripts/smoke_test_api.py` (48 check đọc) và `python scripts/smoke_test_writes.py` (29 check ghi). Cần chạy server trước bằng `python -m uvicorn` — máy này KHÔNG có `uvicorn` trên PATH.
- **sqlcmd cần `-I`** khi xoá/sửa bảng có computed column / filtered index, nếu không báo lỗi 1934 về `QUOTED_IDENTIFIER`.

- **sqlcmd mặc định tắt `QUOTED_IDENTIFIER`** → tạo filtered index / computed column báo lỗi 1934. Đầu file T-SQL phải có `SET QUOTED_IDENTIFIER ON; SET ANSI_NULLS ON;` (file hướng dẫn đã có).
- **SQL Server coi nhiều `NULL` là trùng nhau** trong UNIQUE. `inventory` và `inventory_transactions` phải dùng filtered unique index `WHERE ... IS NOT NULL`.
- **Không cascade được trên khoá tự tham chiếu** (`categories.parent_category_id`) → lỗi 1785. `sp_Categories_Delete` tự set `parent_category_id = NULL` cho các con rồi mới xoá.
- **`DATEPART(WEEKDAY, ...)` phụ thuộc `DATEFIRST`.** View `v_daily_sales` tính thứ bằng `DATEDIFF(DAY, '1900-01-01', ngày) % 7 + 1` (1900-01-01 là thứ Hai) để không phụ thuộc cấu hình.
- **`ORDER BY` + `OFFSET/FETCH` phải nằm trong CTE** khi cần join thêm bảng, nếu không SQL Server báo lỗi cú pháp.
- **`WITH` (CTE) không đứng ngay sau `IF`** → phải gán biến trong CTE rồi mới `IF`.
- **Không gọi procedure ghi khác trong lúc transaction đang mở** nếu procedure đó cũng `COMMIT` — transaction ngoài bị commit sớm. Các procedure `Create/Update` trong file đã tự inline phần tính lại tổng thay vì gọi `sp_Orders_RecalculateTotals`.
- **`GO` không gửi được qua pyodbc** — chỉ dùng trong SSMS/sqlcmd.
- **`THROW` bắt buộc câu lệnh trước kết thúc bằng `;`.** Đã gặp lỗi cú pháp khi đặt `IF ... THROW` ngay sau CTE.
- **`@@ROWCOUNT` phải đọc ngay sau câu lệnh vừa chạy**, trước mọi `IF`/`SELECT` khác.
- **Mã lỗi nghiệp vụ** 50001–50005 (xem mục SQL Rules) — router phải map sang HTTP, không trả 500.
- **Script tạo schema có `DROP`** — chạy trên DB đang có dữ liệu sẽ mất sạch. Chỉ chạy khi DB trống hoặc đã backup.

#### Làm mới dữ liệu cảnh báo (10/11/2026)

- **Seed cũ sinh ngày 24/10/2026 và không bao giờ tự cập nhật** → cảnh báo hiện
  "hết hạn 33 ngày" nhưng `created_at` vẫn 24/10. Đã thêm migration
  `database/03-migrations/012-refresh-alert-demo-data.sql` với **2 procedure bảo trì**:
  `sp_Maintenance_RefreshInventoryDates` (ghi lại `expiry_date`/`received_date` theo
  hôm nay, xoá sạch `alerts`) và `sp_Maintenance_FinalizeAlerts` (xoá cảnh báo
  `over_stock`, dàn `created_at` trong 3 ngày gần nhất).
- **Script `scripts/refresh_alert_demo_data.py` gọi tuần tự 3 procedure** (không ghi
  trực tiếp bảng): RefreshInventoryDates → `sp_Alerts_Generate @WarningDays = 7` →
  FinalizeAlerts. Chạy lại nhiều lần vẫn **không tích luỹ** cặp tồn kho thấp
  (procedure tự nâng các cặp còn dưới `min_stock` mà lần này không chọn lên trước).
- **`created_at` phải dàn theo hai chiều:** cảnh báo `expired` tạo **sau** ngày hết hạn,
  cảnh báo `expiring_soon` tạo **trước** ngày hết hạn. Nếu chỉ dàn ngẫu nhiên 0–3 ngày
  sẽ có dòng "hết hạn 1 ngày" nhưng "tạo 3 ngày trước" — vẫn vô lý.
- **Phải xoá cảnh báo `over_stock` sau khi generate.** `max_stock` trong seed (40–100)
  không cùng thang đo với nhu cầu Kaggle (hàng trăm/ngày) nên **mỗi cặp** đều vượt
  ngưỡng → 492 cảnh báo rác. Đây đúng là hạn chế đã ghi ở mục "KHÔNG sửa `max_stock`".
- **`sp_Alerts_Generate` không tạo được `low_stock` với seed gốc** vì mỗi cặp tồn
  400–1.000 đơn vị trong khi `min_stock` chỉ 8–30. Procedure bảo trì chọn **8 cặp**
  (theo `group_no % 63 = 1`) rồi hạ số lượng xuống dưới `min_stock` để có dữ liệu demo
  cho pill "Tồn kho thấp". Tổng tồn kho giảm ~2,6% — chấp nhận được với dữ liệu mẫu.
- **Không để `quantity = 0`** sau khi hạ tồn kho: các lô còn lại được đặt **1 đơn vị**
  (không phải 0) để bảng Kho hàng không hiện dòng "0" vô nghĩa.

### Điều chuyển hàng · dự báo mùa vụ · chatbot (31/10/2026)

- **`transfer_requests` có 5 khoá ngoại trỏ tới `users` đều phải `NO ACTION`.** Đặt
  `CASCADE` cho cả 5 → SQL Server báo lỗi **1785** (*may cause cycles or multiple
  cascade paths*). Cùng loại lỗi đã gặp với `categories.parent_category_id`.
- **`uq_transactions_reference` phải gồm `store_id`.** Một lần điều chuyển sinh **2**
  dòng `inventory_transactions` (xuất ở kho gửi, nhập ở kho nhận) cùng
  `reference_type='transfer'` và cùng `reference_id`. Thiếu `store_id` trong khoá là
  hai dòng đụng nhau ngay lần hoàn tất đầu tiên.
- **`chk_inv_tx_reference_type` phải mở rộng thêm `'transfer'`**, nếu không không ghi
  được giao dịch nào của điều chuyển.
- **`sp_Transfer_Complete` trừ kho theo FEFO:** chọn `expiry_date` thì trừ đúng lô đó,
  để trống thì lặp qua các lô **hết hạn trước**. Cộng kho đích thì gộp vào lô cùng hạn
  nếu đã có, chưa có mới tạo lô mới. Toàn bộ nằm trong **một** transaction.
- **`INSERT ... EXEC` KHÔNG dùng được với Stored Procedure có `BEGIN TRY/CATCH` +
  `ROLLBACK`.** SQL Server báo `Msg 3915 Cannot use the ROLLBACK statement within an
  INSERT-EXEC statement` **ngay cả khi procedure chạy thành công**. Muốn lấy kết quả
  thì gọi trực tiếp `EXEC` (hoặc `sqlcmd -o file`), đừng bọc trong `INSERT ... EXEC`.
- **Chỉ số mùa vụ phải là chỉ số TƯƠNG ĐỐI + XẾP HẠNG, không dùng ngưỡng tuyệt đối.**
  Chỉ số tuyệt đối (doanh số mùa/ngày ÷ doanh số năm/ngày) cho **mọi** sản phẩm cùng
  một giá trị (≈0,91 Xuân · ≈1,06 Thu) vì mùa vụ Walmart tác động đều lên 50 sản phẩm.
  Chỉ số tương đối (tỷ trọng sản phẩm trong mùa ÷ tỷ trọng toàn hệ thống) chỉ có biên độ
  **0,992–1,009** → ngưỡng 1,05/0,95 cho ra **200/200 `neutral`**. Cách đang dùng:
  **top 20% → `import`, bottom 20% → `avoid`** (10 + 30 + 10 mỗi mùa). Khi viết Chương 4
  phải nói rõ đây là so sánh **giữa các sản phẩm trong cùng mùa**, không phải mức tăng
  tuyệt đối.
- **`sp_Forecasts_Seasonal` chỉ trả `season_code` (ASCII: spring/summer/autumn/winter).**
  Nhãn tiếng Việt (`Xuân/Hạ/Thu/Đông`) và danh sách tháng nằm ở
  `backend/app/services/seasonal.py`, không nhét vào SQL.
- **Stored Procedure mùa vụ dùng bảng tạm, không dùng CTE** — vì `WITH` không đứng ngay
  sau `IF` (bài học cũ), mà procedure cần `IF` để chặn tham số.
- **`sp_Forecasts_Seasonal` nặng (~3 giây) nên phải cache.** `services/seasonal.py` cache
  **300 giây** trong RAM, đúng bằng chu kỳ auto-refresh 5 phút của frontend. Cache mất
  khi restart backend. Đo thật: lần đầu **3.086 ms**, các lần sau **45 ms**.
- **Route `/transfers/summary` phải khai báo TRƯỚC `/transfers/{transfer_id}`** — nếu
  không FastAPI cố parse chuỗi `"summary"` thành `int` và trả 422.
- **Chatbot có "đường nhanh": câu hỏi không có từ khoá nghiệp vụ thì trả lời ngay**,
  không chạm database và không gọi Gemini (10–144 ms thay vì ~4.500 ms). Từ khoá được
  chia theo khối (`inventory`/`alerts`/`orders`/`forecasts`/`transfers`/`seasonal`) và
  router **chỉ nạp khối liên quan**. Thêm khối mới thì phải thêm từ khoá vào
  `SECTION_KEYWORDS`, nếu không câu hỏi về khối đó sẽ rơi vào đường nhanh và trả lời sai.
- **`TYPO_MAP` phải sắp xếp cụm DÀI trước cụm NGẮN** và dùng ranh giới từ
  `(?<!\w)…(?!\w)`; nếu không `kho` sẽ khớp vào giữa `tồn kho` và `hạ` khớp vào `hạch toán`.
- **Vite dev server trên Windows giữ cache module cũ khi đường dẫn dự án có dấu tiếng Việt.**
  Đã gặp: sửa `Sidebar.jsx` thêm mục menu nhưng giao diện vẫn không đổi, dù file trên đĩa
  đúng và request `?probe=…` trả nội dung mới — vì watcher không nhận thay đổi nên module
  graph vẫn phục vụ bản cũ cho URL **không có query**. → **Khởi động lại `npm run dev`**
  rồi tải lại trang. Đừng mất thời gian tìm lỗi React.

### Quản lý người dùng · phân quyền · email thông báo (19/11/2026)

- **`users` có 7 cột quyền `BIT`** (`can_edit_product`, `can_delete_product`,
  `can_view_report`, `can_manage_inventory`, `can_manage_order`, `can_manage_transfer`,
  `can_manage_user`) + `avatar_url`, thêm bằng migration `013-users-permissions.sql`.
  `/auth/me` trả kèm các cờ này nên frontend không cần gọi thêm API.
- **Phân quyền owner-only ở tầng router**: `APIRouter(dependencies=[Depends(require_role("owner"))])`
  cho `/users`. Manager/Staff nhận **403** dù có cờ `can_manage_user`.
- **`uq_users_email` đổi thành filtered unique index** `WHERE email IS NOT NULL` — cùng lý do
  đã gặp ở `inventory`: SQL Server coi nhiều `NULL` là trùng nhau.
- **Stored Procedure `sp_Users_Update` chặn hạ cấp/xoá owner hoạt động cuối cùng**
  (`50004`) và chặn xoá tài khoản đang được `transfer_requests` tham chiếu (`50003`).
- **Chống tự khoá mình (self-lockout) ở router, không chỉ ở giao diện.** `PUT /users/{id}`
  trả **403** khi caller sửa chính mình mà đổi `role`, tắt một quyền đang bật, hoặc đặt
  `is_active = false`; `DELETE /users/{id}` trả **403** khi xoá chính mình. Thông điệp:
  "Không thể tự thay đổi vai trò của chính mình" · "Không thể tự thu hồi quyền hạn của
  chính mình" · "Không thể tự khoá tài khoản của mình" · "Không thể tự xóa tài khoản của mình".
  Frontend khoá ô Vai trò + toàn bộ công tắc quyền + công tắc hoạt động và **ẩn nút xoá**
  ở dòng của chính mình; payload khi tự sửa **không gửi** `role`/`is_active`/các cờ quyền
  (procedure hiểu là "giữ nguyên").
- **Chỉ chặn khi giá trị THỰC SỰ đổi.** So sánh với dòng hiện tại trước khi trả 403, nhờ vậy
  client gửi kèm nguyên trạng (role cũ, cờ đang bật) vẫn sửa được tên/email/mật khẩu —
  nếu chặn theo kiểu "có mặt trong payload là cấm" thì mọi lần tự sửa đều hỏng.
- **Còn một khe hở nhỏ giữa `_get_row_or_404` và `sp_Users_Update`:** owner thứ hai có thể
  đổi dòng trong khoảng đó. Chấp nhận được ở mô hình một chủ sở hữu; procedure vẫn giữ
  bất biến "luôn còn ít nhất một owner đang hoạt động".
- **Gửi mail là best-effort, chạy SAU khi đã ghi DB.** `POST /users` tạo tài khoản trước rồi
  mới gọi `send_account_info_email`; SMTP lỗi **không** rollback tài khoản. Response
  `UserCreated` có thêm `email_sent` + `email_message` để UI chọn toast xanh/đỏ.
- **`MAIL_PASSWORD` là App Password 16 ký tự của Gmail**, không phải mật khẩu đăng nhập.
  Phải bật 2-Step Verification rồi tạo tại `myaccount.google.com/apppasswords`.
- **Giá trị mẫu trong `.env` được coi là CHƯA cấu hình.** `Settings.mail_configured` loại
  `email_cua_ban@gmail.com` / `mat_khau_ung_dung`, nhờ vậy demo không gửi SMTP bằng thông tin
  giả rồi treo chờ timeout; API trả "Tạo thành công nhưng chưa gửi được mail (chưa cấu hình SMTP)".
- **Muốn kiểm thử đường gửi mail thành công mà không có tài khoản Gmail thật:** chạy server
  với biến môi trường `MAIL_USERNAME`/`MAIL_PASSWORD` giả + `MAIL_SUPPRESS_SEND=1`
  (`fastapi-mail` bỏ qua kết nối SMTP nhưng vẫn dựng message). Biến môi trường **ưu tiên hơn**
  file `.env`.
- **Form Thêm tài khoản dùng `noValidate`.** Để `required` của HTML tự chặn thì Chromium hiện
  bubble tiếng Anh ("Please fill out this field."), không khớp phần còn lại của giao diện.
  `noValidate` + kiểm tra trong `handleSubmit` cho ra thông báo tiếng Việt thống nhất.
- **Email bắt buộc khi TẠO tài khoản, không bắt buộc khi SỬA.** Tài khoản cũ có thể chưa có
  email; bắt buộc ở cả hai chiều sẽ khoá không cho cập nhật tên.
- **Cổng 8000 có thể vẫn do tiến trình cũ giữ.** `Stop-Process` theo `-LocalPort` đôi khi
  không dừng kịp: uvicorn mới bind lỗi `10048` nhưng `/health` vẫn trả `ok` vì **server cũ**
  đang phục vụ → test lại rơi vào code cũ. Kiểm tra `Get-NetTCPConnection -LocalPort 8000`
  và `Get-Content uvicorn_err.log` trước khi kết luận API sai.
- **Avatar lưu KEY, không lưu đường dẫn build.** Cột `avatar_url` giữ `toan`; frontend map key
  sang `src/assets/Avatar.jpg`. Lưu `/assets/Avatar-abc123.jpg` sẽ hỏng ngay lần build sau vì
  Vite băm tên file.

### Gợi ý điều chuyển AI · Prophet-only · timeout chatbot (22/11/2026)

- **`sp_Transfer_SuggestAI` đo bằng "số ngày phủ" chứ không so tồn kho tuyệt đối.**
  `days_cover = current_stock / (predicted_qty / horizon_days)`. Cửa hàng có
  `days_cover > @TargetDays` là dư, `< @TargetDays` là thiếu. Cách này chịu được
  việc mỗi sản phẩm có nhu cầu/ngày rất khác nhau.
- **`@TargetDays` mặc định 14, không phải 30.** Với dữ liệu hiện tại, **100/100 cặp
  đều phủ dưới 30 ngày** (20 cặp < 7 ngày, 54 cặp 7–14 ngày, 26 cặp 14–30 ngày) nên
  mục tiêu 30 ngày sẽ **không có cửa hàng nào dư** → 0 gợi ý. Mức 14 ngày cho ra danh
  sách có nghĩa; giao diện cho chọn 7/14/21/30 để thấy ngưỡng thay đổi kết quả.
- **Ghép cặp theo hạng (greedy) trong từng sản phẩm:** cửa hàng dư xếp theo
  `surplus_qty DESC`, cửa hàng thiếu xếp theo `shortage_qty DESC`, ghép cùng hạng
  `rn`; số lượng gợi ý = `MIN(surplus_qty, shortage_qty)`. Nhờ vậy không bao giờ
  đề xuất chuyển nhiều hơn lượng dư thật của kho nguồn.
- **`@ModelName` mặc định `'prophet'`** để tab AI và trang Dự báo cùng một mô hình.
  Truyền `NULL` nếu muốn trộn mọi mô hình (không dùng trên web).
- **`sp_Forecasts_Latest` thêm `@ModelName`** → `GET /forecasts/latest?model_name=prophet`
  trả **97 cặp** thay vì 100, vì 3 cặp XGBoost thắng không còn dòng Prophet. Đây là
  chủ ý: web chỉ hiển thị Prophet, còn 3 cặp kia vẫn nằm trong bảng để đối chứng.
- **`/transfers/suggestions` phải khai báo TRƯỚC `/transfers/{transfer_id}`**, cùng lý
  do với `/summary`: nếu không FastAPI cố parse chuỗi `"suggestions"` thành `int` → 422.
- **`reason` và `priority` viết ở router Python, không viết trong SQL.** File SQL giữ
  ASCII; câu tiếng Việt có dấu soạn ở `transfer_router.py` (helper `_vi_num` định dạng
  dấu chấm hàng nghìn).
- **Chặn timeout chatbot bằng thread, không bằng timeout của SDK.** `google-genai`
  không bảo đảm tôn trọng timeout HTTP, nên `_generate_with_timeout` chạy
  `generate_content` trong `ThreadPoolExecutor(max_workers=1)` rồi
  `future.result(timeout=remaining)`. Hết hạn → `executor.shutdown(wait=False)` và trả
  câu "Hệ thống đang bận…". **Thread nền vẫn tiếp tục chạy** (Python không kill được
  thread); chấp nhận được vì request đã trả lời và kết nối sẽ tự đóng.
- **Hạn 15 giây là hạn CHUNG cho cả 2 lần thử**, không phải 15 giây mỗi lần. Trước đây
  vòng lặp thử lại có thể giữ người dùng 30+ giây khi Gemini treo.
- **Frontend đặt timeout 60 giây theo URL, không đổi timeout mặc định.** Chỉ
  `config.url.includes('/chat')` mới được nâng lên 60000 ms; API đọc/ghi khác vẫn 20
  giây để lỗi mạng hiện ra sớm.

### Gợi ý điều chuyển: mức khẩn cấp + khoảng cách + lý do chi tiết (27/11/2026)

- **Migration `017-smart-transfer-urgency.sql` KHÔNG thêm procedure**, chỉ thêm hàm
  `dbo.fn_StoreDistanceKm` và `CREATE OR ALTER` lại `sp_Transfer_SuggestAI`. Nhờ vậy
  DB vẫn **95 Stored Procedure**, chỉ thêm 1 hàm. Chạy lại file nhiều lần vẫn an toàn.
- **`distance_km` là khoảng cách GIẢ LẬP, không phải toạ độ thật.** Schema không lưu
  GPS nên hàm dựng một lưới 5 cột × 6 km, hàng × 9 km, cộng offset nhỏ theo `store_id`.
  Hàm **deterministic** (cùng cặp id luôn ra cùng số) để giao diện không nhảy số mỗi
  lần tải lại — đừng dùng `RAND()` hay `NEWID()`. Khi viết Chương 4 phải ghi rõ đây là
  số mô phỏng chỉ để xếp thứ tự ưu tiên.
- **`transfer_urgency` tính theo cửa hàng NHẬN:** `days_cover < 3` → `CRITICAL`,
  `3..7` → `WARNING`, còn lại `NORMAL`. Đây là cột **riêng** với `priority` cũ
  (`urgent/high/normal/low` theo mốc 7/14/21 ngày); `priority` vẫn giữ để form tạo
  yêu cầu prefill đúng trường của bảng `transfer_requests`.
- **Thứ tự sắp xếp đổi từ `suggested_qty DESC` sang `urgency → shortage_qty DESC →
  distance_km ASC`.** Bản cũ sai nghiệp vụ: một cặp CRITICAL chỉ thiếu 5 đơn vị nằm
  dưới một cặp NORMAL thiếu 900 đơn vị. `ORDER BY` lặp lại đúng biểu thức `CASE` của
  cột `transfer_urgency` (không dùng alias trong `ORDER BY` của câu có `TOP`).
- **`reason` do router Python viết thành 4 câu** (tình trạng kho nhận → kho gửi →
  khuyến nghị kèm km và mức phủ sau khi chuyển → câu kết theo urgency). Đo thực tế
  **389–407 ký tự**, cộng tiền tố `[Gợi ý AI · Khẩn cấp] ` vẫn dưới `max_length=500`
  của `TransferCreate.reason`. **Từ 06/12/2026 (migration 022) đã rút còn 161–165 ký
  tự** — xem mục dưới.
- **Số lượng hiển thị phải làm tròn ở CẢ HAI nơi.** `suggested_qty` là `DECIMAL(15,3)`
  (vd `122.667`); `formatNumber` mặc định 1 chữ số thập phân nên thẻ hiện "122,7 chai"
  trong khi `_vi_num(..., 0)` trong lý do và ô Số lượng của form đều là **123**. Đã
  sửa thẻ thành `formatNumber(Math.round(item.suggested_qty))`.
- **Nút "Tạo yêu cầu" thêm tiền tố `[Gợi ý AI · <urgency_label>] ` vào ô Lý do** để
  người duyệt biết yêu cầu sinh từ gợi ý nào; phần còn lại vẫn là `reason` đầy đủ.
- **`/transfers/suggestions` trả `urgency_label` tiếng Việt từ router**
  (`URGENCY_LABELS`), SQL chỉ trả mã ASCII `CRITICAL/WARNING/NORMAL` — giữ đúng quy
  ước "SQL ASCII, tiếng Việt ở Python".
- **Icon `pin` được thêm vào `components/common/Icon.jsx`** cho chip khoảng cách; bộ
  icon hiện tại là inline SVG, thêm icon mới chỉ cần thêm một entry vào `ICONS`.

### Gợi ý điều chuyển: thẻ lý do + tốc độ bán (06/12/2026)

- **Migration `022-smart-transfer-insights.sql` không thêm bảng/procedure**, chỉ
  `CREATE OR ALTER sp_Transfer_SuggestAI` nên DB vẫn **95 Stored Procedure**.
- **`demand_category_*` là chỉ số TƯƠNG ĐỐI, không phải ngưỡng tuyệt đối.** Mẫu số là
  nhu cầu/ngày trung bình của **chính sản phẩm đó trên tất cả cửa hàng** (`>= 115%` →
  `HIGH`, `<= 85%` → `LOW`). Nếu so với ngưỡng tuyệt đối thì sản phẩm bán 800/ngày sẽ
  "HIGH" ở mọi chi nhánh và nhãn mất ý nghĩa — đúng bài học của chỉ số mùa vụ.
- **Nhóm `to = HIGH AND from = LOW` lên `CRITICAL` bất kể số ngày phủ.** Vì vậy có cặp
  phủ 11,62 ngày vẫn CRITICAL (bản chất là cơ hội doanh thu, không phải nguy cơ thiếu
  hàng). Đừng "sửa" thành chỉ dựa trên `days_cover` khi viết báo cáo.
- **`ORDER BY` lặp lại đúng biểu thức `CASE`** thay vì dùng alias `transfer_urgency`
  (câu có `TOP` không dùng alias trong `ORDER BY` được).
- **`tags` dựng ở router, không ở SQL**, để SQL vẫn ASCII và câu tiếng Việt nằm một chỗ.
  Nhãn "Tồn kho cao" chỉ thêm khi `from_days_cover >= target_days * 2` — mọi gợi ý đều
  dư ít nhất `@TargetDays`, gắn nhãn cho tất cả thì nhãn vô nghĩa.
- **`reason` ngắn là câu lưu vào ghi chú khi tạo yêu cầu**, không phải nội dung chính
  trên thẻ. Đừng đưa lại khối văn dài vào `AISuggestionsPanel`; câu đầy đủ nằm ở
  tooltip `title` của hàng badge.
- **FE có fallback dựng `tags` từ các cột số** (`suggestionTags`) cho payload cache cũ
  chưa có mảng `tags`, tránh thẻ trống sau khi backend mới lên mà trình duyệt còn giữ
  response cũ.
- **Màu badge khớp theo tiền tố, không theo chuỗi đầy đủ** (`startsWith`) vì nhãn có
  kèm mã cửa hàng ("Bán rất chạy tại CH03"); thêm loại nhãn mới thì thêm một entry vào
  `TAG_TONES`, không cần sửa chỗ render.
- **`TransferSuggestion.tags` mặc định `[]`**, không phải `None`, để FE không phải kiểm
  tra null và schema cũ vẫn đọc được.

### Kế thừa quyền theo vai trò (27/11/2026)

- **Bảng `users` KHÔNG đổi cấu trúc** — vẫn `role` + 7 cột `BIT`. Thay đổi nằm ở
  procedure: quyền được coi là thuộc về VAI TRÒ, không thuộc về từng tài khoản.
- **`sp_Users_UpdatePermissionsByRole`** (migration `018-rbac-inheritance.sql`) ghi dòng
  đích rồi `UPDATE` mọi tài khoản `is_active = 1` cùng `role` (chỉ `manager` / `staff`),
  trả thêm result set 2 `{affected_users, affected_role}` cho API.
- **`owner` KHÔNG kế thừa:** hai owner không được ghi đè quyền của nhau (một owner có thể
  tự khoá mình khỏi hệ thống); sửa owner chỉ ảnh hưởng chính tài khoản đó,
  `affected_users = 1`.
- **`sp_Users_Create` bỏ qua 7 tham số quyền** và lấy bộ quyền ĐANG DÙNG của vai trò
  (đọc thành viên đang hoạt động đầu tiên); chỉ khi vai trò chưa có ai hoạt động mới dùng
  bộ mặc định cứng. Nhờ vậy tài khoản tạo sau khi admin bật `can_view_report` cho staff
  cũng có quyền đó — không sinh hai bộ quyền khác nhau cho cùng một vai trò.
- **`POST /users` không nhận quyền:** `UserCreate` thôi kế thừa `UserPermissionFields`;
  client cũ còn gửi kèm cờ thì bị bỏ qua (schema không `extra="forbid"`).
- **`PUT /users/{id}/permissions` trả `UserPermissionsResult`** = `UserRead` +
  `affected_users` + `affected_role`; frontend dùng để báo "Đã cập nhật quyền cho X tài
  khoản Nhân viên thành công."
- **Đổi vai trò trong tab Phân quyền nạp sẵn bộ quyền của vai trò mới** (`changeDraftRole`
  đọc bộ quyền của một thành viên khác cùng vai trò, chưa có thì dùng `ROLE_DEFAULTS`),
  nếu không lần lưu sẽ ghi đè vai trò mới bằng các cờ cũ.
- **Tài khoản bị khoá giữ quyền cũ**, không nhận lan truyền; mở khoá xong sẽ đồng bộ ở
  lần lưu kế tiếp của vai trò đó. `affected_users` đếm thành viên đang hoạt động **cộng**
  chính tài khoản đích.
- **Chuẩn hoá chỉ chạy một lần:** file 018 đồng bộ 7 cột theo vai trò ở lần chạy ĐẦU
  (phát hiện bằng `OBJECT_ID('dbo.sp_Users_UpdatePermissionsByRole') IS NULL`, lưu vào
  bảng tạm vì biến không qua được `GO`), nên chạy lại không ghi đè lựa chọn của admin.
- **Modal "Thêm tài khoản mới" không còn công tắc quyền** — chỉ có ghi chú "Quyền hạn sẽ
  được tự động thiết lập theo Vai trò". Tab Phân quyền có banner vàng khi vai trò là
  `manager`/`staff`, và nút "Lưu thay đổi quyền" mở `ConfirmDialog` (tone `warning`,
  icon `shield`) trước khi gọi API.
- **3 chốt chống tự khoá mình vẫn giữ nguyên** ở cả `PUT /users/{id}` và
  `PUT /users/{id}/permissions` (403 khi tự đổi vai trò, tự tắt quyền đang bật, tự khoá).

### Báo cáo rủi ro hao hụt · view `v_spoilage_risk` (23/11/2026)

- **Một view giữ toàn bộ công thức, hai procedure chỉ lọc.** `v_spoilage_risk` trả **một
  dòng cho mỗi lô còn tồn** (`quantity > 0` và có `expiry_date`), không lọc cửa hàng /
  nhóm / số ngày; `sp_Reports_SpoilageRisk` và `sp_Reports_SpoilageSummary` tự lọc. Sửa
  công thức rủi ro chỉ sửa một chỗ, không sợ hai bên lệch nhau.
- **Tốc độ bán ưu tiên Prophet, fallback về bán thực tế.** `daily_demand` lấy
  `SUM(predicted_quantity) / COUNT(DISTINCT forecast_date)` của `model_name='prophet'`;
  chưa có dự báo thì lấy `SUM(order_items.quantity) / 30` trong 30 ngày quanh **ngày bán
  cuối cùng** (`MAX(order_date)` của đơn `completed` + `sale`), không neo `GETDATE()`.
  Nhờ vậy nạp lại dữ liệu cũ không làm tốc độ bán tụt về 0. Cột `demand_source` =
  `forecast | sales | none`.
- **`sellable_qty = MIN(quantity, daily_demand × days_left)`**, `unsold_qty =
  quantity - sellable_qty`, **hết hạn thì toàn bộ lô là unsold**. `loss_value =
  unsold_qty × unit_cost` (giá vốn trong `products.unit_cost`).
- **Điểm rủi ro = `100 × (0.7 × unsold/quantity + 0.3 × (1 - days_left/30))`**; lô
  `days_left < 0` luôn **100 điểm**; `days_left ≥ 30` thì phần khẩn cấp bằng 0. Ngưỡng:
  **≥70 `high` · ≥40 `warning` · còn lại `safe`**.
- **`@Days` là cửa sổ hạn sử dụng tính TỚI TƯƠNG LAI, không phải số ngày quá khứ.**
  `0` = lô hết hạn hôm nay **cộng toàn bộ lô đã hết hạn** (vì `days_left` âm luôn
  `<= @Days`); `7` / `30` là mốc mở rộng. Đừng hiểu `0` là "không lọc gì".
- **`expired_lots` đếm toàn bộ lô đã hết hạn; `high_risk_lots` và `lots_to_handle` chỉ
  đếm trong cửa sổ `@Days`.** Vì lô hết hạn luôn nằm trong cửa sổ nên `expired_lots`
  không đổi khi đổi 7 ↔ 30 ngày; `high_risk_lots` thì đổi.
- **`trend` gom theo `expiry_date` và chỉ lấy `expiry_date >= hôm nay - 30`**, nên trục
  thời gian **có khoảng trống** ở ngày không có lô nào hết hạn — đúng bản chất dữ liệu,
  không phải lỗi biểu đồ. `handled_rate = 100 × (1 - loss_value/total_value)` là **tỷ lệ
  giá trị còn cứu được**, không phải log thao tác thủ công (hệ thống chưa lưu lịch sử xử
  lý) — khi viết Chương 4 phải nói rõ.
- **Giao diện có hiệu ứng đếm số ở thẻ KPI.** Ngay sau khi đổi bộ lọc, đọc DOM có thể
  thấy `0 đơn vị` trong lúc animation chạy; chờ ~0,5 giây rồi đọc lại mới đúng. Đừng kết
  luận API trả 0 khi test bằng trình duyệt — kiểm tra `network.get` hoặc gọi thẳng API.
- **Bảng chi tiết mặc định `limit=500`** (tối đa 2.000) và sắp theo `risk_score DESC,
  loss_value DESC, days_left ASC`; trang hiển thị đủ 500 lô đầu, không phân trang.
- **CSV/PDF dùng tiêu đề cột ASCII không dấu** ("Ma lo", "Ten SP"…) để reportlab
  không lỗi font khi vẽ PDF; dữ liệu tiếng Việt trong ô vẫn giữ nguyên. PDF giới hạn
  1.000 dòng như các báo cáo khác.
- **XLSX có đường render riêng `_spoilage_xlsx()`, KHÔNG dùng `_render()`** (24/11/2026):
  tiêu đề tiếng Việt có dấu ở dòng 3, dòng 1–2 là tiêu đề báo cáo + dòng ngữ cảnh
  (`Xuất lúc … · Khung N ngày · Danh mục … · Cửa hàng … · Mức rủi ro … · N lô`),
  header `1F3864` in đậm, zebra `F8FAFC`, freeze `A4`, auto-filter, khổ ngang
  `fitToWidth = 1`. Cột số (`Số lượng`, `Tốc độ bán/ngày`, `Điểm rủi ro`,
  `Giá trị thất thoát`) là **số thật** với number-format `#,##0.###` / `#,##0.00` /
  `0.0` / `#,##0`; `Hạn sử dụng` là ô **datetime** với format `dd/mm/yyyy`;
  `Mức độ rủi ro` tô màu theo mức (`high` đỏ · `warning` vàng · `safe` xanh) và dịch
  sang tiếng Việt. `Nguồn tốc độ` / `Gợi ý xử lý` cũng dịch key ASCII sang nhãn tiếng Việt.
- **Độ rộng cột tính từ nội dung thật, có chặn trên** (`_display_len()` + `min/max` trong
  `SPOILAGE_XLSX_COLUMNS`): cột co theo ô dài nhất nhưng không vượt `maximum`, nên tên
  sản phẩm dài sẽ xuống dòng thay vì đẩy các cột số ra ngoài khổ ngang. Ba cột được
  phép `wrap_text` nằm trong `SPOILAGE_WRAP_COLUMNS` (4, 6, 16).
- **Dòng ngữ cảnh ghi cả danh mục và cửa hàng đang lọc** — `_spoilage_filter_labels()`
  đọc tên qua `sp_Categories_Get` / `sp_Stores_Get` (best-effort: lỗi tra cứu thì in
  `#id`, không làm hỏng file). Nhờ vậy mở file là biết ngay đang xem phạm vi nào.
- **Đổi tên file tải về lấy từ `Content-Disposition`** (`Bao_Cao_Hao_Hut_YYYYMMDD_HHMM.xlsx`)
  và có hàm dựng lại cùng quy ước nếu proxy bỏ header. Vì `responseType: 'blob'` nên
  body lỗi cũng là Blob — `readBlobError()` đọc text rồi parse `detail` trước khi hiện
  Toast. **Riêng 403 luôn hiện câu tiếng Việt** ("Bạn không có quyền xuất báo cáo…")
  chứ không dùng `detail` của backend, vì `require_permission` trả thông điệp tiếng Anh.
- **AI advice chạy 10 giây trong thread rồi fallback luật tiếng Việt** (`model="fallback"`);
  panel tải độc lập với bảng nên Gemini chậm không chặn trang. Gọi lại API advice mỗi
  lần đổi bộ lọc.

### Mặt hàng bán chạy theo ngày · `sp_Reports_TopSelling` (24/11/2026)

- **`@Date = NULL` phải rơi về ngày bán gần nhất, không phải `GETDATE()`.** Dữ liệu bán
  hàng dừng ở 20/11/2026 trong khi hôm nay là 24/11/2026, nên mở trang với `GETDATE()`
  sẽ ra bảng rỗng và trông như lỗi. Procedure lấy `MAX(order_date)` của đơn
  `completed` + `sale` rồi mới lọc.
- **Doanh thu lấy `SUM(order_items.line_total)`, không nhân lại `quantity × unit_price`.**
  `line_total` là generated column đã trừ `discount_percent`; tự tính lại sẽ lệch với mọi
  báo cáo khác.
- **Chỉ tính đơn `status='completed' AND order_type='sale'`.** Thiếu điều kiện này thì hôm
  nay có một đơn nháp là số liệu đổi, và đơn `return` / `purchase` bị cộng vào doanh thu.
- **Một dòng cho mỗi sản phẩm, gom 10 cửa hàng.** `GROUP BY product_id`, `SUM` cả số lượng
  lẫn doanh thu; ngày 16/11/2026 ra **50 sản phẩm / 26.441 đơn vị / 1.016.451.000 đ**.
- **`sale_date` trả về theo từng dòng dữ liệu, không phải tham số đầu vào.** Nhờ vậy
  frontend biết ngày thực tế đang xem mà không phải đoán lại khi gọi API không kèm `date`.
- **Ngày `2026-11-21` trở đi trả mảng rỗng** (không có đơn) — đúng dữ liệu, không phải lỗi.
  Giao diện phân biệt rõ "ngày không có dữ liệu" với "bộ lọc không khớp".
- **Đừng dùng `new Date('2026-11-16')` trong JS.** Chuỗi ISO trần bị hiểu là UTC; máy ở
  múi giờ âm sẽ hiện 15/11. Hàm `parseISO` tách chuỗi và dựng `new Date(y, m-1, d)` theo
  giờ địa phương.
- **Hàng chờ trong lúc đổi ngày:** `loading` giữ danh sách cũ ở `opacity-60` thay vì xoá
  trắng, để bấm mũi tên liên tục không bị nháy. Chỉ hiện skeleton khi chưa có dòng nào.

### Bài học giữ lại từ giai đoạn đầu

- Token Antigravity có giới hạn → cần commit thường xuyên.
- Khi chuyển sang Cursor/OpenCode, PHẢI yêu cầu AI đọc file AGENTS.md trước.
- WebSocket cần bật CORS cho frontend localhost:3000.
- **Không có bảng `sales`.** Dữ liệu bán hàng nằm ở `orders` + `order_items`.
- Không ghi mật khẩu database vào bất kỳ file nào trong repo.
- PowerShell máy này KHÔNG hỗ trợ `&&` — dùng `;`.
- SSMS đang giữ kết nối thì `DROP DATABASE` bị lỗi → đóng kết nối hoặc `ALTER DATABASE ... SET SINGLE_USER WITH ROLLBACK IMMEDIATE` trước khi drop.
- **`max_stock` trong seed data KHÔNG cùng thang đo với Kaggle.** Seed đặt `max_stock` 48–300, nhưng nhu cầu thực tế 861–2.793/ngày → `max_stock` chỉ bằng **0,5–3 ngày bán**. Hệ quả: **100/100 cặp bị `max_stock` chặn** khi tính `recommended_import_qty` (nhu cầu thuần 232.397 → đề xuất sau cap chỉ 7.286). Đây là hạn chế dữ liệu, KHÔNG phải lỗi mô hình. Khi viết báo cáo phải nêu rõ.
- **pandas 3.0**: `pd.DataFrame({"ds": <DataFrame>})` sẽ báo `ValueError: If using all scalar values, you must pass an index` — phải truyền **Series** (`df["sale_date"]`).
- **FastAPI 0.143 đổi cách `include_router`:** `app.routes` giờ chứa một đối tượng `_IncludedRouter` thay vì flatten từng endpoint vào danh sách. **ĐỪNG kiểm tra `app.routes` để xác nhận router đã đăng ký** — hãy gọi thật qua HTTP (`Invoke-WebRequest http://localhost:8000/health`).
- **Chạy uvicorn phải `cd backend` trước.** Module import theo đường dẫn tuyệt đối `from app.config import settings`; chạy từ thư mục gốc sẽ báo `ModuleNotFoundError: No module named 'app'`.
- **File `.env` đã tạo ở thư mục gốc** (có trong `.gitignore`) — backend **và script AI/ML** (`live` trong `scripts/`, `ai-model/scripts/train_models.py`, `ai-model/scripts/forecast_next_month_sqlserver.py`) đều đọc từ đó. **KHÔNG chuyển `.env` sang `backend/`** sẽ làm hỏng script AI/ML. Mẫu cấu hình cho người clone repo: `backend/.env.example`.
- **`CORS_ORIGINS` phải khai báo kiểu `str` + property, KHÔNG dùng `list[str]`.** Biến môi trường luôn là chuỗi; khai báo `list[str]` khiến pydantic chỉ chấp nhận JSON (`["http://..."]`) và báo `ValidationError: Input should be a valid list` khi ai đó viết dạng dấu phẩy — **đúng dạng `backend/.env.example` đang dùng**. Trong `main.py` dùng property **`settings.cors_origins_list`**.
  - `@field_validator(mode="before")` **không cứu được** lỗi này — validator không can thiệp được vào env source của pydantic-settings.
  - Hành vi khi `CORS_ORIGINS=` rỗng: trả `[]` (fail-closed, chặn mọi origin). Muốn dùng mặc định thì **xoá hẳn dòng** khỏi `.env`, đừng để trống.
- Console Windows dùng cp1252 — khi in chuỗi có dấu tiếng Việt ra terminal sẽ báo `UnicodeEncodeError: charmap`. Thêm `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`.
- **Cột NUMERIC trả về `Decimal`, không phải `float`.** Khi so sánh/tính toán phải ép `float(...)` cả hai vế, nếu không sẽ nhận `TypeError: unsupported operand type(s) for -: 'float' and 'decimal.Decimal'`.
- **`order_items.line_total` là computed persisted column** → **không được gán giá trị** cho cột này khi INSERT/UPDATE, SQL Server tự tính: `quantity * unit_price * (1 - discount_percent/100)`.
- **`categories` có quan hệ tự tham chiếu** (`parent_category_id` → chính nó). SQL Server không cho cascade trên khoá tự tham chiếu, nên `sp_Categories_Delete` phải set `parent_category_id = NULL` cho các con trước khi xoá cha.
- **Tên nhóm hàng trong DB là tiếng Anh** (`Food`, `Fresh Food`, `Beverages`…), khác với tên tiếng Việt trong tài liệu. Khi viết test đừng đoán tên — query `categories` trước.
- **`IDENTITY` có thể trôi khỏi dữ liệu.** Khi nạp hàng loạt bằng `SET IDENTITY_INSERT ON` rồi insert **chỉ định khoá chính**, SQL Server không tự đẩy giá trị IDENTITY. Nếu IDENTITY đang nhỏ hơn `MAX(id)`, lần INSERT kế tiếp sẽ đụng khoá chính. Sau khi nạp hàng loạt, chạy `DBCC CHECKIDENT('<bang>', RESEED, <max_id>)` cho từng bảng.
- **Sau `db.commit()`, lỗi phát sinh ở `db.refresh()` không rollback được** — dữ liệu đã ghi vĩnh viễn. Đã gặp: `NameError` ở `db.refresh()` làm POST trả 500 nhưng bản ghi vẫn được tạo. Nếu test thất bại, **kiểm tra dữ liệu thừa** trước khi chạy lại.
- **Cổng 8000 dễ bị chiếm bởi server cũ** — `Kill-Process` trước khi start lại, nếu không sẽ báo `[winerror 10048] only one usage of each socket address` và test vẫn chạy vào code cũ.
- **FastAPI khớp route THEO THỨ TỰ khai báo.** Path đặc biệt phải khai báo trước path có tham số: `GET /alerts/unread` **trước** `GET /alerts/{alert_id}`. Nếu đảo, `alert_id: int` sẽ cố parse chuỗi `"unread"` và trả 422 thay vì vào handler. Tương tự `/forecasts/latest` và `/inventory/expiring`.
- **`alerts` có CHECK `chk_alert_resolved_at`**: `resolved_at` phải khác NULL **khi và chỉ khi** `is_resolved = TRUE`. Khi update phải gán **cả hai cùng lúc** — set riêng cờ sẽ bị DB từ chối với `IntegrityError` khó hiểu.
- **View `v_expiring_inventory` giới hạn cứng 30 ngày** — trong `WHERE` của nó: `expiry_date <= CURRENT_DATE + 30`. API `/dashboard/expiring` vì thế chặn `days > 30` bằng 422 thay vì âm thầm trả về kết quả không đổi.
- **Không đọc view bằng raw SQL trong router.** Mỗi view được bọc trong Stored Procedure (`sp_Dashboard_*`, `sp_Reports_*`); procedure trả result set và router chỉ ánh xạ sang schema.
- **`SUM(orders.total_amount)` phải đếm trên bảng `orders` đơn lẻ** — cộng cột này sau `JOIN order_items` sẽ nhân lên ~50 lần vì mỗi đơn có ~50 dòng chi tiết (18.260 × 50 ≈ 913.000). Xem GHI-CHU-TIEN-DO.md mục 8c.
- **Gom theo năm:** `period=year` + `year=2017` cho ra **1** điểm (cả năm gộp 1 bucket), không phải 5. Bỏ filter `year` mới được 5 điểm cho 5 năm dữ liệu.
- **`DbSession` mở transaction riêng cho mỗi lần ghi.** Procedure `Create` tự `COMMIT` sau khi tính lại tổng, nên router không mở transaction bao ngoài; muốn tính tổng sau khi ghi thì gọi procedure đọc lại dữ liệu thay vì dựa vào trạng thái chưa commit.
- **Lỗi UNIQUE phải được bắt TRONG `try` quanh lời gọi `db.call(...)`.** Vi phạm ràng buộc nổ ra ngay khi procedure `INSERT`/`UPDATE`, nên `map_sqlserver_error` phải bọc cả lời gọi; đặt ngoài `try` thì client nhận **500** thay vì **409**. Đã gặp đúng lỗi này 3 chỗ ở B6.
- **`orders.total_amount` / `total_quantity` là cột thường, KHÔNG phải computed column.** Không có gì trong DB tự đồng bộ chúng với `order_items` — `sp_Orders_Create` phải tính lại bằng `SUM(line_total)` và `SUM(quantity)` sau **mỗi** lần thêm/sửa/xoá dòng hàng, trong cùng transaction. Sửa thiếu bước này là header đơn lệch với dòng của nó ngay lần ghi đầu tiên.
- **`order_date` kiểu `DATETIME2` lưu theo mốc giờ địa phương +07:00, không lưu UTC.** Lọc `from_date`/`to_date` phải dựng mốc ở giờ địa phương; nếu đổi sang mốc UTC sẽ **cắt mất 10 đơn** của ngày 01/01 (đúng 1 đơn/cửa hàng). Lọc năm 2017 bằng UTC ra 3.640, bằng +07:00 ra đúng 3.650.
- **`order_items` có UNIQUE `(order_id, product_id)`.** Thêm lại sản phẩm đã có trong đơn → **409**. Trong `POST /orders`, trùng `product_id` ngay trong payload bị chặn sớm bằng `field_validator` → 422 nêu tên sản phẩm, thay vì để DB trả lỗi UNIQUE chung chung.
- **`order_date` mặc định lấy `datetime.now()` theo giờ địa phương** (cột là `DATETIME2`, không có múi giờ). Muốn ghi UTC thì phải quy ước rõ và đổi cả tầng báo cáo, đừng trộn hai loại mốc trong cùng một cột.
- **Schema KHÔNG đặt `extra="forbid"`** (đã chốt 12/10/2026). Field lạ trong body sẽ bị **bỏ qua âm thầm**, không báo 422. Quyết định giữ nguyên để nhất quán toàn hệ thống. **Hệ quả: gõ sai chính tả tên field (vd `quantitiy`) sẽ không bị phát hiện — phải test kỹ ở tầng frontend.**
- **`python-multipart` là BẮT BUỘC, không phải tuỳ chọn.** FastAPI khai báo `UploadFile`/`File(...)` mà thiếu nó thì router **lỗi ngay lúc import**, không phải lúc chạy. Đã thêm vào `backend/requirements.txt`.
- **File `.xlsx` thực chất là file ZIP** (bắt đầu bằng `PK\x03\x04`). Kiểm tra 4 byte đầu giúp bắt lỗi "đổi tên `.csv` nhưng nội dung vẫn là Excel" và trả **400 kèm hướng dẫn**, thay vì để pandas ném `UnicodeDecodeError` khó hiểu.
- **Chiến lược import: `rollback` (mặc định) hoặc `skip`** qua query param `on_error`. Validate **toàn bộ** trước rồi mới ghi — nếu ghi từng dòng thì không có "trạng thái chưa ghi" nào để so sánh, và file hỏng ở dòng 9.001 sẽ để lại 9.000 dòng.
- **Validator phải trả về `(values, error)` — nếu `error` là `None` thì `values` BẮT BUỘC khác `None`.** Đã vi phạm đúng điều này ở B7: trả `(None, None)` cho `order_code` trùng → `None` lọt vào writer → **500**. Giờ có chặn phòng thủ trong `_run_import`.
- **`inventory` UNIQUE `(store_id, product_id, expiry_date)`** và **`products.order_code`/`product_code` UNIQUE.** Phải kiểm tra trùng **cả trong file lẫn với DB**. Trùng với DB → **409** + không ghi gì. Trùng trong file → báo lỗi theo dòng.
- **Cleanup trong script test phải xoá theo KHÓA CHÍNH (`WHERE id IN (...)`), KHÔNG dùng `WHERE ... LIKE 'prefix%'`.** `LIKE` **không khớp `NULL`**, nên bản ghi không có cột chuỗi (vd lô hàng nhập không có `batch_code`) sẽ lọt khỏi cleanup — mà kiểm tra "còn sót dữ liệu test không" cũng viết bằng `LIKE` nên **báo PASS sai**. Bài học từ B7: dùng `created_ids` mà server đã trả về, rồi xác minh lại bằng `count(*) WHERE id > <mốc seed>`.
- **`v_daily_sales` có `GROUP BY store_id, order_date, product_id` là THỪA — quyết định KHÔNG sửa view (chốt 12/10/2026).** Vì `order_items` UNIQUE `(order_id, product_id)` nên mỗi cặp đơn/sản phẩm chỉ có **đúng 1** dòng — `SUM()` chỉ có thể trả về chính dòng đó. Đọc view tốn thêm một bước sort/aggregate trên 912.999 dòng mà **không đổi kết quả**. Đo: **1.606 ms qua view vs 680 ms join thẳng `order_items`**, tổng tiền khớp từng cent cho cả 7 nhóm. **Lý do không sửa:** đổi view = đổi schema cần migration, đã có workaround, chỉ 2 endpoint bị ảnh hưởng. → **Endpoint cần chi tiết dòng hàng thì join thẳng `order_items`, đừng đọc view.**
- **Báo cáo nhóm hàng PHẢI dùng `SUM(oi.line_total)`**, không tự tính lại `quantity * unit_price * (1-discount/100)` — để DB tự tính bằng computed column.
- **Khi lọc theo ngày trên `orders`, dựng mốc bằng giờ địa phương +07:00, không dùng UTC.** Endpoint B8 khai báo param là `date` (không phải `datetime`) và tự dựng mốc giữa nửa đêm giờ địa phương — nhờ vậy chuỗi `2017-01-01T00:00:00Z` bị **422** thay vì âm thầm cắt mất 10 đơn.
- **⛔ `forecast-vs-actual` KHÔNG tính được MAPE — hạn chế dữ liệu (chốt 12/10/2026).** `forecasts` chỉ phủ **2018-01-01 → 2018-01-30**, còn dữ liệu bán hàng kết thúc **2017-12-31** → **hai khoảng không giao nhau**, `matched_rows = 0`. API trả `mape: null` kèm `message` giải thích, **không** báo số sai. **Khi viết Chương 4 PHẢI nêu rõ điều này — KHÔNG được trình bày như đã đo được độ chính xác trên dữ liệu thật.** Số RMSE/MAE/MAPE 9,97 ở bảng đánh giá 100 cặp là đo trên tập **test nội bộ** của mô hình, là con số khác và không thay thế cho kiểm chứng ngoài mẫu.
### ⚠️ Ba đặc tính dữ liệu phải nhớ khi viết test hoặc báo cáo

| # | Vấn đề | Hệ quả |
|---|--------|--------|
| 1 | **SP 13, 28, 45 chỉ có dự báo cho 9/10 cửa hàng** (270 dòng) — 7 sản phẩm còn lại đủ 300 | Tổng 2.910 dòng prophet **không** chia hết cho 10. Đừng đoán `2910/10`. Cũng đừng giả định mọi cặp (SP × CH) đều có dự báo. |
| 2 | **Category "Food" (id 1) không có sản phẩm nào** | Không có doanh thu → inner join loại khỏi kết quả. DB có **8** nhóm nhưng `/dashboard/revenue-by-category` trả **7**. Đây là đúng, không phải thiếu dữ liệu. |
| 3 | **`avg_order_value` chia cho SỐ ĐƠN, không chia số dòng hàng** | Một đơn có 50 dòng vẫn là **một** lần mua. Chia cho 50 sẽ thấp hơn thực tế 50 lần. Cột `orders.total_amount` đã là tổng của dòng hàng rồi. |

### ⚠️ Ghi chú B8 — đo độ chính xác dự báo trên dữ liệu thật

- **`forecast-vs-actual` chưa đo được MAPE**: `forecasts` phủ 2018-01-01→01-30, dữ liệu bán hàng kết thúc 2017-12-31 → **không giao nhau**, `matched_rows = 0`. API trả `mape: null` + `message` giải thích, **không** báo số bịa.
- **RMSE/MAE/MAPE 9,97 trong bảng đánh giá 100 cặp là đo trên tập test nội bộ của mô hình**, không phải kiểm chứng ngoài mẫu. Khi viết Chương 4 phải phân biệt rõ hai thứ này.
- Logic ghép trong `forecast-vs-actual` đã viết đúng và sẽ chạy được ngay khi có dữ liệu thực tế cho tháng 1/2018.

### ⛔ Ghi chú B8 — sửa hay không sửa view `v_daily_sales`

**Quyết định: KHÔNG sửa view.** Đổi view = đổi schema cần migration; đã có workaround (join thẳng `order_items`); chỉ 2 endpoint bị ảnh hưởng.

`v_daily_sales` có `GROUP BY store_id, order_date, product_id` là **thừa** vì `order_items` UNIQUE `(order_id, product_id)` — mỗi cặp chỉ có đúng 1 dòng. Đọc view tốn `Sort` + `GroupAggregate` trên 912.999 dòng mà **không đổi kết quả** (đo: 1.606 ms qua view vs 680 ms join thẳng, tổng tiền khớp từng cent cả 7 nhóm).

→ **Endpoint cần chi tiết dòng hàng thì join thẳng `order_items`, đừng đọc view.** Ghi nhớ khi viết endpoint mới.

- **Đơn `completed`/`cancelled` bị khóa 2 chiều.** Không sửa được header, không sửa/xoá được dòng hàng. `completed` **không** quay lại `pending` được (cần bút toán bù trừ chứ không phải đảo trạng thái); `cancelled` thì quay lại `pending` được. **Hệ quả thực tế: không có đường qua API để dọn dữ liệu test của một đơn đã `completed`** — phải xoá bằng SQL.
- **`passlib` KHÔNG dùng được với `bcrypt` 5.0** (đã thử 12/10/2026). passlib 1.7.4 đọc `bcrypt.__about__.__version__` — thuộc tính đã bị xoá từ bcrypt 4.1+. Nó **nuốt** lỗi `AttributeError` rồi báo sai hoàn toàn: *"password cannot be longer than 72 bytes"* cho một mật khẩu **7 byte**. Thông báo đó sẽ khiến người đọc đi tìm một lỗi không tồn tại. → Dùng thư viện `bcrypt` trực tiếp (`app/security.py`).
- **JWT PHẢI có claim `type` (`access` / `refresh`).** Thiếu nó thì access token chạy được ở endpoint refresh và ngược lại — vô nghĩa hoá việc có hai vòng đời token. `decode_token()` kiểm tra claim này.
- **Logout dùng denylist trong RAM** (`jti` → hết hạn), **KHÔNG lưu trong DB.** Hệ quả phải nói rõ: **restart server là mọi token đã logout sống lại.** Chấp nhận được với 1 tiến trình dev; với nhiều tiến trình thì phải chuyển sang bảng DB dùng chung.
- **3 user seed ban đầu có `password_hash` = chuỗi placeholder 29 ký tự**, không phải hash → **không mật khẩu nào đăng nhập được**. Đã chạy `scripts/reset_user_passwords.py` để đặt hash bcrypt thật: `owner/Owner@2026`, `manager/Manager@2026`, `staff/Staff@2026` (**chỉ dùng khi phát triển**).
- **`users.role` là `owner | manager | staff`** — KHÔNG có `admin`. CHECK constraint trong DB là nguồn sự thật.
- **Đã bảo vệ 28 endpoint ghi (POST/PUT/DELETE)**. Endpoint GET vẫn mở. Chính sách: sản phẩm · cửa hàng · nhóm · dự báo · import · `DELETE alerts` → **owner+manager**; tồn kho · đơn hàng · trạng thái cảnh báo → **mọi user đã đăng nhập**.
- **Query param phải khớp TÊN mà client gửi.** FastAPI **bỏ qua âm thầm** query param lạ. Đã dính: khai báo `fmt` nhưng spec/client gửi `format` → cả 3 định dạng đều trả CSV, `?format=bogus` vẫn 200. Sửa bằng `Query(..., alias="format")`. Kiểm bằng cách gửi giá trị sai và xem có 422 không.
- **PDF giới hạn 1.000 dòng (`MAX_PDF_ROWS`), CSV/XLSX 50.000.** reportlab vẽ **mỗi ô** bằng `Paragraph` để xuống dòng — đắt gấp ~100 lần so với chuỗi thường: báo cáo lãng phí mất 77 giây cho ~700 dòng, báo cáo bán hàng **timeout quá 120 giây**. Trang PDF có ghi rõ đã cắt và gợi ý dùng CSV/XLSX.
- **`group_by=day` phải gom theo ngày, KHÔNG gom thêm theo cửa hàng/nhóm hàng.** Bản đầu gom cả 3 chiều → 1.826 × 10 × 8 = **146.080 dòng**, file 3 MB, 24 giây. Sửa còn **1.826 dòng**, 91 KB, 4 giây.
- **Mốc "30 ngày gần nhất" phải neo vào ngày CÓ DỮ LIỆU, không phải `CURRENT_DATE`.** Và **phải lọc `status='completed' AND order_type='sale'`** — chỉ cần một đơn nháp tạo "hôm nay" cũng kéo mốc về hiện tại và **làm mọi số bán hàng về 0**. Đã dính lỗi này ở B10.
- **Không đọc tuple kết quả query bằng chỉ số vị trí.** Ở B10 đã đọc nhầm `row[10]` (unit_cost) thay cho `row[11]` (total_value), báo giá trị lô sai 350 lần mà không báo lỗi. Đã chuyển sang **unpack theo tên**.

### Tìm kiếm cảnh báo theo sản phẩm / cửa hàng (04/12/2026)

- **`sp_Alerts_List` nhận thêm `@Search NVARCHAR(200) = NULL`, đặt CUỐI danh sách tham số.**
  Tham số có giá trị mặc định buộc phải nằm cuối; thêm vào giữa sẽ làm mọi lời gọi
  đặt vị trí (`EXEC sp_Alerts_List 1, 2, ...`) lệch nghĩa mà không báo lỗi. Backend gọi
  bằng tham số đặt tên nên an toàn, nhưng `chat_router.py` (dòng gọi `sp_Alerts_List`
  với `IsResolved`/`Page`/`PageSize`) cũng không phải sửa gì.
- **Câu COUNT cũng phải JOIN `stores` + `products`.** Nếu chỉ JOIN ở câu lấy dữ liệu,
  `total` vẫn là 275 trong khi trang chỉ có 20 dòng đã lọc → thanh phân trang hiện
  "Trang 1 / 14" nhưng bấm sang trang 2 thì rỗng.
- **Phải dùng `COLLATE Latin1_General_CI_AI`, TUYỆT ĐỐI không dùng `Vietnamese_CI_AI`.**
  Collation tiếng Việt xếp `u` và `ư` thành **hai chữ khác nhau**, nên
  `N'Nước' COLLATE Vietnamese_CI_AI = N'Nuoc'` trả **0** (đã đo trên SQL Server 2025)
  → gõ "Nước" sẽ không tìm ra "Nuoc loc 500ml". `Latin1_General_CI_AI` bỏ dấu đúng
  (trả 1), nên "sua", "Sua", "Sữa" đều khớp "Sua chua 500g".
- **Dữ liệu mẫu lưu tên KHÔNG dấu** (`Sua chua 500g`, `Cua hang tien loi Q.3`), còn DB
  đang ở collation `SQL_Latin1_General_CP1_CI_AS` (accent-**sensitive**). Vì vậy nếu
  không có `COLLATE ..._CI_AI` thì người dùng gõ đúng tiếng Việt có dấu sẽ ra **0 kết quả**
  trong khi gõ không dấu lại ra kết quả — ngược với thói quen người dùng.
- **`@Search` được `NULLIF(LTRIM(RTRIM(@Search)), N'')`** để chuỗi rỗng hoặc toàn khoảng
  trắng xử lý y hệt "không lọc". Nếu bỏ bước này, `search=` trên URL sẽ lọc
  `LIKE '%%'` — kết quả giống nhưng vẫn quét toàn bảng, và `search=   ` (toàn space)
  thì ra 0 dòng, rất khó hiểu cho người dùng.
- **`search` khai báo `Query(None, max_length=200)`** khớp độ dài cột tham số. Gửi 201
  ký tự trả **422** thay vì để SQL Server cắt ngầm.
- **`search=sua` trong đề bài trả 0 dòng, và đó là đúng dữ liệu**: 5 sản phẩm chứa "sua"
  (Sữa chua, Sữa tắm…) đều **không có cảnh báo nào**; 275 cảnh báo chỉ phủ 12 sản phẩm
  (rượu, bánh, trứng, rau…). Dùng `search=nuoc` (55) hoặc `search=banh` (54) để demo.
- **Frontend tách `searchInput` (gõ) và `search` (đã debounce 300 ms)** rồi đưa `search`
  vào mảng phụ thuộc của effect tải dữ liệu. Nếu debounce thẳng vào state dùng cho URL,
  mỗi ký tự vẫn gọi API; nếu đưa `searchInput` vào mảng phụ thuộc, request bắn theo từng
  phím. Cùng công thức đã dùng ở `ProductsPage`.
- **`setPage(1)` phải nằm trong effect phụ thuộc `[alertType, severity, unreadOnly,
  storeId, search]`.** Đổi bộ lọc khi đang ở trang 5 mà không reset sẽ gọi trang 5 của
  tập kết quả mới (thường rỗng) và người dùng tưởng "không có dữ liệu".

### Tạo đơn hàng thủ công (05/12/2026)

- **KHÔNG cần procedure mới.** `sp_Orders_Create` đã nhận `@ItemsJson` (JSON các dòng),
  INSERT `orders` → INSERT `order_items` → `UPDATE` lại `total_amount`/`total_quantity`
  bằng `SUM` trong **cùng một transaction** có `TRY/CATCH`, nên `sp_Orders_CreateWithItems`
  trong đề bài không phải viết. Cấu trúc `orders`/`order_items` giữ nguyên.
- **`order_code` do server sinh khi client bỏ trống** (`ORD-YYYYMMDD-HHMMSS-XXXX`,
  `secrets.token_hex(2)`): 4 ký tự ngẫu nhiên là để hai nhân viên lưu trong cùng một
  giây không đụng UNIQUE rồi nhận 409 oan. Client cũ vẫn gửi mã riêng được.
- **`user_id` mặc định = người đang đăng nhập** (`current["user_id"]`), nên đơn tạo tay
  luôn truy được ai bán. Muốn ghi đè thì truyền `user_id` trong payload.
- **`unit_cost` phải gửi kèm từ `products.unit_cost`.** Cột này cho phép NULL, nhưng thiếu
  nó thì báo cáo lợi nhuận của đơn đó không tính được.
- **Chọn trùng sản phẩm thì CỘNG số lượng, không thêm dòng.** `order_items` có UNIQUE
  `(order_id, product_id)`; nếu để hai dòng thì backend trả 422
  ("product_id X appears more than once").
- **Công thức thành tiền ở frontend phải giống hệt generated column:**
  `quantity * unit_price * (1 - discount_percent/100)`. Đổi một bên mà quên bên kia thì
  số trên hộp thoại lệch với hoá đơn đã lưu.
- **Toast 4,5 giây nên test tự động dễ "không thấy".** Khi kiểm bằng script, phải poll
  `[role=status]` mỗi 50 ms ngay sau khi bấm Lưu; đọc sau vài giây sẽ thấy `null` và
  tưởng tính năng hỏng. Ngoài ra **phải kiểm `select.value` đã đổi thật chưa** — nếu
  options chưa tải xong, gán `value` sẽ rỗng và form báo "Vui lòng chọn cửa hàng."
- **Đơn tạo tay ở trạng thái `pending`** nên không ảnh hưởng các báo cáo lọc
  `status='completed'`; nhưng nó vẫn nằm đầu danh sách `sp_Orders_List` (sắp theo
  `order_date DESC`). Dọn dữ liệu test bằng `DELETE /api/v1/orders/{id}`
  (`sp_Orders_Delete` xoá dòng hàng trước) — đơn `completed` thì phải xoá bằng SQL.

### Tạo đơn hàng từ file Excel/CSV (05/12/2026)

- **Không thêm procedure, không đổi schema.** Endpoint import dựng `ItemsJson` rồi gọi
  đúng `sp_Orders_Create` như form gõ tay, nên hai đường tạo đơn không thể lệch nhau.
- **Giá lấy từ `products`, không lấy từ file.** File chỉ có mã sản phẩm + số lượng +
  giảm giá; `unit_price = products.selling_price`, `unit_cost = products.unit_cost`.
  Nếu cho file gửi giá thì một bảng tính sai có thể tạo hoá đơn sai giá.
- **`sp_Stores_Get` `THROW 50001` khi cửa hàng không tồn tại** → `map_sqlserver_error`
  biến thành **404 "Store not found"** (tiếng Anh). Vì `store_id` là ô nhập của người
  dùng nên router **bắt `PyodbcError` và trả 400 tiếng Việt** thay vì để lỗi thô lọt ra.
- **Route `/import-template` và `/import-excel` phải khai báo TRƯỚC `GET /{order_id}`**,
  cùng lý do đã gặp ở `/forecasts/latest`: nếu không, `"import-template"` bị parse thành
  `int` và trả 422.
- **Kiểm magic bytes trước khi đọc.** `.csv` mà bắt đầu bằng `PK\x03\x04` là file Excel
  đổi tên; `.xlsx` mà không bắt đầu bằng `PK\x03\x04`, `.xls` mà không bắt đầu bằng
  `D0 CF 11 E0` → trả 400 kèm hướng dẫn, thay vì để pandas ném lỗi khó hiểu.
- **CSV đọc `utf-8-sig` rồi fallback `cp1258`.** Excel trên Windows tiếng Việt lưu CSV
  mặc định theo bảng mã ANSI; chỉ thử `utf-8` sẽ hỏng dấu ở tên sản phẩm/khách hàng.
- **`.xls` (Excel 97-2003) cần `xlrd`, không phải `openpyxl`.** Đã thêm `xlrd==2.0.2`
  vào `backend/requirements.txt`; thiếu nó thì `pd.read_excel` báo
  "Missing optional dependency 'xlrd'" ngay khi người dùng chọn file `.xls`.
- **Chặn trùng sản phẩm trong file bằng lỗi rõ ràng**, yêu cầu gộp dòng — vì
  `order_items` có UNIQUE `(order_id, product_id)`. Nếu để DB chặn thì thông báo là
  `IntegrityError` khó hiểu, còn người dùng chỉ cần cộng hai dòng lại.
- **Số dòng trong thông báo lỗi là số dòng Excel thật** (`offset + 2`, vì dòng 1 là
  tiêu đề) — người dùng mở file ra là thấy đúng dòng được nhắc.
- **`api.js` đặt `Content-Type: application/json` mặc định → axios biến FormData thành
  JSON.** Vì vậy modal import dùng `fetch` trực tiếp cho cả upload và tải file mẫu, để
  trình duyệt tự viết `multipart/form-data; boundary=...` và tự nhận `blob`.
- **Không đọc được file trong trình duyệt test thì copy vào `frontend/public/`** rồi
  `fetch('/ten_file.xlsx')` để dựng `File` + `DataTransfer` gán vào `input[type=file]`
  (input là `sr-only` nên không có ref trong accessibility snapshot). Nhớ xoá file tạm
  khỏi `public/` sau khi test.
- **Toast chỉ sống ~4,5 giây**; muốn chắc chắn bắt được thì chạy một script async ngay
  trong page context: bấm Lưu rồi `setTimeout` 100 ms/lần đọc `[role=status]` (đo thật:
  toast hiện sau **208 ms**). Gọi `evaluate` từng lần bên ngoài thì dễ trượt mất toast.

### Bộ lọc cửa hàng cho báo cáo & phân tích (06/12/2026)

- **`@StoreId` phải nằm CUỐI danh sách tham số** (`sp_Reports_TopSelling @Date, @StoreId`).
  Tham số có default buộc phải đứng cuối; chèn vào giữa làm mọi lời gọi đặt vị trí lệch
  nghĩa mà không báo lỗi. Router gọi bằng tham số đặt tên nên an toàn.
- **Fallback ngày của `sp_Reports_TopSelling` cũng phải lọc theo cửa hàng.** Nếu chỉ lọc ở
  câu SELECT, chọn một chi nhánh không bán được gì trong ngày bán gần nhất của toàn chuỗi
  sẽ ra bảng rỗng — người dùng tưởng tính năng hỏng. Vì vậy `MAX(o.order_date)` cũng có
  `(@StoreId IS NULL OR o.store_id = @StoreId)`.
- **`total_stores` trả 1 (hoặc 0) khi lọc là chủ ý**, không phải lỗi: đang xem phạm vi một
  cửa hàng thì "số cửa hàng" trong phạm vi là một. `total_products` cũng đổi nghĩa thành
  số sản phẩm đang có tồn kho ở chi nhánh đó.
- **`DashboardPage` gửi cùng một object `scope` cho cả 5 endpoint**; nếu chỉ truyền
  `store_id` cho `/overview` mà quên `/revenue` hay `/expiring` thì các khối trên cùng
  trang sẽ nói hai chuyện khác nhau.
- **Dropdown Dashboard nằm trong `div.relative` có icon `box` đè lên** (`pl-9` cho select)
  để không lệch hàng với badge "Giá mô phỏng"; ba trang còn lại dùng `input` trơn.
- **Chọn cửa hàng bằng `evaluate` trong lúc test phải chờ danh sách cửa hàng tải xong.**
  Lúc mới vào trang, `<select>` chỉ có 1 option "Tất cả chi nhánh"; gán `value = '1'` trước
  khi option tồn tại thì React trả về `""` và trông như bộ lọc không chạy. Dùng native
  setter `HTMLSelectElement.prototype.value` + `dispatchEvent(new Event('change'))`, và
  gọi lại lần thứ hai sau khi `options.length` = 11.

### Bộ lọc cửa hàng cho Dự báo + `StoreFilter` dùng chung (06/12/2026)

- **`sp_Forecasts_Seasonal` chỉ cần filter ở `#tagged`.** Mọi bảng tạm phía sau
  (`#season_days`, `#product_total`, `#product_season`, `#season_total`, `#grand_total`)
  đều dựng từ `#tagged` nên chỉ số mùa vụ, hạng và số ngày mẫu tự thu hẹp theo cửa hàng —
  không phải sửa từng câu SELECT.
- **Chỉ số mùa vụ theo cửa hàng có nghĩa khác toàn chuỗi.** Với toàn chuỗi, mẫu số là tỷ
  trọng của cả hệ thống; với một cửa hàng, mẫu số là tỷ trọng của chính cửa hàng đó. Vì
  vậy top "nên nhập" đổi hẳn (mùa Đông: toàn chuỗi "Bong bien sang" 1,0065 → CH Q.3 "Nuoc
  tang rut" 1,0147). Không được cache chung payload giữa các cửa hàng.
- **`_CACHE` của `services/seasonal.py` là dict theo `store_id`.** Bản cũ một ô duy nhất
  sẽ trả nhầm dữ liệu toàn chuỗi cho cửa hàng vừa chọn (hoặc ngược lại) trong 5 phút.
- **`seasonal.get_seasonal(..., store_id=None)` giữ nguyên chữ ký cũ cho chatbot**
  (`chat_router.py` gọi `seasonal.get_seasonal(db)` không truyền store) — chatbot vẫn trả
  lời theo toàn chuỗi.
- **`StoreFilter` tải `/stores` một lần cho cả app bằng promise ở module level.** Nếu mỗi
  trang tự gọi, chuyển Dashboard → Báo cáo → Dự báo sẽ có 3 request giống nhau. Promise
  reset về `null` khi lỗi để lần mount sau thử lại.
- **`StoreFilter` nhận `value`/`onChange` dạng CHUỖI, không phải event.** Nhờ vậy truyền
  thẳng `setStoreId` của `useState('')` được; trang nào cần thêm việc (reset trang, reset
  ngày) thì bọc hàm.
- **Đổi cửa hàng ở `ForecastsPage` phải `setPage(1)`.** Một cửa hàng chỉ có 10 cặp, đang ở
  trang 5 mà không reset sẽ gọi trang 5 của tập 10 dòng → bảng rỗng.
- **Hai tab Dự báo dùng chung một `storeId` ở cha.** `SeasonalPanel` nhận `storeId` +
  `onStoreChange` từ `ForecastsPage`, nên chọn Q.3 ở tab mới nhất rồi sang tab mùa vụ vẫn
  là Q.3. Khi đổi cửa hàng, panel reset `seasonCode` và bật lại khung tải để không hiện
  bảng xếp hạng của chi nhánh trước.
- **Vite trên Windows giữ module cache cũ sau khi sửa nhiều file liên tiếp** — đã gặp
  `ReferenceError: StoreFilter is not defined` dù file có `import` đúng và `npm run build`
  PASS. Khởi động lại `npm run dev` rồi tải lại trang là hết; đừng đi tìm lỗi import.
- **`/reports/top-selling` trả về MẢNG trần, không bọc `{items}`** (khác các endpoint phân
  trang). Khi test bằng PowerShell phải đọc `$rows.Count` và `$rows[0].sale_date`, không
  dùng `$resp.items`.

## ⛔ Quyết định đã chốt 03/10/2026 — KHÔNG sửa, ghi chú vào Chương 4

### 1. KHÔNG sửa Chương 2. Giữ nguyên "XGBoost = mô hình chính"

Chương 2 là cơ sở lý thuyết, trình bày cả 5 mô hình, chỉ **kỳ vọng** XGBoost là mô hình chính. Kết quả thực nghiệm ở Chương 4: **Prophet thắng 97/100 cặp**, đảo ngược dự kiến.

**Khi viết Chương 4, phải trình bày đúng như sau:**
- Nêu rõ đây là **kết quả thực nghiệm đảo ngược kỳ vọng ban đầu** — không giấu, không sửa lại giả định
- Giải thích cơ chế: XGBoost dựa trên `lag_1..lag_28`, mạnh ở chế độ one-step nhưng **suy giảm khi dự báo 30 ngày liên tục** (phải đệ quy, sai lệch tích luỹ). Prophet vốn là mô hình đa bước và có `yearly_seasonality` sẵn
- Dẫn chiếu lợi thế của cách trình bày này: dự đoán ban đầu khác kết quả thực tế → **thể hiện quá trình nghiên cứu khoa học**, đúng như GVHD đánh giá cao
- **KHÔNG sửa Chương 2.** Chương 2 là lý thuyết chung, không sai — sai ở chỗ dự đoán mô hình nào sẽ thắng, và điều đó chính là giá trị của phần thực nghiệm

### 2. KHÔNG sửa `max_stock` trong seed data

`max_stock` trong seed được đặt **độc lập với doanh số Kaggle** (48–300), trong khi nhu cầu thực tế là 861–2.793/ngày. Hệ quả: **100/100 cặp bị cap** khi tính `recommended_import_qty` (nhu cầu thuần 232.397 → đề xuất sau cap 7.286).

**Đây là hạn chế của dữ liệu, KHÔNG phải lỗi đồ án.** Sửa `max_stock` sẽ phải seed lại `inventory` — tốn thời gian, không đáng.

**Khi viết Chương 4, phải nêu rõ:**
- Con số `recommended_import_qty` trong DB bị nén bởi `max_stock`, **không phản ánh đúng nhu cầu dự báo**
- Cột `raw_need` trong `ai-model/outputs/forecast_summary_30d.csv` giữ lại nhu cầu chưa cap để đối chiếu
- Nếu không nói rõ, người đọc sẽ hiểu nhầm rằng mô hình dự báo thiếu chính xác

## Current Progress

- [x] Cấu trúc thư mục — 8 thư mục gốc + 30+ thư mục con (commit `31df9f7`)
- [x] T1: README.md chính, 11 mục (commit `31df9f7`)
- [x] T3: Sơ đồ kiến trúc hệ thống, 4 sơ đồ Mermaid (commit `31df9f7`)
- [x] T4.1: Chương 1 — Tổng quan đề tài (commit `f55dce4`)
- [x] T4.2: Chương 2 — Cơ sở lý thuyết (commit `40020ca`)
- [x] Ghi chú tiến độ — GHI-CHU-TIEN-DO.md (commit `8245924`)
- [x] D1: SQL Schema 10 bảng — đã test thật, 10/10 bảng + 16 khoá ngoại (commit `ea9e96e`)
- [x] Fix encoding SQL — comment sang tiếng Anh, thuần ASCII (commit `48f4b4b`)
- [x] i18n — SQL lưu key, tạo `backend/app/i18n/vi.json` (commit `9372a0d`)
- [x] Quy tắc SQL bắt buộc trong AGENTS.md (commit `aaec0c6`)
- [x] Tải dataset Kaggle về `datasets/raw/` (không commit — có trong .gitignore)
- [x] D2: Seed data — categories 8, stores 10, products 50, users 3 (đã test `psql -f`)
- [x] D3: Import Kaggle 2017 → 3.650 orders + 182.500 order_items (giá MÔ PHỎNG theo nhóm hàng)
- [x] D4: Seed inventory (1.330 lô) + transactions (11.412) + alerts (518) — đã test `psql -f`
- [x] Sửa comment SQL sai về nguồn dữ liệu dự báo (migration 004) — dữ liệu không đổi
- [x] Chọn 10 sản phẩm huấn luyện (điều tra lại tiêu chí mùa vụ — không dùng được)
- [x] M0: Import lại dataset Kaggle **5 năm** (2013–2017) — 912.999 dòng, 1.826 ngày
- [x] M0: Tune Prophet trên 5 năm → `cps=0.01, multiplicative, yearly=20`
- [x] M0: Test 1 cặp — Prophet RMSE 9,98 (thắng), XGBoost 10,91, ARIMA 18,36
- [x] M1: Chạy **100 cặp** trong 13,2 phút — Prophet RMSE 9,97 (thắng 97/100)
- [x] M2: Dự báo 30 ngày (01/01–30/01/2018) → **3.000 dòng** trong bảng `forecasts`
- [x] M3: `docs/05-tham-khao/ket-qua-danh-gia-model.md`
- [x] B1: Setup backend FastAPI — config/database/main + CORS + 3 endpoint health, test thật `localhost:8000/docs` (đã chụp màn hình)
- [x] B2: 10 ORM models trong `app/models/` — test thật 947.590 dòng qua ORM, relationship OK
- [x] B3: CRUD products `/api/v1/products` — 5 endpoint + Pydantic schemas, test 27/27 pass
- [x] B4: CRUD stores · categories · inventory + read-only forecasts · alerts — 37 operation, test toàn bộ pass
- [x] B5: API dashboard tổng hợp — 6 endpoint, test toàn bộ pass, mọi số đối chiếu khớp DB/CSV
- [x] B6: API bán hàng — orders (7 endpoint) + order-items (5 endpoint), 155 check PASS
- [x] B7: API import Excel/CSV — 3 endpoint upload + 2 endpoint template, 115 check PASS
- [x] B8: API dashboard nâng cao — 6 endpoint (doanh thu theo CH/nhóm · top CH · giá trị tồn kho · lãng phí · forecast-vs-actual), 121 check PASS
- [x] B10: API đề xuất nhập hàng — 3 endpoint (import · expiring · slow-moving)
- [x] B11: API xuất báo cáo — 4 endpoint × 3 định dạng (CSV · XLSX · PDF)
- [x] B12: Authentication JWT — login · refresh · me · logout + bảo vệ **28** endpoint ghi
- [x] **SQL Server BƯỚC 1**: cập nhật AGENTS.md + GHI-CHU-TIEN-DO.md cho việc dựng database SQL Server (24/10/2026)
- [x] **SQL Server BƯỚC 2**: `database/HUONG-DAN-CHAY-SSMS.md` — 10 bảng + index + 6 trigger + 4 view + **49 Stored Procedure** (đã test thật trên SQL Server 2025)
- [x] **SQL Server BƯỚC 3**: `config.py`/`database.py` dùng pyodbc (`DbSession` + `autocommit`), 18 router gọi Stored Procedure, migration `010` thêm **25 SP** (tổng **74**), nạp lại **912.999 `order_items`** — test HTTP **48/48** đọc + **29/29** ghi PASS (24/10/2026)
- [x] F1: Setup Frontend React + Tailwind — Login JWT, phân quyền owner/manager vs staff, Dark Mode, Responsive, Dashboard mockup, trang Sản phẩm gọi API thật (24/10/2026)
- [x] F2: Hoàn thiện các trang giao diện còn lại — Kho hàng (tabs hết hạn), Đơn hàng (xem chi tiết), Cảnh báo (đánh dấu đã đọc), Dự báo (bảng + biểu đồ), Nhóm hàng/Cửa hàng, cập nhật menu/routes (24/10/2026)
- [x] I1: Tích hợp AI Chatbot (Google Gemini) + WebSocket realtime cảnh báo (24/10/2026)
- [x] FIX: Thêm nút "Quay lại" cho tất cả trang con (24/10/2026)
- [x] SCRIPT: Thêm `start_all.bat` tự động dọn cổng 8000/3000 và khởi động cả 2 server (27/10/2026)
- [x] DOCS: Viết lại toàn bộ `README.md` theo đúng tech stack SQL Server + Gemini + WebSocket (27/10/2026)
- [x] FIX: Đổi `GEMINI_MODEL=gemini-3.5-flash-lite` tránh lỗi 503 quá tải + sửa `start_all.bat` dùng `cd backend &&` (27/10/2026)
- [x] FIX: Tạo lại `start_all.bat` bằng script Python — CRLF, ASCII, không BOM, có `cd /d "%~dp0"` để chạy đúng khi đường dẫn có dấu cách; đã test thật cả 2 cổng lên (27/10/2026)
- [x] FIX: Chatbot trả lời tự nhiên — viết lại System Prompt (3-5 câu, không danh sách thô, xưng "Tôi"/"Bạn") + context dùng tên sản phẩm/cửa hàng thay vì `SP#`/`CH#`, đổi `SL`/`HH` thành câu tiếng Việt (27/10/2026)
- [x] F3: Hoàn thiện CRUD thật cho Sản phẩm · Nhóm hàng · Cửa hàng · Kho hàng — Modal thêm/sửa, ConfirmDialog xoá, Toast thông báo, phân quyền owner/manager; sửa `_extract_detail` để lỗi 409 không còn trả tuple pyodbc thô (27/10/2026)
- [x] **ĐIỀU CHUYỂN HÀNG (31/10/2026)**: migration `011-transfers-seasonal.sql` — bảng `transfer_requests` (11 bảng), mở rộng `chk_inv_tx_reference_type` + `uq_transactions_reference`, **10 Stored Procedure** (Create/Submit/Approve/Reject/Cancel/Ship/Complete/Get/List/Summary); `transfer_router.py` (9 endpoint) + `transfer_schema.py`; trang `/transfers` với thanh 5 bước, modal tạo yêu cầu, modal xác nhận, modal chi tiết tiến trình. Test: sqlcmd đủ 5 bước (kho 489→484 / 1.179→1.184) + **HTTP 30/30 PASS**
- [x] **DỰ BÁO THEO MÙA VỤ (31/10/2026)**: `sp_Forecasts_Seasonal` (200 dòng = 50 SP × 4 mùa, dữ liệu 2013-01-01→2017-12-31); `services/seasonal.py` (cache 300 giây, nhãn tiếng Việt); `GET /api/v1/forecasts/seasonal` (lần đầu 3.086 ms → cache 45 ms); tab "Dự báo theo mùa" + **tự động làm mới 5 phút** (đã kiểm chứng bằng cách hạ tạm xuống 10 giây)
- [x] **TỐI ƯU CHATBOT (31/10/2026)**: đường nhanh cho câu ngoài nghiệp vụ (4.500 ms → 10–144 ms), `TYPO_MAP` ~45 mục (sửa cả gõ sai dấu và gõ không dấu), chỉ nạp khối dữ liệu liên quan, thêm khối mùa vụ + điều chuyển, System Prompt 10 quy tắc. Test 8 câu thật, không câu nào lộ `SP#`/`CH#`/`SL`
- [x] Kiểm chứng sau nâng cấp (31/10/2026): smoke test **48/48** đọc + **29/29** ghi; `npm run build` PASS (681 module); `npm run lint` 0 error; DB **11 bảng · 4 view · 85 Stored Procedure**
- [x] **QUẢN LÝ NGƯỜI DÙNG + PHÂN QUYỀN CHI TIẾT (19/11/2026)**: migration `013-users-permissions.sql` (7 cột quyền `BIT` + `avatar_url`, filtered unique index cho `email`, 4 procedure CRUD); `user_router.py` owner-only + `UserRead` trả quyền cho `/auth/me`; trang `/users` với modal thêm/sửa có công tắc từng quyền, `Avatar.jpg` chuyển vào `frontend/src/assets/`, Header hiện ảnh + tên "Toàn"; Sidebar ẩn "Báo cáo" khi thiếu `can_view_report`. Test: sqlcmd + API + trình duyệt (tạo Manager tắt quyền báo cáo → đăng nhập Manager → mục Báo cáo biến mất), `npm run build` PASS
- [x] **EMAIL THÔNG BÁO TÀI KHOẢN (19/11/2026)**: `fastapi-mail==1.6.8` + `services/email_service.py`; `POST /users` gửi thông tin đăng nhập tới email trong form (best-effort, không rollback tài khoản nếu SMTP lỗi); response `UserCreated` thêm `email_sent`/`email_message`; form bắt buộc Email khi tạo + toast "Đã tạo tài khoản và gửi thông tin về email …" hoặc cảnh báo vàng. Test: API 201 + `email_sent=false` khi chưa cấu hình SMTP, `email_sent=true` với `MAIL_SUPPRESS_SEND=1`
- [x] **CHẶN TỰ HẠ QUYỀN / TỰ XOÁ MÌNH (19/11/2026)**: `PUT /users/{id}` trả 403 khi tự đổi vai trò, tự tắt quyền đang bật hoặc tự khoá tài khoản; `DELETE /users/{id}` trả 403 khi xoá chính mình. Modal Sửa tài khoản của chính mình khoá Vai trò + 7 công tắc quyền + công tắc hoạt động, ẩn nút xoá, và không gửi các trường bị khoá trong payload. Test API 6/6 PASS (4 lần 403 + tự sửa tên 200 + owner vẫn hoạt động); trình duyệt xác nhận disable/ẩn đúng; `npm run build` PASS
- [x] **CHUẨN HOÁ RBAC + ĐỒNG BỘ DỮ LIỆU 2026 (20/11/2026)**: `dependencies.require_permission(flag)` chặn theo 7 cờ quyền (đọc lại `users` mỗi request nên có hiệu lực ngay); gắn vào toàn bộ endpoint ghi — sản phẩm/nhóm/cửa hàng/import dùng `can_edit_product` (+ `can_delete_product` khi xoá), kho dùng `can_manage_inventory`, đơn hàng `can_manage_order`, điều chuyển `can_manage_transfer`, `/reports/*` là `can_view_report`, `/chat` yêu cầu đăng nhập. Frontend tách `canEdit`/`canDelete`/`canWrite` cho Sản phẩm · Nhóm hàng · Cửa hàng, dùng cờ cho Kho/Đơn hàng/Điều chuyển (staff vẫn ghi được). Script `scripts/shift_and_generate_2026.py`: cộng **3287 ngày** cho dữ liệu trước 2019 (2013→2022 … 2017→2026), sinh lại bán hàng 01/01→20/11/2026 (3.240 đơn · 162.000 dòng hàng) theo mùa vụ + ngày lễ, dời khung dự báo về 21/11–20/12/2026, chạy lại 3 procedure cảnh báo. 0 lỗi FK, `npm run build` PASS
- [x] **TÁCH TAB DANH SÁCH / PHÂN QUYỀN (21/11/2026)**: `/users` có 2 tab — "Danh sách tài khoản" (bảng có cột **Ngày giờ tạo** `dd/mm/yyyy HH:mm`, chỉ Thêm / Sửa thông tin cơ bản (tên + email) / Khoá–Mở khoá, không có công tắc quyền) và "Cấp phép & Phân quyền" (danh sách chọn bên trái, khung 7 công tắc + ô vai trò + "Lưu thay đổi quyền" bên phải). Backend thêm `PUT /users/{id}/permissions` và `PUT /users/{id}/status` (owner-only, merge dòng hiện tại rồi gọi `sp_Users_Update` với `PasswordHash = NULL`, không thêm procedure mới). Test API **30/30 PASS**, quyền mới có hiệu lực ngay với token đang dùng (report 403 → 200), tài khoản bị khoá không đăng nhập được; trình duyệt xác nhận 2 tab, modal sửa cơ bản, hộp khoá tài khoản; `npm run build` PASS, `npm run lint` 0 error
- [x] **GỢI Ý ĐIỀU CHUYỂN TỪ AI + TINH GỌN PROPHET + CHẶN TIMEOUT CHATBOT (22/11/2026)**: migration `014-smart-transfer.sql` (`sp_Transfer_SuggestAI` + `sp_Forecasts_Latest` có `@ModelName`); `GET /transfers/suggestions` (so dự báo với tồn kho, `target_days=14`, `model_name=prophet`, `reason`/`priority` viết ở router); tab "Gợi ý từ AI" trong `/transfers` với nút "Tạo yêu cầu" điền sẵn form; trang `/forecasts` chỉ gọi `model_name=prophet` và bỏ cột "Mô hình"; `api.js` timeout 60 giây riêng `/chat`; `chat_router.py` gọi Gemini trong thread với hạn chung 15 giây và trả "Hệ thống đang bận, vui lòng thử lại sau". Test: API suggestions 5 dòng đúng, `/forecasts/latest?model_name=prophet` trả 97 cặp, timeout guard 0,5 giây raise đúng và nhánh busy trả đúng câu, chat thật 1,7 giây; `npm run build` PASS (688 module), `npm run lint` 0 error
- [x] **BÁO CÁO HÀNG HÓA & RỦI RO HAO HỤT (23/11/2026)**: xoá mục "Đề xuất nhập hàng" ("SẮP RA MẮT") khỏi Sidebar, thay bằng **Báo cáo Hàng hóa** (`/reports/spoilage`, icon biểu đồ); migration `015-spoilage-risk-report.sql` (view `v_spoilage_risk` + `sp_Reports_SpoilageRisk` + `sp_Reports_SpoilageSummary`); 4 endpoint `GET /reports/spoilage`, `/spoilage/summary`, `/spoilage/advice` (Gemini 10 giây, fallback luật), `/spoilage/export?format=xlsx|pdf|csv` (kế thừa `can_view_report`); trang `SpoilageReportPage.jsx` có 4 thẻ KPI, biểu đồ cột chồng theo danh mục, biểu đồ đường xu hướng thất thoát, panel AI, bảng 500 lô và Drawer "Xử lý" (Khuyến mãi · Điều chuyển · Kiểm kê). Đo thực tế khung 30 ngày: **331.239 đơn vị · 8.877.108.500 đ tồn kho · 834.809.519 đ nguy cơ (9,4%) · 648 lô trong khung · 290 lô cần xử lý · 183 lô hết hạn · 261 lô nguy cơ cao** (7 danh mục, 28 điểm xu hướng, 5 lô rủi ro nhất); khung 7 ngày còn 797.213.585 đ (8,98%) / 363 lô, "Hôm nay" còn 233 lô. Trình duyệt: lọc danh mục + chi nhánh + mức rủi ro ra đúng 3 lô Fresh Food/CH Q.3; Drawer mở đúng, "Khuyến mãi" hiện kế hoạch giảm 50% cho lô quá hạn, "Điều chuyển" → `/transfers`, "Kiểm kê" → `/inventory`; tải XLSX 22.912 byte và PDF 95.771 byte. `npm run build` PASS (689 module), `npm run lint` 0 error
- [x] **MẶT HÀNG BÁN CHẠY THEO NGÀY (24/11/2026)**: migration `016-top-selling.sql` (`sp_Reports_TopSelling @Date`, mặc định ngày bán gần nhất); `GET /reports/top-selling?date=YYYY-MM-DD` + `top_selling_schema.py` (kế thừa `can_view_report`); thanh tab dùng chung `components/reports/ReportTabs.jsx` gắn ở cả hai trang báo cáo; trang `TopSellingPage.jsx` kiểu app bán hàng (nút quay lại · kính lúp · phễu lọc; hàng ngày `‹ Thứ Sáu, 20/11/2026 ›` mở date picker; 3 ô tổng hợp; danh sách dọc tên + nhóm + doanh thu + SL), tìm kiếm bỏ dấu tiếng Việt, lọc sắp xếp (số lượng/doanh thu/tên) và giới hạn 10/20/50/tất cả. Đo thật qua API: 16/11 **50 sản phẩm · 26.441 đơn vị · 1.016.451.000 đ** (top Kẹo mút 888), 19/11 **31.741 / 1.223.421.000 đ** (top Cà phê sữa 1.104), 20/11 **21.165 / 817.332.500 đ**; ngày 21/11 trả rỗng và hiện đúng khung "Không có dữ liệu". Trình duyệt: mũi tên ‹ › đổi ngày đúng, tìm `sua` ra 5 sản phẩm, giới hạn 10 dòng, sắp theo doanh thu ra Thịt bò 90.045.000 đ, Dark Mode + khung 360 px không tràn. `npm run build` PASS (963,76 kB), `npm run lint` 0 error
- [x] **GỢI Ý ĐIỀU CHUYỂN: MỨC KHẨN CẤP + KHOẢNG CÁCH + LÝ DO CHI TIẾT (27/11/2026)**: migration `017-smart-transfer-urgency.sql` thêm hàm `dbo.fn_StoreDistanceKm` (khoảng cách giả lập deterministic theo `store_id`, lưới 5 cột × 6 km / hàng × 9 km) và `CREATE OR ALTER sp_Transfer_SuggestAI` trả thêm `transfer_urgency` (`CRITICAL` < 3 ngày phủ · `WARNING` 3–7 · `NORMAL` còn lại) + `distance_km`; đổi `ORDER BY` từ `suggested_qty DESC` sang **urgency → `shortage_qty DESC` → `distance_km ASC`**. Router viết `reason` 4 câu tiếng Việt (389–407 ký tự), thêm `urgency_label` + `URGENCY_LABELS`/`URGENCY_CLOSING`. UI `AISuggestionsPanel`: badge đỏ/vàng/xanh, chip "Khoảng cách: X km" (icon `pin` mới), khối "Lý do gợi ý" nền xám, đếm số gợi ý theo mức; nút "Tạo yêu cầu" thêm tiền tố `[Gợi ý AI · <mức>]` vào ô Lý do. Đo thật (target 14 ngày, limit 20): **1 CRITICAL / 15 WARNING / 4 NORMAL**, dòng đầu Ruou dua co NH02→CH03 · 9,9 km · phủ 1,08 ngày · 122,667 chai; trình duyệt xác nhận badge + chip km + reason đúng dấu, form prefill 123 chai/`urgent`/ghi chú đầy đủ; `npm run build` PASS (957,47 kB), `npm run lint` 0 error
- [x] **KẾ THỪA QUYỀN THEO VAI TRÒ — RBAC INHERITANCE (27/11/2026)**: migration
      `018-rbac-inheritance.sql` thêm **`sp_Users_UpdatePermissionsByRole`** (ghi dòng đích
      rồi `UPDATE` mọi tài khoản `is_active = 1` cùng `role` với `manager`/`staff`; `owner`
      không kế thừa; trả thêm `affected_users` + `affected_role`) và viết lại
      **`sp_Users_Create`** (bỏ qua 7 tham số quyền, lấy bộ quyền đang dùng của vai trò,
      chỉ dùng bộ mặc định cứng khi vai trò chưa có ai hoạt động). **Không đổi cấu trúc
      bảng `users`.** Backend: `PUT /users/{id}/permissions` gọi SP mới và trả
      `UserPermissionsResult` (`UserRead` + `affected_users` + `affected_role`);
      `UserCreate` thôi kế thừa `UserPermissionFields` nên `POST /users` bỏ qua cờ quyền;
      `PUT /users/{id}` khi đổi vai trò thì nạp bộ quyền của vai trò mới (`_role_flags`).
      Frontend: tab Phân quyền có **banner vàng** cảnh báo áp dụng cho toàn vai trò (kèm số
      tài khoản), nút "Lưu thay đổi quyền" mở `ConfirmDialog` (`tone="warning"`,
      `icon="shield"`) rồi mới gọi API, Toast "Đã cập nhật quyền cho X tài khoản [Vai trò]
      thành công."; modal Thêm tài khoản **ẩn toàn bộ công tắc quyền** và chỉ ghi chú
      "Quyền hạn sẽ được tự động thiết lập theo Vai trò"; đổi Vai trò tự nạp bộ quyền của
      vai trò mới. Test: sqlcmd tạo staff/manager → đúng bộ mặc định; lan quyền
      `can_view_report` cho 1 staff → **3/3 staff** nhận (affected_users=3), manager 2/2;
      tạo staff sau khi đã bật quyền → kế thừa đúng (cả qua API); chốt tự khoá mình vẫn
      **403**; đã xoá 6 tài khoản test, DB trở về 3 tài khoản gốc. `npm run build` PASS
      (43,19 s), `npm run lint` 0 error
- [x] **TÌM KIẾM + LỌC CỬA HÀNG CHO TRANG CẢNH BÁO (04/12/2026)**: migration
      `019-alerts-search-filter.sql` thêm tham số `@Search NVARCHAR(200)` cho
      `sp_Alerts_List` (không đổi cấu trúc bảng `alerts`); `GET /alerts` và
      `GET /alerts/unread` nhận thêm `search` (chuỗi ≤ 200 ký tự); `AlertsPage.jsx` có ô
      tìm kiếm debounce 300 ms + dropdown cửa hàng (`/stores?page_size=100`), cả hai chạy
      song song với 4 pill và ô mức độ. Test HTTP: không lọc 275 · `store_id=1` 31 ·
      `search=nuoc` 55 (khớp cả khi gõ "Nước") · `search=banh` 54 · `expired` 133 ·
      `expired+store_id=1+search=banh` 3 · `search=zzzz` 0 · `search=` (rỗng) 275.
      `npm run build` PASS (963,28 kB)
- [x] **TẠO ĐƠN HÀNG THỦ CÔNG (05/12/2026)**: nối trang `/orders` với luồng bán hàng thật.
      Backend `POST /api/v1/orders` đã có sẵn (gọi `sp_Orders_Create` với `@ItemsJson`);
      bổ sung **tự sinh `order_code`** khi client bỏ trống (`ORD-YYYYMMDD-HHMMSS-XXXX`,
      4 ký tự hex ngẫu nhiên chống trùng trong cùng giây) và **mặc định `user_id` = người
      đang đăng nhập**, nên `OrderCreate.order_code` chuyển thành tuỳ chọn (client cũ vẫn
      gửi mã riêng được, trùng mã vẫn 409). Frontend: `components/orders/OrderFormModal.jsx`
      (modal `size="xl"` — thêm kích thước `xl: max-w-4xl` cho `Modal`): dropdown cửa hàng,
      tên khách hàng (không bắt buộc), phương thức thanh toán, ghi chú, ô tìm sản phẩm
      **bỏ dấu tiếng Việt** (gõ `rau muong` vẫn ra "Rau muong toi"), chọn là thêm dòng
      (chọn lại thì cộng số lượng thay vì tạo dòng trùng), sửa được Đơn giá / Số lượng /
      Giảm giá %, thành tiền và tổng thanh toán tính live. `OrdersPage` có nút
      "Tạo đơn hàng" (chỉ hiện khi `can_manage_order`), Toast xanh
      "Đã tạo đơn hàng … với N mặt hàng, tổng …", tự xoá lọc `purchase`/trạng thái khác
      `pending`, về trang 1 và tải lại danh sách. Test API: đơn 2 dòng
      (3 × 28.000 + 5 × 25.000 −10%) → `total_amount = 196.500`,
      `total_quantity = 8`, khớp **tuyệt đối** với `SUM(line_total)`/`SUM(quantity)`
      trong DB; 422 cho items rỗng / trùng sản phẩm / sản phẩm lạ / cửa hàng lạ /
      số lượng âm / giảm giá 150; 401 khi chưa đăng nhập; 409 khi trùng `order_code`.
      Trình duyệt: tạo đơn 2 mặt hàng (28.000 + 112.500 = **140.500 đ**, Toast hiện sau
      ~350 ms, modal đóng, danh sách về trang 1) rồi xoá sạch 6 đơn test
      (DB trở về 17.850 đơn, 0 `order_items` mồ côi). `npm run build` PASS (974,25 kB),
      `npm run lint` 0 error
- [x] **TẠO ĐƠN HÀNG TỪ FILE EXCEL/CSV (05/12/2026)**: thêm nút "Tạo từ Excel" cạnh
      "Tạo đơn hàng" ở `/orders` (`components/orders/OrderImportModal.jsx` — dropdown cửa
      hàng, ô tên khách hàng, vùng kéo thả `.xlsx/.xls/.csv`, nút "Tải file mẫu", bảng mô
      tả cấu trúc file, lỗi đỏ tiếng Việt trong modal). Backend: `POST
      /api/v1/orders/import-excel` (multipart, `store_id` bắt buộc, `customer_name` tuỳ
      chọn) + `GET /api/v1/orders/import-template` (CSV mã sản phẩm thật, UTF-8 BOM);
      đọc file bằng pandas (magic bytes, `utf-8-sig` → `cp1258`, tối đa 5 MB / 500 dòng),
      giá và giá vốn lấy từ `products`, rồi gọi lại `sp_Orders_Create` — **không thêm
      procedure, không đổi schema**. Thêm `xlrd==2.0.2` cho `.xls`; thêm icon `file`,
      `download`, `upload` vào `Icon.jsx`. Test API: xlsx + csv 2 dòng → 201,
      `total_amount = 196.500` khớp `SUM(line_total)`; 400 tiếng Việt cho thiếu cột
      `quantity`, mã `SP9999`, trùng sản phẩm, số lượng âm, file `.txt`, file rỗng, cửa
      hàng không tồn tại; 401 khi chưa đăng nhập; file mẫu 69 byte đúng 3 cột. Trình
      duyệt: upload `valid_2_products.xlsx` → Toast "Đã tạo đơn hàng … với 2 mặt hàng,
      tổng 196.500 đ" sau **208 ms**, đơn #18276 đúng 2 dòng (84.000 + 112.500); upload
      file thiếu cột → chữ đỏ "File thiếu cột bắt buộc: quantity…"; upload CSV → đơn
      #18277/#18278. Đã xoá 4 đơn test, DB về **17.850 đơn / 892.499 `order_items` / 0
      dòng mồ côi**. `npm run build` PASS (982,70 kB), `npm run lint` 0 error
- [x] **BỘ LỌC CỬA HÀNG ĐỒNG BỘ TRÊN BÁO CÁO & PHÂN TÍCH (06/12/2026)**: migration
      `020-store-filters.sql` `CREATE OR ALTER` **3 procedure** (`sp_Reports_TopSelling`,
      `sp_Dashboard_Overview`, `sp_Dashboard_Revenue`) thêm `@StoreId INT = NULL` — không
      đổi bảng, không thêm procedure; `sp_Reports_SpoilageRisk/SpoilageSummary` và
      `sp_Dashboard_TopProducts/Expiring/AlertsSummary/LowStock` đã có `@StoreId` từ trước.
      Router thêm `store_id` cho `/dashboard/overview`, `/dashboard/revenue`,
      `/reports/top-selling` (spoilage + alerts đã có). `DashboardPage.jsx` **nối API thật
      lần đầu** (bỏ toàn bộ số mockup): 4 thẻ KPI, biểu đồ doanh thu 12 tháng, top sản phẩm,
      cảnh báo theo loại, bảng lô sắp hết hạn + dropdown "Tất cả chi nhánh" ở góc trên phải;
      `TopSellingPage.jsx` thêm dropdown cạnh ô ngày (đổi cửa hàng thì `setDate(null)` để
      lấy ngày bán gần nhất của chi nhánh đó). Đo thật: `sp_Reports_TopSelling @StoreId=1`
      ngày 20/11 → **50 sản phẩm · 1.893 đơn vị · 73.852.000 đ** so với toàn chuỗi
      **21.165 · 817.332.500 đ**; `/dashboard/overview?store_id=1` → 1.785 đơn ·
      157.944.368.000 đ · 893.767.500 đ tồn kho · 31 cảnh báo (toàn chuỗi 17.850 đơn ·
      1.746.973.089.000 đ · 275 cảnh báo); `/reports/spoilage/summary?days=30&store_id=1`
      → 36.142 đơn vị · 934.465.500 đ · 179.692.169,5 đ nguy cơ (toàn chuỗi 331.239 ·
      8.877.108.500 · 2.122.041.387). Trình duyệt: Dashboard đổi 4 thẻ KPI + 2 biểu đồ, top
      sản phẩm và bảng lô sắp hết hạn theo chi nhánh; Mặt hàng bán chạy đổi 21.165 → 1.893;
      Rủi ro hao hụt đổi 331.239 → 36.142 đơn vị; Cảnh báo đổi 275 → "Trang 1 / 2 · Tổng 31
      cảnh báo". `npm run build` PASS (985,94 kB), `npm run lint` 0 error
- [x] **BỘ LỌC CỬA HÀNG CHO DỰ BÁO + `StoreFilter` DÙNG CHUNG (06/12/2026)**: migration
      `021-forecast-store-filter.sql` chỉ `CREATE OR ALTER` **`sp_Forecasts_Seasonal`**
      thêm `@StoreId INT = NULL` (filter ở `#tagged`, chỉ số mùa vụ tính lại trong phạm vi
      cửa hàng); `sp_Forecasts_Latest` (014) và `sp_Reports_TopSelling` (020) đã có sẵn.
      `services/seasonal.py` đổi `_CACHE` sang **dict theo `store_id`** (cache 300 giây),
      `get_seasonal(db, force=..., store_id=...)`; `GET /forecasts/seasonal` nhận
      `store_id`. Frontend thêm component dùng chung
      `components/common/StoreFilter.jsx` (tải `/stores` một lần cho cả app) và thay vào
      DashboardPage, TopSellingPage, SpoilageReportPage, AlertsPage, ForecastsPage +
      SeasonalPanel (2 tab Dự báo dùng chung `storeId` của trang cha). Đo thật:
      `/forecasts/latest?store_id=1` → **10 cặp** đều `store_id=1` (toàn chuỗi 97);
      `/forecasts/seasonal?store_id=1` → top mùa Đông "Nuoc tang rut" 1,0147 (toàn chuỗi
      "Bong bien sang" 1,0065); `/reports/top-selling?store_id=1` → 1.893 đơn vị ·
      73.852.000 đ; `/dashboard/overview?store_id=1` → 1.785 đơn · 62 lô tồn kho. Trình
      duyệt: Dự báo 11 lựa chọn → chọn Q.3 còn **10 cặp / 10 cột biểu đồ**, tab mùa vụ gọi
      `?store_id=1`; Dashboard đổi 5 endpoint; Mặt hàng bán chạy 21.165 → 1.893. Phải khởi
      động lại Vite vì cache module cũ báo `StoreFilter is not defined`.
      `npm run build` PASS (985,74 kB), `npm run lint` 0 error
- [x] **GỢI Ý ĐIỀU CHUYỂN: THẺ LÝ DO + TIÊU CHÍ TỐC ĐỘ BÁN (06/12/2026)**: migration
      `022-smart-transfer-insights.sql` chỉ `CREATE OR ALTER` **`sp_Transfer_SuggestAI`**
      — thêm `demand_category_from` / `demand_category_to` (`HIGH` khi nhu cầu/ngày
      `>= 115%` mức trung bình của cùng sản phẩm trên toàn chuỗi, `LOW` khi `<= 85%`) và
      **đẩy `transfer_urgency` lên `CRITICAL`** khi nơi nhận `HIGH` còn nơi gửi `LOW`;
      `ORDER BY` đặt nhóm này lên đầu rồi mới tới số ngày phủ, lượng thiếu, khoảng cách.
      Router `transfer_router.py` rút `reason` từ ~400 xuống **161–165 ký tự** (câu mẫu
      "CH03 đang bán rất chạy … trong khi NH02 bán rất chậm … Nên điều chuyển để tối ưu
      doanh thu.") và trả thêm mảng `tags`; schema `TransferSuggestion` thêm
      `demand_category_from/to` + `tags: list[str] = []`. `AISuggestionsPanel.jsx` bỏ khối
      "Lý do gợi ý" dài, thay bằng hàng badge màu (Khẩn cấp đỏ · Cảnh báo vàng · Tồn kho
      cao xanh dương · Bán rất chạy xanh lá · Bán chậm tím), câu đầy đủ nằm ở tooltip.
      Đo thật `GET /transfers/suggestions?target_days=14&limit=20&model_name=prophet`:
      **20 gợi ý = 8 CRITICAL + 9 WARNING + 3 NORMAL**, cả 8 CRITICAL đều `LOW → HIGH`
      (phủ 1,08–11,62 ngày); dòng đầu `SP0025` NH02 → CH03 · 122,667 (hiển thị 123) ·
      9,9 km · tags `["Khẩn cấp","Bán rất chạy tại CH03","Bán chậm tại NH02"]`.
      `npm run build` PASS (986,91 kB), `npm run lint` 0 error
- [x] **LỌC CHÉO TỪ BÁO CÁO HAO HỤT + TINH GỌN CẢNH BÁO/KHO HÀNG (16/12/2026)**: migration
      `025-category-filters.sql` thêm `@CategoryId` cho `sp_Alerts_List` + `sp_Inventory_List`
      (JOIN `products` ở COUNT + SELECT); backend thêm `category_id` cho `/alerts`,
      `/alerts/unread`, `/inventory`. AlertsPage: thanh lọc 1 hàng (3 pill + dropdown thời gian
      động `≤`/`>` + cửa hàng), bỏ nút "Đã đọc" và cột Thao tác (còn 4 cột), nhận
      `product_id`/`category_id`/`store_id` từ URL + banner "Đang lọc theo" + "Xóa bộ lọc".
      InventoryPage: banner + lọc URL, vẫn `fresh=true`. SpoilageReportPage drawer: lô đỏ
      (high/warning/score≥70/hết hạn) có Điều chuyển → `/transfers?...&mode=ai`, Kiểm kê →
      `/alerts?...`; lô xanh ẩn Điều chuyển, Kiểm kê → `/inventory?...`. TransfersPage: mở tab
      AI, banner kèm sản phẩm - danh mục - cửa hàng, không có gợi ý thì tạo thủ công với sản
      phẩm điền sẵn + số lượng 1. Component mới `QueryFilterBanner.jsx`. Đã kiểm API thật và
      trình duyệt 5 kịch bản (banner, nút xoá lọc, dropdown ngày, red/green drawer, prefill
      form gợi ý/thủ công). `npm run lint` 0 error, `npm run build` PASS (995,90 kB).
- [x] **NÚT SẮP XẾP NGÀY CÒN LẠI TRÊN CẢNH BÁO (16/12/2026)**: migration
      `026-alerts-sort-direction.sql` thêm `@SortDir VARCHAR(4) = 'asc'` (cuối danh sách
      tham số) cho `sp_Alerts_List`; `asc` xếp `expiry_date ASC` (quá hạn lâu/ngày còn lại
      nhỏ lên đầu), `desc` xếp `expiry_date DESC`, dòng không có hạn luôn cuối; giá trị
      khác `asc`/`desc` trả **422** ở router và procedure tự về `asc`. `/alerts` và
      `/alerts/unread` nhận `sort_dir`; `AlertsPage` có nút toggle 2 mũi tên cạnh dropdown
      mốc thời gian (mặc định tăng dần), giữ nguyên hướng khi đổi pill/mốc thời gian và khi
      chuyển trang; `sort_dir` luôn gửi kèm request. `npm run lint` 0 error, `npm run build`
      PASS (996,76 kB).
- [x] **GỢI Ý ĐIỀU CHUYỂN TỪ CẢNH BÁO VÀNG (16/12/2026)**: migration
      `027-alert-yellow-suggestions.sql` viết lại `sp_Transfer_SuggestAI` (không thêm
      procedure/bảng) trả thêm `suggestion_type`, `alert_level`, `supply_mode`; mọi cảnh báo
      vàng (`severity IN ('medium','warning')`) chưa xử lý sinh gợi ý (117 cặp / 30 sản phẩm)
      xếp sau 17 cặp dư → thiếu và không bị `@Limit` cắt; tìm kho dư theo tồn kho > trung
      bình, fallback kho trung tâm (`KHO1`) hoặc `import_required`. Backend thêm schema +
      reason/tags riêng; `AISuggestionsPanel` có badge vàng `Cảnh báo vàng` và fallback
      thông tin; `TransfersPage` để trống kho gửi khi `import_required`. Test API: 134 gợi
      ý = 17 + 117, phủ 30/30 sản phẩm cảnh báo vàng; ép `min_qty=1000000` → 100
      `central_warehouse` + 17 `import_required`; trình duyệt hiện badge amber + prefill
      form đúng; lint 0 error, build PASS (999,06 kB).
- [x] **LỌC THEO CỬA HÀNG CHO KHO HÀNG + ĐƠN HÀNG (16/12/2026)**: gắn `StoreFilter` dùng
      chung vào `InventoryPage` (`id="inventory-store-filter"`, ghi `store_id` vào URL nên
      thống nhất với banner "Đang lọc theo" và nút "Xóa bộ lọc") và `OrdersPage`
      (`id="order-store-filter"`, state riêng, `setPage(1)` khi đổi). Bảng Đơn hàng thêm cột
      **Cửa hàng** (tên + mã từ `order.store`, 8 cột, `min-w-[980px]`); tạo đơn ở chi nhánh
      khác bộ lọc thì tự xoá bộ lọc. Backend + CSDL **không đổi** vì `/inventory` và
      `/orders` đã nhận `store_id` và 2 procedure đã có `@StoreId`. Đo thật: kho 452 → 38 lô
      (CH01); đơn 17.852 → 1.786 (CH01) / 1.785 (CH02); `store_id=abc`/`0` → 422. Trình
      duyệt: 11 lựa chọn, đổi cửa hàng tự về trang 1, console 0 error; lint 0 error,
      build PASS (999,73 kB).
- [x] **CẬP NHẬT TRẠNG THÁI ĐƠN HÀNG + CỘNG TỒN KHO KHI HOÀN THÀNH ĐƠN NHẬP HÀNG (17/12/2026)**:
      modal `DetailModal` trong `OrdersPage` có nút **"Xác nhận hoàn thành"** (xanh) / **"Hủy
      đơn"** (đỏ) cho đơn `pending` (chỉ khi `can_manage_order`); đơn `completed`/`cancelled`
      chỉ còn nút disabled tương ứng; gọi `PUT /orders/{id}/status`, thành công đóng modal +
      tải lại danh sách + Toast xanh, lỗi Toast đỏ. `order_router.py` truyền `UserId` và gọi
      `sp_Alerts_SyncExpiry` best-effort sau khi hoàn thành đơn `purchase`. Migration
      `028-order-complete-purchase.sql` viết lại `sp_Orders_UpdateStatus` (thêm `@UserId`): khi
      `purchase` chuyển `completed` và chưa có giao dịch nhập nào thì MERGE `order_items` vào
      `inventory` (hạn today+30) + ghi `inventory_transactions` (`reference_type='order'`),
      không cộng đôi cho đơn import Excel. Test API: +10/+4 đúng, gọi lại không cộng thêm, đơn
      import giữ nguyên 7, `completed→pending` 409, đơn lạ 404 / status lạ 422 / thiếu token
      401; trình duyệt xác nhận Toast xanh + modal đóng + badge đổi + nút disabled (đơn hoàn
      thành +6/+3 vào kho); đã dọn dữ liệu test; lint 0 error, build PASS (978,41 kB).
- [x] **SỬA NÚT THAO TÁC DRAWER LÔ HẾT HẠN (17/12/2026)**: `SpoilageReportPage.jsx` thêm
      `lotDaysLeft` + `isExpiredLot`; lô hết hạn (`days_left <= 0`, kể cả hết hạn hôm nay)
      ẩn hẳn Khuyến mãi & Điều chuyển, chỉ còn **Kiểm kê** + cảnh báo *"Lô đã hết hạn, không
      thể khuyến mãi hoặc điều chuyển. Vui lòng kiểm kê và tiêu hủy."*; lô `0 < days_left <= 30`
      đủ 3 nút; lô `> 30` chỉ Điều chuyển + Kiểm kê; Kiểm kê vẫn đi `/alerts` hoặc `/inventory`
      theo `isRedRiskLot`. Trình duyệt: *Que doi* hết hạn 30 ngày chỉ còn 1 nút Kiểm kê +
      cảnh báo, lô còn 2 ngày đủ 3 nút, console 0 error; lint 0 error, build PASS (979,32 kB).
- [x] **ĐỔI ẢNH ĐẠI DIỆN (17/12/2026)**: router mới `avatar_router.py` (`POST /avatars/me`,
      `POST /avatars/{user_id}` cho owner/manager, `GET /avatars/file/{filename}`); validate
      extension + magic bytes + 2 MB (đọc chunk → 413); lưu file `backend/static/avatars/`
      (gitignore) và key `upload:<filename>` vào `users.avatar_url` qua `sp_Users_Update`; xoá
      file cũ khi thay. Frontend: `AvatarUploadModal.jsx` (kéo thả, preview, lỗi tiếng Việt),
      Header bấm avatar để mở, `AuthContext.updateUser` cập nhật ngay không F5, Toast xanh.
      Test API 16/16 PASS (400/403/404/413/401 đủ nhánh), trình duyệt xác nhận preview + đổi ảnh
      trên Header + console 0 error; đã dọn dữ liệu test; lint 0 error, build PASS (1.008,79 kB).
- [x] **HỒ SƠ CÁ NHÂN CHO MANAGER/STAFF (17/12/2026)**: trang `/profile` (`ProfilePage.jsx`)
      dạng card chỉ đọc — avatar lớn + họ tên/username/email/vai trò/trạng thái/ngày tạo, 7 quyền
      dạng badge Được phép/Không có (`x/7 quyền`, không công tắc), nút "Đổi ảnh đại diện"
      (AvatarUploadModal) + "Đăng xuất". `OwnerRoute.jsx` chặn `/users` với manager/staff (chuyển
      về `/profile`); owner vẫn dùng `/users` đầy đủ. Sidebar thêm "Hồ sơ cá nhân", giữ "Người
      dùng" owner-only. Không thêm API/sửa backend (`/auth/me` đã đủ trường). Kiểm chứng trình
      duyệt cả 3 vai trò + console 0 error; lint 0 error, build PASS (1.016,78 kB). Cập nhật
      17/12/2026: chỉ render quyền đang bật (màu xanh), ẩn quyền tắt, giữ badge `x/7 quyền`,
      có thông báo khi không có quyền nào.
- [x] **SỬA MODAL ĐỔI ẢNH ĐẠI DIỆN BỊ LỆCH LÊN TRÊN (17/12/2026)**: `Modal.jsx` render qua
      `createPortal` vào `document.body` (thoát containing block của Header có `backdrop-filter`),
      overlay `fixed inset-0 z-50 flex items-center justify-center overflow-y-auto p-4`, modal
      `max-h-[calc(100vh-32px)] overflow-y-auto rounded-xl`; `AvatarUploadModal` dùng
      `size="avatar"` (`max-w-[480px]`). Logic upload không đổi. Kiểm chứng 1366×768 và
      1920×1080 (iframe) + stress nội dung 1600 px: căn giữa, tiêu đề/vùng kéo thả/2 nút hiển
      thị đủ, cuộn trong hộp, Escape đóng, console 0 error; lint 0 error, build PASS.
- [x] **ĐỔI NHÃN THẺ KPI CẢNH BÁO TRÊN DASHBOARD (20/12/2026)**: `DashboardPage.jsx` đổi
      "Cảnh báo chưa đọc" → **"Tổng cảnh báo"**, giá trị lấy `alertSummary.total` (tổng cảnh
      báo từ `/dashboard/alerts-summary`) thay cho `overview.total_alerts_unread`; dòng phụ
      vẫn `${critical_unread} cảnh báo nghiêm trọng`. Không sửa backend/CSDL; 3 thẻ KPI khác
      giữ nguyên. Kiểm chứng trình duyệt: 899 / 578 cảnh báo nghiêm trọng, console 0 error;
      API `store_id=1` → 117 / 63; lint 0 error, build PASS (1.017,16 kB).
- [x] **CHATBOT LỌC THEO TỪNG CỬA HÀNG (21/12/2026)**: `chat_router.py` thêm
      `STORE_IDENTIFY_KEYWORDS` (tên 10 cửa hàng, mã, `Q3`…), `_store_rows` cache 300s,
      refactor `_detect_store` (bỏ dấu, `Q.3`→`Q3`→`quan 3`, bỏ ứng viên số) và thêm
      **`_extract_store_id(question, db=None)`** dùng trong `_build_context`; từ khoá mới
      `"top 5"` / `"bán ế"` / `"mùa hè"` / `"cận hạn"`; `pure_catalog` không đè câu hỏi khối
      khác; prompt quy tắc 1/2/16. Test 5 câu bắt buộc + 2 câu mẫu + 7 câu phụ qua API owner
      đều khớp SP theo `store_id` (Q.3→1, Bình Thạnh→2, Thủ Đức→3, Hai Ba Trưng→5, Món Ăn
      1→6, KHO1→9, Đà Nẵng→10; câu "lấy đại 1 cửa hàng" → None/toàn hệ thống). Không đổi
      frontend/DB/procedure. `py_compile` OK, `npm run build` PASS (1.017,16 kB).
- [ ] T2: README con cho từng thư mục
- [ ] Tích hợp AI Model


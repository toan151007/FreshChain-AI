## 3.4. Thiết kế cơ sở dữ liệu

### 3.4.1. Mô hình thực thể kết hợp

Mô hình thực thể kết hợp gồm mười một thực thể. Trung tâm là thực thể sản phẩm và cửa hàng, hai thực thể này kết hợp với nhau tạo ra ba thực thể giao dịch: tồn kho, giao dịch kho và dự báo. Đơn hàng là thực thể đầu phiếu, có quan hệ một nhiều với dòng hàng. Cảnh báo là thực thể phái sinh, tham chiếu đến cửa hàng và sản phẩm. Yêu cầu điều chuyển là thực thể quy trình, tham chiếu đến hai cửa hàng, một sản phẩm và năm người dùng ở các vai trò khác nhau.

Các quan hệ chính như sau. Một nhóm hàng có nhiều sản phẩm, mỗi sản phẩm thuộc đúng một nhóm. Một nhóm hàng có thể có nhóm cha, tạo thành cây phân cấp. Một cửa hàng có nhiều dòng tồn kho, nhiều đơn hàng, nhiều dự báo. Một sản phẩm có nhiều dòng tồn kho, nhiều dòng hàng, nhiều dự báo. Một đơn hàng có nhiều dòng hàng, mỗi dòng hàng ứng với một sản phẩm và là duy nhất trong đơn. Một yêu cầu điều chuyển có một sản phẩm, hai cửa hàng và tối đa năm người dùng tham gia.

Khóa chính của mọi bảng là cột số tự tăng kiểu IDENTITY, trừ bảng không cần khóa riêng. Cách dùng khóa đơn tự tăng giúp tránh phụ thuộc vào dữ liệu nghiệp vụ và giúp cập nhật dễ dàng. Các mã nghiệp vụ như mã sản phẩm, mã đơn, mã điều chuyển vẫn tồn tại nhưng được đặt trong unique index, không dùng làm khóa chính.

> [Hình 3.10] Sơ đồ ERD của hệ thống với 11 thực thể và các quan hệ

### 3.4.2. Từ điển dữ liệu bảng Người dùng

Bảng người dùng lưu tài khoản đăng nhập và bảy cờ quyền. Cột avatar lưu khóa ảnh đại diện, không lưu đường dẫn build, để tránh hỏng khi build lại làm thay đổi tên tệp.

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | user_id | INT IDENTITY | PK | Mã người dùng |
| 2 | username | NVARCHAR(50) | UNIQUE, NOT NULL | Tên đăng nhập |
| 3 | email | NVARCHAR(150) | UNIQUE có lọc NULL | Email nhận thông báo |
| 4 | password_hash | NVARCHAR(255) | NOT NULL | Mật khẩu đã băm bcrypt |
| 5 | full_name | NVARCHAR(150) | NOT NULL | Họ tên hiển thị |
| 6 | role | VARCHAR(20) | CHECK owner manager staff | Vai trò |
| 7 | store_id | INT | FK tới cửa hàng, NULL | Cửa hàng phụ trách |
| 8 | is_active | BIT | DEFAULT 1 | Đang hoạt động |
| 9 | avatar_url | NVARCHAR(500) | NULL | Khóa ảnh đại diện |
| 10 | can_edit_product | BIT | DEFAULT theo vai trò | Quyền sửa sản phẩm |
| 11 | can_delete_product | BIT | DEFAULT theo vai trò | Quyền xóa sản phẩm |
| 12 | can_view_report | BIT | DEFAULT theo vai trò | Quyền xem báo cáo |
| 13 | can_manage_inventory | BIT | DEFAULT theo vai trò | Quyền quản lý kho |
| 14 | can_manage_order | BIT | DEFAULT theo vai trò | Quyền quản lý đơn |
| 15 | can_manage_transfer | BIT | DEFAULT theo vai trò | Quyền điều chuyển |
| 16 | can_manage_user | BIT | DEFAULT theo vai trò | Quyền quản lý người dùng |
| 17 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm tạo |
| 18 | updated_at | DATETIME2 | DEFAULT GETDATE | Thời điểm cập nhật |

Bảng 3.9. Từ điển dữ liệu bảng users

### 3.4.3. Từ điển dữ liệu bảng Cửa hàng và Nhóm hàng

Bảng cửa hàng lưu thông tin điểm bán. Bảng nhóm hàng lưu phân loại sản phẩm và hỗ trợ phân cấp tự tham chiếu.

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | store_id | INT IDENTITY | PK | Mã cửa hàng |
| 2 | store_code | NVARCHAR(20) | UNIQUE | Mã viết tắt |
| 3 | store_name | NVARCHAR(200) | NOT NULL | Tên cửa hàng |
| 4 | address | NVARCHAR(MAX) | NULL | Địa chỉ |
| 5 | phone | NVARCHAR(20) | NULL | Điện thoại |
| 6 | store_type | VARCHAR(20) | CHECK | Loại cửa hàng |
| 7 | opening_date | DATE | NULL | Ngày khai trương |
| 8 | is_active | BIT | DEFAULT 1 | Đang hoạt động |
| 9 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm tạo |
| 10 | updated_at | DATETIME2 | DEFAULT GETDATE | Thời điểm cập nhật |

Bảng 3.10. Từ điển dữ liệu bảng stores

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | category_id | INT IDENTITY | PK | Mã nhóm hàng |
| 2 | category_name | NVARCHAR(150) | NOT NULL | Tên nhóm |
| 3 | description | NVARCHAR(MAX) | NULL | Mô tả |
| 4 | parent_category_id | INT | FK tự tham chiếu, NULL | Nhóm cha |
| 5 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm tạo |
| 6 | updated_at | DATETIME2 | DEFAULT GETDATE | Thời điểm cập nhật |

Bảng 3.11. Từ điển dữ liệu bảng categories

### 3.4.4. Từ điển dữ liệu bảng Sản phẩm

Bảng sản phẩm là bảng quan trọng nhất về mặt nghiệp vụ. Cột shelf_life_days quyết định hạn sử dụng mặc định khi nhập lô mới. Cột min_stock và max_stock dùng cho cảnh báo và đề xuất nhập. Cột reorder_point là ngưỡng đặt hàng lại.

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | product_id | INT IDENTITY | PK | Mã sản phẩm |
| 2 | product_code | NVARCHAR(50) | UNIQUE | Mã sản phẩm |
| 3 | product_name | NVARCHAR(255) | NOT NULL | Tên sản phẩm |
| 4 | category_id | INT | FK tới nhóm hàng | Nhóm hàng |
| 5 | unit | NVARCHAR(20) | NOT NULL | Đơn vị tính gốc |
| 6 | unit_cost | DECIMAL(15,2) | CHECK không âm | Giá vốn |
| 7 | selling_price | DECIMAL(15,2) | CHECK không âm | Giá bán |
| 8 | shelf_life_days | INT | CHECK dương | Số ngày sử dụng |
| 9 | min_stock | DECIMAL(15,3) | CHECK không âm | Tồn tối thiểu |
| 10 | max_stock | DECIMAL(15,3) | NULL | Tồn tối đa |
| 11 | is_perishable | BIT | DEFAULT 0 | Hàng dễ hỏng |
| 12 | reorder_point | DECIMAL(15,3) | NULL | Ngưỡng đặt lại |
| 13 | supplier | NVARCHAR(200) | NULL | Nhà cung cấp |
| 14 | is_active | BIT | DEFAULT 1 | Đang kinh doanh |
| 15 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm tạo |
| 16 | updated_at | DATETIME2 | DEFAULT GETDATE | Thời điểm cập nhật |

Bảng 3.12. Từ điển dữ liệu bảng products

### 3.4.5. Từ điển dữ liệu bảng Tồn kho

Bảng tồn kho là nơi hiện thực nguyên tắc FEFO. Mỗi dòng là một lô, xác định bởi cửa hàng, sản phẩm và ngày hết hạn. Ràng buộc duy nhất phải là filtered unique index vì ngày hết hạn có thể NULL với hàng không có hạn.

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | inventory_id | BIGINT IDENTITY | PK | Mã dòng tồn kho |
| 2 | store_id | INT | FK tới cửa hàng | Cửa hàng |
| 3 | product_id | INT | FK tới sản phẩm | Sản phẩm |
| 4 | expiry_date | DATE | NULL, unique có lọc | Ngày hết hạn |
| 5 | quantity | DECIMAL(15,3) | CHECK không âm | Số lượng còn lại |
| 6 | received_date | DATE | NOT NULL | Ngày nhận lô |
| 7 | batch_code | NVARCHAR(50) | NULL | Mã lô nhà cung cấp |
| 8 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm tạo |
| 9 | updated_at | DATETIME2 | DEFAULT GETDATE | Thời điểm cập nhật |

Bảng 3.13. Từ điển dữ liệu bảng inventory

### 3.4.6. Từ điển dữ liệu bảng Giao dịch kho

Bảng giao dịch kho lưu lịch sử mọi thay đổi số lượng. Cột reference_type và reference_id liên kết giao dịch với chứng từ gốc, ví dụ đơn hàng hoặc yêu cầu điều chuyển.

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | transaction_id | BIGINT IDENTITY | PK | Mã giao dịch |
| 2 | store_id | INT | FK tới cửa hàng | Cửa hàng |
| 3 | product_id | INT | FK tới sản phẩm | Sản phẩm |
| 4 | expiry_date | DATE | NULL | Hạn của lô liên quan |
| 5 | transaction_type | VARCHAR(20) | CHECK | Loại giao dịch |
| 6 | quantity | DECIMAL(15,3) | CHECK khác 0 | Số lượng thay đổi |
| 7 | unit_cost | DECIMAL(15,2) | NULL | Giá vốn tại thời điểm |
| 8 | reference_type | VARCHAR(30) | NULL | Loại chứng từ |
| 9 | reference_id | BIGINT | NULL | Mã chứng từ |
| 10 | transaction_date | DATETIME2 | NOT NULL | Thời điểm phát sinh |
| 11 | user_id | INT | FK tới người dùng, NULL | Người thực hiện |
| 12 | note | NVARCHAR(MAX) | NULL | Ghi chú |
| 13 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm ghi nhận |

Bảng 3.14. Từ điển dữ liệu bảng inventory_transactions

### 3.4.7. Từ điển dữ liệu bảng Đơn hàng và Dòng hàng

Bảng đơn hàng lưu đầu phiếu, bảng dòng hàng lưu chi tiết. Cột line_total trong bảng dòng hàng là cột sinh tự động, không được gán giá trị khi ghi.

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | order_id | BIGINT IDENTITY | PK | Mã đơn |
| 2 | order_code | NVARCHAR(50) | UNIQUE | Mã đơn nghiệp vụ |
| 3 | store_id | INT | FK tới cửa hàng | Cửa hàng bán |
| 4 | order_type | VARCHAR(20) | CHECK sale purchase return | Loại đơn |
| 5 | order_date | DATETIME2 | NOT NULL | Ngày bán |
| 6 | total_amount | DECIMAL(18,2) | DEFAULT 0 | Tổng tiền |
| 7 | total_quantity | DECIMAL(15,3) | DEFAULT 0 | Tổng số lượng |
| 8 | status | VARCHAR(20) | CHECK | Trạng thái |
| 9 | payment_method | VARCHAR(30) | NULL | Phương thức thanh toán |
| 10 | customer_name | NVARCHAR(150) | NULL | Tên khách |
| 11 | user_id | INT | FK tới người dùng, NULL | Người tạo |
| 12 | note | NVARCHAR(MAX) | NULL | Ghi chú |
| 13 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm tạo |
| 14 | updated_at | DATETIME2 | DEFAULT GETDATE | Thời điểm cập nhật |

Bảng 3.15. Từ điển dữ liệu bảng orders

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | order_item_id | BIGINT IDENTITY | PK | Mã dòng hàng |
| 2 | order_id | BIGINT | FK tới đơn hàng | Đơn chứa dòng |
| 3 | product_id | INT | FK tới sản phẩm | Sản phẩm |
| 4 | quantity | DECIMAL(15,3) | CHECK dương | Số lượng |
| 5 | unit_price | DECIMAL(15,2) | CHECK không âm | Đơn giá bán |
| 6 | unit_cost | DECIMAL(15,2) | NULL | Giá vốn |
| 7 | discount_percent | DECIMAL(5,2) | CHECK từ 0 đến 100 | Phần trăm giảm |
| 8 | line_total | DECIMAL(18,2) | Computed | Thành tiền tự tính |
| 9 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm tạo |

Bảng 3.16. Từ điển dữ liệu bảng order_items

Cột line_total được định nghĩa là cột sinh với công thức: quantity nhân unit_price nhân (1 trừ discount_percent chia 100), làm tròn hai chữ số. Vì là cột sinh, mọi lệnh INSERT hoặc UPDATE không được đưa cột này vào danh sách gán. Nếu đưa vào, SQL Server báo lỗi. Đây là chi tiết đã gây lỗi trong quá trình phát triển và được ghi lại trong tài liệu.

### 3.4.8. Từ điển dữ liệu bảng Dự báo

Bảng dự báo lưu kết quả của mô hình. Mỗi dòng là một ngày dự báo cho một cặp sản phẩm – cửa hàng, kèm khoảng tin cậy và các chỉ số sai số của mô hình đã sinh ra dòng đó.

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | forecast_id | BIGINT IDENTITY | PK | Mã dự báo |
| 2 | store_id | INT | FK tới cửa hàng | Cửa hàng |
| 3 | product_id | INT | FK tới sản phẩm | Sản phẩm |
| 4 | model_name | VARCHAR(50) | NOT NULL | Tên mô hình |
| 5 | forecast_date | DATE | NOT NULL | Ngày được dự báo |
| 6 | horizon_days | INT | NOT NULL | Khoảng dự báo |
| 7 | predicted_quantity | DECIMAL(15,3) | CHECK không âm | Số lượng dự báo |
| 8 | lower_bound | DECIMAL(15,3) | NULL | Cận dưới |
| 9 | upper_bound | DECIMAL(15,3) | NULL | Cận trên |
| 10 | recommended_import_qty | DECIMAL(15,3) | NULL | Đề xuất nhập |
| 11 | rmse | DECIMAL(12,4) | NULL | RMSE của mô hình |
| 12 | mae | DECIMAL(12,4) | NULL | MAE của mô hình |
| 13 | mape | DECIMAL(12,4) | NULL | MAPE của mô hình |
| 14 | trained_at | DATETIME2 | NOT NULL | Thời điểm huấn luyện |
| 15 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm ghi |

Bảng 3.17. Từ điển dữ liệu bảng forecasts

### 3.4.9. Từ điển dữ liệu bảng Cảnh báo

Bảng cảnh báo lưu ba loại cảnh báo. Ràng buộc kiểm tra bảo đảm trạng thái đã giải quyết và thời điểm giải quyết luôn đi cùng nhau.

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | alert_id | BIGINT IDENTITY | PK | Mã cảnh báo |
| 2 | store_id | INT | FK tới cửa hàng, NULL | Cửa hàng liên quan |
| 3 | product_id | INT | FK tới sản phẩm, NULL | Sản phẩm liên quan |
| 4 | alert_type | VARCHAR(30) | CHECK ba loại | Loại cảnh báo |
| 5 | severity | VARCHAR(10) | CHECK low medium high | Mức độ |
| 6 | title | NVARCHAR(255) | NOT NULL | Tiêu đề |
| 7 | message | NVARCHAR(MAX) | NULL | Nội dung |
| 8 | expiry_date | DATE | NULL | Hạn của lô |
| 9 | current_stock | DECIMAL(15,3) | NULL | Tồn tại thời điểm |
| 10 | threshold_value | DECIMAL(15,3) | NULL | Ngưỡng so sánh |
| 11 | is_read | BIT | DEFAULT 0 | Đã đọc |
| 12 | is_resolved | BIT | DEFAULT 0 | Đã xử lý |
| 13 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm tạo |
| 14 | resolved_at | DATETIME2 | NULL | Thời điểm xử lý |

Bảng 3.18. Từ điển dữ liệu bảng alerts

### 3.4.10. Từ điển dữ liệu bảng Yêu cầu điều chuyển

Bảng yêu cầu điều chuyển là bảng nhiều cột nhất vì phải lưu dấu vết của năm bước. Mỗi bước có hai cột: người thực hiện và thời điểm. Cách lưu này cho phép dựng lại toàn bộ tiến trình mà không cần bảng lịch sử riêng.

| STT | Thuộc tính | Kiểu dữ liệu | Ràng buộc | Mô tả |
|-----|------------|--------------|-----------|-------|
| 1 | transfer_id | INT IDENTITY | PK | Mã yêu cầu |
| 2 | transfer_code | NVARCHAR(30) | UNIQUE | Mã nghiệp vụ |
| 3 | from_store_id | INT | FK tới cửa hàng | Nơi gửi |
| 4 | to_store_id | INT | FK tới cửa hàng | Nơi nhận |
| 5 | product_id | INT | FK tới sản phẩm | Sản phẩm |
| 6 | quantity | DECIMAL(15,3) | CHECK dương | Số lượng |
| 7 | expiry_date | DATE | NULL | Hạn mong muốn |
| 8 | status | VARCHAR(20) | CHECK sáu trạng thái | Trạng thái |
| 9 | priority | VARCHAR(10) | CHECK bốn mức | Mức ưu tiên |
| 10 | reason | NVARCHAR(MAX) | NULL | Lý do đề xuất |
| 11 | note | NVARCHAR(MAX) | NULL | Ghi chú xử lý |
| 12 | requested_by | INT | FK tới người dùng | Người đề xuất |
| 13 | requested_at | DATETIME2 | NOT NULL | Thời điểm đề xuất |
| 14 | approved_by | INT | FK tới người dùng, NULL | Người duyệt |
| 15 | approved_at | DATETIME2 | NULL | Thời điểm duyệt |
| 16 | rejected_by | INT | FK tới người dùng, NULL | Người từ chối |
| 17 | rejected_at | DATETIME2 | NULL | Thời điểm từ chối |
| 18 | shipped_by | INT | FK tới người dùng, NULL | Người giao |
| 19 | shipped_at | DATETIME2 | NULL | Thời điểm giao |
| 20 | received_by | INT | FK tới người dùng, NULL | Người nhận |
| 21 | completed_at | DATETIME2 | NULL | Thời điểm hoàn tất |
| 22 | created_at | DATETIME2 | DEFAULT GETDATE | Thời điểm tạo |
| 23 | updated_at | DATETIME2 | DEFAULT GETDATE | Thời điểm cập nhật |

Bảng 3.19. Từ điển dữ liệu bảng transfer_requests

Năm khóa ngoại của bảng này đều trỏ đến bảng người dùng và đều đặt chế độ NO ACTION. Nếu đặt CASCADE cho cả năm, SQL Server báo lỗi 1785 vì có nhiều đường cascade dẫn đến cùng một bảng. Đây là ràng buộc kỹ thuật đã gặp và được xử lý bằng cách để procedure kiểm tra tham chiếu trước khi xóa người dùng.

### 3.4.11. Chuẩn hóa dữ liệu

Lược đồ đạt chuẩn một (1NF) vì mọi cột đều chứa giá trị nguyên tử, không có cột chứa danh sách. Các trường nhiều giá trị như danh sách ngày lễ không nằm trong bảng nghiệp vụ mà nằm trong tệp cấu hình của mô hình. Lược đồ đạt chuẩn hai (2NF) vì mọi bảng dùng khóa đơn tự tăng, không có khóa ghép, nên không thể có phụ thuộc một phần. Lược đồ đạt chuẩn ba (3NF) vì các thuộc tính không khóa chỉ phụ thuộc vào khóa chính, không phụ thuộc vào nhau. Ví dụ, tên nhóm hàng nằm ở bảng nhóm hàng, không lặp trong bảng sản phẩm; tên cửa hàng nằm ở bảng cửa hàng, không lặp trong bảng đơn hàng.

Có một chỗ cố ý vi phạm chuẩn ba để tăng hiệu năng: cột total_amount và total_quantity trong bảng đơn hàng có thể tính lại từ bảng dòng hàng. Việc lưu sẵn hai cột này giúp tránh phải join và tổng hợp mỗi lần hiển thị danh sách đơn. Đổi lại, hệ thống phải cập nhật hai cột này mỗi khi thêm, sửa hoặc xóa dòng hàng. Việc cập nhật được thực hiện trong cùng procedure để bảo đảm nhất quán. Đây là ví dụ điển hình của đánh đổi giữa chuẩn hóa và hiệu năng, và quyết định được ghi rõ để người đọc biết đó là chủ ý.

### 3.4.12. Ràng buộc toàn vẹn và chỉ mục

Ràng buộc thực thể được bảo đảm bằng khóa chính trên mọi bảng. Ràng buộc tham chiếu được bảo đảm bằng mười sáu khóa ngoại, với chế độ NO ACTION cho các bảng có nhiều đường tham chiếu. Ràng buộc miền giá trị được bảo đảm bằng CHECK cho các cột trạng thái, loại đơn, mức ưu tiên và phần trăm giảm. Ràng buộc ngữ nghĩa được bảo đảm bằng procedure, ví dụ không cho xóa nhóm hàng đang có sản phẩm, không cho hoàn tất điều chuyển khi kho nguồn không đủ.

Chỉ mục được đặt trên các cột thường xuyên lọc và join. Bảng dòng hàng có chỉ mục trên order_id và product_id. Bảng tồn kho có chỉ mục trên store_id, product_id và expiry_date. Bảng dự báo có chỉ mục trên store_id, product_id và forecast_date. Bảng giao dịch kho có chỉ mục trên store_id, product_id và transaction_date. Bảng đơn hàng có chỉ mục trên store_id và order_date. Các chỉ mục này giúp các truy vấn báo cáo chạy trong thời gian chấp nhận được với gần 900.000 dòng.

Một chỉ mục đặc biệt là unique index có điều kiện trên bảng tồn kho, gồm ba cột store_id, product_id và expiry_date, với điều kiện expiry_date khác NULL. Lý do là SQL Server coi nhiều giá trị NULL là trùng nhau, nên nếu không có điều kiện, chỉ có một lô không hạn cho mỗi cặp sản phẩm – cửa hàng. Điều kiện lọc cho phép nhiều lô không hạn cùng tồn tại. Cách xử lý tương tự được áp dụng cho cột email của bảng người dùng.

### 3.4.13. View và công thức dùng chung

Hệ thống có năm view. View v_daily_sales tổng hợp doanh số theo ngày, cửa hàng và sản phẩm, là đầu vào cho mô hình dự báo. View v_expiring_inventory lọc các lô sắp hết hạn trong ba mươi ngày. View v_low_stock lọc các cặp sản phẩm – cửa hàng có tồn dưới mức tối thiểu. View v_product_stock_summary tổng hợp tồn kho theo sản phẩm và cửa hàng. View v_spoilage_risk là view quan trọng nhất, chứa toàn bộ công thức tính rủi ro hao hụt cho từng lô.

Việc đặt công thức rủi ro trong một view có ba lợi ích. Thứ nhất, hai procedure báo cáo cùng đọc một nguồn nên không thể lệch nhau. Thứ hai, khi cần sửa công thức, chỉ sửa một chỗ. Thứ ba, người đọc có thể kiểm tra công thức bằng cách truy vấn view trực tiếp, không cần đọc mã procedure. Đây là áp dụng nguyên tắc một nguồn sự thật cho logic nghiệp vụ.

## 3.5. Thiết kế API

### 3.5.1. Quy ước chung

Mọi endpoint có tiền tố /api/v1/. Định dạng dữ liệu là JSON, trừ các endpoint xuất tệp trả về nhị phân với header Content-Disposition. Phương thức HTTP được dùng đúng ngữ nghĩa: GET để đọc, POST để tạo, PUT để cập nhật toàn phần hoặc cập nhật trạng thái, DELETE để xóa. Mã trạng thái tuân theo chuẩn: 200 cho thành công, 201 cho tạo mới, 204 cho xóa thành công, 400 cho yêu cầu sai, 401 cho chưa xác thực, 403 cho không đủ quyền, 404 cho không tìm thấy, 409 cho xung đột, 422 cho dữ liệu không hợp lệ.

Phân trang dùng hai tham số page và page_size, trả về tổng số bản ghi để giao diện tính số trang. Lọc dùng query param, không dùng body, để có thể đặt link trực tiếp. Sắp xếp mặc định theo cột thời gian giảm dần, trừ khi có tham số sort.

Lỗi trả về có cấu trúc thống nhất gồm trường detail chứa thông báo tiếng Việt. Với lỗi nghiệp vụ, thông báo được lấy từ bảng ánh xạ mã lỗi, không lấy nguyên văn lỗi SQL. Cách làm này tránh lộ tên bảng, tên cột và câu lệnh, đồng thời bảo đảm người dùng đọc hiểu được.

### 3.5.2. Danh sách endpoint theo nhóm

Bảng dưới đây liệt kê các endpoint chính. Tổng số endpoint đọc và ghi là hơn một trăm, trong đó khoảng bốn mươi endpoint ghi được bảo vệ bởi kiểm tra quyền.

| Nhóm | Endpoint tiêu biểu | Quyền |
|------|--------------------|-------|
| Xác thực | POST /auth/login, POST /auth/refresh, GET /auth/me, POST /auth/logout | Công khai hoặc đã đăng nhập |
| Sản phẩm | GET và POST /products, PUT và DELETE /products/{id} | can_edit_product, can_delete_product |
| Nhóm hàng | GET và POST /categories, PUT và DELETE /categories/{id} | can_edit_product, can_delete_product |
| Cửa hàng | GET và POST /stores, PUT và DELETE /stores/{id} | can_edit_product, can_delete_product |
| Kho hàng | GET /inventory, POST /inventory, PUT /inventory/{id} | can_manage_inventory |
| Đơn hàng | GET /orders, POST /orders, PUT /orders/{id}/status | can_manage_order |
| Dòng hàng | GET /orders/{id}/items, POST /order-items | can_manage_order |
| Nhập tệp | POST /import/orders, POST /import/inventory, GET /import/templates | can_edit_product |
| Cảnh báo | GET /alerts, GET /alerts/unread, PUT /alerts/{id}/read | Đã đăng nhập |
| Dự báo | GET /forecasts/latest, GET /forecasts/seasonal | Đã đăng nhập |
| Điều chuyển | GET /transfers, POST /transfers, PUT /transfers/{id}/approve | can_manage_transfer |
| Gợi ý | GET /transfers/suggestions | can_manage_transfer |
| Báo cáo | GET /reports/spoilage, GET /reports/top-selling | can_view_report |
| Xuất tệp | GET /reports/spoilage/export?format=xlsx | can_view_report |
| Người dùng | GET và POST /users, PUT /users/{id}/permissions | Chỉ owner |
| Chatbot | POST /chat | Đã đăng nhập |

Bảng 3.20. Danh sách endpoint chính theo nhóm chức năng

### 3.5.3. Thứ tự khai báo route

Một chi tiết kỹ thuật quan trọng là thứ tự khai báo route trong FastAPI. FastAPI khớp route theo thứ tự khai báo, nên route có tham số phải đặt sau route cố định. Ví dụ, route /transfers/summary phải khai báo trước route /transfers/{transfer_id}. Nếu đảo, FastAPI cố phân tích chuỗi "summary" thành số nguyên và trả lỗi 422. Lỗi này đã gặp với ba route: /alerts/unread, /forecasts/latest và /transfers/suggestions. Cả ba đều được đưa lên trước route có tham số.

### 3.5.4. Xác thực và phân quyền

Xác thực dùng header Authorization với giá trị Bearer token. Dependency lấy token, giải mã, kiểm tra claim type là access, kiểm tra hạn, sau đó trả về đối tượng người dùng. Nếu token không hợp lệ, trả 401. Nếu token hợp lệ nhưng người dùng đã bị khoá, trả 403.

Phân quyền có hai dependency. Dependency thứ nhất kiểm tra vai trò, dùng cho các router chỉ dành cho chủ sở hữu. Dependency thứ hai kiểm tra một cờ quyền cụ thể, dùng cho từng endpoint ghi. Cờ quyền được đọc lại từ CSDL mỗi request, nên thay đổi quyền có hiệu lực ngay. Cách làm này tốn một truy vấn nhỏ mỗi request nhưng bảo đảm tính đúng đắn, phù hợp với hệ thống có ít người dùng.

## 3.6. Thiết kế thuật toán và dịch vụ

### 3.6.1. Công thức rủi ro hao hụt

Công thức được xây dựng theo bốn bước. Bước một, xác định tốc độ bán hằng ngày của cặp sản phẩm – cửa hàng. Nguồn ưu tiên là dự báo Prophet: lấy tổng số lượng dự báo chia cho số ngày dự báo. Nếu chưa có dự báo, lấy trung bình số lượng bán trong ba mươi ngày quanh ngày bán cuối cùng. Việc neo vào ngày bán cuối cùng thay vì ngày hiện tại là quan trọng, vì dữ liệu có thể cũ và nếu neo vào hôm nay thì tốc độ bán sẽ về không.

Bước hai, tính số ngày còn lại của lô: days_left bằng ngày hết hạn trừ ngày hiện tại. Nếu âm, lô đã hết hạn. Bước ba, tính số lượng có thể bán: sellable_qty bằng giá trị nhỏ hơn giữa số lượng hiện có và tích của tốc độ bán với số ngày còn lại. Số lượng không bán được là unsold_qty bằng số lượng trừ sellable_qty. Nếu lô đã hết hạn, toàn bộ số lượng là không bán được.

Bước bốn, tính giá trị thất thoát và điểm rủi ro. Giá trị thất thoát bằng unsold_qty nhân giá vốn. Điểm rủi ro bằng 100 nhân với tổng của hai thành phần: 0,7 nhân tỷ lệ không bán được và 0,3 nhân tỷ lệ khẩn cấp. Tỷ lệ khẩn cấp bằng 1 trừ tỷ số giữa số ngày còn lại và 30, chỉ tính khi số ngày còn lại nhỏ hơn 30. Lô đã hết hạn luôn nhận 100 điểm. Ngưỡng phân loại là từ 70 điểm trở lên là nguy cơ cao, từ 40 đến dưới 70 là cảnh báo, dưới 40 là an toàn.

Cách đặt trọng số 0,7 và 0,3 phản ánh mức độ quan trọng tương đối. Tỷ lệ không bán được quan trọng hơn vì nó trực tiếp quyết định thiệt hại. Tỷ lệ khẩn cấp quan trọng thứ hai vì nó quyết định thời gian còn lại để hành động. Nếu chỉ dùng tỷ lệ không bán được, một lô còn ba mươi ngày nhưng bán rất chậm sẽ có điểm cao ngang một lô còn một ngày, trong khi mức độ cấp bách khác nhau. Nếu chỉ dùng tỷ lệ khẩn cấp, một lô sắp hết hạn nhưng số lượng rất ít sẽ được ưu tiên hơn lô sắp hết hạn với số lượng lớn. Kết hợp hai thành phần cho kết quả cân bằng hơn.

### 3.6.2. Procedure gợi ý điều chuyển

Procedure gợi ý nhận bốn tham số: số ngày mục tiêu, tên mô hình, số dòng tối đa và mã sản phẩm tùy chọn. Procedure thực hiện theo các bước: tính nhu cầu dự báo cho từng cặp, tính tồn kho hiện tại, tính số ngày phủ, tách danh sách dư và thiếu, ghép theo hạng, tính khoảng cách, xếp hạng ưu tiên và trả về.

Kết quả trả về gồm mã cửa hàng gửi, mã cửa hàng nhận, tên sản phẩm, số lượng đề xuất, số ngày phủ hiện tại, số ngày phủ sau khi chuyển, mức khẩn cấp và khoảng cách. Router Python dùng các trường này để sinh lý do bằng tiếng Việt và nhãn mức khẩn cấp. Việc sinh lý do ở Python thay vì SQL là để giữ tệp SQL thuần ASCII và để dễ sửa câu chữ mà không cần chạy lại migration.

### 3.6.3. Đơn vị tính thông minh

Dữ liệu gốc dùng đơn vị tính chung là "unit", không phù hợp để hiển thị. Ví dụ, nói "123 unit nước ngọt" không tự nhiên bằng "123 lon nước ngọt". Hệ thống giải quyết bằng một hàm ánh xạ ở router Python, không thay đổi cấu trúc bảng. Quy tắc ánh xạ như sau: sản phẩm có dung tích 330 ml là lon; nước uống các loại khác là chai; thịt bò, thịt heo là kg; sữa chua và kem thuộc nhóm Dairy là hộp; bánh, kẹo, mì là gói; còn lại lấy đơn vị gốc và chuẩn hóa một số giá trị như hop thành hộp, goi thành gói, tube thành tuýp.

Hàm ánh xạ được đặt ở một nơi duy nhất để mọi màn hình dùng chung. Nếu đặt rải rác, cùng một sản phẩm có thể hiển thị "lon" ở trang điều chuyển và "unit" ở trang báo cáo, gây khó hiểu. Đây là ví dụ nhỏ nhưng thể hiện nguyên tắc một nguồn sự thật.

### 3.6.4. Kế thừa quyền theo vai trò

Thiết kế ban đầu gán quyền cho từng tài khoản. Cách này linh hoạt nhưng gây ra vấn đề thực tế: hai nhân viên cùng vai trò có thể có quyền khác nhau do lịch sử tạo tài khoản, dẫn đến khó giải thích và khó hỗ trợ. Thiết kế mới coi quyền thuộc về vai trò. Khi quản lý lưu thay đổi quyền cho một tài khoản, procedure cập nhật dòng đích và sau đó cập nhật mọi tài khoản đang hoạt động cùng vai trò.

Có ba ngoại lệ. Thứ nhất, vai trò chủ sở hữu không kế thừa, để tránh hai chủ sở hữu ghi đè nhau. Thứ hai, tài khoản bị khoá không nhận lan truyền, nhưng sẽ đồng bộ ở lần lưu tiếp theo của vai trò đó sau khi mở khoá. Thứ ba, khi tạo tài khoản mới, procedure lấy bộ quyền đang dùng của vai trò thay vì dùng bộ mặc định cứng, nhờ vậy tài khoản mới không có bộ quyền khác với đồng nghiệp.

### 3.6.5. Cache dự báo mùa vụ

Procedure dự báo mùa vụ tính chỉ số cho 50 sản phẩm và 4 mùa, phải quét toàn bộ dữ liệu bán hàng nhiều năm. Thời gian chạy đo được khoảng ba giây. Nếu gọi trực tiếp mỗi lần mở tab, trải nghiệm sẽ kém, đặc biệt khi tab tự làm mới mỗi năm phút. Hệ thống dùng cache trong bộ nhớ với thời gian sống 300 giây, đúng bằng chu kỳ làm mới. Lần đầu mất 3.086 mili giây, các lần sau mất 45 mili giây.

Cache được đặt ở tầng dịch vụ, không đặt ở tầng router, để có thể tái sử dụng nếu sau này có thêm endpoint khác cần cùng dữ liệu. Cache bị xóa khi khởi động lại máy chủ. Với một tiến trình duy nhất, cách làm này đủ tốt. Nếu triển khai nhiều tiến trình, cần chuyển sang cache chia sẻ như Redis.

## 3.7. Thiết kế giao diện

### 3.7.1. Nguyên tắc thiết kế

Giao diện được thiết kế theo bốn nguyên tắc. Nguyên tắc thứ nhất là màu sắc có chủ đích: màu chủ đạo là xanh dương của Trường Đại học Lạc Hồng, cụ thể là mã 2a5aaa cho màu chính và 3b7bdb cho màu nhấn. Màu đỏ chỉ dùng cho cảnh báo nguy hiểm và lỗi, màu vàng cho cảnh báo trung bình, màu xanh lá cho trạng thái an toàn.

Nguyên tắc thứ hai là phân cấp thông tin rõ ràng. Mỗi trang có một tiêu đề, một dòng mô tả ngắn, khu vực lọc và khu vực nội dung. Các hành động chính đặt ở góc trên bên phải, các hành động phụ đặt trong menu hoặc trong dòng. Cách bố trí này giúp người dùng mới tìm được chức năng mà không cần hướng dẫn dài.

Nguyên tắc thứ ba là phản hồi tức thời. Mọi hành động ghi đều có thông báo thành công hoặc thất bại. Trong lúc chờ, nút bị vô hiệu hóa và hiển thị trạng thái đang xử lý để tránh bấm hai lần. Bảng dữ liệu giữ dữ liệu cũ với độ mờ giảm trong lúc tải dữ liệu mới, tránh hiện tượng nháy trắng.

Nguyên tắc thứ tư là khả năng tiếp cận. Các nút chỉ có biểu tượng đều có nhãn ẩn cho trình đọc màn hình. Độ tương phản đủ cao ở cả chế độ sáng và tối. Bảng dài cuộn ngang thay vì ép chữ xuống dòng. Trên màn hình hẹp, menu chuyển thành ngăn kéo có nút mở và lớp phủ.

### 3.7.2. Sơ đồ điều hướng

Hệ thống có mười một trang chính. Trang đăng nhập nằm ngoài khung. Sau khi đăng nhập, người dùng vào bảng điều khiển. Menu bên trái gồm các nhóm: tổng quan, danh mục, bán hàng, phân tích và hệ thống. Nhóm tổng quan có bảng điều khiển. Nhóm danh mục có sản phẩm, cửa hàng và kho hàng. Nhóm bán hàng có đơn hàng và điều chuyển. Nhóm phân tích có dự báo, cảnh báo và báo cáo hàng hóa. Nhóm hệ thống có người dùng.

Mục nhóm hàng bị ẩn khỏi menu vì nhóm hàng được quản lý gián tiếp qua biểu mẫu sản phẩm. Route và mã nguồn vẫn giữ để có thể bật lại khi cần. Quyết định này nhằm giảm số mục menu, giúp người dùng tập trung vào các chức năng chính.

> [Hình 3.11] Sơ đồ điều hướng và cấu trúc menu của hệ thống

### 3.7.3. Thiết kế các màn hình chính

Màn hình bảng điều khiển gồm bốn thẻ chỉ số ở trên, hai biểu đồ ở giữa và bảng cảnh báo gần đây ở dưới. Các thẻ chỉ số dùng chữ số lớn, đơn vị rõ ràng và định dạng phân cách hàng nghìn theo kiểu Việt Nam. Biểu đồ dùng màu xanh dương để nhất quán với nhận diện.

Màn hình sản phẩm gồm thanh tìm kiếm, bộ lọc nhóm hàng, bảng có phân trang và các nút thêm, sửa, xóa. Biểu mẫu thêm và sửa dùng hộp thoại, có kiểm tra dữ liệu ngay trong hộp thoại và hiển thị lỗi bằng chữ đỏ. Xóa luôn có hộp xác nhận.

Màn hình kho hàng hiển thị từng lô với ngày hết hạn và tình trạng. Lô còn hạn lâu hiển thị chữ xám bình thường; lô còn từ bảy ngày trở xuống hoặc đã hết hạn mới có màu và chấm tròn. Cách hiển thị này tránh làm người dùng bị rối bởi quá nhiều màu.

Màn hình điều chuyển có hai tab. Tab danh sách có thanh năm bước bấm được để lọc, ba thẻ tổng hợp và bảng yêu cầu. Tab gợi ý có bộ chọn số ngày mục tiêu, danh sách thẻ gợi ý với nhãn mức khẩn cấp, khoảng cách và lý do. Nút tạo yêu cầu trên thẻ gợi ý mở biểu mẫu đã điền sẵn.

Màn hình báo cáo hao hụt có bốn thẻ chỉ số, biểu đồ cột chồng theo danh mục, biểu đồ đường xu hướng, khung khuyến nghị và bảng chi tiết. Ngăn xử lý mở từ bên phải với ba hành động. Màn hình bán chạy được thiết kế theo phong cách ứng dụng di động, với hàng chọn ngày, ba ô tổng hợp và danh sách dọc.

> [Hình 3.12] Wireframe màn hình bảng điều khiển
> [Hình 3.13] Wireframe màn hình điều chuyển với hai tab

## 3.8. Tổng kết chương

Chương này đã trình bày toàn bộ phân tích và thiết kế của hệ thống. Phần yêu cầu xác định chín nhóm chức năng, các yêu cầu phi chức năng và ma trận quyền của ba vai trò. Phần use case trình bày biểu đồ tổng quát, bốn biểu đồ theo vai trò và đặc tả sáu use case cốt lõi. Phần hoạt động và tuần tự mô tả luồng điều chuyển năm bước và ba luồng quan trọng khác. Phần cơ sở dữ liệu trình bày mười một bảng với từ điển dữ liệu chi tiết, chuẩn hóa, ràng buộc, chỉ mục và năm view. Phần API trình bày quy ước, danh sách endpoint, thứ tự route và cơ chế phân quyền. Phần thuật toán trình bày công thức rủi ro, procedure gợi ý, đơn vị tính, kế thừa quyền và cache. Phần giao diện trình bày nguyên tắc thiết kế, sơ đồ điều hướng và các màn hình chính.

Những thiết kế này không chỉ là bản vẽ mà đã được hiện thực và kiểm chứng. Chương 4 sẽ trình bày kết quả triển khai thực tế, bao gồm cấu trúc mã nguồn, các con số đo được trên dữ liệu thật, và kịch bản trình diễn từng bước để hội đồng có thể theo dõi.

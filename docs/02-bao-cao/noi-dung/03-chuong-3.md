# CHƯƠNG 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG

Chương 3 chuyển từ yêu cầu sang thiết kế theo ba bước. Bước thứ nhất là mô hình Use Case: xác định tác nhân, quyền hạn và đặc tả các use case cốt lõi. Bước thứ hai là thiết kế cơ sở dữ liệu: sơ đồ thực thể kết hợp, từ điển dữ liệu của đủ mười một bảng, các ràng buộc toàn vẹn và chỉ mục. Bước thứ ba là kiến trúc hệ thống theo mô hình Client – Server – Database, kèm thiết kế API, dịch vụ xử lý và giao diện. Cuối chương là các biểu đồ hoạt động và tuần tự mô tả những luồng phức tạp nhất.

## 3.1. Mô hình Use Case

Mục này xác định tác nhân, quyền hạn và đặc tả các use case cốt lõi. Yêu cầu chức năng và phi chức năng được trình bày trước để làm căn cứ; sau đó là ma trận quyền theo vai trò, năm biểu đồ use case và bảng đặc tả sáu use case quan trọng nhất.

### 3.1.1. Yêu cầu chức năng

Yêu cầu chức năng được thu thập từ ba nguồn: khảo sát quy trình hiện tại, phân tích các khoảng trống ở Chương 1 và đối chiếu với các hệ thống tham khảo. Kết quả là chín nhóm chức năng, mỗi nhóm gắn với một hoặc nhiều vai trò. Bảng dưới đây tóm tắt các nhóm chức năng và đầu ra chính.

| STT | Nhóm chức năng | Chức năng chính | Vai trò sử dụng |
|-----|----------------|-----------------|-----------------|
| 1 | Bảng điều khiển | KPI doanh thu, tồn kho, cảnh báo, biểu đồ xu hướng | Tất cả |
| 2 | Danh mục | CRUD sản phẩm, nhóm hàng, cửa hàng, kho hàng | Owner, Manager |
| 3 | Đơn hàng | Danh sách, chi tiết, tạo đơn, nhập Excel/CSV | Owner, Manager, Staff |
| 4 | Cảnh báo | Sinh cảnh báo, lọc nhanh, đánh dấu đọc, giải quyết | Tất cả |
| 5 | Dự báo | Dự báo 30 ngày, dự báo theo mùa, biểu đồ | Tất cả |
| 6 | Điều chuyển | Quy trình 5 bước, gợi ý từ AI, thống kê | Tất cả, duyệt chỉ Owner/Manager |
| 7 | Báo cáo | Rủi ro hao hụt, mặt hàng bán chạy, xuất tệp | Có quyền xem báo cáo |
| 8 | Người dùng | Danh sách, phân quyền, khoá tài khoản, email | Owner |
| 9 | Trợ lý và realtime | Chatbot hỏi đáp, WebSocket cảnh báo | Tất cả |

Bảng 3.1. Chín nhóm chức năng của hệ thống

Nhóm thứ nhất là bảng điều khiển. Đây là màn hình đầu tiên sau khi đăng nhập, tổng hợp các chỉ số quan trọng nhất: doanh thu theo thời gian, giá trị tồn kho, số cảnh báo chưa xử lý, top sản phẩm bán chạy và doanh thu theo nhóm hàng. Mục tiêu của màn hình này không phải thay thế báo cáo chi tiết mà là giúp người quản lý phát hiện bất thường trong vài giây đầu.

Nhóm thứ hai là danh mục. Bao gồm bốn thực thể: sản phẩm, nhóm hàng, cửa hàng và kho hàng. Mỗi thực thể có đầy đủ bốn thao tác thêm, đọc, sửa, xóa. Các thao tác ghi yêu cầu quyền chỉnh sửa hoặc xóa tương ứng. Xóa bị chặn nếu bản ghi đang được tham chiếu, ví dụ xóa sản phẩm đã có trong đơn hàng.

Nhóm thứ ba là đơn hàng. Bao gồm danh sách đơn có lọc theo cửa hàng, trạng thái và khoảng ngày; xem chi tiết đơn với các dòng hàng; tạo đơn mới; cập nhật trạng thái; và nhập hàng loạt từ tệp Excel hoặc CSV. Việc nhập hàng loạt có hai chế độ: rollback toàn bộ nếu có lỗi, hoặc bỏ qua dòng lỗi và tiếp tục.

Nhóm thứ tư là cảnh báo. Hệ thống sinh ba loại cảnh báo: hàng đã hết hạn, hàng sắp hết hạn trong bảy ngày và hàng tồn kho dưới mức tối thiểu. Mỗi cảnh báo gắn với một cửa hàng, một sản phẩm và có thể có ngày hết hạn. Người dùng có thể lọc nhanh bằng bốn nút, đánh dấu đã đọc và đánh dấu đã giải quyết.

Nhóm thứ năm là dự báo. Có hai tab: dự báo mới nhất hiển thị ba mươi ngày tới cho từng cặp sản phẩm – cửa hàng, và dự báo theo mùa hiển thị chỉ số tương đối của từng sản phẩm trong bốn mùa. Tab mùa vụ tự làm mới mỗi năm phút và có đồng hồ đếm ngược.

Nhóm thứ sáu là điều chuyển. Đây là nhóm phức tạp nhất, gồm quy trình năm bước có phê duyệt và một tab gợi ý từ dữ liệu dự báo. Quy trình năm bước bảo đảm mọi lần chuyển hàng đều có người đề xuất, người duyệt, người giao và người nhận, tạo ra chuỗi trách nhiệm rõ ràng.

Nhóm thứ bảy là báo cáo. Gồm báo cáo rủi ro hao hụt theo lô và báo cáo mặt hàng bán chạy theo ngày. Cả hai đều hỗ trợ xuất CSV, XLSX và PDF. Báo cáo hao hụt còn có phần tóm tắt và khuyến nghị do mô hình ngôn ngữ sinh ra, với phương án dự phòng bằng luật tiếng Việt nếu dịch vụ không phản hồi.

Nhóm thứ tám là người dùng. Chỉ chủ sở hữu được truy cập. Gồm hai tab: danh sách tài khoản và cấp phép phân quyền. Tab danh sách cho phép thêm tài khoản, sửa họ tên và email, khoá hoặc mở khoá. Tab phân quyền cho phép bật tắt bảy cờ quyền và đổi vai trò, với cơ chế kế thừa theo vai trò.

Nhóm thứ chín là trợ lý và thời gian thực. Chatbot nhận câu hỏi tiếng Việt, truy vấn dữ liệu liên quan và trả lời bằng ngôn ngữ tự nhiên. WebSocket đẩy cảnh báo mới xuống giao diện ngay khi được sinh.

### 3.1.2. Yêu cầu phi chức năng

Yêu cầu về hiệu năng: các API đọc thông thường phải trả về trong dưới một giây với dữ liệu hiện tại; các API tổng hợp nặng như báo cáo hao hụt được phép lâu hơn nhưng không quá năm giây; riêng dự báo mùa vụ lần đầu mất khoảng ba giây nên phải có cache. Chatbot phải trả lời trong dưới mười lăm giây hoặc trả thông báo bận.

Yêu cầu về bảo mật: mật khẩu phải được băm bằng bcrypt; token phải có phân biệt access và refresh; mọi endpoint ghi phải kiểm tra quyền; không lưu mật khẩu CSDL trong mã nguồn; không trả thông tin nội bộ như tên bảng hay câu lệnh SQL trong thông báo lỗi.

Yêu cầu về tính nhất quán: mọi thao tác gồm nhiều bước phải nằm trong một transaction; mã lỗi nghiệp vụ phải được ánh xạ thành HTTP phù hợp; dữ liệu gửi lên phải được kiểm tra trước khi ghi.

Yêu cầu về khả dụng: giao diện phải dùng được trên màn hình từ 360 pixel; hỗ trợ chế độ sáng và tối; thông báo lỗi phải bằng tiếng Việt có dấu; các bảng dài phải cuộn ngang thay vì tràn.

Yêu cầu về khả năng bảo trì: mã nguồn đặt tên theo quy ước rõ ràng; logic nghiệp vụ tập trung một nơi; có tài liệu hướng dẫn chạy; có script kiểm thử tự động.

### 3.1.3. Tác nhân và ma trận quyền

Hệ thống có ba tác nhân người dùng và một tác nhân hệ thống. Tác nhân người dùng gồm chủ sở hữu, quản lý và nhân viên. Tác nhân hệ thống là chatbot, không có quyền ghi mà chỉ đọc dữ liệu theo phạm vi câu hỏi.

| Quyền | Owner | Manager | Staff |
|-------|-------|---------|-------|
| can_edit_product | Có | Có | Không |
| can_delete_product | Có | Có | Không |
| can_view_report | Có | Có | Không |
| can_manage_inventory | Có | Có | Có |
| can_manage_order | Có | Có | Có |
| can_manage_transfer | Có | Có | Có |
| can_manage_user | Có | Không | Không |

Bảng 3.2. Ma trận quyền mặc định theo vai trò

Ma trận trên là giá trị mặc định. Trên thực tế, quản lý có thể bật thêm quyền xem báo cáo cho nhân viên, hoặc tắt quyền quản lý đơn hàng. Khi thay đổi, hệ thống áp dụng cho toàn bộ tài khoản đang hoạt động cùng vai trò, trừ chủ sở hữu. Lý do của ngoại lệ này là hai chủ sở hữu không nên ghi đè quyền của nhau, vì một người có thể vô tình tự khoá mình khỏi hệ thống.

### 3.1.4. Biểu đồ Use Case tổng quát

Biểu đồ use case tổng quát thể hiện ba tác nhân người dùng bên trái và bên phải, các use case ở giữa, và các quan hệ bao gồm (include) hoặc mở rộng (extend). Tác nhân chủ sở hữu kết nối với toàn bộ chín nhóm chức năng. Tác nhân quản lý kết nối với tám nhóm, trừ quản lý người dùng. Tác nhân nhân viên kết nối với năm nhóm: bảng điều khiển, đơn hàng, cảnh báo, dự báo và điều chuyển.

Các use case dùng chung được tách thành use case riêng để tránh lặp. Ví dụ, đăng nhập là use case được bao gồm bởi mọi use case khác. Kiểm tra quyền là use case được bao gồm bởi mọi use case ghi. Gửi thông báo thời gian thực là use case mở rộng của sinh cảnh báo.

> [Hình 3.1] Biểu đồ Use Case tổng quát của hệ thống FreshChain AI

### 3.1.5. Biểu đồ Use Case cho vai trò Chủ sở hữu

Chủ sở hữu có phạm vi rộng nhất. Ngoài các use case nghiệp vụ thông thường, chủ sở hữu có ba use case riêng: quản lý tài khoản, cấp phép phân quyền và xem nhật ký hoạt động. Use case cấp phép phân quyền có hai nhánh: cấp quyền cho một tài khoản cụ thể và cấp quyền theo vai trò. Nhánh thứ hai là nhánh mặc định từ phiên bản gần nhất.

Một ràng buộc quan trọng là chủ sở hữu không thể tự hạ quyền chính mình. Nếu cố tình, hệ thống trả lỗi 403 với thông báo "Không thể tự thay đổi vai trò của chính mình". Ràng buộc này được kiểm tra ở cả giao diện và máy chủ, vì giao diện có thể bị bỏ qua bằng cách gọi API trực tiếp.

> [Hình 3.2] Biểu đồ Use Case cho vai trò Chủ sở hữu

### 3.1.6. Biểu đồ Use Case cho vai trò Quản lý

Quản lý có quyền trên danh mục, đơn hàng, cảnh báo, dự báo, điều chuyển và báo cáo. Quản lý không có quyền quản lý người dùng, nhưng có thể duyệt hoặc từ chối yêu cầu điều chuyển. Đây là điểm khác biệt so với nhân viên: nhân viên tạo yêu cầu, quản lý duyệt yêu cầu.

Use case duyệt điều chuyển có hai nhánh loại trừ: duyệt và từ chối. Nhánh từ chối bắt buộc nhập lý do, nhánh duyệt có thể nhập ghi chú tùy chọn. Lý do bắt buộc khi từ chối là để người đề xuất hiểu vì sao yêu cầu bị bác, tránh việc tạo lại yêu cầu giống hệt.

> [Hình 3.3] Biểu đồ Use Case cho vai trò Quản lý

### 3.1.7. Biểu đồ Use Case cho vai trò Nhân viên

Nhân viên có phạm vi hẹp nhất. Nhân viên xem bảng điều khiển, xem và tạo đơn hàng, xem và xử lý cảnh báo, xem dự báo, tạo yêu cầu điều chuyển, xác nhận giao hàng và xác nhận nhận hàng. Nhân viên không được duyệt yêu cầu, không được xóa sản phẩm và không được xem báo cáo nếu chưa được cấp quyền.

Một điểm thiết kế quan trọng là nhân viên chỉ thấy nút thao tác phù hợp với trạng thái và quyền. Ví dụ, với yêu cầu ở trạng thái chờ duyệt, nhân viên chỉ thấy nút hủy, không thấy nút duyệt. Với yêu cầu ở trạng thái đã duyệt, nhân viên thấy nút xác nhận giao. Cách làm này giảm sai sót thao tác và giảm số lần gọi API bị từ chối.

> [Hình 3.4] Biểu đồ Use Case cho vai trò Nhân viên

### 3.1.8. Biểu đồ Use Case cho Chatbot

Chatbot là tác nhân hệ thống, không có giao diện quản trị riêng. Use case chính là trả lời câu hỏi. Use case này gồm ba nhánh: câu hỏi ngoài nghiệp vụ trả lời bằng đường nhanh, câu hỏi nghiệp vụ có dữ liệu trả lời dựa trên ngữ cảnh, và câu hỏi nghiệp vụ nhưng dịch vụ mô hình không phản hồi thì trả thông báo bận.

Chatbot bị giới hạn quyền: chỉ đọc dữ liệu, không ghi. Chatbot cũng không được phép trả lời các câu hỏi ngoài phạm vi như tư vấn pháp lý hay y tế; trong trường hợp đó, hệ thống trả lời rằng câu hỏi nằm ngoài phạm vi hỗ trợ.

> [Hình 3.5] Biểu đồ Use Case cho Chatbot

### 3.1.9. Đặc tả các Use Case cốt lõi

Dưới đây là đặc tả sáu use case quan trọng nhất, trình bày theo cấu trúc bảy thuộc tính. Cách trình bày này giúp người đọc thấy rõ luồng chính, luồng ngoại lệ và điều kiện tiên quyết, thay vì chỉ mô tả chung chung.

| Thuộc tính | Nội dung |
|------------|----------|
| Tên Use Case | Đăng nhập và nhận token |
| Tác nhân | Chủ sở hữu, Quản lý, Nhân viên |
| Mô tả | Người dùng xác thực bằng tên đăng nhập và mật khẩu, nhận access token và refresh token |
| Tiền điều kiện | Tài khoản tồn tại và đang ở trạng thái hoạt động |
| Luồng chính | Nhập tên đăng nhập và mật khẩu, gọi POST /auth/login, máy chủ kiểm tra bcrypt, phát token, gọi GET /auth/me để lấy vai trò và bảy cờ quyền |
| Luồng ngoại lệ | Sai mật khẩu trả 401; tài khoản bị khoá trả 403; thiếu trường trả 422 |
| Hậu điều kiện | Token được lưu ở phía trình duyệt, giao diện hiển thị menu theo quyền |

Bảng 3.3. Đặc tả Use Case Đăng nhập

| Thuộc tính | Nội dung |
|------------|----------|
| Tên Use Case | Tạo yêu cầu điều chuyển |
| Tác nhân | Nhân viên, Quản lý |
| Mô tả | Tạo yêu cầu chuyển hàng từ cửa hàng này sang cửa hàng khác |
| Tiền điều kiện | Đã đăng nhập và có quyền quản lý điều chuyển |
| Luồng chính | Chọn cửa hàng gửi, cửa hàng nhận, sản phẩm, số lượng, mức ưu tiên và lý do; hệ thống kiểm tra tồn kho nguồn; tạo bản ghi ở trạng thái nháp; người dùng gửi duyệt để chuyển sang chờ duyệt |
| Luồng ngoại lệ | Số lượng vượt tồn kho trả 409; cửa hàng gửi trùng cửa hàng nhận trả 422; sản phẩm ngừng kinh doanh trả 422 |
| Hậu điều kiện | Yêu cầu tồn tại ở trạng thái chờ duyệt, chưa thay đổi tồn kho |

Bảng 3.4. Đặc tả Use Case Tạo yêu cầu điều chuyển

| Thuộc tính | Nội dung |
|------------|----------|
| Tên Use Case | Duyệt hoặc từ chối yêu cầu |
| Tác nhân | Chủ sở hữu, Quản lý |
| Mô tả | Người có thẩm quyền quyết định yêu cầu điều chuyển có được thực hiện hay không |
| Tiền điều kiện | Yêu cầu đang ở trạng thái chờ duyệt |
| Luồng chính | Mở chi tiết yêu cầu, xem lý do và tiến trình, chọn duyệt hoặc từ chối, nhập ghi chú, xác nhận |
| Luồng ngoại lệ | Từ chối mà không nhập lý do trả 422; yêu cầu đã được xử lý trả 409; người duyệt là người đề xuất vẫn được phép nhưng có cảnh báo |
| Hậu điều kiện | Trạng thái chuyển thành đã duyệt hoặc bị từ chối, ghi nhận người duyệt và thời điểm |

Bảng 3.5. Đặc tả Use Case Duyệt yêu cầu điều chuyển

| Thuộc tính | Nội dung |
|------------|----------|
| Tên Use Case | Hoàn tất điều chuyển |
| Tác nhân | Nhân viên |
| Mô tả | Xác nhận đã nhận hàng và cập nhật tồn kho hai bên |
| Tiền điều kiện | Yêu cầu đang ở trạng thái đang chuyển |
| Luồng chính | Mở yêu cầu, bấm xác nhận nhận, hệ thống trừ kho nguồn theo FEFO, cộng kho đích theo lô cùng hạn hoặc tạo lô mới, ghi hai dòng giao dịch, chuyển trạng thái hoàn tất |
| Luồng ngoại lệ | Kho nguồn không đủ hàng trả 409 và rollback toàn bộ; lô đích đã tồn tại thì gộp số lượng |
| Hậu điều kiện | Tồn kho hai bên thay đổi, hai giao dịch được ghi, trạng thái hoàn tất |

Bảng 3.6. Đặc tả Use Case Hoàn tất điều chuyển

| Thuộc tính | Nội dung |
|------------|----------|
| Tên Use Case | Xem báo cáo rủi ro hao hụt |
| Tác nhân | Người có quyền xem báo cáo |
| Mô tả | Xem tổng quan và chi tiết các lô hàng có nguy cơ hỏng, kèm khuyến nghị xử lý |
| Tiền điều kiện | Đã đăng nhập và có cờ can_view_report |
| Luồng chính | Chọn khung thời gian, danh mục, cửa hàng, mức rủi ro; hệ thống trả bốn chỉ số, hai biểu đồ và danh sách lô; mở ngăn xử lý để chọn khuyến mãi, điều chuyển hoặc kiểm kê |
| Luồng ngoại lệ | Không có dữ liệu trả danh sách rỗng kèm thông báo; thiếu quyền trả 403 với thông báo tiếng Việt |
| Hậu điều kiện | Không thay đổi dữ liệu, trừ khi người dùng thực hiện hành động xử lý |

Bảng 3.7. Đặc tả Use Case Xem báo cáo rủi ro

| Thuộc tính | Nội dung |
|------------|----------|
| Tên Use Case | Cấp phép và phân quyền |
| Tác nhân | Chủ sở hữu |
| Mô tả | Thay đổi bảy cờ quyền và vai trò của tài khoản, áp dụng theo vai trò |
| Tiền điều kiện | Đã đăng nhập bằng tài khoản chủ sở hữu |
| Luồng chính | Chọn tài khoản, bật tắt các cờ, bấm lưu, hộp xác nhận hiện cảnh báo áp dụng cho toàn vai trò, xác nhận, hệ thống cập nhật dòng đích và mọi tài khoản cùng vai trò |
| Luồng ngoại lệ | Tự tắt quyền của chính mình trả 403; tự đổi vai trò trả 403; vai trò chủ sở hữu không kế thừa |
| Hậu điều kiện | Quyền có hiệu lực ngay với token đang dùng, số tài khoản bị ảnh hưởng được trả về |

Bảng 3.8. Đặc tả Use Case Cấp phép phân quyền

## 3.2. Thiết kế cơ sở dữ liệu

Cơ sở dữ liệu gồm mười một bảng, được thiết kế để vừa đủ cho nghiệp vụ hiện tại vừa mở rộng được. Mục này trình bày sơ đồ thực thể kết hợp, từ điển dữ liệu của từng bảng với đầy đủ thuộc tính, kiểu dữ liệu và ràng buộc, sau đó là các quy tắc chuẩn hóa, ràng buộc toàn vẹn và view dùng chung. Đây là phần dài nhất của chương vì mỗi bảng đều có lý do thiết kế riêng cần giải thích.

### 3.2.1. Mô hình thực thể kết hợp

Mô hình thực thể kết hợp gồm mười một thực thể. Trung tâm là thực thể sản phẩm và cửa hàng, hai thực thể này kết hợp với nhau tạo ra ba thực thể giao dịch: tồn kho, giao dịch kho và dự báo. Đơn hàng là thực thể đầu phiếu, có quan hệ một nhiều với dòng hàng. Cảnh báo là thực thể phái sinh, tham chiếu đến cửa hàng và sản phẩm. Yêu cầu điều chuyển là thực thể quy trình, tham chiếu đến hai cửa hàng, một sản phẩm và năm người dùng ở các vai trò khác nhau.

Các quan hệ chính như sau. Một nhóm hàng có nhiều sản phẩm, mỗi sản phẩm thuộc đúng một nhóm. Một nhóm hàng có thể có nhóm cha, tạo thành cây phân cấp. Một cửa hàng có nhiều dòng tồn kho, nhiều đơn hàng, nhiều dự báo. Một sản phẩm có nhiều dòng tồn kho, nhiều dòng hàng, nhiều dự báo. Một đơn hàng có nhiều dòng hàng, mỗi dòng hàng ứng với một sản phẩm và là duy nhất trong đơn. Một yêu cầu điều chuyển có một sản phẩm, hai cửa hàng và tối đa năm người dùng tham gia.

Khóa chính của mọi bảng là cột số tự tăng kiểu IDENTITY, trừ bảng không cần khóa riêng. Cách dùng khóa đơn tự tăng giúp tránh phụ thuộc vào dữ liệu nghiệp vụ và giúp cập nhật dễ dàng. Các mã nghiệp vụ như mã sản phẩm, mã đơn, mã điều chuyển vẫn tồn tại nhưng được đặt trong unique index, không dùng làm khóa chính.

> [Hình 3.6] Sơ đồ ERD của hệ thống với 11 thực thể và các quan hệ

### 3.2.2. Từ điển dữ liệu bảng Người dùng (users)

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

### 3.2.3. Từ điển dữ liệu bảng Cửa hàng (stores) và Nhóm hàng (categories)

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

### 3.2.4. Từ điển dữ liệu bảng Sản phẩm (products)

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

### 3.2.5. Từ điển dữ liệu bảng Tồn kho (inventory)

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

### 3.2.6. Từ điển dữ liệu bảng Giao dịch kho (inventory_transactions)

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

### 3.2.7. Từ điển dữ liệu bảng Đơn hàng (orders) và Dòng hàng (order_items)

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

### 3.2.8. Từ điển dữ liệu bảng Dự báo (forecasts)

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

### 3.2.9. Từ điển dữ liệu bảng Cảnh báo (alerts)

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

### 3.2.10. Từ điển dữ liệu bảng Yêu cầu điều chuyển (transfer_requests)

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

### 3.2.11. Chuẩn hóa dữ liệu

Lược đồ đạt chuẩn một (1NF) vì mọi cột đều chứa giá trị nguyên tử, không có cột chứa danh sách. Các trường nhiều giá trị như danh sách ngày lễ không nằm trong bảng nghiệp vụ mà nằm trong tệp cấu hình của mô hình. Lược đồ đạt chuẩn hai (2NF) vì mọi bảng dùng khóa đơn tự tăng, không có khóa ghép, nên không thể có phụ thuộc một phần. Lược đồ đạt chuẩn ba (3NF) vì các thuộc tính không khóa chỉ phụ thuộc vào khóa chính, không phụ thuộc vào nhau. Ví dụ, tên nhóm hàng nằm ở bảng nhóm hàng, không lặp trong bảng sản phẩm; tên cửa hàng nằm ở bảng cửa hàng, không lặp trong bảng đơn hàng.

Có một chỗ cố ý vi phạm chuẩn ba để tăng hiệu năng: cột total_amount và total_quantity trong bảng đơn hàng có thể tính lại từ bảng dòng hàng. Việc lưu sẵn hai cột này giúp tránh phải join và tổng hợp mỗi lần hiển thị danh sách đơn. Đổi lại, hệ thống phải cập nhật hai cột này mỗi khi thêm, sửa hoặc xóa dòng hàng. Việc cập nhật được thực hiện trong cùng procedure để bảo đảm nhất quán. Đây là ví dụ điển hình của đánh đổi giữa chuẩn hóa và hiệu năng, và quyết định được ghi rõ để người đọc biết đó là chủ ý.

### 3.2.12. Ràng buộc toàn vẹn và chỉ mục

Ràng buộc thực thể được bảo đảm bằng khóa chính trên mọi bảng. Ràng buộc tham chiếu được bảo đảm bằng mười sáu khóa ngoại, với chế độ NO ACTION cho các bảng có nhiều đường tham chiếu. Ràng buộc miền giá trị được bảo đảm bằng CHECK cho các cột trạng thái, loại đơn, mức ưu tiên và phần trăm giảm. Ràng buộc ngữ nghĩa được bảo đảm bằng procedure, ví dụ không cho xóa nhóm hàng đang có sản phẩm, không cho hoàn tất điều chuyển khi kho nguồn không đủ.

Chỉ mục được đặt trên các cột thường xuyên lọc và join. Bảng dòng hàng có chỉ mục trên order_id và product_id. Bảng tồn kho có chỉ mục trên store_id, product_id và expiry_date. Bảng dự báo có chỉ mục trên store_id, product_id và forecast_date. Bảng giao dịch kho có chỉ mục trên store_id, product_id và transaction_date. Bảng đơn hàng có chỉ mục trên store_id và order_date. Các chỉ mục này giúp các truy vấn báo cáo chạy trong thời gian chấp nhận được với gần 900.000 dòng.

Một chỉ mục đặc biệt là unique index có điều kiện trên bảng tồn kho, gồm ba cột store_id, product_id và expiry_date, với điều kiện expiry_date khác NULL. Lý do là SQL Server coi nhiều giá trị NULL là trùng nhau, nên nếu không có điều kiện, chỉ có một lô không hạn cho mỗi cặp sản phẩm – cửa hàng. Điều kiện lọc cho phép nhiều lô không hạn cùng tồn tại. Cách xử lý tương tự được áp dụng cho cột email của bảng người dùng.

### 3.2.13. View và công thức dùng chung

Hệ thống có năm view. View v_daily_sales tổng hợp doanh số theo ngày, cửa hàng và sản phẩm, là đầu vào cho mô hình dự báo. View v_expiring_inventory lọc các lô sắp hết hạn trong ba mươi ngày. View v_low_stock lọc các cặp sản phẩm – cửa hàng có tồn dưới mức tối thiểu. View v_product_stock_summary tổng hợp tồn kho theo sản phẩm và cửa hàng. View v_spoilage_risk là view quan trọng nhất, chứa toàn bộ công thức tính rủi ro hao hụt cho từng lô.

Việc đặt công thức rủi ro trong một view có ba lợi ích. Thứ nhất, hai procedure báo cáo cùng đọc một nguồn nên không thể lệch nhau. Thứ hai, khi cần sửa công thức, chỉ sửa một chỗ. Thứ ba, người đọc có thể kiểm tra công thức bằng cách truy vấn view trực tiếp, không cần đọc mã procedure. Đây là áp dụng nguyên tắc một nguồn sự thật cho logic nghiệp vụ.

## 3.3. Kiến trúc hệ thống Client – Server – Database

### 3.3.1. Kiến trúc ba lớp và luồng xử lý một request

FreshChain AI được tổ chức theo kiến trúc ba lớp cổ điển nhưng có hai điểm khác biệt so với mô hình ba lớp thông thường. Thứ nhất, toàn bộ thao tác dữ liệu đi qua Stored Procedure, không có ORM và không có câu SQL nào viết trực tiếp trong router. Thứ hai, lớp dịch vụ ngoài (Gemini API, SMTP) được cô lập sau các hàm service có hạn thời gian, để lỗi của dịch vụ bên thứ ba không kéo sập request nghiệp vụ.

Lớp trình bày là một ứng dụng đơn trang viết bằng React 19, build bằng Vite, tạo kiểu bằng Tailwind. Trình duyệt chỉ giữ token và trạng thái giao diện; mọi tính toán nghiệp vụ đều nằm ở máy chủ. Khi chạy phát triển, Vite phục vụ cổng 3000 và chuyển tiếp mọi request `/api` sang cổng 8000, nhờ vậy không cần cấu hình CORS. Khi build, thư mục `dist` chỉ gồm tệp tĩnh nên có thể phục vụ bằng bất kỳ web server nào.

Lớp ứng dụng là FastAPI 0.143 chạy trên Uvicorn. Mỗi request đi qua bốn chốt: kiểm tra kiểu dữ liệu bằng Pydantic, xác thực JWT, kiểm tra quyền theo bảy cờ trong bảng người dùng, rồi mới vào router. Router không truy vấn bảng trực tiếp mà gọi `DbSession.call()` để thực thi Stored Procedure. Kết quả trả về là danh sách result set, mỗi result set là danh sách từ điển theo tên cột; router ánh xạ sang schema phản hồi và dịch mã lỗi nghiệp vụ sang HTTP tương ứng.

Lớp dữ liệu là SQL Server 2025 Express với mười một bảng, năm view và chín mươi sáu Stored Procedure. Kết nối dùng pyodbc với ODBC Driver 18, chế độ `autocommit=True`, lấy kết nối qua `engine.raw_connection()` thay vì Session của SQLAlchemy. Lý do là procedure tự mở và kết thúc transaction, còn Session của SQLAlchemy không hỗ trợ `nextset()` để đọc nhiều result set. Cách làm này giữ được toàn bộ logic nghiệp vụ trong cơ sở dữ liệu, đúng yêu cầu của giảng viên hướng dẫn.

Ba lớp giao tiếp qua hai giao thức. Trình duyệt và máy chủ nói JSON qua HTTPS, có thể nâng lên WebSocket cho kênh cảnh báo thời gian thực. Máy chủ và cơ sở dữ liệu nói TDS qua ODBC, tham số hóa hoàn toàn nên không có nguy cơ chèn SQL. Dịch vụ ngoài gồm Gemini API cho chatbot và tư vấn, SMTP của Gmail cho email thông tin tài khoản; cả hai đều là best-effort, lỗi không làm hỏng giao dịch đã ghi.

> [Hình 3.7] Sơ đồ kiến trúc ba lớp Client – Server – Database của FreshChain AI

### 3.3.2. Giao tiếp Client – Server: thiết kế API


**Quy ước chung.**

Mọi endpoint có tiền tố /api/v1/. Định dạng dữ liệu là JSON, trừ các endpoint xuất tệp trả về nhị phân với header Content-Disposition. Phương thức HTTP được dùng đúng ngữ nghĩa: GET để đọc, POST để tạo, PUT để cập nhật toàn phần hoặc cập nhật trạng thái, DELETE để xóa. Mã trạng thái tuân theo chuẩn: 200 cho thành công, 201 cho tạo mới, 204 cho xóa thành công, 400 cho yêu cầu sai, 401 cho chưa xác thực, 403 cho không đủ quyền, 404 cho không tìm thấy, 409 cho xung đột, 422 cho dữ liệu không hợp lệ.

Phân trang dùng hai tham số page và page_size, trả về tổng số bản ghi để giao diện tính số trang. Lọc dùng query param, không dùng body, để có thể đặt link trực tiếp. Sắp xếp mặc định theo cột thời gian giảm dần, trừ khi có tham số sort.

Lỗi trả về có cấu trúc thống nhất gồm trường detail chứa thông báo tiếng Việt. Với lỗi nghiệp vụ, thông báo được lấy từ bảng ánh xạ mã lỗi, không lấy nguyên văn lỗi SQL. Cách làm này tránh lộ tên bảng, tên cột và câu lệnh, đồng thời bảo đảm người dùng đọc hiểu được.

**Danh sách endpoint theo nhóm.**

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

**Thứ tự khai báo route.**

Một chi tiết kỹ thuật quan trọng là thứ tự khai báo route trong FastAPI. FastAPI khớp route theo thứ tự khai báo, nên route có tham số phải đặt sau route cố định. Ví dụ, route /transfers/summary phải khai báo trước route /transfers/{transfer_id}. Nếu đảo, FastAPI cố phân tích chuỗi "summary" thành số nguyên và trả lỗi 422. Lỗi này đã gặp với ba route: /alerts/unread, /forecasts/latest và /transfers/suggestions. Cả ba đều được đưa lên trước route có tham số.

**Xác thực và phân quyền.**

Xác thực dùng header Authorization với giá trị Bearer token. Dependency lấy token, giải mã, kiểm tra claim type là access, kiểm tra hạn, sau đó trả về đối tượng người dùng. Nếu token không hợp lệ, trả 401. Nếu token hợp lệ nhưng người dùng đã bị khoá, trả 403.

Phân quyền có hai dependency. Dependency thứ nhất kiểm tra vai trò, dùng cho các router chỉ dành cho chủ sở hữu. Dependency thứ hai kiểm tra một cờ quyền cụ thể, dùng cho từng endpoint ghi. Cờ quyền được đọc lại từ CSDL mỗi request, nên thay đổi quyền có hiệu lực ngay. Cách làm này tốn một truy vấn nhỏ mỗi request nhưng bảo đảm tính đúng đắn, phù hợp với hệ thống có ít người dùng.

### 3.3.3. Xử lý phía máy chủ: thuật toán và dịch vụ


**Công thức rủi ro hao hụt.**

Công thức được xây dựng theo bốn bước. Bước một, xác định tốc độ bán hằng ngày của cặp sản phẩm – cửa hàng. Nguồn ưu tiên là dự báo Prophet: lấy tổng số lượng dự báo chia cho số ngày dự báo. Nếu chưa có dự báo, lấy trung bình số lượng bán trong ba mươi ngày quanh ngày bán cuối cùng. Việc neo vào ngày bán cuối cùng thay vì ngày hiện tại là quan trọng, vì dữ liệu có thể cũ và nếu neo vào hôm nay thì tốc độ bán sẽ về không.

Bước hai, tính số ngày còn lại của lô: days_left bằng ngày hết hạn trừ ngày hiện tại. Nếu âm, lô đã hết hạn. Bước ba, tính số lượng có thể bán: sellable_qty bằng giá trị nhỏ hơn giữa số lượng hiện có và tích của tốc độ bán với số ngày còn lại. Số lượng không bán được là unsold_qty bằng số lượng trừ sellable_qty. Nếu lô đã hết hạn, toàn bộ số lượng là không bán được.

Bước bốn, tính giá trị thất thoát và điểm rủi ro. Giá trị thất thoát bằng unsold_qty nhân giá vốn. Điểm rủi ro bằng 100 nhân với tổng của hai thành phần: 0,7 nhân tỷ lệ không bán được và 0,3 nhân tỷ lệ khẩn cấp. Tỷ lệ khẩn cấp bằng 1 trừ tỷ số giữa số ngày còn lại và 30, chỉ tính khi số ngày còn lại nhỏ hơn 30. Lô đã hết hạn luôn nhận 100 điểm. Ngưỡng phân loại là từ 70 điểm trở lên là nguy cơ cao, từ 40 đến dưới 70 là cảnh báo, dưới 40 là an toàn.

Cách đặt trọng số 0,7 và 0,3 phản ánh mức độ quan trọng tương đối. Tỷ lệ không bán được quan trọng hơn vì nó trực tiếp quyết định thiệt hại. Tỷ lệ khẩn cấp quan trọng thứ hai vì nó quyết định thời gian còn lại để hành động. Nếu chỉ dùng tỷ lệ không bán được, một lô còn ba mươi ngày nhưng bán rất chậm sẽ có điểm cao ngang một lô còn một ngày, trong khi mức độ cấp bách khác nhau. Nếu chỉ dùng tỷ lệ khẩn cấp, một lô sắp hết hạn nhưng số lượng rất ít sẽ được ưu tiên hơn lô sắp hết hạn với số lượng lớn. Kết hợp hai thành phần cho kết quả cân bằng hơn.

**Procedure gợi ý điều chuyển.**

Procedure gợi ý nhận bốn tham số: số ngày mục tiêu, tên mô hình, số dòng tối đa và mã sản phẩm tùy chọn. Procedure thực hiện theo các bước: tính nhu cầu dự báo cho từng cặp, tính tồn kho hiện tại, tính số ngày phủ, tách danh sách dư và thiếu, ghép theo hạng, tính khoảng cách, xếp hạng ưu tiên và trả về.

Kết quả trả về gồm mã cửa hàng gửi, mã cửa hàng nhận, tên sản phẩm, số lượng đề xuất, số ngày phủ hiện tại, số ngày phủ sau khi chuyển, mức khẩn cấp và khoảng cách. Router Python dùng các trường này để sinh lý do bằng tiếng Việt và nhãn mức khẩn cấp. Việc sinh lý do ở Python thay vì SQL là để giữ tệp SQL thuần ASCII và để dễ sửa câu chữ mà không cần chạy lại migration.

**Đơn vị tính thông minh.**

Dữ liệu gốc dùng đơn vị tính chung là "unit", không phù hợp để hiển thị. Ví dụ, nói "123 unit nước ngọt" không tự nhiên bằng "123 lon nước ngọt". Hệ thống giải quyết bằng một hàm ánh xạ ở router Python, không thay đổi cấu trúc bảng. Quy tắc ánh xạ như sau: sản phẩm có dung tích 330 ml là lon; nước uống các loại khác là chai; thịt bò, thịt heo là kg; sữa chua và kem thuộc nhóm Dairy là hộp; bánh, kẹo, mì là gói; còn lại lấy đơn vị gốc và chuẩn hóa một số giá trị như hop thành hộp, goi thành gói, tube thành tuýp.

Hàm ánh xạ được đặt ở một nơi duy nhất để mọi màn hình dùng chung. Nếu đặt rải rác, cùng một sản phẩm có thể hiển thị "lon" ở trang điều chuyển và "unit" ở trang báo cáo, gây khó hiểu. Đây là ví dụ nhỏ nhưng thể hiện nguyên tắc một nguồn sự thật.

**Kế thừa quyền theo vai trò.**

Thiết kế ban đầu gán quyền cho từng tài khoản. Cách này linh hoạt nhưng gây ra vấn đề thực tế: hai nhân viên cùng vai trò có thể có quyền khác nhau do lịch sử tạo tài khoản, dẫn đến khó giải thích và khó hỗ trợ. Thiết kế mới coi quyền thuộc về vai trò. Khi quản lý lưu thay đổi quyền cho một tài khoản, procedure cập nhật dòng đích và sau đó cập nhật mọi tài khoản đang hoạt động cùng vai trò.

Có ba ngoại lệ. Thứ nhất, vai trò chủ sở hữu không kế thừa, để tránh hai chủ sở hữu ghi đè nhau. Thứ hai, tài khoản bị khoá không nhận lan truyền, nhưng sẽ đồng bộ ở lần lưu tiếp theo của vai trò đó sau khi mở khoá. Thứ ba, khi tạo tài khoản mới, procedure lấy bộ quyền đang dùng của vai trò thay vì dùng bộ mặc định cứng, nhờ vậy tài khoản mới không có bộ quyền khác với đồng nghiệp.

**Cache dự báo mùa vụ.**

Procedure dự báo mùa vụ tính chỉ số cho 50 sản phẩm và 4 mùa, phải quét toàn bộ dữ liệu bán hàng nhiều năm. Thời gian chạy đo được khoảng ba giây. Nếu gọi trực tiếp mỗi lần mở tab, trải nghiệm sẽ kém, đặc biệt khi tab tự làm mới mỗi năm phút. Hệ thống dùng cache trong bộ nhớ với thời gian sống 300 giây, đúng bằng chu kỳ làm mới. Lần đầu mất 3.086 mili giây, các lần sau mất 45 mili giây.

Cache được đặt ở tầng dịch vụ, không đặt ở tầng router, để có thể tái sử dụng nếu sau này có thêm endpoint khác cần cùng dữ liệu. Cache bị xóa khi khởi động lại máy chủ. Với một tiến trình duy nhất, cách làm này đủ tốt. Nếu triển khai nhiều tiến trình, cần chuyển sang cache chia sẻ như bảng trong cơ sở dữ liệu.

### 3.3.4. Lớp trình bày: thiết kế giao diện


**Nguyên tắc thiết kế.**

Giao diện được thiết kế theo bốn nguyên tắc. Nguyên tắc thứ nhất là màu sắc có chủ đích: màu chủ đạo là xanh dương của Trường Đại học Lạc Hồng, cụ thể là mã 2a5aaa cho màu chính và 3b7bdb cho màu nhấn. Màu đỏ chỉ dùng cho cảnh báo nguy hiểm và lỗi, màu vàng cho cảnh báo trung bình, màu xanh lá cho trạng thái an toàn.

Nguyên tắc thứ hai là phân cấp thông tin rõ ràng. Mỗi trang có một tiêu đề, một dòng mô tả ngắn, khu vực lọc và khu vực nội dung. Các hành động chính đặt ở góc trên bên phải, các hành động phụ đặt trong menu hoặc trong dòng. Cách bố trí này giúp người dùng mới tìm được chức năng mà không cần hướng dẫn dài.

Nguyên tắc thứ ba là phản hồi tức thời. Mọi hành động ghi đều có thông báo thành công hoặc thất bại. Trong lúc chờ, nút bị vô hiệu hóa và hiển thị trạng thái đang xử lý để tránh bấm hai lần. Bảng dữ liệu giữ dữ liệu cũ với độ mờ giảm trong lúc tải dữ liệu mới, tránh hiện tượng nháy trắng.

Nguyên tắc thứ tư là khả năng tiếp cận. Các nút chỉ có biểu tượng đều có nhãn ẩn cho trình đọc màn hình. Độ tương phản đủ cao ở cả chế độ sáng và tối. Bảng dài cuộn ngang thay vì ép chữ xuống dòng. Trên màn hình hẹp, menu chuyển thành ngăn kéo có nút mở và lớp phủ.

**Sơ đồ điều hướng.**

Hệ thống có mười một trang chính. Trang đăng nhập nằm ngoài khung. Sau khi đăng nhập, người dùng vào bảng điều khiển. Menu bên trái gồm các nhóm: tổng quan, danh mục, bán hàng, phân tích và hệ thống. Nhóm tổng quan có bảng điều khiển. Nhóm danh mục có sản phẩm, cửa hàng và kho hàng. Nhóm bán hàng có đơn hàng và điều chuyển. Nhóm phân tích có dự báo, cảnh báo và báo cáo hàng hóa. Nhóm hệ thống có người dùng.

Mục nhóm hàng bị ẩn khỏi menu vì nhóm hàng được quản lý gián tiếp qua biểu mẫu sản phẩm. Route và mã nguồn vẫn giữ để có thể bật lại khi cần. Quyết định này nhằm giảm số mục menu, giúp người dùng tập trung vào các chức năng chính.

> [Hình 3.8] Sơ đồ điều hướng và cấu trúc menu của hệ thống

**Thiết kế các màn hình chính.**

Màn hình bảng điều khiển gồm bốn thẻ chỉ số ở trên, hai biểu đồ ở giữa và bảng cảnh báo gần đây ở dưới. Các thẻ chỉ số dùng chữ số lớn, đơn vị rõ ràng và định dạng phân cách hàng nghìn theo kiểu Việt Nam. Biểu đồ dùng màu xanh dương để nhất quán với nhận diện.

Màn hình sản phẩm gồm thanh tìm kiếm, bộ lọc nhóm hàng, bảng có phân trang và các nút thêm, sửa, xóa. Biểu mẫu thêm và sửa dùng hộp thoại, có kiểm tra dữ liệu ngay trong hộp thoại và hiển thị lỗi bằng chữ đỏ. Xóa luôn có hộp xác nhận.

Màn hình kho hàng hiển thị từng lô với ngày hết hạn và tình trạng. Lô còn hạn lâu hiển thị chữ xám bình thường; lô còn từ bảy ngày trở xuống hoặc đã hết hạn mới có màu và chấm tròn. Cách hiển thị này tránh làm người dùng bị rối bởi quá nhiều màu.

Màn hình điều chuyển có hai tab. Tab danh sách có thanh năm bước bấm được để lọc, ba thẻ tổng hợp và bảng yêu cầu. Tab gợi ý có bộ chọn số ngày mục tiêu, danh sách thẻ gợi ý với nhãn mức khẩn cấp, khoảng cách và lý do. Nút tạo yêu cầu trên thẻ gợi ý mở biểu mẫu đã điền sẵn.

Màn hình báo cáo hao hụt có bốn thẻ chỉ số, biểu đồ cột chồng theo danh mục, biểu đồ đường xu hướng, khung khuyến nghị và bảng chi tiết. Ngăn xử lý mở từ bên phải với ba hành động. Màn hình bán chạy được thiết kế theo phong cách ứng dụng di động, với hàng chọn ngày, ba ô tổng hợp và danh sách dọc.

> [Hình 3.9] Wireframe màn hình bảng điều khiển
> [Hình 3.10] Wireframe màn hình điều chuyển với hai tab

## 3.4. Biểu đồ hoạt động và biểu đồ tuần tự

Bốn luồng dưới đây được chọn vì chúng bao phủ những tình huống khó nhất: một luồng có phê duyệt nhiều bước, một luồng xác thực, một luồng gọi song song nhiều API và một luồng gọi dịch vụ ngoài có giới hạn thời gian. Mỗi luồng được mô tả bằng lời trước, sau đó là biểu đồ.

### 3.4.1. Luồng điều chuyển năm bước

Biểu đồ hoạt động của luồng điều chuyển được chia thành ba làn: làn nhân viên, làn quản lý và làn hệ thống. Luồng bắt đầu ở làn nhân viên với hành động tạo yêu cầu. Sau khi tạo, hệ thống kiểm tra tồn kho nguồn. Nếu không đủ, hệ thống trả lỗi và luồng kết thúc. Nếu đủ, yêu cầu được lưu ở trạng thái nháp, sau đó nhân viên gửi duyệt để chuyển sang chờ duyệt.

Ở làn quản lý, người duyệt mở yêu cầu và quyết định. Nếu từ chối, yêu cầu chuyển sang trạng thái bị từ chối và luồng kết thúc, nhân viên có thể tạo yêu cầu mới. Nếu duyệt, yêu cầu chuyển sang trạng thái đã duyệt. Ở làn nhân viên, người giao hàng xác nhận đã giao, yêu cầu chuyển sang đang chuyển. Sau đó người nhận xác nhận đã nhận.

Ở làn hệ thống, khi nhận được xác nhận, hệ thống thực hiện ba việc trong một transaction: trừ kho nguồn theo FEFO, cộng kho đích, ghi hai dòng giao dịch. Nếu bất kỳ bước nào lỗi, toàn bộ được rollback và yêu cầu giữ nguyên trạng thái đang chuyển để người dùng thử lại. Nếu thành công, yêu cầu chuyển sang hoàn tất và hệ thống gửi thông báo.

Có ba nhánh ngoại lệ cần xử lý. Nhánh thứ nhất là hủy ở trạng thái nháp hoặc chờ duyệt, do người đề xuất thực hiện. Nhánh thứ hai là từ chối ở bước duyệt, bắt buộc có lý do. Nhánh thứ ba là lỗi tồn kho khi hoàn tất, xảy ra khi hàng đã bị bán trong lúc yêu cầu đang vận chuyển. Trường hợp thứ ba là lý do phải kiểm tra tồn kho lại ở bước cuối, không chỉ ở bước tạo.

> [Hình 3.11] Biểu đồ hoạt động phân làn của luồng điều chuyển hàng

### 3.4.2. Biểu đồ tuần tự đăng nhập

Biểu đồ tuần tự đăng nhập gồm bốn đối tượng: trình duyệt, router xác thực, dịch vụ bảo mật và cơ sở dữ liệu. Trình duyệt gửi yêu cầu đăng nhập với tên và mật khẩu. Router gọi procedure lấy người dùng theo tên đăng nhập. Nếu không tìm thấy, trả 401. Nếu tìm thấy, dịch vụ bảo mật so sánh mật khẩu với hash bằng bcrypt. Nếu khớp, router tạo access token và refresh token, trả về trình duyệt. Trình duyệt lưu token và gọi endpoint lấy thông tin người dùng để hiển thị menu.

Điểm cần lưu ý là mật khẩu không bao giờ được ghi log và không bao giờ được trả về trong bất kỳ phản hồi nào. Hash mật khẩu chỉ nằm trong CSDL và chỉ được đọc bởi procedure phục vụ đăng nhập. Khi quản trị viên tạo tài khoản, mật khẩu được băm trước khi gọi procedure, nên procedure không bao giờ nhận mật khẩu thô.

> [Hình 3.12] Biểu đồ tuần tự luồng đăng nhập và cấp token

### 3.4.3. Biểu đồ tuần tự xem báo cáo hao hụt

Luồng xem báo cáo có nhiều lời gọi song song. Trình duyệt gọi ba API: một API lấy bốn chỉ số tổng hợp, một API lấy danh sách lô chi tiết và một API lấy khuyến nghị. Ba lời gọi này độc lập nên có thể chạy song song, giảm thời gian chờ. API khuyến nghị có thể chậm hơn vì gọi mô hình ngôn ngữ, nên được tải riêng và không chặn hai API còn lại.

Khi người dùng đổi bộ lọc, ba API được gọi lại với tham số mới. Để tránh hiện tượng phản hồi cũ đến sau phản hồi mới, giao diện dùng một biến đếm yêu cầu và chỉ hiển thị kết quả của yêu cầu mới nhất. Đây là chi tiết kỹ thuật nhỏ nhưng ảnh hưởng lớn đến trải nghiệm khi người dùng bấm bộ lọc liên tục.

> [Hình 3.13] Biểu đồ tuần tự luồng xem báo cáo rủi ro hao hụt

### 3.4.4. Biểu đồ tuần tự chatbot

Luồng chatbot bắt đầu ở trình duyệt với câu hỏi. Router kiểm tra từ khóa để quyết định đường nhanh hay đường đầy đủ. Nếu đường nhanh, router trả lời ngay, không chạm CSDL. Nếu đường đầy đủ, router xác định khối dữ liệu liên quan, gọi các procedure đọc để lấy dữ liệu, dựng ngữ cảnh, gọi mô hình trong một luồng riêng với hạn mười lăm giây, rồi trả câu trả lời kèm nguồn dữ liệu.

Nếu hết hạn, router trả câu thông báo bận và nguồn là timeout. Trình duyệt hiển thị câu trả lời và có thể gợi ý câu hỏi tiếp theo. Toàn bộ lịch sử hội thoại chỉ lưu ở phía trình duyệt, không lưu trong CSDL, nhằm giảm dữ liệu nhạy cảm và giảm chi phí.

> [Hình 3.14] Biểu đồ tuần tự luồng xử lý câu hỏi chatbot

## 3.5. Tổng kết chương

Chương này đã trình bày toàn bộ phân tích và thiết kế của hệ thống. Phần yêu cầu xác định chín nhóm chức năng, các yêu cầu phi chức năng và ma trận quyền của ba vai trò. Phần use case trình bày biểu đồ tổng quát, bốn biểu đồ theo vai trò và đặc tả sáu use case cốt lõi. Phần hoạt động và tuần tự mô tả luồng điều chuyển năm bước và ba luồng quan trọng khác. Phần cơ sở dữ liệu trình bày mười một bảng với từ điển dữ liệu chi tiết, chuẩn hóa, ràng buộc, chỉ mục và năm view. Phần API trình bày quy ước, danh sách endpoint, thứ tự route và cơ chế phân quyền. Phần thuật toán trình bày công thức rủi ro, procedure gợi ý, đơn vị tính, kế thừa quyền và cache. Phần giao diện trình bày nguyên tắc thiết kế, sơ đồ điều hướng và các màn hình chính.

Những thiết kế này không chỉ là bản vẽ mà đã được hiện thực và kiểm chứng. Chương 4 sẽ trình bày kết quả triển khai thực tế, bao gồm cấu trúc mã nguồn, các con số đo được trên dữ liệu thật, và kịch bản trình diễn từng bước để hội đồng có thể theo dõi.


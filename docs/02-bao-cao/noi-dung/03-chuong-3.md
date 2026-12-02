# CHƯƠNG 3. PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG

## 3.1. Xác định yêu cầu hệ thống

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

## 3.2. Mô hình Use Case

### 3.2.1. Biểu đồ Use Case tổng quát

Biểu đồ use case tổng quát thể hiện ba tác nhân người dùng bên trái và bên phải, các use case ở giữa, và các quan hệ bao gồm (include) hoặc mở rộng (extend). Tác nhân chủ sở hữu kết nối với toàn bộ chín nhóm chức năng. Tác nhân quản lý kết nối với tám nhóm, trừ quản lý người dùng. Tác nhân nhân viên kết nối với năm nhóm: bảng điều khiển, đơn hàng, cảnh báo, dự báo và điều chuyển.

Các use case dùng chung được tách thành use case riêng để tránh lặp. Ví dụ, đăng nhập là use case được bao gồm bởi mọi use case khác. Kiểm tra quyền là use case được bao gồm bởi mọi use case ghi. Gửi thông báo thời gian thực là use case mở rộng của sinh cảnh báo.

> [Hình 3.1] Biểu đồ Use Case tổng quát của hệ thống FreshChain AI

### 3.2.2. Biểu đồ Use Case cho vai trò Chủ sở hữu

Chủ sở hữu có phạm vi rộng nhất. Ngoài các use case nghiệp vụ thông thường, chủ sở hữu có ba use case riêng: quản lý tài khoản, cấp phép phân quyền và xem nhật ký hoạt động. Use case cấp phép phân quyền có hai nhánh: cấp quyền cho một tài khoản cụ thể và cấp quyền theo vai trò. Nhánh thứ hai là nhánh mặc định từ phiên bản gần nhất.

Một ràng buộc quan trọng là chủ sở hữu không thể tự hạ quyền chính mình. Nếu cố tình, hệ thống trả lỗi 403 với thông báo "Không thể tự thay đổi vai trò của chính mình". Ràng buộc này được kiểm tra ở cả giao diện và máy chủ, vì giao diện có thể bị bỏ qua bằng cách gọi API trực tiếp.

> [Hình 3.2] Biểu đồ Use Case cho vai trò Chủ sở hữu

### 3.2.3. Biểu đồ Use Case cho vai trò Quản lý

Quản lý có quyền trên danh mục, đơn hàng, cảnh báo, dự báo, điều chuyển và báo cáo. Quản lý không có quyền quản lý người dùng, nhưng có thể duyệt hoặc từ chối yêu cầu điều chuyển. Đây là điểm khác biệt so với nhân viên: nhân viên tạo yêu cầu, quản lý duyệt yêu cầu.

Use case duyệt điều chuyển có hai nhánh loại trừ: duyệt và từ chối. Nhánh từ chối bắt buộc nhập lý do, nhánh duyệt có thể nhập ghi chú tùy chọn. Lý do bắt buộc khi từ chối là để người đề xuất hiểu vì sao yêu cầu bị bác, tránh việc tạo lại yêu cầu giống hệt.

> [Hình 3.3] Biểu đồ Use Case cho vai trò Quản lý

### 3.2.4. Biểu đồ Use Case cho vai trò Nhân viên

Nhân viên có phạm vi hẹp nhất. Nhân viên xem bảng điều khiển, xem và tạo đơn hàng, xem và xử lý cảnh báo, xem dự báo, tạo yêu cầu điều chuyển, xác nhận giao hàng và xác nhận nhận hàng. Nhân viên không được duyệt yêu cầu, không được xóa sản phẩm và không được xem báo cáo nếu chưa được cấp quyền.

Một điểm thiết kế quan trọng là nhân viên chỉ thấy nút thao tác phù hợp với trạng thái và quyền. Ví dụ, với yêu cầu ở trạng thái chờ duyệt, nhân viên chỉ thấy nút hủy, không thấy nút duyệt. Với yêu cầu ở trạng thái đã duyệt, nhân viên thấy nút xác nhận giao. Cách làm này giảm sai sót thao tác và giảm số lần gọi API bị từ chối.

> [Hình 3.4] Biểu đồ Use Case cho vai trò Nhân viên

### 3.2.5. Biểu đồ Use Case cho Chatbot

Chatbot là tác nhân hệ thống, không có giao diện quản trị riêng. Use case chính là trả lời câu hỏi. Use case này gồm ba nhánh: câu hỏi ngoài nghiệp vụ trả lời bằng đường nhanh, câu hỏi nghiệp vụ có dữ liệu trả lời dựa trên ngữ cảnh, và câu hỏi nghiệp vụ nhưng dịch vụ mô hình không phản hồi thì trả thông báo bận.

Chatbot bị giới hạn quyền: chỉ đọc dữ liệu, không ghi. Chatbot cũng không được phép trả lời các câu hỏi ngoài phạm vi như tư vấn pháp lý hay y tế; trong trường hợp đó, hệ thống trả lời rằng câu hỏi nằm ngoài phạm vi hỗ trợ.

> [Hình 3.5] Biểu đồ Use Case cho Chatbot

### 3.2.6. Đặc tả các Use Case cốt lõi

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

## 3.3. Biểu đồ hoạt động và biểu đồ tuần tự

### 3.3.1. Luồng điều chuyển năm bước

Biểu đồ hoạt động của luồng điều chuyển được chia thành ba làn: làn nhân viên, làn quản lý và làn hệ thống. Luồng bắt đầu ở làn nhân viên với hành động tạo yêu cầu. Sau khi tạo, hệ thống kiểm tra tồn kho nguồn. Nếu không đủ, hệ thống trả lỗi và luồng kết thúc. Nếu đủ, yêu cầu được lưu ở trạng thái nháp, sau đó nhân viên gửi duyệt để chuyển sang chờ duyệt.

Ở làn quản lý, người duyệt mở yêu cầu và quyết định. Nếu từ chối, yêu cầu chuyển sang trạng thái bị từ chối và luồng kết thúc, nhân viên có thể tạo yêu cầu mới. Nếu duyệt, yêu cầu chuyển sang trạng thái đã duyệt. Ở làn nhân viên, người giao hàng xác nhận đã giao, yêu cầu chuyển sang đang chuyển. Sau đó người nhận xác nhận đã nhận.

Ở làn hệ thống, khi nhận được xác nhận, hệ thống thực hiện ba việc trong một transaction: trừ kho nguồn theo FEFO, cộng kho đích, ghi hai dòng giao dịch. Nếu bất kỳ bước nào lỗi, toàn bộ được rollback và yêu cầu giữ nguyên trạng thái đang chuyển để người dùng thử lại. Nếu thành công, yêu cầu chuyển sang hoàn tất và hệ thống gửi thông báo.

Có ba nhánh ngoại lệ cần xử lý. Nhánh thứ nhất là hủy ở trạng thái nháp hoặc chờ duyệt, do người đề xuất thực hiện. Nhánh thứ hai là từ chối ở bước duyệt, bắt buộc có lý do. Nhánh thứ ba là lỗi tồn kho khi hoàn tất, xảy ra khi hàng đã bị bán trong lúc yêu cầu đang vận chuyển. Trường hợp thứ ba là lý do phải kiểm tra tồn kho lại ở bước cuối, không chỉ ở bước tạo.

> [Hình 3.6] Biểu đồ hoạt động phân làn của luồng điều chuyển hàng

### 3.3.2. Biểu đồ tuần tự đăng nhập

Biểu đồ tuần tự đăng nhập gồm bốn đối tượng: trình duyệt, router xác thực, dịch vụ bảo mật và cơ sở dữ liệu. Trình duyệt gửi yêu cầu đăng nhập với tên và mật khẩu. Router gọi procedure lấy người dùng theo tên đăng nhập. Nếu không tìm thấy, trả 401. Nếu tìm thấy, dịch vụ bảo mật so sánh mật khẩu với hash bằng bcrypt. Nếu khớp, router tạo access token và refresh token, trả về trình duyệt. Trình duyệt lưu token và gọi endpoint lấy thông tin người dùng để hiển thị menu.

Điểm cần lưu ý là mật khẩu không bao giờ được ghi log và không bao giờ được trả về trong bất kỳ phản hồi nào. Hash mật khẩu chỉ nằm trong CSDL và chỉ được đọc bởi procedure phục vụ đăng nhập. Khi quản trị viên tạo tài khoản, mật khẩu được băm trước khi gọi procedure, nên procedure không bao giờ nhận mật khẩu thô.

> [Hình 3.7] Biểu đồ tuần tự luồng đăng nhập và cấp token

### 3.3.3. Biểu đồ tuần tự xem báo cáo hao hụt

Luồng xem báo cáo có nhiều lời gọi song song. Trình duyệt gọi ba API: một API lấy bốn chỉ số tổng hợp, một API lấy danh sách lô chi tiết và một API lấy khuyến nghị. Ba lời gọi này độc lập nên có thể chạy song song, giảm thời gian chờ. API khuyến nghị có thể chậm hơn vì gọi mô hình ngôn ngữ, nên được tải riêng và không chặn hai API còn lại.

Khi người dùng đổi bộ lọc, ba API được gọi lại với tham số mới. Để tránh hiện tượng phản hồi cũ đến sau phản hồi mới, giao diện dùng một biến đếm yêu cầu và chỉ hiển thị kết quả của yêu cầu mới nhất. Đây là chi tiết kỹ thuật nhỏ nhưng ảnh hưởng lớn đến trải nghiệm khi người dùng bấm bộ lọc liên tục.

> [Hình 3.8] Biểu đồ tuần tự luồng xem báo cáo rủi ro hao hụt

### 3.3.4. Biểu đồ tuần tự chatbot

Luồng chatbot bắt đầu ở trình duyệt với câu hỏi. Router kiểm tra từ khóa để quyết định đường nhanh hay đường đầy đủ. Nếu đường nhanh, router trả lời ngay, không chạm CSDL. Nếu đường đầy đủ, router xác định khối dữ liệu liên quan, gọi các procedure đọc để lấy dữ liệu, dựng ngữ cảnh, gọi mô hình trong một luồng riêng với hạn mười lăm giây, rồi trả câu trả lời kèm nguồn dữ liệu.

Nếu hết hạn, router trả câu thông báo bận và nguồn là timeout. Trình duyệt hiển thị câu trả lời và có thể gợi ý câu hỏi tiếp theo. Toàn bộ lịch sử hội thoại chỉ lưu ở phía trình duyệt, không lưu trong CSDL, nhằm giảm dữ liệu nhạy cảm và giảm chi phí.

> [Hình 3.9] Biểu đồ tuần tự luồng xử lý câu hỏi chatbot

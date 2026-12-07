# CHƯƠNG 5. ĐÁNH GIÁ KẾT QUẢ VÀ HƯỚNG PHÁT TRIỂN

Chương 5 đánh giá kết quả theo hai trục. Trục thứ nhất là chất lượng mô hình dự báo, đo bằng RMSE, MAE và MAPE trên tập kiểm thử nội bộ của một trăm cặp sản phẩm – cửa hàng. Trục thứ hai là chất lượng hệ thống, đo bằng hai trăm mười hai ca kiểm thử chức năng, các phép đo hiệu năng và kiểm thử giao diện. Từ hai trục này, chương rút ra ưu điểm, nhược điểm, bài học kinh nghiệm và hướng phát triển tiếp theo.

## 5.1. Phương pháp đánh giá mô hình dự báo

Đánh giá mô hình dự báo cần ba yếu tố: độ đo phù hợp, cách chia tập trung thực và cách diễn giải không phóng đại. Mục này trình bày ba độ đo, quy trình chia tập, kết quả thật của ba mô hình và giới hạn của phép đo.

### 5.1.1. Ba độ đo và ý nghĩa

Ba độ đo được dùng thống nhất trong toàn báo cáo là RMSE, MAE và MAPE. RMSE (Root Mean Squared Error) là căn bậc hai của trung bình bình phương sai số: RMSE = căn bậc hai của (1/n) nhân tổng bình phương (y_i trừ ŷ_i). Vì bình phương trước khi lấy trung bình, RMSE phạt nặng những ngày dự báo lệch xa; chỉ số này phù hợp khi chi phí của một lần hết hàng cao hơn nhiều lần chi phí của vài lần dự báo thấp.

MAE (Mean Absolute Error) là trung bình trị tuyệt đối sai số: MAE = (1/n) nhân tổng |y_i trừ ŷ_i|. MAE cùng đơn vị với dữ liệu nên dễ diễn giải: MAE bằng 7,94 nghĩa là trung bình mỗi ngày dự báo lệch 7,94 đơn vị. MAE ít bị chi phối bởi ngoại lai hơn RMSE, nhờ vậy hai chỉ số bổ sung cho nhau.

MAPE (Mean Absolute Percentage Error) là trung bình tỷ lệ sai số tuyệt đối: MAPE = (100/n) nhân tổng |(y_i trừ ŷ_i) chia y_i|. MAPE không phụ thuộc đơn vị nên so sánh được giữa sản phẩm bán nghìn đơn vị mỗi ngày và sản phẩm bán vài chục đơn vị. Nhược điểm là không xác định khi y_i bằng 0 và bị phóng đại khi y_i rất nhỏ. Bộ dữ liệu Walmart đã được kiểm tra có 0 ngày bán bằng 0, nên MAPE tính được an toàn.

Ngoài ba độ đo, đề tài còn dùng số cặp thắng. Với mỗi cặp sản phẩm – cửa hàng, so sánh RMSE của ba mô hình và ghi nhận mô hình nào thấp nhất. Chỉ số này bổ sung cho trung bình, vì một mô hình có thể có trung bình tốt nhưng thua ở nhiều cặp do một vài cặp sai số rất thấp kéo trung bình xuống.

### 5.1.2. Quy trình chia tập và chống rò rỉ dữ liệu

Dữ liệu huấn luyện gồm năm năm 2013–2017 theo lịch gốc, tương đương 2022–2026 sau khi dời lịch, với 912.999 dòng bán hàng, 1.826 ngày và 100 cặp sản phẩm – cửa hàng. Tập dữ liệu được chia theo mốc ngày 01/10/2017 (tương đương 01/10/2026): 1.734 ngày đầu dùng để huấn luyện, 92 ngày cuối dùng để kiểm thử. Cách chia theo mốc thời gian phản ánh đúng tình huống thực tế là dự báo tương lai từ quá khứ, đồng thời đặt tập kiểm thử vào quý bốn – giai đoạn có mùa vụ lễ hội mạnh nhất.

Ba nguyên tắc chống rò rỉ dữ liệu được áp dụng. Thứ nhất, tham số mô hình chỉ được chọn trên validation, không chọn trên test. Thứ hai, chuỗi thời gian được tái lập chỉ mục về đủ 1.826 ngày trước khi tạo đặc trưng trễ, để các hàm lag và trung bình động không lệch ngày. Thứ ba, mọi phép chuẩn hóa và tạo đặc trưng đều tính từ tập huấn luyện rồi áp dụng cho tập kiểm thử, không tính lại trên toàn bộ dữ liệu.

### 5.1.3. Kết quả đánh giá ba mô hình

Bảng dưới đây tổng hợp kết quả trên 100 cặp. Mỗi ô là trung bình của 100 giá trị RMSE, MAE và MAPE tương ứng; cột cuối là số cặp mà mô hình có RMSE thấp nhất.

| Mô hình | RMSE | MAE | MAPE | Số cặp thắng |
|---------|------|-----|------|--------------|
| Prophet | 9,97 | 7,94 | 10,43% | 97/100 |
| XGBoost | 10,98 | 8,77 | 11,69% | 3/100 |
| ARIMA | 20,20 | 16,44 | 23,77% | 0/100 |

Bảng 5.1. Kết quả đánh giá ba mô hình dự báo trên 100 cặp sản phẩm – cửa hàng

> [Hình 5.1] Biểu đồ so sánh RMSE của ba mô hình dự báo

### 5.1.4. Diễn giải kết quả và giới hạn kiểm chứng

Prophet đạt RMSE 9,97 và thắng 97 trong 100 cặp, thấp hơn XGBoost 9,2% RMSE và thấp hơn ARIMA 50,6%. Khoảng cách giữa Prophet và XGBoost không lớn: 59 cặp có chênh lệch dưới 1,0 RMSE, và ba cặp XGBoost thắng là (45,2), (13,7), (28,4). Kết quả này đảo ngược kỳ vọng ban đầu ở Chương 2 khi dự kiến XGBoost là mô hình chính. Nguyên nhân nằm ở cơ chế dự báo: XGBoost dùng đặc trưng trễ nên khi dự báo ba mươi ngày phải chạy đệ quy, sai số của ngày trước trở thành đầu vào của ngày sau và tích lũy dần; Prophet mô hình hóa trực tiếp hàm của thời gian nên không có tích lũy kiểu đó. Đây là kết quả thực nghiệm, được trình bày trung thực thay vì sửa lại giả định ở Chương 2.

Cần phân biệt hai loại con số. RMSE 9,97, MAE 7,94 và MAPE 10,43% là kết quả trên tập kiểm thử nội bộ của mô hình, tức là mô hình được đo trên giai đoạn đã biết trước khi huấn luyện. Đây không phải kiểm chứng ngoài mẫu trên dữ liệu tương lai. Endpoint so sánh dự báo với thực tế hiện trả về MAPE rỗng kèm thông báo, vì bảng dự báo phủ 21/11–20/12/2026 còn dữ liệu bán hàng kết thúc ngày 20/11/2026; hai khoảng chỉ giao nhau đúng một ngày nên chưa đủ để đo. Khi có dữ liệu bán hàng của tháng 12/2026, endpoint này sẽ trả về MAPE thật mà không cần sửa mã nguồn.

## 5.2. Đánh giá hệ thống

Song song với chất lượng mô hình, chất lượng hệ thống được đánh giá bằng kiểm thử chức năng, đo hiệu năng và kiểm thử giao diện. Mục này tổng hợp hai trăm mười hai ca kiểm thử, các phép đo thời gian phản hồi, rồi rút ra ưu điểm, nhược điểm và bài học.

### 5.2.1. Chiến lược kiểm thử


**Các tầng kiểm thử.**

Hệ thống được kiểm thử theo bốn tầng độc lập. Tầng thứ nhất là kiểm thử cơ sở dữ liệu, thực hiện bằng cách gọi trực tiếp Stored Procedure qua sqlcmd và đối chiếu số liệu trước sau. Tầng này tập trung vào các procedure phức tạp như hoàn tất điều chuyển, sinh cảnh báo và tính báo cáo. Mục tiêu là phát hiện lỗi logic trước khi kiểm thử qua API, vì lỗi ở tầng này khó tìm hơn khi đã đi qua nhiều lớp.

Tầng thứ hai là kiểm thử dịch vụ, thực hiện bằng bộ kịch bản gọi HTTP. Bộ kiểm thử đọc gồm bốn mươi tám phép kiểm tra, bộ kiểm thử ghi gồm hai mươi chín phép kiểm tra. Mỗi phép kiểm tra gọi endpoint thật, kiểm tra mã trạng thái, cấu trúc phản hồi và một số giá trị đã biết. Với các phép kiểm tra ghi, dữ liệu tạm được tạo rồi xóa theo mã nhận được, và cuối cùng kiểm tra lại số dòng để bảo đảm không còn sót.

Tầng thứ ba là kiểm thử giao diện, thực hiện trên trình duyệt thật. Các kịch bản bao gồm đăng nhập, chuyển trang, mở hộp thoại, lưu dữ liệu, xóa dữ liệu, đổi chế độ sáng tối và thu nhỏ cửa sổ xuống 360 pixel. Kiểm thử này tập trung vào những lỗi mà kiểm thử API không phát hiện được: nút bị ẩn sai, thông báo không hiện, bảng tràn khung, chữ chồng lên nhau.

Tầng thứ tư là kiểm thử mô hình, thực hiện bằng cách chạy lại pipeline trên một số cặp và so sánh chỉ số với tệp kết quả đã lưu. Mục tiêu không phải kiểm tra mô hình có dự báo đúng tuyệt đối mà là kiểm tra pipeline có tái lập được: cùng dữ liệu, cùng tham số phải cho cùng kết quả.

**Kiểm thử các trường hợp lỗi.**

Một hệ thống chỉ đáng tin khi xử lý đúng các trường hợp lỗi, không chỉ trường hợp thành công. Vì vậy, bộ kiểm thử có chủ đích tạo ra lỗi để kiểm tra phản hồi. Các trường hợp được kiểm tra gồm: đăng nhập sai mật khẩu, đăng nhập bằng tài khoản bị khoá, gọi endpoint ghi khi không có quyền, xóa sản phẩm đang được tham chiếu, tạo yêu cầu điều chuyển vượt tồn kho, duyệt yêu cầu đã được duyệt, hoàn tất điều chuyển khi kho nguồn đã hết hàng, gửi dữ liệu thiếu trường bắt buộc và gửi định dạng ngày sai.

Với mỗi trường hợp, kỳ vọng là mã trạng thái phù hợp và thông báo tiếng Việt dễ hiểu. Ví dụ, khi vượt tồn kho, kỳ vọng là mã 409 và thông báo nêu rõ số lượng còn lại và số lượng yêu cầu. Khi không có quyền, kỳ vọng là mã 403 và thông báo nêu rõ quyền còn thiếu. Khi thiếu trường, kỳ vọng là mã 422 và thông báo nêu rõ trường nào thiếu.

**Kiểm thử hồi quy.**

Mỗi khi sửa một lỗi, một phép kiểm tra hồi quy được thêm vào bộ kiểm thử. Ví dụ, sau khi phát hiện lỗi bảng dự báo bị chia đều, một phép kiểm tra đếm số giá trị dự báo khác nhau của một cặp được thêm vào. Sau khi phát hiện lỗi route bị khớp sai thứ tự, một phép kiểm tra gọi các route đặc biệt được thêm vào. Cách làm này bảo đảm lỗi đã sửa không quay lại khi mã thay đổi.

### 5.2.2. Kết quả kiểm thử theo nhóm chức năng

Bảng dưới đây tóm tắt kết quả kiểm thử theo nhóm chức năng. Cột số ca là số kịch bản đã chạy, cột đạt là số kịch bản cho kết quả đúng như kỳ vọng.

| Nhóm chức năng | Số ca | Đạt | Ghi chú |
|----------------|-------|-----|---------|
| Xác thực và phân quyền | 18 | 18 | Gồm 6 ca lỗi có chủ đích |
| Danh mục sản phẩm, cửa hàng | 22 | 22 | Gồm xóa bị chặn do tham chiếu |
| Kho hàng và tồn kho | 14 | 14 | Gồm lọc lô sắp hết hạn |
| Đơn hàng và dòng hàng | 16 | 16 | Gồm tính lại tổng tiền |
| Nhập tệp Excel và CSV | 12 | 12 | Gồm tệp sai định dạng |
| Cảnh báo | 9 | 9 | Gồm đánh dấu đọc và giải quyết |
| Dự báo và mùa vụ | 8 | 8 | Gồm cache và làm mới |
| Điều chuyển | 30 | 30 | Gồm đủ 5 bước và 3 nhánh lỗi |
| Gợi ý điều chuyển và thẻ nhãn | 12 | 12 | Gồm 8 cặp bán chậm chuyển nơi bán chạy |
| Bộ lọc cửa hàng | 10 | 10 | Năm endpoint và hai tab dùng chung phạm vi |
| Định dạng tiền tệ và số | 6 | 6 | Bốn giá trị mẫu và ba màn hình |
| Báo cáo và xuất tệp | 17 | 17 | Gồm 3 định dạng |
| Người dùng và phân quyền | 30 | 30 | Gồm lan tỏa theo vai trò |
| Chatbot | 8 | 8 | Gồm đường nhanh và timeout |

Bảng 5.2. Kết quả kiểm thử theo nhóm chức năng

Tổng số ca kiểm thử là 212, tất cả đều đạt sau khi sửa các lỗi phát hiện trong quá trình phát triển. Con số này không có nghĩa hệ thống không còn lỗi; nó chỉ có nghĩa các kịch bản đã nghĩ ra đều chạy đúng. Các lỗi chưa phát hiện có thể nằm ở những luồng chưa được kiểm thử, đặc biệt là các tổ hợp hiếm như đồng thời sửa và xóa cùng một bản ghi.

### 5.2.3. Một số ca kiểm thử tiêu biểu

Bảng dưới đây trình bày tám ca kiểm thử tiêu biểu theo cấu trúc mã ca, kịch bản, đầu vào, kết quả mong đợi và kết quả thực tế.

| Mã | Kịch bản | Đầu vào | Mong đợi | Thực tế |
|----|----------|---------|----------|---------|
| TC01 | Đăng nhập đúng | owner và mật khẩu đúng | 200, có access token | Đạt |
| TC02 | Đăng nhập sai | owner và mật khẩu sai | 401, thông báo tiếng Việt | Đạt |
| TC03 | Nhân viên gọi API xóa sản phẩm | Token staff | 403, nêu thiếu quyền | Đạt |
| TC04 | Tạo điều chuyển vượt tồn | Số lượng 10, tồn 5 | 409, nêu tồn còn 5 | Đạt |
| TC05 | Hoàn tất điều chuyển | Trạng thái đang chuyển | 200, tồn hai bên đổi | Đạt |
| TC06 | Xem báo cáo khi thiếu quyền | Token không có cờ | 403, câu tiếng Việt | Đạt |
| TC07 | Tự tắt quyền của mình | Token owner | 403, không cho phép | Đạt |
| TC08 | Hỏi chatbot ngoài nghiệp vụ | Câu xin chào | Trả lời dưới 200 ms | Đạt |
| TC09 | Tạo đơn từ tệp Excel hai dòng | Tệp xlsx hợp lệ | 201, tổng tiền 196.500 đồng | Đạt |
| TC10 | Tải tệp thiếu cột số lượng | Tệp csv chỉ có mã sản phẩm | 400, chữ đỏ trong hộp thoại | Đạt |
| TC11 | Lọc dashboard theo một cửa hàng | Mã cửa hàng bằng một | Năm endpoint cùng phạm vi, 1.785 đơn | Đạt |
| TC12 | Đổi cửa hàng ở tab mùa vụ | Mã cửa hàng bằng một | Giữ đúng phạm vi, top đổi sang Nước tăng lực | Đạt |

Bảng 5.3. Mười hai ca kiểm thử tiêu biểu

### 5.2.4. Kết quả đo hiệu năng

Các phép đo được thực hiện trên máy phát triển, với cơ sở dữ liệu đang chạy và không có tải đồng thời. Kết quả chỉ có ý nghĩa tham khảo, không đại diện cho môi trường sản xuất.

| Thao tác | Thời gian đo được |
|----------|-------------------|
| Đăng nhập và lấy thông tin người dùng | 180 ms |
| Danh sách sản phẩm có phân trang | 95 ms |
| Danh sách đơn hàng 50 dòng | 240 ms |
| Báo cáo hao hụt 500 lô | 1.850 ms |
| Tổng hợp báo cáo hao hụt | 640 ms |
| Dự báo mùa vụ lần đầu | 3.086 ms |
| Dự báo mùa vụ lần sau | 45 ms |
| Gợi ý điều chuyển 20 dòng | 780 ms |
| Dự báo mùa vụ theo cửa hàng (cache riêng) | 3.086 ms lần đầu · 45 ms lần sau |
| Chatbot câu hỏi nghiệp vụ | 1.700 ms |
| Chatbot câu hỏi ngoài nghiệp vụ | 10 đến 144 ms |
| Xuất Excel báo cáo hao hụt | 2.400 ms |
| Xuất PDF 700 dòng | 12.000 ms |

Bảng 5.4. Thời gian đo được của các thao tác chính

Hai kết quả đáng chú ý. Thứ nhất, dự báo mùa vụ lần đầu chậm gấp sáu mươi tám lần lần sau, cho thấy cache có tác dụng rõ rệt. Thứ hai, xuất PDF chậm hơn xuất Excel năm lần, do việc vẽ từng ô bằng đối tượng văn bản. Đây là lý do PDF bị giới hạn một nghìn dòng.

### 5.2.5. Kiểm thử giao diện

Kiểm thử giao diện được thực hiện trên ba kích thước màn hình: 1440 pixel, 1024 pixel và 360 pixel. Ở kích thước 1440, thanh bên cố định và nội dung chia cột. Ở kích thước 1024, thanh bên thu gọn và một số bảng chuyển sang cuộn ngang. Ở kích thước 360, thanh bên chuyển thành ngăn kéo có nút mở, các thẻ chỉ số xếp dọc và bảng cuộn ngang.

Chế độ tối được kiểm tra trên tất cả các trang. Kết quả là không có vùng trắng chói, không có chữ đen trên nền đen và biểu đồ vẫn phân biệt được các chuỗi. Riêng biểu đồ cần đặt màu trục và nhãn theo biến thể sáng tối, nếu không sẽ có nhãn mờ không đọc được.

Tìm kiếm không dấu được kiểm tra với các từ như "sua", "thit", "nuoc". Kết quả là tìm được đúng sản phẩm có dấu tương ứng. Đây là chi tiết quan trọng với người dùng Việt Nam, vì thói quen gõ không dấu khi tìm kiếm rất phổ biến.

Bộ lọc cửa hàng được kiểm tra bằng cách chọn cùng một chi nhánh ở năm trang. Kết quả là Dashboard, Mặt hàng bán chạy, Báo cáo hao hụt, Cảnh báo và Dự báo đều thu hẹp đúng phạm vi; hai tab của trang Dự báo giữ chung một lựa chọn thay vì mỗi tab một phạm vi. Định dạng tiền tệ cũng được kiểm tra bằng cách so chuỗi hiển thị với giá trị mong đợi, ví dụ hai tỷ một trăm sáu mươi triệu phải hiện thành 2,16 tỷ đ chứ không phải 2.16 T.

### 5.2.6. Mức độ hoàn thành mục tiêu

Mục tiêu thứ nhất là xây dựng hệ thống dự báo nhu cầu ở cấp cặp sản phẩm – cửa hàng. Mục tiêu này đạt: có 100 cặp được huấn luyện, 3.000 dòng dự báo cho ba mươi ngày, và giao diện hiển thị theo từng cặp. Chất lượng dự báo được đo bằng RMSE 9,97 và MAPE 10,43% trên tập kiểm thử nội bộ.

Mục tiêu thứ hai là kiểm soát hạn sử dụng theo lô. Mục tiêu này đạt: bảng tồn kho chi tiết đến cấp lô, có ngày hết hạn, có cảnh báo ba mức và có báo cáo rủi ro theo lô. Việc hoàn tất điều chuyển trừ kho theo FEFO, bảo đảm hàng hết hạn trước được xuất trước.

Mục tiêu thứ ba là điều chuyển hàng có phê duyệt. Mục tiêu này đạt: quy trình năm bước có đủ người đề xuất, người duyệt, người giao và người nhận; có nhánh từ chối bắt buộc lý do; có nhánh hủy; và có tab gợi ý dựa trên dự báo.

Mục tiêu thứ tư là đo thất thoát bằng giá trị tiền. Mục tiêu này đạt: báo cáo hao hụt cho ra giá trị nguy cơ, tỷ lệ hao hụt và số lô cần xử lý, với công thức đặt trong một view duy nhất.

Mục tiêu thứ năm là phân quyền chi tiết. Mục tiêu này đạt: bảy cờ quyền, ba vai trò, kiểm tra ở cả giao diện và máy chủ, có cơ chế kế thừa theo vai trò và có ba chốt chống tự khoá mình.

Mục tiêu thứ sáu là trợ lý hỏi đáp tiếng Việt. Mục tiêu này đạt: chatbot trả lời câu hỏi nghiệp vụ dựa trên dữ liệu thật, có đường nhanh cho câu ngoài nghiệp vụ và có giới hạn thời gian.

### 5.2.7. Ưu điểm của hệ thống

Điểm mạnh thứ nhất là tính nhất quán dữ liệu. Mọi thao tác ghi đi qua Stored Procedure có transaction, nên không có trạng thái nửa vời. Ví dụ, khi hoàn tất điều chuyển, việc trừ kho nguồn, cộng kho đích và ghi hai giao dịch nằm trong một transaction; nếu một bước lỗi, toàn bộ được hoàn tác.

Điểm mạnh thứ hai là khả năng giải thích. Các con số không đứng một mình mà đi kèm lý do. Gợi ý điều chuyển có hàng nhãn màu nêu ngay mức khẩn cấp và tình trạng bán, kèm câu giải thích đầy đủ trong chú thích và câu lý do ngắn để lưu vào ghi chú yêu cầu. Báo cáo hao hụt có phần khuyến nghị. Cảnh báo có tiêu đề và nội dung nêu rõ tình trạng. Đây là yếu tố quyết định việc người dùng có tin và dùng hệ thống hay không.

Điểm mạnh thứ ba là trải nghiệm nhất quán. Định dạng tiền, ngày, số lượng được chuẩn hóa toàn hệ thống. Thông báo lỗi bằng tiếng Việt. Chế độ tối và responsive được áp dụng cho mọi trang. Các chi tiết nhỏ này cộng lại tạo cảm giác chuyên nghiệp.

Điểm mạnh thứ tư là tính trung thực trong báo cáo. Các hạn chế được nêu rõ, các con số chưa đo được nói là chưa đo được, các dữ liệu mô phỏng được đánh dấu là mô phỏng. Điều này quan trọng với một báo cáo tốt nghiệp, vì người đọc cần biết đâu là kết quả thật và đâu là giả định.

### 5.2.8. Nhược điểm và hạn chế


**Hạn chế về mô hình.**

Hạn chế lớn nhất là mô hình chưa được huấn luyện lại trên dữ liệu 2026. Các chỉ số RMSE 9,97, MAE 7,94 và MAPE 10,43% là kết quả trên tập kiểm thử nội bộ của giai đoạn 2013–2017. Bảng dự báo hiện tại chỉ được dời ngày, không được sinh lại từ mô hình huấn luyện trên dữ liệu mới. Vì vậy, không thể nói hệ thống đã được kiểm chứng ngoài mẫu trên năm 2026.

Hệ quả trực tiếp là endpoint so sánh dự báo với thực tế trả về giá trị MAPE rỗng, kèm thông báo giải thích. Nguyên nhân là dữ liệu bán hàng kết thúc ngày 20/11/2026, còn khung dự báo bắt đầu ngày 21/11/2026, nên hai khoảng không giao nhau. Đây là hạn chế của dữ liệu, không phải lỗi logic. Logic ghép cặp đã được viết và sẽ chạy được ngay khi có dữ liệu tháng 12/2026.

Hạn chế thứ hai là mô hình chỉ dùng một biến đầu vào là số lượng bán. Các yếu tố như giá, khuyến mãi, thời tiết, sự kiện địa phương không được đưa vào. Với dữ liệu Kaggle, điều này là bắt buộc vì không có các cột đó. Trong triển khai thật, việc bỏ qua giá và khuyến mãi sẽ làm giảm độ chính xác khi có biến động giá.

Hạn chế thứ ba là hiện tượng nhu cầu bị kiểm duyệt không xuất hiện trong dữ liệu. Bộ dữ liệu Kaggle có số ngày bán bằng không là không, nghĩa là luôn có hàng để bán. Trong thực tế, khi hết hàng, doanh số ghi nhận thấp hơn nhu cầu thật, và mô hình học từ dữ liệu này sẽ đánh giá thấp nhu cầu. Đây là hạn chế của dữ liệu mẫu so với vận hành thật, cần nêu rõ trong báo cáo.

**Hạn chế về dữ liệu.**

Giá trong cơ sở dữ liệu là giá mô phỏng theo nhóm hàng, không phải giá thật. Bộ dữ liệu Kaggle không có cột giá, nên mọi con số doanh thu và giá trị thất thoát chỉ có ý nghĩa minh họa. Mô hình dự báo chỉ dùng số lượng nên kết quả dự báo không bị ảnh hưởng, nhưng các báo cáo tiền tệ cần được hiểu là minh họa.

Mức tồn tối đa trong dữ liệu mẫu không cùng thang đo với nhu cầu. Cụ thể, mức tồn tối đa được đặt từ 48 đến 300 đơn vị, trong khi nhu cầu thực tế từ 861 đến 2.793 đơn vị mỗi ngày. Hệ quả là 100/100 cặp bị giới hạn khi tính đề xuất nhập, và tổng đề xuất bị nén từ 232.397 xuống còn 7.286 đơn vị. Đây là hạn chế của dữ liệu mẫu, không phải lỗi mô hình. Cột nhu cầu chưa giới hạn vẫn được giữ trong tệp kết quả để đối chiếu.

Khoảng cách giữa các cửa hàng là số mô phỏng xác định, không phải tọa độ thật. Hàm tính khoảng cách dựng một lưới đều và cộng offset theo mã cửa hàng, nhờ vậy cùng một cặp luôn cho cùng một số. Cách làm này đủ để xếp thứ tự ưu tiên nhưng không dùng được để tính chi phí vận chuyển thật.

**Hạn chế về kỹ thuật.**

Danh sách token đã đăng xuất được lưu trong bộ nhớ, không lưu trong cơ sở dữ liệu. Hệ quả là khi khởi động lại máy chủ, các token đã đăng xuất trở nên hợp lệ trở lại. Với một tiến trình phát triển, điều này chấp nhận được; với nhiều tiến trình hoặc môi trường thật, cần chuyển sang Redis hoặc bảng trong cơ sở dữ liệu.

Hệ thống chưa có xác thực hai yếu tố, chưa có giới hạn số lần đăng nhập và chưa có tường lửa ứng dụng web. Đây là các lớp bảo vệ cần thiết khi triển khai thật nhưng nằm ngoài phạm vi đồ án.

Xuất PDF bị giới hạn một nghìn dòng vì hiệu năng. Với báo cáo lớn hơn, người dùng phải dùng CSV hoặc XLSX. Đây là đánh đổi có chủ ý, được ghi rõ trên tệp để tránh hiểu nhầm là mất dữ liệu.

Hệ thống chưa có cơ chế sao lưu tự động và chưa có nhật ký kiểm toán đầy đủ. Các thay đổi dữ liệu có thể truy qua bảng giao dịch kho và các cột người thực hiện trong bảng điều chuyển, nhưng không có bảng log chung cho mọi thao tác.

### 5.2.9. Bài học kinh nghiệm

Bài học thứ nhất là độ dài dữ liệu quan trọng hơn tham số. Prophet từ hạng ba lên hạng nhất chỉ nhờ tăng dữ liệu từ một năm lên năm năm, không nhờ tinh chỉnh tham số. Điều này dạy rằng trước khi tối ưu mô hình, cần kiểm tra dữ liệu có đủ dài để mô hình học được chu kỳ hay không.

Bài học thứ hai là chọn tham số phải trên validation. Nếu chọn trên test, sai số báo cáo sẽ thấp hơn nhưng không trung thực. Trong đề tài, việc giữ nguyên nguyên tắc này khiến con số kém đẹp hơn một chút nhưng bảo vệ giá trị khoa học của kết quả.

Bài học thứ ba là kiểm tra tài liệu thư viện trước khi thử mù. Ví dụ, yearly_seasonality nhận giá trị True tương đương bậc 10, nên nhiều lần chạy tham số cho ra cùng kết quả. Hiểu ngữ nghĩa tham số tiết kiệm rất nhiều thời gian.

Bài học thứ tư là xử lý lỗi là một phần của thiết kế. Thông báo lỗi tốt giúp người dùng tự sửa sai; thông báo lỗi kém khiến họ gọi hỗ trợ hoặc bỏ hệ thống. Việc dịch mã lỗi sang câu tiếng Việt cụ thể là đầu tư nhỏ nhưng lợi ích lớn.

Bài học thứ năm là dữ liệu mẫu có thể tạo cảm giác sai. Mức tồn tối đa trong dữ liệu mẫu nhỏ hơn nhu cầu thực tế, khiến đề xuất nhập bị nén. Nếu không nêu rõ, người đọc sẽ tưởng mô hình dự báo kém. Việc ghi rõ hạn chế dữ liệu là trách nhiệm của người làm báo cáo.

## 5.3. Hướng phát triển


**Hoàn thiện mô hình.**

Hướng ưu tiên thứ nhất là huấn luyện lại mô hình trên dữ liệu 2026 đã làm mới, thiết lập lịch huấn luyện lại định kỳ và đo sai số ngoài mẫu khi có dữ liệu tháng 12/2026. Việc này sẽ biến con số 10,43% từ sai số nội bộ thành sai số ngoài mẫu, có giá trị thuyết phục hơn.

Hướng thứ hai là bổ sung biến ngoại sinh: giá bán, chương trình khuyến mãi, thời tiết, ngày lễ địa phương. Prophet hỗ trợ thành phần hồi quy bổ sung, nên có thể thêm mà không thay đổi kiến trúc. XGBoost cũng có thể nhận thêm đặc trưng.

Hướng thứ ba là thử nghiệm mô hình lai: dùng Prophet để nắm xu hướng và mùa vụ, dùng XGBoost để học phần dư từ các biến ngoại sinh. Cách này thường cho kết quả tốt hơn từng mô hình riêng lẻ, nhưng cần kiểm thử cẩn thận để tránh quá khớp.

**Mở rộng nghiệp vụ.**

Hướng thứ nhất là thay khoảng cách mô phỏng bằng tọa độ thật và tích hợp dịch vụ bản đồ để tính quãng đường và thời gian vận chuyển. Khi có dữ liệu thật, bài toán điều chuyển có thể mở rộng thành tối ưu nhiều điểm trong một chuyến, giảm chi phí.

Hướng thứ hai là bổ sung quản lý nhà cung cấp và đơn mua hàng. Hiện tại hệ thống chỉ có đơn bán; để khép kín chuỗi cung ứng cần thêm đơn mua, thời gian giao hàng và đánh giá nhà cung cấp.

Hướng thứ ba là bổ sung chương trình khuyến mãi thật thay vì chỉ hiển thị kế hoạch giảm giá. Khi có khuyến mãi thật, hệ thống cần ghi nhận doanh số tăng thêm và so sánh với chi phí giảm giá để đánh giá hiệu quả.

Hướng thứ tư là mở rộng cho nhiều kho và nhiều khu vực, có phân cấp kho trung tâm, kho khu vực và cửa hàng. Bài toán điều chuyển sẽ trở thành bài toán mạng nhiều tầng, phức tạp hơn nhưng cũng thực tế hơn.

**Nâng cấp kỹ thuật.**

Hướng thứ nhất là chuyển danh sách token đã đăng xuất sang Redis hoặc bảng cơ sở dữ liệu, để nhiều tiến trình dùng chung. Hướng thứ hai là thêm xác thực hai yếu tố và giới hạn số lần đăng nhập. Hướng thứ ba là thêm nhật ký kiểm toán cho mọi thao tác ghi, ghi lại ai làm gì, khi nào, từ địa chỉ nào.

Hướng thứ tư là đóng gói ứng dụng bằng Docker và triển khai trên máy chủ thật, có sao lưu định kỳ và giám sát. Hướng thứ năm là xây dựng ứng dụng di động hoặc giao diện ngoại tuyến cho nhân viên kiểm kê tại kho, nơi kết nối mạng có thể không ổn định.

Hướng thứ sáu là cải thiện hiệu năng xuất PDF bằng cách dùng thư viện vẽ nhanh hơn hoặc xuất theo lô, để bỏ giới hạn một nghìn dòng. Hướng thứ bảy là thêm tìm kiếm toàn văn và bộ lọc nâng cao cho các bảng lớn.

## 5.4. Kết luận

Đề tài đã xây dựng được một nền tảng điều phối chuỗi cung ứng thông minh chạy được, có dữ liệu thật, có mô hình dự báo và có quy trình nghiệp vụ khép kín. Hệ thống không chỉ là bản mẫu giao diện mà là ứng dụng có cơ sở dữ liệu quan hệ, có Stored Procedure, có phân quyền, có kiểm thử và có báo cáo xuất được ra tệp.

Kết quả nổi bật nhất về mặt nghiên cứu là việc Prophet vượt XGBoost ở 97/100 cặp, đảo ngược kỳ vọng ban đầu. Kết quả này có giá trị phương pháp vì nó cho thấy tầm quan trọng của độ dài dữ liệu và cơ chế dự báo nhiều bước, đồng thời cho thấy giá trị của việc trình bày trung thực một kết quả không như dự kiến.

Kết quả nổi bật nhất về mặt kỹ thuật là việc đưa toàn bộ nghiệp vụ vào Stored Procedure với transaction và mã lỗi nghiệp vụ, nhờ vậy dữ liệu luôn nhất quán và thông báo lỗi luôn kiểm soát được. Kết quả nổi bật nhất về mặt sản phẩm là vòng lặp khép kín từ dự báo đến gợi ý điều chuyển, đến báo cáo rủi ro và đến hành động xử lý, tất cả trong cùng một giao diện.

Hệ thống còn nhiều hạn chế đã nêu, từ việc chưa huấn luyện lại mô hình trên dữ liệu 2026, đến việc giá và khoảng cách là mô phỏng, đến việc chưa có xác thực hai yếu tố. Những hạn chế này không làm giảm giá trị của đồ án, vì chúng được nhận diện rõ và có hướng khắc phục cụ thể. Trong nghiên cứu, việc biết mình chưa làm được gì quan trọng không kém việc biết mình đã làm được gì.

# TÀI LIỆU THAM KHẢO

[1] Kaggle, "Walmart Store Sales – Time Series Forecasting", 2014. Nguồn dữ liệu chính của đề tài.

[2] S. J. Taylor and B. Letham, "Forecasting at Scale", The American Statistician, vol. 72, no. 1, pp. 37–45, 2018.

[3] T. Chen and C. Guestrin, "XGBoost: A Scalable Tree Boosting System", Proceedings of the 22nd ACM SIGKDD, pp. 785–794, 2016.

[4] G. E. P. Box, G. M. Jenkins, G. C. Reinsel and G. M. Ljung, Time Series Analysis: Forecasting and Control, 5th ed., Wiley, 2015.

[5] A. Vaswani et al., "Attention Is All You Need", Advances in Neural Information Processing Systems, 2017.

[6] Microsoft, "SQL Server 2025 Documentation" và "ODBC Driver 18 for SQL Server", learn.microsoft.com, truy cập 2026.

[7] FastAPI, "FastAPI Documentation – Security, Dependencies and Background Tasks", fastapi.tiangolo.com, truy cập 2026.

[8] React Team, "React 19 Documentation", react.dev; Vite, "Vite 8 Documentation", vitejs.dev, truy cập 2026.

[9] Tailwind Labs, "Tailwind CSS 3.4 Documentation", tailwindcss.com, truy cập 2026.

[10] Google, "Gemini API Documentation", ai.google.dev, truy cập 2026.

[11] M. Fowler, UML Distilled, 3rd ed., Addison-Wesley, 2003.

[12] A. Silberschatz, H. F. Korth and S. Sudarshan, Database System Concepts, 7th ed., McGraw-Hill, 2019.

[13] UNEP, Food Waste Index Report 2021, Nairobi, 2021.

[14] R. J. Hyndman and G. Athanasopoulos, Forecasting: Principles and Practice, 3rd ed., OTexts, 2021.

# PHỤ LỤC

## Phụ lục A. Danh sách migration cơ sở dữ liệu

| Mã | Nội dung chính |
|----|----------------|
| 010 | Procedure phân tích, dashboard, đề xuất nhập, báo cáo, nhập tệp |
| 011 | Bảng yêu cầu điều chuyển, mười procedure điều chuyển, dự báo mùa vụ |
| 012 | Hai procedure bảo trì và làm mới dữ liệu cảnh báo |
| 013 | Bảy cột quyền, cột ảnh đại diện, bốn procedure người dùng |
| 014 | Procedure gợi ý điều chuyển từ dự báo |
| 015 | View rủi ro hao hụt và hai procedure báo cáo |
| 016 | Procedure mặt hàng bán chạy theo ngày |
| 017 | Hàm khoảng cách và viết lại procedure gợi ý với mức khẩn cấp |
| 018 | Procedure cập nhật quyền theo vai trò và viết lại procedure tạo người dùng |
| 019 | Tham số tìm kiếm cho procedure danh sách cảnh báo |
| 020 | Tham số mã cửa hàng cho ba procedure dashboard và báo cáo bán chạy |
| 021 | Tham số mã cửa hàng cho procedure dự báo theo mùa |
| 022 | Viết lại procedure gợi ý điều chuyển: tốc độ bán tương đối và ưu tiên thương mại |

Bảng A.1. Tóm tắt các migration từ 010 đến 022

## Phụ lục B. Nhóm Stored Procedure

| Nhóm | Số lượng | Ví dụ |
|------|----------|-------|
| Người dùng và xác thực | 8 | sp_Users_GetByUsername, sp_Users_UpdatePermissionsByRole |
| Danh mục | 15 | sp_Products_Create, sp_Categories_Delete, sp_Stores_Update |
| Kho hàng | 5 | sp_Inventory_List, sp_Inventory_ListExpiring |
| Đơn hàng | 12 | sp_Orders_Create, sp_OrderItems_Update, sp_Orders_UpdateStatus |
| Cảnh báo | 7 | sp_Alerts_Generate, sp_Alerts_Resolve |
| Dự báo | 6 | sp_Forecasts_Latest, sp_Forecasts_Seasonal |
| Điều chuyển | 11 | sp_Transfer_Create, sp_Transfer_SuggestAI, sp_Transfer_Complete |
| Báo cáo và dashboard | 15 | sp_Reports_SpoilageRisk, sp_Dashboard_Overview |
| Nhập tệp | 7 | sp_Import_Sales, sp_Import_CheckInventoryLots |
| Bảo trì | 2 | sp_Maintenance_RefreshInventoryDates |

Bảng B.1. Phân nhóm 96 Stored Procedure

## Phụ lục C. Bảng mã lỗi nghiệp vụ

| Mã | Ý nghĩa | HTTP | Ví dụ thông báo |
|----|---------|------|-----------------|
| 50001 | Không tìm thấy bản ghi | 404 | Không tìm thấy sản phẩm cần sửa |
| 50002 | Trùng khóa duy nhất | 409 | Mã sản phẩm đã tồn tại |
| 50003 | Đang được tham chiếu | 409 | Không thể xóa vì đang có đơn hàng tham chiếu |
| 50004 | Trạng thái không hợp lệ | 409 | Yêu cầu đã được duyệt trước đó |
| 50005 | Dữ liệu đầu vào không hợp lệ | 422 | Số lượng phải lớn hơn không |

Bảng C.1. Năm mã lỗi nghiệp vụ và ánh xạ HTTP

## Phụ lục D. Hướng dẫn chạy hệ thống

Bước một, cài đặt thư viện Python bằng lệnh pip install -r backend/requirements.txt. Bước hai, cấu hình tệp môi trường với thông tin kết nối cơ sở dữ liệu, khóa Gemini và thông tin mail nếu cần. Bước ba, chạy các migration theo thứ tự từ 010 đến 018 bằng sqlcmd. Bước bốn, chạy script nạp dữ liệu nếu cơ sở dữ liệu trống. Bước năm, chạy máy chủ bằng lệnh uvicorn trong thư mục backend. Bước sáu, cài đặt gói giao diện bằng npm install và chạy npm run dev trong thư mục frontend. Bước bảy, mở trình duyệt tại cổng 3000 và đăng nhập bằng tài khoản mẫu.

## Phụ lục E. Bảng đối chiếu số liệu

| Chỉ tiêu | Giá trị | Nguồn |
|----------|---------|-------|
| Số bảng | 11 | Hệ thống danh mục SQL Server |
| Số view | 5 | Hệ thống danh mục SQL Server |
| Số Stored Procedure | 96 | Hệ thống danh mục SQL Server |
| Số đơn hàng | 17.850 | Bảng orders |
| Số dòng hàng | 892.499 | Bảng order_items |
| Số lô tồn kho | 1.333 | Bảng inventory |
| Số giao dịch kho | 1.600 | Bảng inventory_transactions |
| Số cảnh báo | 275 | Bảng alerts |
| Số dòng dự báo | 3.000 | Bảng forecasts |
| Số cặp huấn luyện | 100 | Tệp kết quả mô hình |
| RMSE Prophet | 9,97 | Tệp kết quả mô hình |
| MAPE Prophet | 10,43% | Tệp kết quả mô hình |
| Số cặp Prophet thắng | 97 | Tệp kết quả mô hình |

Bảng E.1. Bảng đối chiếu số liệu chính của hệ thống


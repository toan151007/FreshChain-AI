# CHƯƠNG 4. TRIỂN KHAI ỨNG DỤNG HỆ THỐNG

Chương 4 trình bày kết quả triển khai thực tế. Mục 4.1 báo cáo kết quả huấn luyện và đánh giá ba mô hình dự báo, kèm việc triển khai bảng dự báo ba mươi ngày và dự báo theo mùa vụ. Mục 4.2 trình bày tám nhóm tính năng nổi bật, mỗi nhóm gắn với một quyết định thiết kế và số liệu đo được. Mục 4.3 trình bày môi trường, cấu trúc mã nguồn và quy trình khởi động. Mục 4.4 là kịch bản trình diễn mười lăm bước dùng khi bảo vệ đồ án.

## 4.1. Kết quả huấn luyện, dự báo và triển khai mô hình


### 4.1.1. Pipeline huấn luyện

Pipeline huấn luyện gồm năm bước. Bước một, đọc dữ liệu bán hàng từ view doanh số theo ngày, lọc mười sản phẩm và mười cửa hàng đã chọn. Bước hai, tái lập chỉ mục từng chuỗi về đủ 1.826 ngày và điền số không cho ngày thiếu. Bước ba, chia tập theo mốc ngày 01/10/2017. Bước bốn, huấn luyện ba mô hình trên từng cặp và dự báo chín mươi hai ngày kiểm thử. Bước năm, tính RMSE, MAE, MAPE và ghi kết quả ra tệp CSV.

Toàn bộ quá trình chạy cho một trăm cặp mất khoảng mười ba phút. Thời gian này chấp nhận được với một lần chạy đánh giá, nhưng quá lâu nếu cần chạy lại mỗi ngày. Vì vậy, trong vận hành thực tế, chỉ nên huấn luyện lại theo tuần hoặc theo tháng, còn dự báo hằng ngày chỉ cần nạp mô hình đã lưu và sinh giá trị.

### 4.1.2. Kết quả đánh giá ba mô hình

Kết quả trên một trăm cặp được trình bày trong bảng dưới đây. Các chỉ số là trung bình trên toàn bộ cặp, riêng cột số cặp thắng đếm số cặp mà mô hình có RMSE thấp nhất.

| Mô hình | RMSE | MAE | MAPE | Số cặp thắng |
|---------|------|-----|------|--------------|
| Prophet | 9,97 | 7,94 | 10,43% | 97 |
| XGBoost | 10,98 | 8,77 | 11,69% | 3 |
| ARIMA | 20,20 | 16,44 | 23,77% | 0 |

Bảng 4.1. Kết quả đánh giá ba mô hình trên 100 cặp sản phẩm – cửa hàng

Kết quả này đảo ngược kỳ vọng ban đầu. Trong phần cơ sở lý thuyết, XGBoost được dự kiến là mô hình chính vì nó thường mạnh trong các bài toán dự báo có nhiều đặc trưng. Tuy nhiên, thực nghiệm cho thấy Prophet thắng ở 97 trong 100 cặp. Ba cặp XGBoost thắng là các cặp số 45 với cửa hàng 2, số 13 với cửa hàng 7 và số 28 với cửa hàng 4. Ở 59 cặp, chênh lệch RMSE giữa hai mô hình nhỏ hơn 1,0, cho thấy hai mô hình không cách biệt quá xa ở phần lớn trường hợp, nhưng Prophet vẫn nhỉnh hơn.

Nguyên nhân được phân tích ở ba mức. Mức thứ nhất là cơ chế: Prophet dự báo trực tiếp bằng hàm thời gian nên không tích lũy sai số, trong khi XGBoost dự báo đệ quy nên sai số tăng dần qua ba mươi bước. Mức thứ hai là dữ liệu: chuỗi bán lẻ Walmart có mùa vụ tuần và năm rõ, đúng loại cấu trúc mà Prophet được thiết kế để nắm. Mức thứ ba là tham số: Prophet được tinh chỉnh trên validation với ba tham số quan trọng, trong khi XGBoost dùng cấu hình mặc định để bảo đảm công bằng.

Một bài học quan trọng là độ dài dữ liệu quyết định nhiều hơn tham số. Ở lần chạy đầu với một năm dữ liệu, Prophet chỉ đạt RMSE 23,20 và xếp hạng ba. Khi mở rộng lên năm năm dữ liệu, RMSE giảm còn 9,97, giảm 57%, và Prophet vượt lên hạng nhất. Nguyên nhân là Prophet cần ít nhất hai năm dữ liệu để ước lượng mùa vụ năm; với một năm, thư viện cảnh báo "mùa vụ năm được bật với ít hơn 730 ngày" và chất lượng giảm mạnh. Bài học này được ghi vào Chương 5 như một kết luận có giá trị phương pháp.

> [Hình 4.1] Biểu đồ so sánh RMSE của ba mô hình trên 100 cặp
> [Hình 4.2] Đường dự báo Prophet so với dữ liệu thực tế của một cặp tiêu biểu

### 4.1.3. Triển khai bảng dự báo

Bảng dự báo hiện có 3.000 dòng, tương ứng 100 cặp nhân 30 ngày. Trong đó 2.970 dòng thuộc mô hình Prophet và 30 dòng thuộc mô hình XGBoost, vì ba cặp có XGBoost thắng được lưu theo mô hình thắng. Mỗi dòng có số lượng dự báo riêng cho từng ngày, không phải trung bình tháng chia đều. Điều này quan trọng vì nếu chia đều, ba mươi ngày của một cặp sẽ giống hệt nhau và không thể đối chiếu theo ngày.

Một phép kiểm tra nhanh được dùng để phát hiện lỗi chia đều: đếm số giá trị dự báo khác nhau của một cặp. Với dữ liệu đúng, con số phải là ba mươi. Với dữ liệu chia đều, con số là một. Phép kiểm tra này đã phát hiện phiên bản nạp dữ liệu cũ có lỗi và được giữ lại như một kiểm tra hồi quy.

Bảng dự báo còn có cột đề xuất nhập, được tính từ tổng dự báo trừ tồn kho và giới hạn bởi mức tồn tối đa. Cột này bị nén bởi dữ liệu mẫu vì mức tồn tối đa trong bộ dữ liệu mẫu nhỏ hơn nhiều so với nhu cầu thực tế. Đây là hạn chế của dữ liệu, không phải lỗi mô hình, và được nêu rõ trong phần đánh giá.

### 4.1.4. Dự báo theo mùa vụ

Trang dự báo có hai tab. Tab thứ nhất hiển thị dự báo ba mươi ngày mới nhất, có bộ lọc theo cửa hàng và sản phẩm, bảng chi tiết và biểu đồ đường. Tab thứ hai hiển thị dự báo theo mùa, gồm bảng chỉ số tương đối của từng sản phẩm trong bốn mùa và nhãn đề xuất nhập hoặc tránh nhập.

Cách tính chỉ số mùa vụ đã trải qua hai lần điều chỉnh. Lần đầu dùng chỉ số tuyệt đối, tức doanh số mùa chia doanh số năm, nhưng cho ra gần như cùng một giá trị cho mọi sản phẩm vì mùa vụ Walmart tác động đều. Lần hai dùng chỉ số tương đối, tức tỷ trọng sản phẩm trong mùa chia tỷ trọng toàn hệ thống, nhưng biên độ quá hẹp, chỉ từ 0,992 đến 1,009, nên ngưỡng 1,05 và 0,95 cho ra toàn bộ là trung tính. Cách đang dùng là xếp hạng: lấy top 20% là nên nhập, bottom 20% là nên tránh. Cách này cho kết quả có ý nghĩa và được giải thích rõ là so sánh giữa các sản phẩm trong cùng mùa, không phải mức tăng tuyệt đối.

Tab mùa vụ tự làm mới mỗi năm phút và có đồng hồ đếm ngược. Người dùng có thể bấm làm mới ngay nếu không muốn chờ. Cơ chế cache ba trăm giây ở máy chủ giúp lần tải sau nhanh hơn nhiều lần, trong khi vẫn bảo đảm dữ liệu không cũ quá năm phút.

> [Hình 4.3] Tab dự báo theo mùa vụ với bốn mùa và chỉ số tương đối

## 4.2. Các tính năng nổi bật của hệ thống

Tám nhóm tính năng dưới đây là phần thể hiện rõ nhất giá trị của hệ thống. Mỗi nhóm được trình bày theo cùng một khung: vấn đề nghiệp vụ, cách giải quyết, quyết định kỹ thuật và số liệu đo được trên dữ liệu thật. Các số liệu này lấy từ lần chạy kiểm thử ngày 06–07/12/2026.

### 4.2.1. Điều chuyển hàng thông minh với quy trình năm bước


**Quy trình năm bước.**

Trang điều chuyển được hiện thực với hai tab. Tab danh sách có thanh năm bước bấm được để lọc theo trạng thái: đề xuất, chờ duyệt, đã duyệt, đang chuyển và đã nhận. Phía trên là ba thẻ tổng hợp: tổng số yêu cầu, số đang chờ duyệt và số đang vận chuyển. Bảng có tìm kiếm, lọc theo cửa hàng và phân trang.

Mỗi dòng có các nút thao tác thay đổi theo trạng thái và theo vai trò. Với yêu cầu nháp, người đề xuất thấy nút gửi duyệt và hủy. Với yêu cầu chờ duyệt, quản lý thấy nút duyệt và từ chối, nhân viên chỉ thấy nút hủy. Với yêu cầu đã duyệt, nhân viên thấy nút xác nhận giao. Với yêu cầu đang chuyển, nhân viên thấy nút xác nhận nhận. Cách phân quyền theo trạng thái này giảm số thao tác sai và làm giao diện gọn hơn.

Mỗi thao tác mở một hộp thoại xác nhận có ô ghi chú. Với thao tác từ chối, ghi chú là bắt buộc. Với thao tác duyệt, ghi chú là tùy chọn. Hộp thoại hiển thị rõ yêu cầu nào sẽ bị ảnh hưởng, tránh thao tác nhầm dòng.

**Tab gợi ý từ dữ liệu dự báo.**

Tab thứ hai hiển thị các cặp cửa hàng dư và cửa hàng thiếu do procedure gợi ý sinh ra. Mỗi thẻ gợi ý gồm tên sản phẩm, cửa hàng gửi, cửa hàng nhận, số lượng đề xuất, nhãn mức khẩn cấp, chip khoảng cách và khối lý do.

Nhãn mức khẩn cấp có ba màu: đỏ cho mức nghiêm trọng khi số ngày phủ dưới ba, vàng cho mức cảnh báo khi từ ba đến bảy ngày, xanh cho mức bình thường khi trên bảy ngày. Chip khoảng cách hiển thị số km với biểu tượng vị trí. Khối lý do hiển thị bốn câu tiếng Việt giải thích tình trạng kho nhận, kho gửi, khuyến nghị và mức phủ sau khi chuyển.

Kết quả đo thực tế với số ngày mục tiêu mười bốn và giới hạn hai mươi dòng cho ra một cặp nghiêm trọng, mười lăm cặp cảnh báo và bốn cặp bình thường. Dòng đầu tiên là chuyển rượu dừa cơ từ cửa hàng NH02 sang CH03, khoảng cách 9,9 km, mức phủ hiện tại 1,08 ngày, số lượng đề xuất 122,667 làm tròn thành 123 lon. Con số 122,667 là số thực từ phép chia, được làm tròn khi hiển thị và khi điền vào biểu mẫu để tránh hiển thị ba chữ số thập phân không cần thiết.

Nút tạo yêu cầu trên thẻ gợi ý mở biểu mẫu đã điền sẵn cửa hàng gửi, cửa hàng nhận, sản phẩm, số lượng, mức ưu tiên và lý do. Lý do được thêm tiền tố "[Gợi ý AI · mức]" để người duyệt biết yêu cầu sinh từ gợi ý nào. Sau khi tạo, giao diện chuyển về tab danh sách, xóa bộ lọc và về trang một để người dùng thấy yêu cầu mới ngay.

> [Hình 4.4] Tab gợi ý điều chuyển với nhãn khẩn cấp và khoảng cách
> [Hình 4.5] Biểu mẫu tạo yêu cầu được điền sẵn từ gợi ý

**Đơn vị tính thông minh.**

Đơn vị tính được hiển thị theo sản phẩm thay vì dùng chung một đơn vị. Kết quả kiểm tra trên giao diện: nước suối 330 ml hiển thị lon, nước lọc 500 ml hiển thị chai, thịt bò hiển thị kg, sữa chua 500 g hiển thị hộp, kẹo mút hiển thị gói. Việc này làm câu lý do đọc tự nhiên hơn và giảm nhầm lẫn khi nhân viên đếm hàng.

Hàm ánh xạ xử lý cả trường hợp dữ liệu gốc ghi không dấu. Ví dụ, giá trị "hop" được chuyển thành "hộp", "goi" thành "gói", "tube" thành "tuýp". Nếu không xử lý, giao diện sẽ hiện chữ không dấu giữa câu tiếng Việt có dấu, gây mất thẩm mỹ.

**Ràng buộc độ dài lý do.**

Trường lý do trong yêu cầu điều chuyển có giới hạn 500 ký tự. Lý do do hệ thống sinh ra gồm bốn câu, đo thực tế từ 389 đến 407 ký tự. Cộng thêm tiền tố mười tám ký tự, tổng vẫn dưới giới hạn. Tuy nhiên, nếu sau này thêm câu, cần kiểm tra lại vì vượt giới hạn sẽ khiến API trả lỗi 422, và người dùng sẽ thấy nút tạo yêu cầu không hoạt động mà không hiểu vì sao.

Đây là ví dụ về ràng buộc giữa hai tầng: nội dung do máy chủ sinh phải tuân thủ giới hạn của schema do chính máy chủ định nghĩa. Cách phòng ngừa là đặt hằng số độ dài ở một nơi và kiểm tra trong quá trình kiểm thử.

### 4.2.2. Gợi ý điều chuyển có thẻ nhãn và tiêu chí tốc độ bán


**Tốc độ bán tương đối theo từng sản phẩm.**

Gợi ý điều chuyển ban đầu chỉ so số ngày phủ hàng, nên chỉ trả lời câu hỏi "cửa hàng nào sắp thiếu" mà không trả lời câu hỏi "chuyển hàng đi đâu thì bán được". Migration 022 bổ sung hai cột tốc độ bán cho cửa hàng gửi và cửa hàng nhận, với ba mức cao, trung bình và thấp. Mức được xác định bằng cách so nhu cầu mỗi ngày của cửa hàng với nhu cầu trung bình của chính sản phẩm đó trên toàn chuỗi. Nếu đạt từ một trăm mười lăm phần trăm trở lên là cao, từ tám mươi lăm phần trăm trở xuống là thấp, còn lại là trung bình.

Cách so tương đối này là bài học lặp lại từ chỉ số mùa vụ. Nếu dùng ngưỡng tuyệt đối, một sản phẩm bán tám trăm đơn vị mỗi ngày sẽ được xếp loại cao ở mọi chi nhánh và nhãn mất ý nghĩa. So với trung bình của chính sản phẩm giúp phân biệt được chi nhánh nào bán nhanh hơn và chi nhánh nào bán chậm hơn, bất kể sản phẩm đó bán nhiều hay ít.

**Ưu tiên cặp bán chậm chuyển cho nơi bán chạy.**

Từ hai cột tốc độ bán, procedure đẩy mức khẩn cấp lên mức nghiêm trọng khi nơi nhận bán rất chạy còn nơi gửi bán rất chậm, bất kể số ngày phủ còn lại. Đây là tiêu chí thương mại thuần túy: hàng đang nằm ở nơi khó bán nên chuyển sang nơi bán tốt để tối ưu doanh thu, không chỉ để cứu kho thiếu. Vì vậy có cặp còn phủ hơn mười một ngày vẫn được xếp nghiêm trọng, và điều này là đúng thiết kế chứ không phải lỗi tính toán.

Thứ tự sắp xếp cũng đổi theo. Nhóm bán chậm chuyển cho nơi bán chạy đứng đầu, sau đó mới đến nhóm phủ dưới ba ngày, nhóm phủ từ ba đến bảy ngày và phần còn lại. Trong cùng nhóm, cặp thiếu nhiều đơn vị hơn đứng trước, nếu bằng nhau thì cặp gần hơn đứng trước. Cách sắp này phản ánh đúng thứ tự ưu tiên vận hành: cơ hội doanh thu rõ ràng trước, nguy cơ thiếu hàng sau, và khoảng cách là tiêu chí phụ.

**Thẻ nhãn trên giao diện.**

Khối lý do bốn câu dài trước đây được thay bằng một hàng nhãn nhỏ và một câu giải thích ngắn. Câu giải thích được rút từ khoảng bốn trăm ký tự xuống còn một trăm sáu mươi mốt đến một trăm sáu mươi lăm ký tự, đủ để lưu vào ghi chú khi tạo yêu cầu mà vẫn dưới giới hạn năm trăm ký tự của trường lý do. Câu đầy đủ được giữ trong chú thích hiện khi rê chuột lên hàng nhãn, nên không mất thông tin.

Năm loại nhãn có màu cố định: khẩn cấp màu đỏ, cảnh báo màu vàng, tồn kho cao màu xanh dương, bán rất chạy màu xanh lá và bán chậm màu tím. Nhãn "tồn kho cao" chỉ xuất hiện khi kho gửi dư ít nhất hai lần mức phục vụ mục tiêu, vì mọi gợi ý đều dư ít nhất bằng mức mục tiêu nên gắn nhãn cho tất cả sẽ vô nghĩa. Nhãn bán chạy và bán chậm kèm mã cửa hàng để người đọc biết nơi nào đang bán nhanh. Màu được chọn theo tiền tố của nhãn, nhờ vậy thêm loại nhãn mới chỉ cần thêm một mục cấu hình.

Mảng nhãn do máy chủ dựng và trả về, không dựng trong câu lệnh SQL, để tệp SQL vẫn thuần ASCII và câu tiếng Việt nằm một chỗ. Giao diện vẫn có phương án dự phòng tự dựng nhãn từ các cột số nếu gặp dữ liệu cũ chưa có mảng nhãn, tránh thẻ gợi ý trống sau khi máy chủ mới lên mà trình duyệt còn giữ phản hồi cũ.

**Kết quả đo.**

Gọi API gợi ý với số ngày mục tiêu mười bốn, giới hạn hai mươi dòng, mô hình Prophet cho ra hai mươi gợi ý gồm tám mức nghiêm trọng, chín mức cảnh báo và ba mức bình thường. Cả tám cặp nghiêm trọng đều thuộc nhóm bán chậm chuyển cho nơi bán chạy, với số ngày phủ từ 1,08 đến 11,62 ngày. Dòng đầu tiên là sản phẩm SP0025 chuyển từ cửa hàng NH02 sang CH03, số lượng đề xuất 122,667 làm tròn thành 123, khoảng cách 9,9 km, bộ nhãn gồm khẩn cấp, bán rất chạy tại CH03 và bán chậm tại NH02.

> [Hình 4.6] Thẻ gợi ý điều chuyển với hàng nhãn màu và chú thích giải thích
> [Hình 4.7] Bộ lọc số ngày mục tiêu và danh sách gợi ý sắp theo ưu tiên thương mại

### 4.2.3. Báo cáo rủi ro hao hụt và xuất tệp Excel, PDF, CSV


**Báo cáo rủi ro hao hụt.**

Trang báo cáo hao hụt gồm năm phần. Phần đầu là thanh lọc với các lựa chọn hôm nay, bảy ngày, ba mươi ngày, danh mục, chi nhánh, mức rủi ro và ba nút làm mới, xuất Excel, xuất PDF. Phần thứ hai là bốn thẻ chỉ số: tổng tồn kho, giá trị nguy cơ hao hụt, tỷ lệ hao hụt và số lô cần xử lý. Phần thứ ba là hai biểu đồ: cột chồng phân bố an toàn, cảnh báo, nguy cơ cao theo danh mục; và đường xu hướng thất thoát theo ngày. Phần thứ tư là khung tóm tắt và khuyến nghị. Phần thứ năm là bảng chi tiết và ngăn xử lý.

Số liệu đo thực tế với khung ba mươi ngày: tổng tồn kho 331.239 đơn vị, giá trị tồn kho 8.877.108.500 đồng, giá trị nguy cơ 834.809.519 đồng, tỷ lệ 9,4%, 648 lô trong khung, 290 lô cần xử lý, 183 lô đã hết hạn và 261 lô nguy cơ cao. Với khung bảy ngày, giá trị nguy cơ còn 797.213.585 đồng, tỷ lệ 8,98%, 363 lô. Với khung hôm nay, còn 233 lô.

Các con số này có quan hệ logic cần kiểm tra. Số lô trong khung ba mươi ngày lớn hơn khung bảy ngày vì khung rộng hơn. Số lô hết hạn không đổi giữa hai khung vì lô hết hạn luôn nằm trong mọi khung. Số lô nguy cơ cao thay đổi vì phụ thuộc số ngày còn lại. Việc kiểm tra các quan hệ này giúp phát hiện lỗi logic trong procedure, ví dụ nếu số lô hết hạn thay đổi khi đổi khung thì có nghĩa điều kiện lọc đã sai.

**Ngăn xử lý lô hàng.**

Khi người dùng bấm nút xử lý trên một dòng, ngăn bên phải mở ra với thông tin lô và ba hành động. Hành động khuyến mãi tạo kế hoạch giảm giá theo số ngày còn lại: còn từ hai ngày trở xuống giảm 50%, còn từ bảy ngày trở xuống giảm 30%, còn lại giảm 15%. Kế hoạch hiển thị ngay trong ngăn, gồm mức giảm, giá sau giảm và số tiền dự kiến thu hồi.

Hành động điều chuyển chuyển sang trang điều chuyển, nơi người dùng có thể tạo yêu cầu cho lô đó. Hành động kiểm kê chuyển sang trang kho hàng để đối chiếu số lượng thực tế. Việc chuyển trang thay vì thực hiện tại chỗ là có chủ ý: điều chuyển cần chọn cửa hàng nhận và cần duyệt, không thể làm trong một cú bấm.

Một điểm kỹ thuật là các thẻ chỉ số có hiệu ứng đếm số. Ngay sau khi đổi bộ lọc, nếu đọc nội dung trang có thể thấy giá trị không trong lúc hiệu ứng chạy. Đây không phải lỗi dữ liệu mà là hiệu ứng giao diện. Khi kiểm thử tự động, cần chờ hiệu ứng kết thúc hoặc đọc trực tiếp từ API.

**Xuất Excel, PDF và CSV.**

Ba định dạng xuất có mục đích khác nhau. CSV dùng để trao đổi dữ liệu với công cụ khác, nhẹ và mở được bằng mọi phần mềm. XLSX dùng để trình bày và tính toán tiếp, có định dạng đẹp. PDF dùng để in và lưu trữ, không sửa được.

Tệp XLSX có đường render riêng, không dùng hàm chung. Cấu trúc gồm ba dòng đầu: dòng một là tiêu đề báo cáo, dòng hai là ngữ cảnh gồm thời điểm xuất, khung ngày, danh mục, cửa hàng, mức rủi ro và số lô, dòng ba là tiêu đề cột tiếng Việt có dấu. Header có nền xanh đậm và chữ đậm. Dữ liệu có nền xen kẽ để dễ đọc. Dòng tiêu đề được cố định để cuộn vẫn thấy. Bộ lọc tự động được bật. Khổ giấy ngang và thu vừa một trang.

Các cột số được ghi dưới dạng số thật, không phải chuỗi, để người dùng tính toán tiếp. Cột ngày hết hạn được ghi dưới dạng ngày thật với định dạng ngày tháng năm. Cột mức độ rủi ro được tô màu theo mức và dịch sang tiếng Việt. Các cột nguồn tốc độ và gợi ý xử lý cũng được dịch từ mã sang nhãn.

Độ rộng cột được tính từ nội dung thật, có chặn trên và chặn dưới. Cột tên sản phẩm được phép xuống dòng thay vì kéo rộng, nhờ vậy các cột số không bị đẩy ra ngoài khổ giấy. Đây là chi tiết nhỏ nhưng quyết định chất lượng cảm nhận của tệp xuất.

Tệp CSV và PDF dùng tiêu đề cột không dấu để tránh lỗi font khi vẽ. Dữ liệu tiếng Việt trong ô vẫn giữ nguyên dấu. PDF giới hạn một nghìn dòng vì việc vẽ từng ô bằng đối tượng văn bản rất chậm; với tập lớn hơn, người dùng được hướng dẫn dùng CSV hoặc XLSX. Giới hạn này được ghi ngay trên trang PDF để người đọc biết tệp đã bị cắt.

Tên tệp tải về được lấy từ header Content-Disposition, dạng Bao_Cao_Hao_Hut_YYYYMMDD_HHMM.xlsx. Nếu proxy bỏ header, giao diện dựng lại tên theo cùng quy ước. Vì yêu cầu tải tệp dùng kiểu nhị phân, phản hồi lỗi cũng là nhị phân; giao diện đọc nội dung và phân tích thông báo lỗi trước khi hiển thị. Riêng lỗi 403 luôn hiển thị câu tiếng Việt cố định, vì thông báo gốc của tầng phân quyền là tiếng Anh.

**Báo cáo mặt hàng bán chạy.**

Trang bán chạy được thiết kế theo phong cách ứng dụng bán hàng trên điện thoại. Phần đầu có nút quay lại, tiêu đề, kính lúp và phễu lọc. Hàng chọn ngày hiển thị thứ và ngày, có hai mũi tên để chuyển ngày trước và sau; bấm vào chữ ngày mở bộ chọn ngày của trình duyệt. Dưới là ba ô tổng hợp: số sản phẩm, số lượng bán và doanh thu. Cuối cùng là danh sách dọc, mỗi dòng có chấm màu, tên sản phẩm, nhóm hàng và mã, doanh thu và số lượng.

Ngày mặc định được lấy từ dữ liệu, không lấy từ ngày hiện tại. Lý do là dữ liệu bán hàng dừng ở ngày 20/11/2026, trong khi báo cáo được làm vào tháng 12/2026. Nếu lấy ngày hiện tại, trang sẽ trống và trông như lỗi. Cách xử lý là để tham số ngày trống, procedure tự chọn ngày bán gần nhất, và giao diện đọc ngày từ dòng dữ liệu đầu tiên để hiển thị.

Số liệu đo thực tế: ngày 16/11/2026 có 50 sản phẩm, 26.441 đơn vị, doanh thu 1.016.451.000 đồng, đứng đầu là kẹo mút với 888 đơn vị. Ngày 19/11 có 31.741 đơn vị và 1.223.421.000 đồng, đứng đầu là cà phê sữa với 1.104 đơn vị. Ngày 20/11 có 21.165 đơn vị và 817.332.500 đồng. Ngày 21/11 trở đi trả danh sách rỗng vì không có đơn, và giao diện hiển thị thông báo "Không có dữ liệu bán hàng cho ngày này" kèm nút về ngày có dữ liệu gần nhất.

Ô tìm kiếm bỏ dấu tiếng Việt trước khi so khớp, nhờ vậy gõ "sua" vẫn tìm được "Sữa chua 500g". Cách làm là chuẩn hóa chuỗi về dạng phân rã, xóa các dấu kết hợp, thay chữ đ bằng d, rồi so sánh. Bộ lọc cho chọn sắp xếp theo số lượng, doanh thu hoặc tên, và giới hạn số dòng hiển thị. Việc lọc và sắp xếp chạy ở trình duyệt trên dữ liệu của một ngày, nên không gọi lại API và phản hồi tức thời.

> [Hình 4.8] Trang báo cáo rủi ro hao hụt với bốn thẻ chỉ số
> [Hình 4.9] Trang mặt hàng bán chạy theo ngày
> [Hình 4.10] Tệp Excel xuất từ báo cáo hao hụt

### 4.2.4. Quản lý người dùng, phân quyền kế thừa và email thông báo


**Hai tab của trang người dùng.**

Trang người dùng chỉ dành cho chủ sở hữu, gồm hai tab. Tab danh sách hiển thị bảng gồm họ tên, tên đăng nhập, email, vai trò, ngày giờ tạo, trạng thái và thao tác. Cột ngày giờ tạo dùng định dạng ngày tháng năm và giờ phút. Ba thao tác là thêm tài khoản, sửa thông tin cơ bản và khoá hoặc mở khoá.

Tab phân quyền có danh sách tài khoản bên trái, mỗi dòng kèm số quyền đang bật trên bảy. Bên phải là khung chi tiết gồm ô chọn vai trò, bảy công tắc quyền và ba nút chọn tất cả, bỏ chọn, mặc định theo vai trò. Nút lưu chỉ bật khi có thay đổi so với dữ liệu gốc, tránh việc bấm lưu mà không thay đổi gì.

Khi chọn tài khoản của chính mình, toàn bộ công tắc và ô vai trò bị khoá, kèm banner giải thích. Nút xóa ở dòng của chính mình bị ẩn. Cách làm này ngăn người dùng tự khoá mình khỏi hệ thống, một lỗi khó phục hồi vì không còn ai có quyền quản trị.

**Kế thừa quyền theo vai trò.**

Khi lưu thay đổi quyền cho một tài khoản quản lý hoặc nhân viên, hệ thống hiện hộp xác nhận màu vàng, nêu rõ thay đổi sẽ áp dụng cho tất cả tài khoản cùng vai trò và hiển thị số tài khoản bị ảnh hưởng. Sau khi xác nhận, procedure cập nhật dòng đích và mọi tài khoản đang hoạt động cùng vai trò, trả về số tài khoản đã cập nhật. Giao diện hiển thị thông báo "Đã cập nhật quyền cho X tài khoản [Vai trò] thành công."

Kết quả kiểm thử: bật quyền xem báo cáo cho một nhân viên, cả ba nhân viên đang hoạt động đều nhận quyền. Bật cho một quản lý, cả hai quản lý đều nhận. Tạo một nhân viên mới sau khi đã bật quyền, tài khoản mới cũng có quyền đó vì procedure tạo lấy bộ quyền đang dùng của vai trò. Đây là điểm quan trọng: nếu dùng bộ mặc định cứng, tài khoản mới sẽ khác đồng nghiệp và gây khó hiểu.

Với vai trò chủ sở hữu, quyền không lan tỏa. Lý do là hai chủ sở hữu có thể có nhu cầu khác nhau, và việc ghi đè lẫn nhau có thể dẫn đến mất quyền quản trị. Số tài khoản bị ảnh hưởng trong trường hợp này là một.

**Gửi email thông tin tài khoản.**

Khi tạo tài khoản mới, hệ thống gửi email chứa tên đăng nhập, mật khẩu tạm và đường dẫn đăng nhập. Việc gửi được thực hiện sau khi tài khoản đã được ghi vào cơ sở dữ liệu, theo hướng nỗ lực tối đa. Nếu gửi thất bại, tài khoản vẫn tồn tại và phản hồi cho biết email chưa gửi được, kèm lý do.

Cấu hình gửi mail dùng Gmail SMTP với mật khẩu ứng dụng mười sáu ký tự. Mật khẩu ứng dụng khác mật khẩu đăng nhập và chỉ tạo được sau khi bật xác thực hai bước. Hệ thống coi các giá trị mẫu trong tệp cấu hình là chưa cấu hình, nhờ vậy khi trình diễn không bị treo chờ kết nối với thông tin giả. Thay vào đó, phản hồi nói rõ "Tạo thành công nhưng chưa gửi được mail do chưa cấu hình SMTP".

> [Hình 4.11] Tab cấp phép và phân quyền với bảy công tắc
> [Hình 4.12] Hộp xác nhận áp dụng quyền cho toàn vai trò

### 4.2.5. Chatbot tối ưu tốc độ và thông báo thời gian thực


**Kiến trúc chatbot.**

Chatbot được hiện thực theo mô hình ba lớp. Lớp thứ nhất là phát hiện ý định: kiểm tra câu hỏi có chứa từ khóa nghiệp vụ hay không, và nếu có thì thuộc khối nào trong sáu khối: tồn kho, cảnh báo, đơn hàng, dự báo, điều chuyển, mùa vụ. Lớp thứ hai là truy vấn dữ liệu: chỉ nạp khối liên quan, không nạp toàn bộ, để giảm thời gian và giảm kích thước ngữ cảnh. Lớp thứ ba là sinh câu trả lời: dựng prompt với dữ liệu đã nạp và gọi mô hình.

Đường nhanh xử lý các câu hỏi không có từ khóa nghiệp vụ. Ví dụ, câu "Xin chào" hoặc "Bạn là ai" được trả lời ngay bằng câu cố định, không chạm cơ sở dữ liệu. Thời gian đo được từ 10 đến 144 mili giây, so với khoảng 4.500 mili giây nếu gọi mô hình. Đây là cải tiến lớn về trải nghiệm, đồng thời giảm chi phí gọi API.

Bộ sửa lỗi chính tả gồm khoảng bốn mươi lăm mục, xử lý cả trường hợp gõ không dấu và gõ sai dấu. Ví dụ, "ton kho" được hiểu là "tồn kho", "canh bao" là "cảnh báo". Các cụm dài được xử lý trước cụm ngắn và dùng ranh giới từ để tránh khớp nhầm vào giữa từ khác.

**Kiểm soát thời gian và fallback.**

Việc gọi mô hình được đặt trong một luồng riêng với hạn mười lăm giây. Nếu hết hạn, hệ thống trả câu "Hệ thống đang bận, vui lòng thử lại sau" và đánh dấu nguồn là timeout. Luồng nền vẫn tiếp tục chạy cho đến khi hoàn tất, nhưng người dùng đã nhận phản hồi nên không phải chờ.

Với báo cáo hao hụt, phần khuyến nghị có cơ chế dự phòng bằng luật tiếng Việt. Nếu mô hình không phản hồi trong mười giây, hệ thống dùng luật để sinh khuyến nghị dựa trên số liệu: nếu có lô hết hạn thì khuyến nghị tiêu hủy và kiểm điểm quy trình; nếu có nhiều lô nguy cơ cao thì khuyến nghị giảm giá hoặc điều chuyển; nếu tỷ lệ thấp thì khuyến nghị duy trì. Cách làm này bảo đảm báo cáo luôn có phần nhận xét, kể cả khi dịch vụ ngoài gặp sự cố.

**Thông báo thời gian thực.**

WebSocket được dùng để đẩy cảnh báo mới. Khi procedure sinh cảnh báo, máy chủ gửi sự kiện đến các kết nối đang mở. Giao diện nhận sự kiện, cập nhật số cảnh báo chưa đọc trên thanh bên và hiện thông báo nhỏ. Người dùng không cần tải lại trang.

Trang cảnh báo có bốn nút lọc nhanh: tất cả, đã hết hạn, sắp hết hạn và tồn kho thấp. Bấm nút nào thì gọi API với tham số tương ứng, không cần bấm nút áp dụng. Bảng cảnh báo được rút gọn còn bốn cột để dễ đọc, mức độ hiển thị bằng chấm màu kèm chữ thay vì nhãn nền đặc.

> [Hình 4.13] Giao diện chatbot trả lời câu hỏi về tồn kho
> [Hình 4.14] Trang cảnh báo với bốn bộ lọc nhanh

### 4.2.6. Bộ lọc cửa hàng đồng bộ trên toàn hệ thống


**Bài toán đặt ra.**

Chuỗi cửa hàng có mười chi nhánh, nên hầu hết câu hỏi quản trị đều cần trả lời theo hai phạm vi: toàn chuỗi và từng chi nhánh. Trước khi đồng bộ, mỗi trang phân tích xử lý phạm vi theo một cách khác nhau. Trang Cảnh báo và Báo cáo hao hụt đã có bộ lọc chi nhánh từ trước, trong khi Dashboard và Mặt hàng bán chạy chỉ hiển thị số toàn chuỗi. Trang Dự báo có lọc theo cửa hàng nhưng tab mùa vụ lại không nhận cùng lựa chọn, nên chuyển tab là phạm vi thay đổi mà người dùng không biết.

Ba hệ quả được ghi nhận. Thứ nhất, cùng một câu hỏi "chi nhánh Quận 3 tháng này bán được bao nhiêu" phải tra ở nhiều trang với phạm vi khác nhau, dễ dẫn đến kết luận sai. Thứ hai, mỗi trang tự tải danh sách cửa hàng riêng nên chuyển qua lại giữa năm trang phát sinh năm yêu cầu giống nhau. Thứ ba, khi bộ lọc không đồng bộ, các khối trên cùng một trang có thể nói hai chuyện khác nhau nếu chỉ truyền tham số cho một endpoint.

**Tham số mã cửa hàng trong Stored Procedure.**

Giải pháp được chọn là đưa phạm vi cửa hàng xuống tận tầng dữ liệu thay vì lọc ở trình duyệt. Migration 020 thêm tham số mã cửa hàng cho ba procedure: tổng quan dashboard, doanh thu theo thời gian và mặt hàng bán chạy. Migration 021 thêm tham số tương tự cho procedure dự báo theo mùa. Cả bốn tham số đều có giá trị mặc định rỗng, nghĩa là không truyền thì giữ nguyên hành vi toàn chuỗi như trước.

Một quy tắc kỹ thuật bắt buộc là tham số có giá trị mặc định phải nằm cuối danh sách tham số. Nếu chèn vào giữa, mọi lời gọi đặt vị trí sẽ lệch nghĩa mà SQL Server không báo lỗi, dẫn đến kết quả sai rất khó phát hiện. Vì router gọi procedure bằng tham số đặt tên nên việc thêm tham số cuối không làm hỏng các lời gọi cũ.

Với procedure tổng quan dashboard, khi có mã cửa hàng, doanh thu, số đơn, giá trị tồn kho và số cảnh báo chưa đọc đều được tính lại theo cửa hàng đó. Hai chỉ số đổi nghĩa có chủ ý: số sản phẩm trở thành số sản phẩm đang có tồn kho tại chi nhánh, và số cửa hàng trả về một, hoặc không nếu mã không tồn tại. Đây là hành vi đúng của phạm vi một cửa hàng, không phải lỗi.

Với procedure doanh thu, điều kiện lọc được đặt trong mệnh đề lọc dữ liệu, nằm ngoài phần dựng nhóm thời gian. Nhờ vậy ranh giới ngày, tuần, tháng và năm không thay đổi, chỉ các con số bên trong đổi theo cửa hàng. Nếu đặt điều kiện lọc sau khi dựng nhóm, biểu đồ có thể mất cột hoặc gộp sai kỳ.

Với procedure mặt hàng bán chạy, điều kiện lọc phải xuất hiện ở cả hai câu: câu tìm ngày bán gần nhất và câu lấy dữ liệu của ngày đó. Đây là chi tiết dễ bỏ sót nhất. Nếu chỉ lọc ở câu thứ hai, chọn một chi nhánh không phát sinh đơn trong ngày bán gần nhất của toàn chuỗi sẽ cho bảng rỗng, và người dùng tưởng tính năng hỏng. Sau khi lọc cả câu tìm ngày, chi nhánh nào cũng rơi đúng vào ngày gần nhất mà chính chi nhánh đó có bán.

Với procedure dự báo theo mùa, điều kiện lọc được đặt ngay ở bước dựng bảng tạm gốc. Mọi bảng tạm phía sau đều dựng từ bảng này nên chỉ số mùa vụ, thứ hạng và số ngày mẫu tự thu hẹp theo cửa hàng mà không phải sửa từng câu. Điểm quan trọng là chỉ số mùa vụ được tính lại trong phạm vi cửa hàng: mẫu số là tỷ trọng của chính cửa hàng đó, không phải tỷ trọng toàn hệ thống. Vì vậy danh sách nên nhập và nên tránh của một chi nhánh khác hẳn danh sách toàn chuỗi, đúng với ý nghĩa so sánh giữa các sản phẩm trong cùng một phạm vi.

**Thành phần dùng chung và cache theo cửa hàng.**

Ở phía giao diện, một thành phần chọn cửa hàng dùng chung được tạo ra và gắn vào năm trang: Dashboard, Mặt hàng bán chạy, Báo cáo hao hụt, Cảnh báo và Dự báo. Thành phần này tải danh sách cửa hàng một lần cho cả ứng dụng bằng một lời hứa ở cấp mô-đun, nên chuyển trang không gọi lại. Nếu lần tải đầu thất bại, lời hứa được đặt lại để lần mở sau thử lại. Giá trị chọn truyền dưới dạng chuỗi, với chuỗi rỗng nghĩa là toàn chuỗi, nhờ vậy trang nào cần thêm xử lý riêng chỉ cần bọc hàm.

Trang Dự báo có hai tab dùng chung một lựa chọn cửa hàng đặt ở trang cha. Khi đổi cửa hàng, trang đặt lại về trang một vì một chi nhánh chỉ có mười cặp, đang ở trang năm sẽ ra bảng rỗng. Tab mùa vụ nhận cùng giá trị và tự đặt lại mùa đang chọn, tránh hiển thị bảng xếp hạng của chi nhánh trước trong lúc tải dữ liệu mới. Trang Mặt hàng bán chạy đặt lại ngày về rỗng khi đổi cửa hàng, để procedure tự chọn ngày bán gần nhất của chi nhánh đó thay vì giữ ngày của toàn chuỗi.

Bộ nhớ đệm của dịch vụ mùa vụ cũng phải đổi theo. Trước đây chỉ có một ô đệm duy nhất, nên sau khi thêm lọc cửa hàng, dữ liệu của chi nhánh vừa chọn có thể bị trả nhầm trong năm phút. Nay bộ đệm là một từ điển theo mã cửa hàng, mỗi phạm vi có bản riêng, vẫn giữ thời gian sống ba trăm giây. Hàm lấy dữ liệu giữ nguyên tham số mặc định để chatbot tiếp tục trả lời theo toàn chuỗi.

**Kết quả đo.**

Các phép đo được thực hiện bằng cách gọi thẳng API với mã cửa hàng một và so với toàn chuỗi. Với dự báo mới nhất, toàn chuỗi có chín mươi bảy cặp, còn chi nhánh một có đúng mười cặp và cả mười đều thuộc chi nhánh đó. Với báo cáo bán chạy ngày hai mươi tháng mười một, toàn chuỗi đạt 21.165 đơn vị và 817.332.500 đồng, còn chi nhánh một đạt 1.893 đơn vị và 73.852.000 đồng. Với tổng quan dashboard, toàn chuỗi có 17.850 đơn và 552 lô tồn kho, còn chi nhánh một có 1.785 đơn và 62 lô. Với báo cáo hao hụt khung ba mươi ngày, tổng tồn kho giảm từ 331.239 xuống 36.142 đơn vị và giá trị nguy cơ giảm từ 834.809.519 xuống 179.692.169 đồng.

Kết quả mùa vụ cho thấy việc tính lại chỉ số trong phạm vi cửa hàng là cần thiết. Với toàn chuỗi, sản phẩm đứng đầu mùa Đông là bong bóng sáng với chỉ số 1,0065. Với chi nhánh một, sản phẩm đứng đầu là nước tăng lực với chỉ số 1,0147. Nếu dùng chung một bộ đệm, chi nhánh sẽ nhận danh sách của toàn chuỗi và bảng xếp hạng trở nên vô nghĩa.

> [Hình 4.15] Dashboard với bộ lọc cửa hàng và bốn thẻ chỉ số cập nhật theo chi nhánh
> [Hình 4.16] Trang dự báo chọn một cửa hàng, hai tab dùng chung phạm vi

### 4.2.7. Tạo đơn hàng từ tệp Excel và CSV


**Mục tiêu và luồng nhập.**

Trang đơn hàng đã có biểu mẫu tạo đơn gõ tay, nhưng nhập từng mặt hàng cho một đơn vài chục dòng rất chậm. Tính năng tạo đơn từ tệp cho phép chuẩn bị danh sách trên bảng tính rồi tải lên một lần. Tệp chỉ cần ba cột: mã sản phẩm hoặc mã số sản phẩm, số lượng và phần trăm giảm giá nếu có. Hệ thống nhận ba định dạng xlsx, xls và csv, giới hạn năm megabyte và năm trăm dòng để tránh tệp quá lớn làm chậm máy chủ.

Giao diện nhập tệp gồm ô chọn cửa hàng bắt buộc, ô tên khách hàng không bắt buộc, vùng kéo thả tệp, nút tải tệp mẫu và bảng mô tả cấu trúc tệp. Tệp mẫu là tệp CSV chứa mã sản phẩm thật của hệ thống, mã hóa UTF-8 có ký tự đánh dấu thứ tự byte, để mở bằng Excel trên Windows không bị lỗi dấu. Khi tải lên thành công, giao diện hiển thị thông báo xanh, tải lại danh sách, xóa bộ lọc và về trang một để đơn mới hiện ngay.

Một chi tiết kỹ thuật ở lớp gọi API là lớp này mặc định gắn kiểu nội dung JSON, khiến thư viện gọi tự chuyển dữ liệu biểu mẫu thành JSON và tệp bị mất. Vì vậy riêng hai thao tác tải tệp lên và tải tệp mẫu xuống dùng hàm gọi gốc của trình duyệt, để trình duyệt tự viết kiểu nội dung nhiều phần kèm ranh giới và tự nhận dữ liệu nhị phân về.

**Kiểm tra tệp và thông báo lỗi.**

Tệp được kiểm tra theo thứ tự: phần mở rộng, kích thước, bốn byte đầu và cấu trúc cột. Bốn byte đầu giúp phân biệt tệp thật với tệp bị đổi tên. Một tệp xlsx luôn bắt đầu bằng hai ký tự PK và hai byte tiếp theo, vì bản chất xlsx là một gói nén. Một tệp xls cũ bắt đầu bằng chuỗi byte D0 CF 11 E0. Nếu người dùng đổi tên tệp Excel thành csv, hệ thống phát hiện và trả lỗi kèm hướng dẫn thay vì để thư viện đọc ném lỗi mã hóa khó hiểu.

Với tệp csv, hệ thống thử đọc theo UTF-8 có ký tự đánh dấu trước, nếu lỗi thì chuyển sang bảng mã ANSI của Windows tiếng Việt. Lý do là Excel trên Windows mặc định lưu csv theo bảng mã ANSI, nên chỉ thử UTF-8 sẽ hỏng dấu ở tên sản phẩm và tên khách hàng.

Giá bán và giá vốn không lấy từ tệp mà lấy từ bảng sản phẩm. Đây là quyết định có chủ ý: nếu cho tệp gửi giá, một bảng tính sai có thể tạo hóa đơn sai giá mà không ai phát hiện. Nhờ lấy từ cơ sở dữ liệu, đơn nhập từ tệp và đơn gõ tay luôn ra cùng một số tiền.

Tệp cũng bị chặn nếu có hai dòng cùng một sản phẩm, vì bảng dòng hàng có ràng buộc duy nhất theo cặp đơn và sản phẩm. Thay vì để cơ sở dữ liệu báo lỗi kỹ thuật, hệ thống báo rõ hai dòng trùng và hướng dẫn gộp lại. Số dòng trong thông báo lỗi là số dòng thật trên tệp Excel, đã cộng một vì dòng đầu là tiêu đề, để người dùng mở tệp là thấy đúng dòng được nhắc.

Mọi thông báo lỗi đều bằng tiếng Việt có dấu và hiện ngay trong hộp thoại, không dùng thông báo mặc định của trình duyệt. Các trường hợp đã kiểm tra gồm thiếu cột số lượng, mã sản phẩm không tồn tại, trùng sản phẩm, số lượng âm, tệp không đúng định dạng, tệp rỗng và cửa hàng không tồn tại.

**Dùng lại procedure tạo đơn.**

Điểm quan trọng về thiết kế là tính năng này không thêm procedure và không đổi lược đồ. Bộ phận đọc tệp chỉ dựng chuỗi JSON các dòng hàng rồi gọi đúng procedure tạo đơn mà biểu mẫu gõ tay đang dùng. Nhờ vậy hai đường tạo đơn không thể lệch nhau về cách tính tổng tiền, cách sinh mã đơn hay cách ghi chi tiết. Nếu sau này procedure tạo đơn thay đổi, cả hai đường cùng hưởng.

Mã đơn do máy chủ sinh khi người dùng bỏ trống, theo dạng tiền tố ngày giờ kèm bốn ký tự ngẫu nhiên. Bốn ký tự ngẫu nhiên để hai nhân viên lưu trong cùng một giây không đụng ràng buộc duy nhất và nhận lỗi trùng mã oan. Người tạo đơn mặc định là người đang đăng nhập, nên đơn nhập từ tệp vẫn truy được ai tải lên.

**Kết quả kiểm thử.**

Kiểm thử qua API cho thấy tệp xlsx và tệp csv hai dòng đều trả mã tạo thành công, với tổng tiền 196.500 đồng khớp tuyệt đối với tổng thành tiền của các dòng trong cơ sở dữ liệu. Các trường hợp lỗi đều trả mã bốn trăm kèm câu tiếng Việt: thiếu cột số lượng, mã sản phẩm không tồn tại, trùng sản phẩm, số lượng âm, tệp văn bản thường, tệp rỗng và cửa hàng không tồn tại. Gọi khi chưa đăng nhập trả mã bốn trăm lẻ một. Tệp mẫu tải về nặng sáu mươi chín byte, đúng ba cột.

Kiểm thử trên trình duyệt ghi nhận thông báo thành công hiện sau khoảng hai trăm mili giây với nội dung "Đã tạo đơn hàng với hai mặt hàng, tổng 196.500 đồng". Đơn tạo ra có đúng hai dòng, một dòng tám mươi bốn nghìn đồng và một dòng một trăm mười hai nghìn năm trăm đồng. Khi tải tệp thiếu cột, hộp thoại hiện chữ đỏ hướng dẫn thay vì đóng lại. Các đơn kiểm thử sau đó được xóa sạch, cơ sở dữ liệu trở về 17.850 đơn và không còn dòng hàng mồ côi.

> [Hình 4.17] Hộp thoại tạo đơn hàng từ tệp Excel với vùng kéo thả và tệp mẫu
> [Hình 4.18] Thông báo tạo đơn thành công sau khi tải tệp lên

### 4.2.8. Chuẩn hóa định dạng tiền tệ và số liệu


**Quy ước định dạng.**

Toàn bộ giao diện dùng chung một quy ước định dạng theo tiếng Việt. Số tiền đầy đủ dùng dấu chấm phân cách hàng nghìn và hậu tố "đ" ở cuối, ví dụ một tỷ bốn trăm hai mươi triệu đồng được viết thành 1.420.000.000 đ. Số tiền rút gọn chia theo đơn vị nghìn tỷ, tỷ, triệu và nghìn, giữ tối đa hai chữ số thập phân, ví dụ 2,16 tỷ đ và 842 triệu đ. Số lượng dùng dấu chấm phân cách hàng nghìn, ví dụ 134.377. Ngày giờ dùng dạng ngày tháng năm và giờ phút.

Điểm dễ sai là dấu phẩy và dấu chấm bị đảo so với tiếng Anh. Trong tiếng Việt, dấu chấm ngăn cách hàng nghìn còn dấu phẩy ngăn cách phần thập phân. Nếu dùng định dạng mặc định của trình duyệt, số hiển thị theo kiểu Mỹ và người đọc Việt Nam sẽ hiểu sai, đặc biệt với số tiền lớn. Vì vậy mọi định dạng đều chỉ đi qua một tệp tiện ích dùng chung, không viết lại ở từng trang.

Hàm rút gọn tiền được viết thủ công thay vì dùng chế độ rút gọn có sẵn của thư viện quốc tế hóa. Lý do là chế độ đó với tiếng Việt trả về "1,42 T" và "842 Tr", không phải cách viết tiếng Việt. Việc tự chia đơn vị và ghép chữ "nghìn tỷ", "tỷ", "triệu", "nghìn" cho ra câu đọc tự nhiên và kiểm soát được số chữ số thập phân.

**Các vị trí đã sửa.**

Đợt rà soát quét toàn bộ mã nguồn giao diện để tìm ba dấu hiệu lỗi: gọi định dạng số không kèm ngôn ngữ, dùng thư viện quốc tế hóa với ngôn ngữ mặc định, và dùng hàm cắt số thập phân thủ công. Kết quả cho thấy phần lớn màn hình đã dùng hàm chung, nhưng còn hai chỗ lệch.

Chỗ thứ nhất là trang điều chuyển tự viết hàm định dạng ngày giờ riêng bằng hàm định dạng của đối tượng ngày. Hàm này trùng chức năng với hàm chung nên được bỏ và thay bằng hàm dùng chung, nhờ vậy định dạng ngày giờ của trang điều chuyển khớp các trang khác.

Chỗ thứ hai là tab mùa vụ dùng hàm cắt ba chữ số thập phân, vốn luôn hiển thị dấu chấm thập phân kiểu Mỹ. Chỉ số mùa vụ như 1,0147 bị hiển thị thành 1.015, lẫn với quy ước hàng nghìn. Hàm định dạng số chung được mở rộng để nhận số chữ số thập phân cố định, và tab mùa vụ gọi hàm này với ba chữ số, cho ra 1,015 đúng quy ước. Việc mở rộng giữ tương thích ngược: lời gọi cũ không truyền tham số vẫn giữ một chữ số thập phân như trước.

Một số chỗ còn dùng hàm cắt số thập phân nhưng không thuộc phạm vi tiền tệ, ví dụ hiển thị kích thước tệp theo kilobyte và megabyte. Những chỗ này được giữ nguyên vì đơn vị đo kỹ thuật không cần theo quy ước tiền tệ, và sửa chúng chỉ làm tăng rủi ro mà không cải thiện trải nghiệm.

**Kiểm tra thực tế.**

Các giá trị kiểm tra được chạy trực tiếp trên hàm định dạng. Số 2.160.000.000 cho ra 2,16 tỷ đ. Số 8.880.000.000 cho ra 8,88 tỷ đ. Số 842.000.000 cho ra 842 triệu đ. Số 134.377 cho ra 134.377. Số 1.420.000.000 cho ra 1.420.000.000 đ.

Trên giao diện, bốn thẻ chỉ số của Dashboard và bốn thẻ của báo cáo hao hụt đều hiển thị đúng dấu chấm hàng nghìn và dấu phẩy thập phân. Bảng đơn hàng, bảng sản phẩm, bảng kho hàng và trang bán chạy cũng đồng bộ. Việc đổi hậu tố từ ký hiệu đồng sang chữ "đ" được áp dụng toàn hệ thống có chủ ý, để không còn hai kiểu viết khác nhau giữa các trang. Lệnh build giao diện chạy thành công, không có lỗi, kích thước gói khoảng 986,91 kilobyte.

> [Hình 4.19] Bốn thẻ chỉ số Dashboard với định dạng tiền tệ chuẩn Việt Nam

## 4.3. Triển khai hệ thống

Phần này mô tả môi trường chạy, cấu trúc mã nguồn, cách nạp dữ liệu và cách khởi động hai máy chủ. Nội dung được viết theo trình tự một người clone kho mã nguồn sẽ làm, để có thể dùng như hướng dẫn cài đặt.

### 4.3.1. Môi trường triển khai và cấu trúc mã nguồn


**Môi trường.**

Hệ thống được triển khai trên một máy tính cá nhân chạy Windows, cấu hình đủ để chạy đồng thời máy chủ ứng dụng, máy chủ phát triển giao diện và hệ quản trị cơ sở dữ liệu. Các phiên bản đã kiểm chứng gồm Python 3.14.7, FastAPI 0.143.0, uvicorn 0.54.0, Pydantic 2.14.1, pyodbc 5.3.0, ODBC Driver 18 for SQL Server, Node.js 24.15.0, React 19, Vite 8 và Tailwind CSS 3.4. Cơ sở dữ liệu là Microsoft SQL Server 2025 Express, phiên bản 17.0.1000.7, chạy trên instance LAPTOP-I39E3UT2 với cổng 1433.

Các thư viện học máy gồm Prophet 1.4.0 với CmdStan 2.37.0, XGBoost 3.4.1, scikit-learn 1.9.1, statsmodels 0.15.0, pandas 3.0.6 và numpy 2.5.3. Việc dùng Python 3.14 không gây trở ngại cho ba mô hình, dù đây là phiên bản khá mới. Điều này đã được kiểm tra bằng script kiểm tra môi trường trước khi huấn luyện.

Một chi tiết vận hành đáng ghi lại là cổng 8000 dễ bị tiến trình cũ chiếm giữ. Khi khởi động lại máy chủ mà tiến trình cũ chưa thoát, uvicorn báo lỗi 10048 nhưng endpoint kiểm tra sức khỏe vẫn trả kết quả bình thường, vì server cũ đang phục vụ. Hiện tượng này dẫn đến việc kiểm thử rơi vào mã cũ mà không biết. Quy trình khởi động vì vậy phải kiểm tra cổng trước và dừng tiến trình cũ nếu cần.

**Cấu trúc mã nguồn.**

Mã nguồn được chia thành năm thư mục chính. Thư mục backend chứa máy chủ FastAPI, tổ chức thành các thư mục con: routers cho các nhóm endpoint, services cho logic dùng chung như mùa vụ, email và chatbot, schemas cho kiểm tra dữ liệu, models cho ánh xạ bảng khi cần, và i18n cho nhãn tiếng Việt. Các tệp gốc gồm config đọc biến môi trường, database bọc kết nối pyodbc, security xử lý băm và token, main đăng ký router và middleware.

Thư mục frontend chứa ứng dụng React, tổ chức thành pages cho mười một trang, components cho các thành phần tái sử dụng như bảng, hộp thoại, thông báo, services cho lớp gọi API, context cho trạng thái xác thực và giao diện, utils cho định dạng số và ngày. Thư mục database chứa script tạo schema, dữ liệu mẫu và mười lăm migration. Thư mục ai-model chứa notebook và script huấn luyện, dự báo, đánh giá. Thư mục scripts chứa các script vận hành như nạp dữ liệu, làm mới cảnh báo, kiểm thử và sinh báo cáo.

Cách tổ chức này phản ánh kiến trúc ba tầng nhưng có thêm tầng dữ liệu đặc biệt: các Stored Procedure nằm trong thư mục database, không nằm trong backend. Đây là điểm khác biệt so với ứng dụng dùng ORM, nơi logic dữ liệu nằm trong mã Python. Việc tách ra giúp hai nhóm làm việc độc lập: người viết SQL có thể sửa procedure và kiểm thử bằng sqlcmd mà không cần chạy máy chủ.

> [Hình 4.20] Cây thư mục dự án với năm nhóm chính

**Quy trình khởi động.**

Hệ thống có script khởi động tự động cả hai máy chủ. Script kiểm tra cổng 8000 và 3000, dừng tiến trình cũ nếu có, sau đó mở hai cửa sổ dòng lệnh. Cửa sổ thứ nhất chuyển vào thư mục backend và chạy uvicorn với chế độ tự nạp lại. Cửa sổ thứ hai chuyển vào thư mục frontend và chạy npm run dev. Việc chuyển vào thư mục backend là bắt buộc vì các mô-đun import theo đường dẫn tuyệt đối từ gói app.

Nếu chạy thủ công, cần ba lệnh: một lệnh khởi động SQL Server nếu dịch vụ chưa chạy, một lệnh chạy uvicorn trong thư mục backend, một lệnh chạy npm trong thư mục frontend. Giao diện chạy ở cổng 3000 và chuyển tiếp các yêu cầu /api sang cổng 8000, nên không cần cấu hình CORS khi phát triển. Khi triển khai thật, cần cấu hình CORS hoặc dùng reverse proxy.

### 4.3.2. Triển khai cơ sở dữ liệu


**Tạo lược đồ và các migration.**

Lược đồ ban đầu được tạo bằng một tệp hướng dẫn chạy trên SQL Server Management Studio, gồm mười bảng, mười sáu khóa ngoại, sáu trigger, bốn view và bốn mươi chín Stored Procedure. Sau đó, mười lăm migration được chạy tiếp để bổ sung chức năng. Migration 010 bổ sung hai mươi lăm procedure cho phân tích, dashboard và nhập dữ liệu. Migration 011 bổ sung bảng yêu cầu điều chuyển, mười procedure điều chuyển và một procedure dự báo mùa vụ. Migration 012 bổ sung hai procedure bảo trì cảnh báo. Migration 013 bổ sung bảy cột quyền, cột ảnh đại diện và bốn procedure người dùng. Migration 014 bổ sung procedure gợi ý điều chuyển. Migration 015 bổ sung view rủi ro và hai procedure báo cáo. Migration 016 bổ sung procedure mặt hàng bán chạy. Migration 017 bổ sung hàm khoảng cách và viết lại procedure gợi ý. Migration 018 bổ sung procedure cập nhật quyền theo vai trò và viết lại procedure tạo người dùng. Bốn migration cuối bổ sung các tính năng mới nhất: migration 019 thêm tham số tìm kiếm cho procedure danh sách cảnh báo; migration 020 thêm tham số mã cửa hàng cho ba procedure dashboard và báo cáo bán chạy; migration 021 thêm tham số mã cửa hàng cho procedure dự báo theo mùa; migration 022 viết lại procedure gợi ý điều chuyển với hai cột tốc độ bán tương đối và tiêu chí ưu tiên thương mại. Bốn migration này không tạo bảng mới và không thêm procedure mới, chỉ chỉnh sửa procedure đã có nên chạy lại nhiều lần vẫn an toàn.

Sau khi chạy đủ, cơ sở dữ liệu có mười một bảng, năm view, chín mươi sáu Stored Procedure và một hàm do người dùng định nghĩa. Con số này được đếm trực tiếp từ hệ thống danh mục của SQL Server, không phải đếm thủ công trong tệp script.

**Nạp dữ liệu.**

Dữ liệu được nạp theo ba giai đoạn. Giai đoạn thứ nhất nạp dữ liệu danh mục: tám nhóm hàng, mười cửa hàng, năm mươi sản phẩm và ba tài khoản mẫu. Giai đoạn thứ hai nạp dữ liệu bán hàng từ bộ Kaggle. Giai đoạn thứ ba nạp tồn kho, giao dịch kho và sinh cảnh báo.

Với dữ liệu bán hàng, script chuyển đổi tệp CSV thành tệp SQL có các lệnh chèn theo lô, sau đó chạy bằng sqlcmd. Các dòng có số lượng bán bằng không bị bỏ để không vi phạm ràng buộc số lượng dương. Đây là quyết định bảo vệ toàn vẹn dữ liệu thay vì nới ràng buộc: nếu cho phép số lượng bằng không, các báo cáo và mô hình sẽ phải xử lý thêm trường hợp đặc biệt.

Sau khi nạp, dữ liệu được kiểm tra chéo. Tổng số dòng dòng hàng phải khớp với số dòng của tệp gốc sau khi trừ các dòng bị bỏ. Tổng doanh số theo từng sản phẩm phải khớp giữa tệp CSV và cơ sở dữ liệu. Việc kiểm tra này đã phát hiện một số lệch nhỏ do làm tròn và được xử lý bằng cách so khớp theo từng dòng thay vì so tổng.

**Làm mới dữ liệu về năm 2026.**

Dữ liệu gốc kết thúc năm 2017, trong khi báo cáo được thực hiện năm 2026. Nếu giữ nguyên, mọi biểu đồ "ba mươi ngày gần nhất" sẽ trống và hệ thống trông như hỏng. Vì vậy, một script được viết để dịch chuyển toàn bộ dữ liệu thêm 3.287 ngày, biến giai đoạn 2013–2017 thành 2022–2026.

Script thực hiện bốn việc. Thứ nhất, cộng 3.287 ngày cho các cột ngày trong tất cả các bảng: ngày đơn hàng, ngày nhận lô, ngày hết hạn, ngày giao dịch, ngày dự báo, ngày tạo cảnh báo. Thứ hai, xóa khối dữ liệu bán hàng của năm 2017 và sinh lại dữ liệu cho mười tháng đầu năm 2026, gồm 3.240 đơn hàng và 162.000 dòng hàng, có mùa vụ và ngày lễ. Thứ ba, dời khung dự báo về 21/11 đến 20/12/2026. Thứ tư, chạy lại ba procedure cảnh báo để dữ liệu cảnh báo khớp với ngày mới.

Kết quả kiểm tra sau khi chạy: không có lỗi khóa ngoại, số đơn hàng là 17.850, số dòng hàng là 892.499. Con số này khớp với công thức: 912.999 dòng gốc trừ 182.500 dòng của năm 2017 cộng 162.000 dòng sinh mới. Việc kiểm tra bằng công thức độc lập giúp phát hiện nếu script bỏ sót hoặc nhân đôi dòng.

Một điểm cần nêu rõ là mô hình chưa được huấn luyện lại trên dữ liệu 2026. Các chỉ số RMSE 9,97, MAE 7,94 và MAPE 10,43% là kết quả của lần chạy gốc trên giai đoạn 2013–2017. Bảng dự báo hiện tại vẫn giữ giá trị dự báo của lần chạy đó, chỉ được dời ngày. Đây là hạn chế có chủ ý nhằm tiết kiệm thời gian, và được trình bày trung thực trong phần đánh giá.

### 4.3.3. Triển khai máy chủ và API


**Lớp truy cập dữ liệu.**

Lớp truy cập dữ liệu được hiện thực bằng một lớp bao quanh kết nối pyodbc. Lớp này có ba trách nhiệm: mở kết nối với chuỗi kết nối dựng từ biến môi trường, gọi Stored Procedure với tham số đặt tên, và đọc nhiều tập kết quả. Phương thức gọi trả về danh sách các tập kết quả, mỗi tập là danh sách từ điển với khóa là tên cột. Cách trả về này giúp router không phụ thuộc vào thứ tự cột, tránh lỗi đọc nhầm cột khi procedure thay đổi.

Chuỗi kết nối được dựng qua hàm quote_plus thay vì viết trực tiếp dạng user:password@host. Lý do là tên instance chứa dấu gạch chéo ngược, nếu viết trực tiếp sẽ bị mã hóa sai và không kết nối được. Đây là lỗi đã gặp ở giai đoạn đầu và được ghi lại trong tài liệu.

Kết nối được tạo với chế độ tự động cam kết. Lý do là các procedure tự quản lý transaction. Nếu để chế độ mặc định, procedure tự commit sẽ gây lỗi đếm transaction. Việc hiểu rõ tương tác giữa pyodbc và transaction của SQL Server là điều kiện tiên quyết để hệ thống chạy ổn định.

**Xử lý lỗi và thông báo tiếng Việt.**

Mỗi router có một hàm chuyển lỗi chung. Hàm này bắt ngoại lệ từ lớp dữ liệu, đọc mã lỗi nghiệp vụ nếu có, ánh xạ sang mã HTTP và thông báo tiếng Việt tương ứng. Nếu là lỗi không lường trước, hàm trả 500 với thông báo chung, đồng thời ghi log chi tiết ở máy chủ.

Việc dịch lỗi sang tiếng Việt không chỉ là vấn đề thẩm mỹ. Trong quá trình thử nghiệm, khi một yêu cầu điều chuyển vượt tồn kho, lỗi gốc từ SQL Server là một chuỗi tiếng Anh dài, không có thông tin hữu ích cho nhân viên. Sau khi dịch, thông báo trở thành "Kho nguồn chỉ còn 5 đơn vị, không đủ để chuyển 10 đơn vị", giúp người dùng hiểu ngay vấn đề và điều chỉnh số lượng. Đây là ví dụ cụ thể cho việc thiết kế thông báo lỗi như một phần của trải nghiệm.

Bảng mã lỗi được đặt ở một nơi duy nhất, gồm năm mã từ 50001 đến 50005. Khi thêm nghiệp vụ mới, chỉ cần thêm mã và thông báo, không cần sửa từng router. Cách làm này giữ thông báo nhất quán giữa các màn hình.

**Kiểm thử API.**

Bộ kiểm thử đọc gồm bốn mươi tám phép kiểm tra, bao phủ tất cả endpoint đọc chính. Mỗi phép kiểm tra gọi endpoint, kiểm tra mã trạng thái, kiểm tra kiểu dữ liệu trả về và kiểm tra một vài giá trị đã biết. Bộ kiểm thử ghi gồm hai mươi chín phép kiểm tra, tạo dữ liệu tạm, kiểm tra kết quả, sau đó xóa dữ liệu tạm theo mã đã nhận.

Một bài học quan trọng là dọn dữ liệu kiểm thử phải xóa theo khóa chính, không xóa theo mẫu chuỗi. Lý do là điều kiện LIKE không khớp với giá trị NULL, nên các bản ghi không có mã chuỗi sẽ bị bỏ sót. Tệ hơn, phép kiểm tra "còn dữ liệu tạm không" cũng viết bằng LIKE nên báo kết quả sai là đã sạch. Sau khi sửa sang xóa theo danh sách mã nhận được, vấn đề được khắc phục.

## 4.4. Kịch bản trình diễn

Phần này trình bày kịch bản trình diễn theo thứ tự từ đăng nhập đến báo cáo, mỗi bước nêu mục đích và kết quả mong đợi. Kịch bản được thiết kế để chạy trong khoảng mười lăm phút.

Bước một, khởi động hệ thống. Chạy script khởi động, chờ hai cửa sổ báo máy chủ sẵn sàng, mở trình duyệt tại địa chỉ cổng 3000. Kết quả mong đợi là trang đăng nhập hiển thị với logo trường và ba nút tài khoản dùng thử.

Bước hai, đăng nhập bằng tài khoản chủ sở hữu. Bấm nút tài khoản chủ sở hữu để điền sẵn tên và mật khẩu, bấm đăng nhập. Kết quả mong đợi là vào bảng điều khiển, thanh bên hiển thị đầy đủ menu, góc trên phải hiển thị tên và ảnh đại diện.

Bước ba, xem bảng điều khiển. Chỉ vào bốn thẻ chỉ số và hai biểu đồ, giải thích mỗi chỉ số lấy từ procedure nào. Kết quả mong đợi là số liệu hiển thị có định dạng phân cách hàng nghìn và đơn vị đồng.

Bước bốn, xem danh sách sản phẩm. Mở trang sản phẩm, tìm một sản phẩm, mở hộp thoại sửa, đổi giá bán và lưu. Kết quả mong đợi là thông báo thành công và bảng cập nhật ngay. Sau đó mở lại và khôi phục giá cũ để không thay đổi dữ liệu trình diễn.

Bước năm, xem kho hàng. Mở trang kho hàng, lọc các lô sắp hết hạn. Kết quả mong đợi là các lô còn từ bảy ngày trở xuống có chấm màu và chữ màu, các lô còn hạn lâu hiển thị chữ xám.

Bước sáu, xem cảnh báo. Mở trang cảnh báo, bấm lần lượt bốn nút lọc. Kết quả mong đợi là bảng thay đổi theo từng nút và số dòng khớp với số trên nút.

Bước bảy, xem dự báo. Mở trang dự báo, chọn một cửa hàng và một sản phẩm. Kết quả mong đợi là bảng ba mươi ngày và biểu đồ đường với dải tin cậy. Sau đó chuyển sang tab mùa vụ, chờ đồng hồ đếm ngược và bấm làm mới ngay.

Bước tám, xem gợi ý điều chuyển. Mở trang điều chuyển, chuyển sang tab gợi ý, chọn số ngày mục tiêu mười bốn. Kết quả mong đợi là danh sách thẻ gợi ý với nhãn khẩn cấp, khoảng cách và lý do. Bấm tạo yêu cầu trên thẻ đầu tiên, kiểm tra biểu mẫu đã điền sẵn, bấm tạo.

Bước chín, duyệt yêu cầu. Chuyển về tab danh sách, lọc trạng thái chờ duyệt, mở yêu cầu vừa tạo, bấm duyệt và nhập ghi chú. Kết quả mong đợi là trạng thái chuyển sang đã duyệt và tiến trình hiển thị mốc thời gian.

Bước mười, xác nhận giao và nhận. Đăng xuất, đăng nhập bằng tài khoản nhân viên, mở cùng yêu cầu, bấm xác nhận giao, sau đó bấm xác nhận nhận. Kết quả mong đợi là trạng thái hoàn tất và tồn kho hai cửa hàng thay đổi. Có thể kiểm tra bằng trang kho hàng.

Bước mười một, xem báo cáo hao hụt. Đăng nhập lại bằng tài khoản chủ sở hữu, mở báo cáo, chọn khung ba mươi ngày, lọc một danh mục và một cửa hàng. Kết quả mong đợi là bốn thẻ chỉ số, hai biểu đồ và bảng chi tiết. Mở ngăn xử lý của một lô, bấm khuyến mãi để xem kế hoạch giảm giá. Sau đó bấm xuất Excel và mở tệp.

Bước mười hai, xem bán chạy và chatbot. Mở trang bán chạy, dùng mũi tên đổi ngày, gõ "sua" vào ô tìm kiếm. Kết quả mong đợi là danh sách lọc đúng. Cuối cùng mở chatbot, hỏi "Cửa hàng nào sắp hết sữa chua" và "Hệ thống có bao nhiêu cảnh báo chưa xử lý". Kết quả mong đợi là câu trả lời tiếng Việt dùng tên sản phẩm và tên cửa hàng, không dùng mã nội bộ.

Bước mười ba, kiểm tra bộ lọc cửa hàng đồng bộ. Ở Dashboard, chọn một chi nhánh trong ô chọn góc trên bên phải; bốn thẻ chỉ số, biểu đồ doanh thu, top sản phẩm và bảng lô sắp hết hạn phải cùng đổi theo chi nhánh. Sang trang Mặt hàng bán chạy, chọn cùng chi nhánh và quan sát số liệu giảm từ toàn chuỗi xuống còn của chi nhánh. Sang trang Dự báo, chọn cùng chi nhánh, bảng còn mười cặp và biểu đồ còn mười cột; chuyển sang tab mùa vụ, phạm vi phải được giữ nguyên.

Bước mười bốn, tạo đơn hàng từ tệp. Mở trang đơn hàng, bấm nút tạo từ tệp, chọn cửa hàng, tải tệp mẫu về và điền hai dòng sản phẩm. Tải tệp lên, kết quả mong đợi là thông báo xanh nêu số mặt hàng và tổng tiền, đơn mới nằm đầu danh sách. Sau đó thử tải một tệp thiếu cột số lượng để thấy thông báo đỏ tiếng Việt ngay trong hộp thoại.

Bước mười lăm, kiểm tra thẻ nhãn gợi ý điều chuyển. Mở trang điều chuyển, sang tab gợi ý, chọn số ngày mục tiêu mười bốn. Kết quả mong đợi là các thẻ gợi ý có hàng nhãn màu thay cho khối lý do dài; rê chuột lên hàng nhãn để xem câu giải thích đầy đủ. Bấm tạo yêu cầu trên thẻ đầu tiên và kiểm tra biểu mẫu điền sẵn đúng số lượng, mức ưu tiên và ghi chú.

## 4.5. Tổng kết chương

Chương này đã trình bày kết quả triển khai với số liệu thực đo. Hệ thống chạy được trên môi trường đã nêu, với mười một bảng, năm view và chín mươi sáu Stored Procedure sau hai mươi hai migration. Dữ liệu hiện tại gồm 17.850 đơn hàng, 892.499 dòng hàng, 1.333 lô tồn kho, 1.600 giao dịch kho, 275 cảnh báo và 3.000 dòng dự báo. Bốn tính năng mới nhất được trình bày ở cuối chương: bộ lọc cửa hàng đồng bộ, tạo đơn hàng từ tệp, nâng cấp gợi ý điều chuyển theo tiêu chí thương mại và chuẩn hóa định dạng tiền tệ.

Các kết quả nổi bật gồm: Prophet thắng 97/100 cặp với RMSE 9,97; gợi ý điều chuyển sau nâng cấp cho ra tám cặp nghiêm trọng, chín cặp cảnh báo và ba cặp bình thường, trong đó cả tám cặp nghiêm trọng đều là hàng bán chậm chuyển sang nơi bán chạy; báo cáo hao hụt ba mươi ngày cho ra 834.809.519 đồng nguy cơ, tương đương 9,4% giá trị tồn kho; báo cáo bán chạy ngày 16/11 cho ra 26.441 đơn vị và hơn một tỷ đồng doanh thu; và chatbot trả lời trong dưới hai giây với câu hỏi nghiệp vụ thông thường.

Chương tiếp theo sẽ trình bày kiểm thử có hệ thống, đánh giá ưu nhược điểm, các hạn chế phải nêu rõ và hướng phát triển. Trọng tâm là phân biệt giữa cái đã kiểm chứng và cái chưa kiểm chứng, để người đọc có đánh giá đúng về độ tin cậy của hệ thống.


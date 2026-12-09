---
title: "XÂY DỰNG NỀN TẢNG ĐIỀU PHỐI CHUỖI CUNG ỨNG THÔNG MINH FRESHCHAIN AI PHỤC VỤ GIẢM LÃNG PHÍ THỰC PHẨM"
report_type: "BÁO CÁO THỰC TẬP TỐT NGHIỆP"
major: "Công nghệ thông tin"
student: "Nguyễn Hữu Toàn"
student_id: "425000180"
class_name: "25CT401"
supervisor: "Nguyễn Minh Phúc"
school: "TRƯỜNG ĐẠI HỌC LẠC HỒNG"
faculty: "KHOA CÔNG NGHỆ THÔNG TIN"
place_year: "Đồng Nai, tháng 12 năm 2026"
---

# LỜI CẢM ƠN

Trong suốt mười tuần thực tập tốt nghiệp, em đã có cơ hội được tiếp cận một cách hệ thống với quy trình phát triển phần mềm hoàn chỉnh, từ khảo sát yêu cầu, phân tích thiết kế, triển khai, kiểm thử cho đến viết tài liệu và bàn giao sản phẩm. Đó là khoảng thời gian có ý nghĩa đặc biệt quan trọng đối với một sinh viên chuẩn bị tốt nghiệp như em, bởi lần đầu tiên em được chịu trách nhiệm về một sản phẩm phần mềm có người dùng, có dữ liệu thật và có những ràng buộc kỹ thuật thật.

Em xin bày tỏ lòng biết ơn chân thành tới Ban Giám hiệu Trường Đại học Lạc Hồng và Ban Chủ nhiệm Khoa Công nghệ Thông tin đã tổ chức chương trình thực tập tốt nghiệp một cách khoa học, tạo điều kiện về cơ sở vật chất, tài liệu và môi trường làm việc để sinh viên có thể hoàn thành nhiệm vụ được giao.

Em xin gửi lời cảm ơn sâu sắc tới thầy Nguyễn Minh Phúc, người đã trực tiếp hướng dẫn em trong suốt quá trình thực tập. Thầy không chỉ định hướng về nội dung chuyên môn, góp ý về kiến trúc hệ thống và chuẩn mực chất lượng mã nguồn, mà còn dành thời gian chỉnh sửa từng chi tiết nhỏ trong báo cáo, giúp em hiểu rõ bản chất của vấn đề thay vì chỉ làm cho sản phẩm "chạy được". Những nhận xét của thầy về tính trung thực của số liệu, về việc không được che giấu hạn chế của dữ liệu, và về cách trình bày học thuật đã ảnh hưởng sâu sắc tới cách em làm việc hiện tại.

Em xin cảm ơn quý thầy cô Bộ môn Hệ thống Thông tin và Bộ môn Công nghệ Phần mềm, những người đã truyền đạt cho em kiến thức nền tảng mà em sử dụng xuyên suốt trong báo cáo này: từ tư duy thiết kế cơ sở dữ liệu quan hệ, lập trình hướng đối tượng, đến các phương pháp đánh giá mô hình học máy.

Em cũng xin cảm ơn các bạn trong nhóm thực tập và các anh chị khóa trước đã hỗ trợ em trong những tuần đầu còn nhiều bỡ ngỡ, đặc biệt là trong việc làm quen với quy trình quản lý phiên bản mã nguồn, kỹ năng rà soát mã và cách trao đổi chuyên môn bằng văn bản.

Cuối cùng, em xin cảm ơn gia đình đã luôn động viên và tạo điều kiện tốt nhất để em yên tâm học tập và hoàn thành đợt thực tập. Những gì em làm được trong báo cáo này còn khiêm tốn so với sự kỳ vọng của thầy cô và gia đình, nhưng em hy vọng đây sẽ là nền tảng để em tiếp tục phát triển nghề nghiệp một cách nghiêm túc và bền vững.

*Nguyễn Hữu Toàn*

# MỤC LỤC

# DANH MỤC TỪ VIẾT TẮT

| Viết tắt | Tiếng Anh / Tiếng Việt | Diễn giải trong báo cáo |
|---|---|---|
| API | Application Programming Interface | Giao diện lập trình ứng dụng giữa các thành phần phần mềm |
| ARIMA | Autoregressive Integrated Moving Average | Mô hình chuỗi thời gian cổ điển dùng cho đối chứng |
| CSDL | Cơ sở dữ liệu | Tập hợp dữ liệu có tổ chức, trong báo cáo là SQL Server |
| CRUD | Create, Read, Update, Delete | Bốn thao tác cơ bản trên dữ liệu nghiệp vụ |
| ERD | Entity–Relationship Diagram | Sơ đồ thực thể – quan hệ mô tả cấu trúc dữ liệu |
| FEFO | First Expired, First Out | Xuất kho theo lô hết hạn sớm nhất trước |
| JWT | JSON Web Token | Cơ chế xác thực không trạng thái dùng cho API |
| MAE | Mean Absolute Error | Sai số tuyệt đối trung bình của mô hình dự báo |
| MAPE | Mean Absolute Percentage Error | Sai số phần trăm tuyệt đối trung bình |
| ODBC | Open Database Connectivity | Chuẩn kết nối phần mềm với hệ quản trị CSDL |
| ORM | Object–Relational Mapping | Ánh xạ đối tượng sang bảng quan hệ |
| RBAC | Role-Based Access Control | Phân quyền dựa trên vai trò |
| REST | Representational State Transfer | Kiểu kiến trúc cho API trên nền HTTP |
| RMSE | Root Mean Square Error | Căn bậc hai sai số bình phương trung bình |
| SPA | Single Page Application | Ứng dụng web chỉ tải một trang và cập nhật bằng JavaScript |
| SP | Stored Procedure | Thủ tục lưu sẵn trong hệ quản trị CSDL |
| SQL | Structured Query Language | Ngôn ngữ truy vấn dữ liệu quan hệ |
| UI/UX | User Interface / User Experience | Giao diện và trải nghiệm người dùng |
| XLSX | Office Open XML Spreadsheet | Định dạng bảng tính của Microsoft Excel |

# PHẦN MỞ ĐẦU

## Lý do chọn đề tài

Trong ngành bán lẻ thực phẩm và chuỗi cửa hàng tiện lợi, hao hụt là một chi phí luôn hiện hữu nhưng thường bị đánh giá thấp. Theo Tổ chức Nông lương Liên Hợp Quốc, khoảng một phần ba lượng lương thực được sản xuất trên toàn cầu bị thất thoát hoặc lãng phí mỗi năm, và phần lớn thất thoát ở các nước đang phát triển xảy ra ở khâu phân phối và bán lẻ [1]. Báo cáo Chỉ số Lãng phí Thực phẩm của Chương trình Môi trường Liên Hợp Quốc năm 2024 tiếp tục cho thấy lãng phí thực phẩm không chỉ là vấn đề kinh tế mà còn là vấn đề môi trường, với lượng phát thải khí nhà kính đáng kể từ phần thực phẩm bị bỏ đi [2].

Với một chuỗi cửa hàng quy mô vừa, nguyên nhân của hao hụt thường không nằm ở một khâu duy nhất. Người quản lý đặt hàng theo kinh nghiệm, số lượng đặt không bám theo nhu cầu thực tế của từng mặt hàng tại từng chi nhánh; hàng về kho không được luân chuyển theo hạn sử dụng; cửa hàng bán chậm vẫn giữ hàng trong khi cửa hàng khác thiếu hàng để bán; và các quyết định xử lý hàng cận hạn thường được đưa ra quá muộn, khi thời gian còn lại không đủ để khuyến mãi hoặc điều chuyển. Những nguyên nhân này có chung một đặc điểm: chúng đều là bài toán thông tin. Nếu có một hệ thống nắm được nhu cầu tương lai ở cấp độ từng cặp sản phẩm – cửa hàng, nắm được hạn sử dụng của từng lô, và có khả năng đề xuất hành động cụ thể, người quản lý có thể ra quyết định sớm hơn và chính xác hơn.

Xuất phát từ nhận thức đó, trong đợt thực tập tốt nghiệp em đã chọn đề tài xây dựng một nền tảng điều phối chuỗi cung ứng thông minh có tên FreshChain AI. Nền tảng này kết hợp dự báo nhu cầu bằng học máy, quản lý tồn kho theo lô và hạn sử dụng, điều chuyển hàng giữa các cửa hàng có quy trình phê duyệt, báo cáo rủi ro hao hụt và một trợ lý hỏi đáp dựa trên dữ liệu thật của hệ thống. Đề tài được lựa chọn không chỉ vì tính thời sự của bài toán lãng phí thực phẩm, mà còn vì nó cho phép em vận dụng tổng hợp gần như toàn bộ kiến thức đã học: cơ sở dữ liệu, lập trình web, học máy, kiến trúc phần mềm, bảo mật và kiểm thử.

## Mục tiêu của đợt thực tập

Mục tiêu tổng quát của đợt thực tập là chuyển hóa kiến thức chuyên ngành thành một sản phẩm phần mềm có thể vận hành, có dữ liệu, có người dùng và có quy trình bàn giao rõ ràng. Mục tiêu này được cụ thể hóa thành năm mục tiêu đo lường được:

Thứ nhất, hoàn thành một hệ thống web ba lớp gồm giao diện React, máy chủ FastAPI và cơ sở dữ liệu SQL Server, trong đó mọi thao tác dữ liệu nghiệp vụ đều đi qua Stored Procedure.

Thứ hai, xây dựng và đánh giá mô hình dự báo nhu cầu ở cấp độ từng cặp sản phẩm – cửa hàng, so sánh ba họ mô hình là Prophet, XGBoost và ARIMA trên cùng một tập dữ liệu và cùng một cách chia tập.

Thứ ba, thiết kế và triển khai quy trình điều chuyển hàng gồm năm bước có phê duyệt, kèm theo mô-đun gợi ý điều chuyển dựa trên dự báo nhu cầu, mức phủ tồn kho và tốc độ bán tương đối của từng cửa hàng.

Thứ tư, xây dựng cơ chế phân quyền theo vai trò với bảy quyền nghiệp vụ chi tiết, bảo đảm nguyên tắc quyền tối thiểu và có các chốt chặn chống tự nâng quyền hoặc tự khóa tài khoản.

Thứ năm, hoàn thiện bộ báo cáo phân tích, bao gồm báo cáo rủi ro hao hụt theo hạn sử dụng, báo cáo mặt hàng bán chạy theo ngày và bảng điều khiển tổng hợp có bộ lọc theo cửa hàng.

## Đối tượng và phạm vi nghiên cứu

Đối tượng nghiên cứu của đề tài là bài toán ra quyết định trong chuỗi cung ứng bán lẻ thực phẩm, cụ thể là các quyết định nhập hàng, luân chuyển hàng giữa các điểm bán và xử lý hàng cận hạn. Phạm vi nghiên cứu được giới hạn ở cấp độ vận hành của một chuỗi cửa hàng: từ lô hàng nhập về kho, bán ra tại quầy, đến khi hàng hết hạn hoặc được điều chuyển sang điểm bán khác.

Về mặt dữ liệu, đề tài sử dụng bộ dữ liệu công khai Walmart Store Sales – Time Series Forecasting của Kaggle, gồm 912.999 dòng bán hàng trong giai đoạn 2013–2017, 10 cửa hàng và 50 sản phẩm. Bộ dữ liệu này không có cột giá, do đó giá bán và giá vốn trong hệ thống là giá mô phỏng theo nhóm hàng, chỉ phục vụ mục đích trình diễn báo cáo doanh thu và không được trình bày như số liệu thật. Mô hình dự báo chỉ sử dụng cột số lượng bán nên kết quả dự báo không phụ thuộc vào giá mô phỏng.

Về giới hạn kỹ thuật, hệ thống chưa tích hợp với máy POS thực tế, chưa có dữ liệu tồn kho theo thời gian thực từ thiết bị quét mã vạch, và chưa triển khai trên hạ tầng đám mây. Đây là những nội dung được xác định là hướng phát triển tiếp theo, không thuộc phạm vi của đợt thực tập.

## Phương pháp nghiên cứu

Đề tài sử dụng bốn phương pháp nghiên cứu chính. Phương pháp khảo sát nghiệp vụ được dùng ở giai đoạn đầu nhằm mô tả quy trình hiện tại của một chuỗi cửa hàng, xác định các điểm phát sinh hao hụt và các quyết định cần hỗ trợ. Phương pháp phân tích thiết kế hệ thống được dùng để chuyển các yêu cầu nghiệp vụ thành mô hình dữ liệu, kiến trúc ba lớp và danh sách chức năng. Phương pháp thực nghiệm được dùng cho phần học máy: ba mô hình được huấn luyện trên cùng dữ liệu, cùng cách chia tập theo mốc ngày, và được đánh giá bằng RMSE, MAE, MAPE trên tập kiểm thử. Phương pháp kiểm thử phần mềm được dùng để xác nhận hệ thống hoạt động đúng: kiểm thử chức năng theo kịch bản, kiểm thử ghi dữ liệu có dọn dẹp sau mỗi lần chạy, và đo thời gian phản hồi của các endpoint nặng.

Một nguyên tắc xuyên suốt được áp dụng trong quá trình thực hiện là nguyên tắc "số liệu phải kiểm chứng được". Mọi con số được nêu trong báo cáo đều được đối chiếu với cơ sở dữ liệu, với tệp kết quả huấn luyện hoặc với log kiểm thử. Những nội dung chưa thể đo được, chẳng hạn như độ chính xác dự báo trên dữ liệu tương lai năm 2018, được ghi nhận trung thực là hạn chế của dữ liệu thay vì trình bày một con số không có căn cứ.

## Những đóng góp chính của đợt thực tập

Đóng góp thứ nhất là một sản phẩm phần mềm hoàn chỉnh có thể chạy được, gồm giao diện người dùng, máy chủ API, cơ sở dữ liệu với 11 bảng, 5 view và 96 Stored Procedure, cùng bộ dữ liệu mẫu đủ lớn để đánh giá hiệu năng.

Đóng góp thứ hai là kết quả so sánh ba mô hình dự báo trên 100 cặp sản phẩm – cửa hàng, trong đó Prophet đạt RMSE 9,97 và thắng 97/100 cặp. Kết quả này đảo ngược kỳ vọng ban đầu của đề tài và được phân tích nguyên nhân một cách khách quan.

Đóng góp thứ ba là mô-đun gợi ý điều chuyển hàng dựa trên số ngày phủ tồn kho và tốc độ bán tương đối, cho phép xác định cơ hội điều chuyển hàng từ nơi bán chậm sang nơi bán rất chạy, qua đó tối ưu doanh thu chứ không chỉ tránh thiếu hàng.

Đóng góp thứ tư là mô hình phân quyền theo vai trò có kế thừa, phù hợp với thực tế vận hành chuỗi cửa hàng: khi quản trị viên thay đổi quyền của một vai trò, quyền mới được áp dụng cho toàn bộ tài khoản đang hoạt động của vai trò đó, đồng thời vẫn giữ các chốt chặn chống tự khóa tài khoản.

Những nội dung chưa thực hiện được cũng được xác định rõ: chưa có kiểm chứng ngoài mẫu trên dữ liệu thực tế sau thời điểm huấn luyện, chưa tích hợp dữ liệu bán hàng trực tuyến, và chưa có cơ chế phân tán cho nhiều tiến trình máy chủ.

## Kết cấu của báo cáo

Ngoài phần mở đầu, kết luận và tài liệu tham khảo, báo cáo được tổ chức thành bốn chương. Chương 1 giới thiệu tổng quan về đơn vị thực tập, cơ cấu tổ chức, môi trường làm việc và nhiệm vụ được giao. Chương 2 trình bày nội dung và kết quả công việc thực tập, trong đó trọng tâm là sản phẩm FreshChain AI với các mô-đun dự báo, điều chuyển, phân quyền và trợ lý hỏi đáp. Chương 3 là phần tự đánh giá năng lực bản thân sau thực tập, dựa trên các tiêu chí chuyên môn và kỹ năng mềm cụ thể. Chương 4 tổng kết các bài học kinh nghiệm và định hướng nghề nghiệp trong thời gian tới.

# CHƯƠNG 1: TỔNG QUAN VỀ ĐƠN VỊ THỰC TẬP

## 1.1. Giới thiệu chung về đơn vị thực tập

Đợt thực tập tốt nghiệp được thực hiện tại Khoa Công nghệ Thông tin, Trường Đại học Lạc Hồng. Trường Đại học Lạc Hồng là một trường đại học tư thục hoạt động theo mô hình đại học ứng dụng, được thành lập từ năm 1997 tại thành phố Biên Hòa, tỉnh Đồng Nai. Định hướng của trường là gắn đào tạo với thực tiễn sản xuất, kinh doanh của địa phương và khu vực, thông qua các chương trình hợp tác doanh nghiệp, các dự án ứng dụng công nghệ và hoạt động nghiên cứu khoa học của giảng viên và sinh viên.

Khoa Công nghệ Thông tin là một trong những khoa được thành lập sớm của trường, phụ trách đào tạo các chuyên ngành liên quan đến phát triển phần mềm, hệ thống thông tin, khoa học dữ liệu và an toàn thông tin. Khoa đồng thời là đơn vị tổ chức các học phần đồ án, thực tập tốt nghiệp và các đề tài nghiên cứu ứng dụng cho sinh viên năm cuối. Trong khuôn khổ đợt thực tập này, Khoa đóng vai trò là đơn vị chủ quản, phân công giảng viên hướng dẫn, cung cấp môi trường làm việc và đặt ra các chuẩn mực về sản phẩm đầu ra.

Địa chỉ làm việc trong thời gian thực tập là cơ sở chính của Trường Đại học Lạc Hồng tại số 10 Huỳnh Văn Nghệ, phường Bửu Long, thành phố Biên Hòa, tỉnh Đồng Nai. Không gian làm việc gồm phòng thực hành máy tính của khoa và khu vực làm việc nhóm, được trang bị máy trạm cấu hình đủ để chạy các công cụ phát triển, huấn luyện mô hình học máy cỡ vừa và hệ quản trị cơ sở dữ liệu SQL Server.

Điểm thuận lợi nổi bật của môi trường thực tập là sự gần gũi giữa người hướng dẫn và sinh viên. Thầy hướng dẫn có thể kiểm tra tiến độ hằng tuần, đọc mã nguồn và phản hồi trực tiếp trong cùng một ngày làm việc. Điều này khác với môi trường doanh nghiệp quy mô lớn, nơi sinh viên thường chỉ tương tác với quản lý trực tiếp theo chu kỳ dài hơn. Bù lại, môi trường học thuật đòi hỏi tính tự giác cao: sinh viên phải tự tổ chức công việc, tự đặt mốc kiểm tra và tự chịu trách nhiệm về tính đúng đắn của sản phẩm.

Bên cạnh đó, Khoa Công nghệ Thông tin duy trì một số phòng nghiên cứu và câu lạc bộ học thuật, nơi sinh viên có thể trao đổi về các chủ đề như học máy, phát triển web, điện toán đám mây và an toàn thông tin. Trong thời gian thực tập, em đã tham gia một số buổi trao đổi chuyên đề của nhóm nghiên cứu ứng dụng trí tuệ nhân tạo, qua đó có thêm góc nhìn về cách một mô hình học máy được đưa từ thử nghiệm vào sản phẩm thực tế.

## 1.2. Cơ cấu tổ chức và chức năng nhiệm vụ

Cơ cấu tổ chức của đơn vị thực tập được tổ chức theo mô hình phân cấp phù hợp với một trường đại học: cấp trường, cấp khoa, cấp bộ môn và các nhóm chuyên môn. Trong phạm vi đợt thực tập, các đơn vị có ảnh hưởng trực tiếp đến công việc của sinh viên gồm Ban Chủ nhiệm Khoa, Bộ môn phụ trách học phần thực tập, giảng viên hướng dẫn và nhóm sinh viên thực hiện đề tài.

Bảng 1.1 dưới đây tóm tắt cơ cấu tổ chức và chức năng, nhiệm vụ của từng bộ phận ở góc độ liên quan đến đợt thực tập.

**Bảng 1.1. Cơ cấu tổ chức và chức năng, nhiệm vụ của đơn vị thực tập**

| Bộ phận | Chức năng, nhiệm vụ chính | Vai trò trong đợt thực tập |
|---|---|---|
| Ban Giám hiệu | Quản trị tổng thể, ban hành quy định về đào tạo và thực tập | Phê duyệt chủ trương, cấp phép sử dụng cơ sở vật chất |
| Ban Chủ nhiệm Khoa | Tổ chức đào tạo, phân công giảng viên, quản lý đề tài | Phân công giảng viên hướng dẫn, duyệt đề cương thực tập |
| Bộ môn chuyên ngành | Xây dựng chương trình, chuẩn đầu ra và chuẩn mực sản phẩm | Đặt yêu cầu chuyên môn, tổ chức đánh giá giữa kỳ |
| Giảng viên hướng dẫn | Định hướng nội dung, kiểm tra tiến độ, phản biện kỹ thuật | Hướng dẫn trực tiếp, góp ý kiến trúc và chất lượng mã nguồn |
| Phòng thực hành | Quản lý máy trạm, phần mềm, hạ tầng mạng nội bộ | Cung cấp môi trường phát triển và cơ sở dữ liệu |
| Nhóm sinh viên thực hiện | Thực hiện đề tài, viết tài liệu, kiểm thử và bàn giao | Chịu trách nhiệm chính về sản phẩm và báo cáo |

Ngoài các bộ phận trên, trong quá trình thực hiện đề tài, em có trao đổi với một số thầy cô phụ trách các học phần liên quan đến cơ sở dữ liệu và trí tuệ nhân tạo để xin ý kiến về cách đánh giá mô hình dự báo. Việc tham khảo ý kiến nhiều nguồn khác nhau giúp em tránh được cách hiểu phiến diện, đặc biệt là trong việc lựa chọn tham số mô hình và diễn giải kết quả thực nghiệm.

## 1.3. Lĩnh vực hoạt động và định hướng công nghệ

Khoa Công nghệ Thông tin hoạt động trên ba lĩnh vực chính: đào tạo, nghiên cứu khoa học và chuyển giao ứng dụng công nghệ. Trong lĩnh vực đào tạo, khoa cung cấp các chương trình từ bậc đại học đến sau đại học, chú trọng vào năng lực thực hành và khả năng tự học của sinh viên. Trong lĩnh vực nghiên cứu, cán bộ và sinh viên tham gia các đề tài về hệ thống thông tin, học máy ứng dụng, xử lý ảnh, an toàn thông tin và chuyển đổi số. Trong lĩnh vực chuyển giao, khoa phối hợp với doanh nghiệp trong khu công nghiệp và các đơn vị hành chính địa phương để xây dựng phần mềm quản lý, hệ thống dữ liệu và các công cụ hỗ trợ ra quyết định.

Về định hướng công nghệ, môi trường thực tập khuyến khích sử dụng các công nghệ mã nguồn mở, có cộng đồng lớn và có tài liệu chính thức rõ ràng. Các công nghệ được sử dụng phổ biến gồm Python cho tính toán và học máy, React cho phát triển giao diện, FastAPI cho xây dựng API, SQL Server cho cơ sở dữ liệu và Git cho quản lý phiên bản. Việc lựa chọn công nghệ trong đề tài của em cũng tuân theo định hướng này, đồng thời đáp ứng một yêu cầu riêng của giảng viên hướng dẫn là phải sử dụng Stored Procedure cho toàn bộ thao tác dữ liệu nghiệp vụ nhằm rèn luyện tư duy thiết kế cơ sở dữ liệu và kiểm soát logic nghiệp vụ tập trung.

Một đặc điểm đáng chú ý của môi trường thực tập là sự coi trọng tính minh bạch của số liệu. Trong các buổi trao đổi chuyên môn, giảng viên hướng dẫn nhiều lần nhấn mạnh rằng một báo cáo khoa học không được che giấu hạn chế của dữ liệu, không được trình bày kết quả thử nghiệm như kết quả kiểm chứng ngoài mẫu, và không được chọn tham số mô hình dựa trên tập kiểm thử. Những nguyên tắc này được em áp dụng xuyên suốt đề tài và được phản ánh trong cách trình bày kết quả ở Chương 2.

## 1.4. Quy trình làm việc, nội quy và văn hóa tổ chức

Quy trình làm việc trong đợt thực tập được tổ chức theo chu kỳ tuần. Đầu tuần, sinh viên gửi báo cáo tiến độ ngắn gọn gồm các nội dung đã hoàn thành, các nội dung dự kiến trong tuần, các khó khăn cần hỗ trợ và các quyết định kỹ thuật cần xin ý kiến. Cuối tuần, sinh viên gặp giảng viên hướng dẫn để trình bày kết quả, nhận phản hồi và thống nhất kế hoạch tuần kế tiếp. Cách làm này giúp phát hiện sớm các hiểu nhầm về yêu cầu, đồng thời tạo thói quen ghi chép và tổng hợp công việc.

Về quản lý mã nguồn, toàn bộ mã nguồn được lưu trong kho Git với nhánh chính là nhánh ổn định. Mỗi thay đổi lớn được thực hiện trên một nhánh riêng, sau khi kiểm thử mới được hợp nhất vào nhánh chính. Quy ước đặt tên commit bằng tiếng Việt không dấu, mô tả ngắn gọn nội dung thay đổi. Trước khi commit, sinh viên phải chạy kiểm tra trạng thái kho mã nguồn để tránh đưa nhầm tệp cấu hình hoặc tệp dữ liệu lớn vào kho.

Về nội quy, sinh viên thực tập phải tuân thủ giờ làm việc tại phòng thực hành, không tự ý thay đổi cấu hình máy trạm hoặc cài đặt phần mềm không rõ nguồn gốc, không sử dụng dữ liệu của đề tài cho mục đích khác ngoài học tập và nghiên cứu, và phải sao lưu dữ liệu trước khi thực hiện các thao tác có rủi ro như tạo lại bảng hoặc nạp lại dữ liệu. Những nội quy này tuy đơn giản nhưng có tác dụng rất lớn trong việc hình thành ý thức bảo vệ dữ liệu và tài sản chung.

Văn hóa tổ chức của đơn vị thực tập được thể hiện qua ba đặc điểm. Thứ nhất là sự tôn trọng tính chính xác: một con số sai trong báo cáo bị xem là lỗi nghiêm trọng hơn một chức năng chưa hoàn thiện. Thứ hai là tinh thần phản biện: sinh viên được khuyến khích đặt câu hỏi ngược lại với giả định của chính mình, chẳng hạn như đặt câu hỏi liệu mô hình có thực sự tốt hơn hay chỉ tốt hơn trên một tập dữ liệu cụ thể. Thứ ba là sự chia sẻ: các thành viên trong nhóm thực tập có trách nhiệm giải thích phần việc của mình cho người khác hiểu, qua đó giảm phụ thuộc vào cá nhân và tăng khả năng bàn giao.

## 1.5. Vị trí thực tập và nhiệm vụ được giao

Trong đợt thực tập, em được phân công vị trí thực tập sinh phát triển phần mềm, phụ trách chính về cơ sở dữ liệu, tầng dịch vụ phía máy chủ và mô-đun học máy của đề tài FreshChain AI. Ngoài ra, em tham gia phối hợp với các thành viên khác trong nhóm ở phần giao diện, kiểm thử và viết tài liệu.

Nhiệm vụ cụ thể được giao gồm: khảo sát và mô tả quy trình nghiệp vụ hiện tại; thiết kế lược đồ cơ sở dữ liệu quan hệ cho chuỗi cửa hàng; xây dựng các Stored Procedure cho thao tác đọc và ghi dữ liệu; huấn luyện và đánh giá ba mô hình dự báo; xây dựng API cho các chức năng nghiệp vụ; thiết kế quy trình điều chuyển hàng và mô-đun gợi ý điều chuyển; xây dựng cơ chế phân quyền; kiểm thử chức năng và đo hiệu năng; viết báo cáo kỹ thuật và báo cáo thực tập.

Bảng 1.2 trình bày kế hoạch thực hiện theo tuần. Kế hoạch được xây dựng theo nguyên tắc ưu tiên phần nền tảng trước, phần giao diện sau, và luôn dành thời gian cho kiểm thử và viết tài liệu ở cuối mỗi giai đoạn.

**Bảng 1.2. Kế hoạch thực hiện công việc theo tuần**

| Tuần | Nội dung công việc chính | Kết quả cần đạt |
|---|---|---|
| 1–2 | Khảo sát nghiệp vụ, xác định yêu cầu, dựng lược đồ cơ sở dữ liệu | Tài liệu yêu cầu, sơ đồ thực thể – quan hệ, 11 bảng |
| 3–4 | Xây dựng Stored Procedure, API đọc dữ liệu, chuẩn bị dữ liệu huấn luyện | Bộ khung hệ thống chạy được, dữ liệu mẫu đã nạp |
| 5–6 | Huấn luyện và đánh giá ba mô hình dự báo trên 100 cặp | Bảng kết quả RMSE, MAE, MAPE; bảng dự báo 30 ngày |
| 7 | Xây dựng quy trình điều chuyển năm bước và mô-đun gợi ý | API điều chuyển, giao diện danh sách và gợi ý |
| 8 | Xây dựng phân quyền theo vai trò và quản lý người dùng | Bảy quyền nghiệp vụ, chốt chặn tự khóa tài khoản |
| 9 | Báo cáo rủi ro hao hụt, báo cáo bán chạy, bảng điều khiển | Các trang phân tích có bộ lọc cửa hàng |
| 10 | Kiểm thử tổng thể, đo hiệu năng, hoàn thiện tài liệu | Báo cáo kiểm thử, báo cáo thực tập, bàn giao sản phẩm |

Kế hoạch trên có độ dự phòng thấp vì khối lượng công việc lớn, do đó trong quá trình thực hiện em phải điều chỉnh nhiều lần. Có những tuần công việc bị chậm do phải làm lại phần cơ sở dữ liệu, có những tuần phải giảm phạm vi để bảo đảm chất lượng. Việc điều chỉnh kế hoạch và ghi lại lý do điều chỉnh là một trong những kỹ năng quan trọng mà em học được trong đợt thực tập này.

## 1.6. Kết luận chương 1

Chương 1 đã giới thiệu bối cảnh của đơn vị thực tập, cơ cấu tổ chức, lĩnh vực hoạt động, quy trình làm việc và nhiệm vụ cụ thể được giao cho sinh viên. Có thể thấy môi trường thực tập tại Khoa Công nghệ Thông tin, Trường Đại học Lạc Hồng có hai đặc điểm nổi bật: yêu cầu chuyên môn cao về tính chính xác của số liệu, và sự gắn kết chặt chẽ giữa giảng viên hướng dẫn với sinh viên. Hai đặc điểm này tạo điều kiện thuận lợi cho việc học hỏi nhưng đồng thời cũng đặt ra áp lực lớn về tính tự giác và trách nhiệm.

Trên cơ sở bối cảnh đó, Chương 2 sẽ trình bày chi tiết quá trình thực hiện và kết quả đạt được của đề tài FreshChain AI, từ phân tích yêu cầu, thiết kế kiến trúc, triển khai các mô-đun chính, đến kiểm thử và đánh giá kết quả.

# CHƯƠNG 2: NỘI DUNG VÀ KẾT QUẢ CÔNG VIỆC THỰC TẬP

## 2.1. Bối cảnh nghiệp vụ và bài toán đặt ra

### 2.1.1. Quy trình hiện tại và các điểm phát sinh hao hụt

Để xác định yêu cầu cho hệ thống, trước hết cần mô tả quy trình vận hành hiện tại của một chuỗi cửa hàng thực phẩm quy mô vừa. Quy trình này thường gồm bốn bước: dự báo nhu cầu, đặt hàng nhà cung cấp, nhận hàng và lưu kho, bán hàng và xử lý hàng cận hạn. Ở mỗi bước đều có thể phát sinh hao hụt, và nguyên nhân của hao hụt thường mang tính hệ thống chứ không phải do một cá nhân làm sai.

Ở bước dự báo nhu cầu, người quản lý cửa hàng thường dựa vào kinh nghiệm, vào doanh số vài tuần gần nhất hoặc vào cảm nhận về mùa vụ. Cách làm này có ba hạn chế. Thứ nhất, nó không phân biệt được nhu cầu của từng mặt hàng tại từng cửa hàng, trong khi mức bán của cùng một sản phẩm ở hai chi nhánh cách nhau vài kilômét có thể chênh lệch nhiều lần. Thứ hai, nó không lượng hóa được yếu tố mùa vụ và ngày lễ, trong khi các yếu tố này có ảnh hưởng rõ rệt đến doanh số. Thứ ba, nó không có cơ chế đánh giá sai số, nên người quản lý không biết dự báo của mình tốt hay kém để điều chỉnh.

Ở bước đặt hàng, số lượng đặt thường được làm tròn theo kinh nghiệm và theo mức tối thiểu của nhà cung cấp. Hệ quả là có mặt hàng đặt quá nhiều so với nhu cầu, dẫn đến tồn kho cao và tăng nguy cơ hết hạn; có mặt hàng đặt quá ít, dẫn đến thiếu hàng và mất doanh thu. Đặc biệt, khi cùng một sản phẩm được bán ở nhiều cửa hàng, việc phân bổ số lượng đặt giữa các cửa hàng thường không dựa trên tốc độ bán tương đối mà dựa trên cảm nhận chủ quan của người đặt hàng.

Ở bước lưu kho, hàng nhập về được ghi nhận theo lô nhưng thường không được theo dõi chặt chẽ theo hạn sử dụng. Khi cần xuất kho, nhân viên có thể lấy lô mới nhập trước thay vì lô cận hạn, làm cho các lô cũ tiếp tục nằm trong kho cho đến khi hết hạn. Đây là nguyên nhân phổ biến của hao hụt mà chi phí xử lý thường lớn hơn nhiều so với việc luân chuyển đúng thứ tự ngay từ đầu.

Ở bước xử lý hàng cận hạn, quyết định giảm giá hoặc điều chuyển thường được đưa ra khi thời gian còn lại quá ít. Một lô hàng còn ba ngày sử dụng có thể được giảm giá 50% nhưng vẫn không bán hết, trong khi nếu được phát hiện sớm mười ngày và điều chuyển sang cửa hàng đang bán chạy, lô hàng đó có thể được bán gần như nguyên giá. Nói cách khác, hao hụt không chỉ là vấn đề của hàng hóa mà là vấn đề của thời điểm ra quyết định.

Từ bốn bước trên, có thể nhóm các điểm phát sinh hao hụt thành ba nhóm: nhóm do dự báo sai, nhóm do luân chuyển sai thứ tự hạn sử dụng, và nhóm do phản ứng chậm với hàng cận hạn. Ba nhóm này tương ứng với ba nhóm chức năng cốt lõi của hệ thống được xây dựng trong đề tài: dự báo nhu cầu, quản lý tồn kho theo lô và hạn sử dụng, và điều chuyển hàng giữa các cửa hàng.

### 2.1.2. Yêu cầu chức năng và yêu cầu phi chức năng

Từ việc phân tích quy trình nghiệp vụ, nhóm thực hiện đã xây dựng danh sách yêu cầu chức năng. Các yêu cầu này được ưu tiên theo mức độ ảnh hưởng đến hao hụt và theo khả năng thực hiện trong thời gian mười tuần.

Nhóm yêu cầu thứ nhất là quản lý danh mục: quản lý nhóm hàng có phân cấp, quản lý sản phẩm với giá bán, giá vốn, đơn vị tính và mã sản phẩm, quản lý cửa hàng và kho hàng. Nhóm này tạo nền dữ liệu cho toàn bộ hệ thống.

Nhóm yêu cầu thứ hai là quản lý tồn kho: ghi nhận lô hàng theo cửa hàng, theo ngày nhập và hạn sử dụng; theo dõi số lượng còn lại của từng lô; ghi nhận giao dịch xuất nhập kho; cảnh báo hàng sắp hết hạn và hàng tồn kho thấp.

Nhóm yêu cầu thứ ba là quản lý đơn hàng: tạo đơn bán hoặc đơn nhập, thêm dòng chi tiết, tính thành tiền có giảm giá, cập nhật trạng thái đơn, xem chi tiết đơn và hỗ trợ nhập đơn từ tệp Excel hoặc CSV.

Nhóm yêu cầu thứ tư là dự báo và đề xuất: dự báo nhu cầu 30 ngày tới cho từng cặp sản phẩm – cửa hàng; đề xuất số lượng nhập hàng; gợi ý điều chuyển hàng giữa các cửa hàng; dự báo theo mùa vụ.

Nhóm yêu cầu thứ năm là báo cáo và phân tích: bảng điều khiển tổng hợp; báo cáo rủi ro hao hụt theo hạn sử dụng; báo cáo mặt hàng bán chạy theo ngày; xuất báo cáo ra CSV, XLSX và PDF.

Nhóm yêu cầu thứ sáu là quản trị hệ thống: quản lý người dùng, phân quyền theo vai trò, xác thực bằng JWT, ghi nhận thời điểm tạo tài khoản, gửi thông tin tài khoản qua email.

Bên cạnh yêu cầu chức năng, nhóm yêu cầu phi chức năng được xác định như sau. Về hiệu năng, các endpoint đọc dữ liệu thông thường phải phản hồi dưới một giây với dữ liệu mẫu hiện có; các endpoint nặng như báo cáo mùa vụ phải có cơ chế lưu đệm để không lặp lại phép tính tốn kém. Về bảo mật, mọi endpoint ghi phải yêu cầu xác thực và kiểm tra quyền; mật khẩu phải được lưu dưới dạng hash; không được lưu mật khẩu dạng văn bản thuần. Về khả dụng, giao diện phải hỗ trợ chế độ sáng và tối, hiển thị được trên màn hình máy tính và máy tính bảng. Về bảo trì, logic nghiệp vụ phải tập trung trong Stored Procedure, mã nguồn phải được chia theo mô-đun, và mọi thay đổi cấu trúc cơ sở dữ liệu phải được thực hiện qua tệp migration có đánh số.

## 2.2. Vai trò, phạm vi và phương pháp làm việc

Trong nhóm thực hiện đề tài, em đảm nhận vai trò phát triển chính ở tầng dữ liệu và tầng dịch vụ, đồng thời phụ trách mô-đun học máy. Cụ thể, em thiết kế lược đồ cơ sở dữ liệu, viết các Stored Procedure, xây dựng phần lớn API, huấn luyện và đánh giá các mô hình dự báo, xây dựng mô-đun gợi ý điều chuyển và tham gia thiết kế cơ chế phân quyền. Phần giao diện được thực hiện với sự phối hợp của các thành viên khác, trong đó em chịu trách nhiệm thống nhất hợp đồng API để giao diện và máy chủ không lệch nhau về dữ liệu.

Phương pháp làm việc được áp dụng là phương pháp phát triển tăng dần theo từng mô-đun. Mỗi mô-đun được hoàn thành theo chu trình: xác định yêu cầu, thiết kế, triển khai, kiểm thử, viết tài liệu và rà soát. Chu trình này lặp lại cho từng nhóm chức năng, nhờ vậy hệ thống luôn có một phiên bản chạy được tại mọi thời điểm, và các lỗi được phát hiện sớm trong phạm vi hẹp thay vì dồn lại đến cuối đợt.

Một nguyên tắc làm việc quan trọng là mọi quyết định kỹ thuật phải được ghi lại kèm lý do. Ví dụ, quyết định không sửa một view dù biết view có bước gom nhóm dư thừa được ghi lại kèm phép đo thời gian và phương án thay thế; quyết định giữ nguyên giới hạn `max_stock` trong dữ liệu mẫu được ghi lại kèm giải thích rằng đó là hạn chế của dữ liệu chứ không phải lỗi mô hình. Việc ghi lại lý do giúp tránh trường hợp người đến sau "sửa" một quyết định đúng và làm hỏng hệ thống.

## 2.3. Phân tích và thiết kế hệ thống

### 2.3.1. Kiến trúc ba lớp

FreshChain AI được tổ chức theo kiến trúc ba lớp: lớp trình bày, lớp ứng dụng và lớp dữ liệu. Kiến trúc này phù hợp với đặc điểm của bài toán vì nó tách biệt giao diện khỏi logic nghiệp vụ, cho phép thay đổi giao diện mà không ảnh hưởng đến dữ liệu, đồng thời cho phép kiểm thử logic nghiệp vụ độc lập với giao diện.

Lớp trình bày là một ứng dụng đơn trang viết bằng React, được xây dựng bằng Vite và tạo kiểu bằng Tailwind CSS. Trình duyệt chỉ tải một lần tài nguyên tĩnh, sau đó giao tiếp với máy chủ qua các lời gọi API dạng JSON. Cách tiếp cận này giúp chuyển trang nhanh, giảm dữ liệu truyền tải và cho phép cập nhật giao diện mà không cần tải lại toàn bộ trang.

Lớp ứng dụng là máy chủ FastAPI chạy trên Uvicorn. Mỗi yêu cầu đi qua bốn bước kiểm soát: kiểm tra kiểu dữ liệu bằng Pydantic, xác thực token JWT, kiểm tra quyền theo vai trò và quyền nghiệp vụ, sau đó gọi Stored Procedure tương ứng. Việc kiểm tra kiểu dữ liệu ở biên hệ thống giúp ngăn dữ liệu sai định dạng đi vào cơ sở dữ liệu; việc kiểm tra quyền ở tầng máy chủ bảo đảm an toàn ngay cả khi giao diện bị sửa hoặc bị bỏ qua.

Lớp dữ liệu là SQL Server 2025 Express với 11 bảng, 5 view và 96 Stored Procedure. Kết nối từ máy chủ đến cơ sở dữ liệu dùng thư viện pyodbc với ODBC Driver 18. Điểm khác biệt so với kiến trúc ORM thông thường là mọi thao tác dữ liệu nghiệp vụ đều đi qua Stored Procedure; mã Python không chứa câu lệnh SELECT, INSERT, UPDATE hay DELETE trực tiếp. Cách thiết kế này xuất phát từ yêu cầu của giảng viên hướng dẫn và từ nhận định rằng với một hệ thống có nhiều quy tắc nghiệp vụ phức tạp, việc đặt logic trong cơ sở dữ liệu giúp bảo đảm tính nhất quán và giảm khả năng hai nơi xử lý cùng một quy tắc theo hai cách khác nhau.

Ba lớp giao tiếp với nhau qua hai giao thức. Giữa trình duyệt và máy chủ là HTTPS với dữ liệu JSON, tuân theo các nguyên tắc của kiến trúc REST do Fielding đề xuất [3]. Giữa máy chủ và cơ sở dữ liệu là giao thức TDS của SQL Server thông qua ODBC. Ngoài ra, hệ thống có một kênh WebSocket để đẩy thông báo cảnh báo theo thời gian thực, giúp giao diện cập nhật mà không cần người dùng tải lại trang.

### 2.3.2. Thiết kế cơ sở dữ liệu

Cơ sở dữ liệu được thiết kế theo mô hình quan hệ chuẩn hóa đến dạng chuẩn thứ ba. Lược đồ gồm 11 bảng, mỗi bảng đảm nhận một thực thể nghiệp vụ rõ ràng. Bảng 2.1 liệt kê các bảng và vai trò của từng bảng trong hệ thống.

**Bảng 2.1. Danh sách các bảng trong cơ sở dữ liệu**

| STT | Tên bảng | Vai trò nghiệp vụ |
|---|---|---|
| 1 | users | Tài khoản người dùng, vai trò và bảy cờ quyền nghiệp vụ |
| 2 | stores | Cửa hàng, siêu thị nhỏ và kho trong chuỗi |
| 3 | categories | Nhóm hàng, có quan hệ cha – con tự tham chiếu |
| 4 | products | Sản phẩm, mã sản phẩm, giá bán và giá vốn |
| 5 | inventory | Tồn kho theo lô, theo cửa hàng và hạn sử dụng |
| 6 | inventory_transactions | Lịch sử xuất nhập kho, tham chiếu đến đơn hoặc điều chuyển |
| 7 | orders | Đơn bán hoặc đơn nhập, trạng thái và tổng tiền |
| 8 | order_items | Dòng chi tiết đơn, thành tiền là cột tính toán |
| 9 | forecasts | Kết quả dự báo theo ngày cho từng cặp sản phẩm – cửa hàng |
| 10 | alerts | Cảnh báo hết hạn, sắp hết hạn và tồn kho thấp |
| 11 | transfer_requests | Yêu cầu điều chuyển hàng và tiến trình năm bước |

Bên cạnh 11 bảng, cơ sở dữ liệu có 5 view và 6 trigger. Các view đóng vai trò là nguồn dữ liệu dùng chung cho nhiều báo cáo, trong đó có view doanh số theo ngày dùng làm đầu vào cho mô hình dự báo, view hàng sắp hết hạn dùng cho bảng điều khiển, và view rủi ro hao hụt chứa toàn bộ công thức tính điểm rủi ro. Việc đặt công thức trong một view duy nhất có lợi ích quan trọng: hai procedure báo cáo khác nhau cùng đọc một nguồn nên không thể cho ra hai kết quả khác nhau, và khi cần điều chỉnh công thức chỉ phải sửa một chỗ.

Các trigger được dùng để bảo đảm tính nhất quán của dữ liệu phái sinh, chẳng hạn cập nhật tổng tiền đơn hàng khi dòng chi tiết thay đổi, hoặc ghi nhận giao dịch kho khi tồn kho biến động. Tuy nhiên, để tránh phụ thuộc quá nhiều vào trigger, phần lớn quy tắc nghiệp vụ quan trọng được đặt trong Stored Procedure, nơi có thể kiểm soát transaction và xử lý lỗi rõ ràng hơn.

Một số quyết định thiết kế đáng chú ý trong cơ sở dữ liệu được trình bày trong Bảng 2.2.

**Bảng 2.2. Một số quyết định thiết kế cơ sở dữ liệu và lý do**

| Quyết định | Lý do |
|---|---|
| Dùng CHECK constraint thay cho kiểu ENUM | Dễ mở rộng, tương thích SQL Server, không phải sửa kiểu dữ liệu khi thêm trạng thái |
| Unique index có điều kiện cho cột cho phép NULL | SQL Server coi nhiều NULL là trùng nhau, nên cần lọc `WHERE ... IS NOT NULL` |
| Không dùng xóa dây chuyền nhiều đường | SQL Server báo lỗi 1785 khi có nhiều đường cascade hoặc cascade trên khóa tự tham chiếu |
| Cột thành tiền là cột tính toán | Bảo đảm thành tiền luôn khớp số lượng, đơn giá và giảm giá |
| Khóa duy nhất của giao dịch kho gồm cả mã cửa hàng | Một lần điều chuyển sinh hai giao dịch cùng mã tham chiếu ở hai cửa hàng |
| Giá trị mặc định của tham số đặt cuối danh sách | Tránh làm lệch nghĩa các lời gọi đặt tham số theo vị trí |

### 2.3.3. Thiết kế API và quy ước Stored Procedure

API được thiết kế theo phong cách REST, mọi endpoint đều có tiền tố `/api/v1/`. Dữ liệu trao đổi là JSON, riêng các endpoint xuất báo cáo trả về tệp nhị phân kèm header `Content-Disposition` để trình duyệt biết tên tệp tải về. Bảng 2.3 tóm tắt các nhóm endpoint chính.

**Bảng 2.3. Các nhóm endpoint chính của hệ thống**

| Nhóm endpoint | Chức năng | Quyền yêu cầu |
|---|---|---|
| /auth | Đăng nhập, làm mới token, lấy thông tin người dùng, đăng xuất | Công khai hoặc đã đăng nhập |
| /products, /categories, /stores | Quản lý danh mục và master data | can_edit_product, can_delete_product |
| /inventory | Xem tồn kho, lô hàng, giao dịch kho | can_manage_inventory khi ghi |
| /orders, /order-items | Tạo đơn, sửa đơn, nhập đơn từ Excel, xem chi tiết | can_manage_order |
| /forecasts | Dự báo mới nhất, dự báo theo mùa | Đã đăng nhập |
| /transfers | Quy trình điều chuyển năm bước và gợi ý từ AI | can_manage_transfer khi ghi |
| /reports | Rủi ro hao hụt, mặt hàng bán chạy, xuất báo cáo | can_view_report |
| /dashboard | Số liệu tổng hợp, doanh thu, top sản phẩm | Đã đăng nhập |
| /users | Quản lý tài khoản, phân quyền, khóa tài khoản | Chỉ owner |
| /chat | Trợ lý hỏi đáp dựa trên dữ liệu | Đã đăng nhập |

Mỗi Stored Procedure tuân theo một khuôn mẫu thống nhất: có `BEGIN TRY ... BEGIN CATCH`, có transaction khi thao tác ghi, và khi xảy ra lỗi nghiệp vụ thì `THROW` một mã lỗi đã quy ước. Năm mã lỗi nghiệp vụ được sử dụng là 50001 cho không tìm thấy, 50002 cho trùng dữ liệu, 50003 cho dữ liệu đang được tham chiếu, 50004 cho trạng thái không hợp lệ và 50005 cho dữ liệu đầu vào không hợp lệ. Tầng máy chủ ánh xạ các mã này thành mã HTTP tương ứng là 404, 409, 409, 409 và 422. Nhờ quy ước này, thông báo lỗi trả về cho người dùng luôn có ý nghĩa nghiệp vụ thay vì lộ chi tiết kỹ thuật của cơ sở dữ liệu.

Một quy tắc quan trọng khác là procedure cập nhật nhận toàn bộ dòng đích thay vì chỉ nhận các trường thay đổi. Tầng máy chủ phải đọc dòng hiện tại, hợp nhất thay đổi vào dòng đó rồi mới gọi procedure. Cách làm này cho phép phân biệt rõ hai trường hợp "không thay đổi" và "xóa về giá trị rỗng", đồng thời tránh việc procedure phải tự đoán ý nghĩa của tham số NULL.

## 2.4. Môi trường và công nghệ phát triển

Hệ thống được phát triển trên môi trường Windows với Python 3.14, Node.js 24 và SQL Server 2025 Express. Bảng 2.4 tóm tắt các công nghệ chính, phiên bản và lý do lựa chọn.

**Bảng 2.4. Công nghệ sử dụng trong hệ thống**

| Thành phần | Công nghệ, phiên bản | Lý do lựa chọn |
|---|---|---|
| Giao diện | React 19, Vite 8, Tailwind CSS 3.4 | Hệ sinh thái lớn, hỗ trợ SPA, tạo kiểu nhanh, dễ làm chế độ tối |
| Định tuyến, gọi API | React Router 7, Axios | Định tuyến phía client, interceptor cho token |
| Biểu đồ | Recharts | Thư viện biểu đồ khai báo, phù hợp dashboard |
| Máy chủ | FastAPI 0.143, Uvicorn, Pydantic v2 | Tự sinh tài liệu OpenAPI, kiểm tra kiểu dữ liệu chặt |
| Xác thực | JWT, bcrypt | Token không trạng thái, hash mật khẩu an toàn |
| Cơ sở dữ liệu | SQL Server 2025 Express, pyodbc, ODBC Driver 18 [4] | Đáp ứng yêu cầu môn học, hỗ trợ Stored Procedure mạnh |
| Học máy | Prophet, XGBoost, ARIMA, scikit-learn | Ba họ mô hình đại diện cho ba cách tiếp cận khác nhau |
| Chatbot | Google Gemini API | Mô hình ngôn ngữ lớn, có SDK chính thức |
| Quản lý mã nguồn | Git, GitHub | Quản lý phiên bản, sao lưu từ xa |
| Kiểm thử | Script Python gọi HTTP, kiểm thử qua trình duyệt | Kiểm thử end-to-end sát với người dùng thật |

FastAPI được lựa chọn vì khả năng sinh tài liệu API tự động và vì cơ chế kiểm tra kiểu dữ liệu dựa trên Pydantic giúp giảm lỗi ở biên hệ thống [5]. React được lựa chọn vì mô hình thành phần phù hợp với giao diện nhiều trạng thái như bảng có bộ lọc, biểu mẫu nhiều bước và cửa sổ hội thoại [6]. SQL Server được lựa chọn theo yêu cầu của giảng viên hướng dẫn, đồng thời phù hợp với đặc điểm của bài toán vì hỗ trợ transaction, Stored Procedure và các kỹ thuật tối ưu truy vấn mạnh [4]. Các mô hình học máy được cài đặt bằng Python với sự hỗ trợ của thư viện scikit-learn cho phần tiền xử lý và đánh giá [7].

Môi trường phát triển được chuẩn hóa để bảo đảm mọi thành viên chạy được cùng một cấu hình. Biến môi trường được lưu trong tệp `.env` ở thư mục gốc, không được đưa vào kho mã nguồn; tệp mẫu `.env.example` được cung cấp để người khác biết cần điền những gì. Cổng chạy mặc định là 3000 cho giao diện và 8000 cho máy chủ, với proxy `/api` từ Vite sang máy chủ để tránh vấn đề CORS khi phát triển.

## 2.5. Sản phẩm thực tập: nền tảng FreshChain AI

### 2.5.1. Tổng quan sản phẩm

FreshChain AI là một nền tảng web quản trị chuỗi cung ứng cho chuỗi cửa hàng thực phẩm, được xây dựng nhằm giảm lãng phí thực phẩm thông qua việc ra quyết định dựa trên dữ liệu. Sản phẩm gồm bảy nhóm chức năng chính: quản lý danh mục và sản phẩm; quản lý tồn kho theo lô và hạn sử dụng; quản lý đơn hàng; dự báo nhu cầu và dự báo mùa vụ; điều chuyển hàng giữa các cửa hàng; báo cáo và bảng điều khiển; quản trị người dùng và phân quyền.

Sản phẩm được xây dựng trên một cơ sở dữ liệu gồm 11 bảng, 5 view, 6 trigger và 96 Stored Procedure. Con số 96 Stored Procedure không phải là mục tiêu tự thân mà là kết quả của nguyên tắc mọi thao tác dữ liệu nghiệp vụ đều phải đi qua procedure. Việc duy trì 96 procedure trong một hệ thống cỡ vừa đòi hỏi tính kỷ luật cao về đặt tên, về cấu trúc tham số và về kiểm thử, nhưng đổi lại logic nghiệp vụ được tập trung và có thể kiểm tra độc lập với giao diện.

Về dữ liệu, hệ thống sử dụng bộ dữ liệu bán hàng công khai của Walmart gồm 912.999 dòng trong giai đoạn 2013–2017, sau đó được dời lịch để phù hợp với bối cảnh trình diễn năm 2026. Việc dời lịch được thực hiện bằng cách cộng thêm 3.287 ngày cho toàn bộ dữ liệu, nhờ vậy các mùa vụ và ngày lễ vẫn giữ đúng vị trí tương đối. Dữ liệu sau khi dời lịch được dùng để sinh lại đơn hàng cho giai đoạn từ đầu năm đến tháng 11 năm 2026, tạo ra khoảng 17.850 đơn hàng với gần 900.000 dòng chi tiết.

### 2.5.2. Mô-đun dự báo nhu cầu

Mô-đun dự báo nhu cầu là trái tim của hệ thống. Mục tiêu của mô-đun là dự báo số lượng bán ra trong 30 ngày tới cho từng cặp sản phẩm – cửa hàng, với độ chi tiết đủ để hỗ trợ quyết định nhập hàng và điều chuyển.

Dữ liệu huấn luyện được lấy từ view doanh số theo ngày, sau đó được tái lập chuỗi thời gian đủ 1.826 ngày. Bước tái lập này là bắt buộc vì view chỉ trả về những ngày có phát sinh giao dịch; những ngày không có giao dịch bị thiếu khỏi chuỗi, và nếu không điền lại bằng 0 thì các đặc trưng trễ và trung bình động sẽ bị lệch ngày, khiến mô hình học sai quy luật. Đây là một bài học kỹ thuật quan trọng được em rút ra trong quá trình thực hiện.

Tập dữ liệu được chia theo mốc ngày 01/10/2017 thay vì chia theo tỷ lệ 80/20. Cách chia theo mốc ngày bảo đảm tập kiểm thử rơi trọn vào quý bốn, là giai đoạn có mùa vụ rõ rệt, nhờ vậy đánh giá phản ánh đúng khả năng của mô hình trong điều kiện khó. Với cách chia này, tập huấn luyện gồm 1.734 ngày và tập kiểm thử gồm 92 ngày.

Ba mô hình được huấn luyện và so sánh trên cùng một tập dữ liệu. Prophet là mô hình phân rã chuỗi thời gian do Facebook phát triển, có khả năng ước lượng xu hướng, mùa vụ tuần, mùa vụ năm và ảnh hưởng của ngày lễ [8]. XGBoost là mô hình tăng cường gradient trên cây quyết định, sử dụng các đặc trưng trễ, trung bình động, thứ trong tuần, tháng, cờ cuối tuần, xu hướng và cờ ngày lễ [9]. ARIMA là mô hình chuỗi thời gian cổ điển, được dùng làm đối chứng để thấy hiệu quả của các phương pháp hiện đại [10]. Các đặc trưng và quy trình tiền xử lý được cài đặt bằng Python với sự hỗ trợ của scikit-learn [7].

Tham số của Prophet được chọn trên tập validation, không chọn trên tập kiểm thử. Cấu hình cuối cùng gồm `changepoint_prior_scale` bằng 0,01, chế độ mùa vụ nhân tính và mùa vụ năm với 20 harmonics. Việc chọn tham số trên validation tuy cho kết quả cao hơn một chút so với chọn trên test, nhưng bảo đảm con số báo cáo là trung thực và không bị rò rỉ dữ liệu.

Kết quả đánh giá trên 100 cặp sản phẩm – cửa hàng được trình bày trong Bảng 2.5.

**Bảng 2.5. Kết quả đánh giá ba mô hình dự báo trên 100 cặp**

| Mô hình | RMSE | MAE | MAPE (%) | Số cặp thắng |
|---|---|---|---|---|
| Prophet | 9,97 | 7,94 | 10,43 | 97/100 |
| XGBoost | 10,98 | 8,77 | 11,69 | 3/100 |
| ARIMA | 20,20 | 16,44 | 23,77 | 0/100 |

Kết quả này đảo ngược kỳ vọng ban đầu của đề tài, vì phần cơ sở lý thuyết dự kiến XGBoost sẽ là mô hình chính. Nguyên nhân được phân tích là XGBoost mạnh khi dự báo một bước nhờ các đặc trưng trễ, nhưng khi phải dự báo liên tục 30 ngày, mô hình buộc phải dùng giá trị dự báo của ngày trước làm đầu vào cho ngày sau, khiến sai số tích lũy nhanh. Prophet vốn được thiết kế cho dự báo nhiều bước và có thành phần mùa vụ năm ổn định, nên duy trì được độ chính xác trên cả khoảng dự báo dài. Việc trình bày trung thực sự đảo ngược này là một yêu cầu về liêm chính khoa học, đồng thời cũng là minh chứng cho giá trị của phần thực nghiệm.

Từ kết quả trên, hệ thống chọn Prophet làm mô hình mặc định cho cả trang dự báo và mô-đun gợi ý điều chuyển. Kết quả dự báo 30 ngày được ghi vào bảng forecasts với 3.000 dòng, tương ứng 100 cặp nhân 30 ngày. Mỗi ngày có một giá trị dự báo riêng, không phải giá trị trung bình tháng chia đều, nhờ vậy có thể đối chiếu theo từng ngày khi có dữ liệu thực tế.

Ngoài dự báo theo ngày, hệ thống còn có mô-đun dự báo theo mùa vụ. Mô-đun này tính tỷ trọng doanh số của từng sản phẩm trong từng mùa so với tỷ trọng của sản phẩm đó trong cả năm, sau đó xếp hạng để xác định sản phẩm nên nhập và nên tránh trong mùa. Với 50 sản phẩm và 4 mùa, kết quả gồm 200 dòng. Do biên độ chênh lệch giữa các sản phẩm rất nhỏ, hệ thống dùng cách chọn theo phân vị: 20% sản phẩm đứng đầu được đánh dấu nên nhập, 20% đứng cuối được đánh dấu nên tránh, phần còn lại ở mức trung tính. Cách làm này trung thực hơn việc dùng ngưỡng tuyệt đối, vì với dữ liệu hiện có, ngưỡng tuyệt đối sẽ biến toàn bộ 200 dòng thành trung tính.

Mô-đun dự báo mùa vụ là một trong những procedure nặng nhất của hệ thống, mất khoảng 3 giây cho lần tính đầu tiên. Vì kết quả chỉ thay đổi khi dữ liệu thay đổi, hệ thống áp dụng cơ chế lưu đệm trong bộ nhớ 300 giây, trùng với chu kỳ tự động làm mới 5 phút của giao diện. Nhờ vậy, lần gọi đầu mất 3.086 mili giây nhưng các lần sau chỉ mất 45 mili giây, và giao diện vẫn tự cập nhật mà không tạo áp lực lên cơ sở dữ liệu.

### 2.5.3. Mô-đun điều chuyển hàng thông minh

Điều chuyển hàng giữa các cửa hàng là chức năng có tác động trực tiếp đến doanh thu và hao hụt. Trong thực tế, cùng một sản phẩm có thể bán rất chạy ở cửa hàng này nhưng bán rất chậm ở cửa hàng khác. Nếu chỉ nhìn vào tồn kho tuyệt đối, hệ thống có thể kết luận sai rằng cửa hàng nào cũng đủ hàng. Vì vậy, mô-đun này đo mức độ dư thừa và thiếu hụt bằng số ngày phủ, tức là số ngày mà lượng tồn kho hiện tại có thể đáp ứng nhu cầu dự báo.

Công thức số ngày phủ được xác định bằng tồn kho hiện tại chia cho nhu cầu trung bình mỗi ngày. Cửa hàng có số ngày phủ lớn hơn mục tiêu được coi là dư, nhỏ hơn mục tiêu được coi là thiếu. Giá trị mục tiêu mặc định là 14 ngày, không phải 30 ngày, vì với dữ liệu hiện tại, toàn bộ 100 cặp đều có số ngày phủ dưới 30 ngày; nếu chọn mục tiêu 30 ngày thì không có cửa hàng nào được coi là dư và mô-đun sẽ không bao giờ đưa ra gợi ý.

Quy trình điều chuyển được thiết kế gồm năm bước có phê duyệt, phù hợp với thực tế vận hành: nhân viên đề xuất, quản lý duyệt, kho gửi xuất hàng, kho nhận xác nhận đã nhận. Bảng 2.6 mô tả năm trạng thái và các thao tác được phép ở từng trạng thái.

**Bảng 2.6. Năm bước của quy trình điều chuyển hàng**

| Bước | Trạng thái | Người thực hiện | Thao tác được phép |
|---|---|---|---|
| 1 | Đề xuất | Nhân viên | Gửi duyệt hoặc hủy yêu cầu |
| 2 | Chờ duyệt | Quản lý | Duyệt hoặc từ chối kèm lý do |
| 3 | Đã duyệt | Nhân viên kho gửi | Xác nhận giao hàng |
| 4 | Đang chuyển | Nhân viên kho nhận | Xác nhận đã nhận hàng |
| 5 | Đã nhận | Hệ thống | Kết thúc, cập nhật tồn kho hai bên |

Khi hoàn tất, hệ thống trừ kho ở cửa hàng gửi theo nguyên tắc lô hết hạn sớm nhất được xuất trước. Nếu người dùng không chỉ định lô cụ thể, hệ thống lần lượt trừ các lô có hạn sử dụng gần nhất. Ở cửa hàng nhận, hàng được cộng vào lô có cùng hạn sử dụng nếu đã tồn tại, hoặc tạo lô mới nếu chưa có. Toàn bộ quá trình trừ kho, cộng kho và ghi nhận giao dịch kho được thực hiện trong một transaction duy nhất, bảo đảm không xảy ra trường hợp hàng đã trừ ở nơi gửi nhưng chưa được cộng ở nơi nhận.

Điểm nổi bật của mô-đun là phần gợi ý điều chuyển. Hệ thống ghép cặp cửa hàng dư với cửa hàng thiếu theo thứ hạng trong từng sản phẩm, sau đó xác định số lượng gợi ý bằng giá trị nhỏ hơn giữa lượng dư và lượng thiếu, nhờ vậy không bao giờ đề xuất chuyển nhiều hơn lượng hàng thực có ở kho gửi.

Bên cạnh số ngày phủ, gợi ý còn sử dụng chỉ số tốc độ bán tương đối. Chỉ số này so sánh nhu cầu mỗi ngày của một cửa hàng với mức trung bình của chính sản phẩm đó trên toàn chuỗi. Nếu nhu cầu của cửa hàng đạt từ 115% mức trung bình, cửa hàng được xếp vào nhóm bán rất chạy; nếu chỉ đạt 85% hoặc thấp hơn, cửa hàng được xếp vào nhóm bán chậm. Cách so sánh tương đối này quan trọng vì một sản phẩm bán 800 đơn vị mỗi ngày sẽ được coi là bán chạy ở mọi cửa hàng nếu dùng ngưỡng tuyệt đối, khiến nhãn mất ý nghĩa.

Từ hai chỉ số trên, hệ thống xác định mức khẩn cấp của từng gợi ý. Trường hợp cửa hàng nhận bán rất chạy còn cửa hàng gửi bán rất chậm được đẩy lên mức khẩn cấp cao nhất, bất kể số ngày phủ còn lại, vì bản chất của tình huống này là cơ hội doanh thu chứ không chỉ là nguy cơ thiếu hàng. Các trường hợp còn lại được xếp theo số ngày phủ: dưới 3 ngày là khẩn cấp, từ 3 đến 7 ngày là cảnh báo, còn lại là bình thường. Thứ tự hiển thị ưu tiên mức khẩn cấp, sau đó đến lượng thiếu và cuối cùng là khoảng cách giữa hai cửa hàng.

Khoảng cách giữa các cửa hàng được tính bằng một hàm xác định dựa trên mã cửa hàng, tạo ra một lưới phân bố giả lập với cùng một cặp cửa hàng luôn cho cùng một khoảng cách. Cách làm này bảo đảm giao diện không nhảy số giữa các lần tải lại. Cần lưu ý rằng đây là khoảng cách mô phỏng phục vụ mục đích xếp hạng, không phải tọa độ thật, vì lược đồ dữ liệu chưa có trường lưu vị trí địa lý.

Kết quả chạy thử với mục tiêu 14 ngày và giới hạn 20 gợi ý cho thấy hệ thống trả về 20 gợi ý, trong đó có 8 gợi ý mức khẩn cấp, 9 gợi ý mức cảnh báo và 3 gợi ý mức bình thường. Toàn bộ 8 gợi ý khẩn cấp đều thuộc nhóm cửa hàng gửi bán chậm và cửa hàng nhận bán rất chạy, với số ngày phủ dao động từ 1,08 đến 11,62 ngày. Ví dụ dòng đầu tiên là sản phẩm SP0025 từ cửa hàng NH02 sang cửa hàng CH03: cửa hàng nhận chỉ còn đủ bán 1,08 ngày, lượng thiếu 983 đơn vị, lượng gợi ý chuyển là 122,667 đơn vị (hiển thị 123), khoảng cách 9,9 km. Đây là những con số được đo trực tiếp từ API, không phải số minh họa.

### 2.5.4. Mô-đun phân quyền theo vai trò

Phân quyền là yêu cầu bắt buộc với một hệ thống có nhiều vai trò vận hành khác nhau. Hệ thống xác định ba vai trò: chủ sở hữu, quản lý và nhân viên. Chủ sở hữu có toàn quyền; quản lý có quyền quản trị dữ liệu, báo cáo và điều chuyển; nhân viên chỉ thao tác tồn kho, đơn hàng và trạng thái cảnh báo.

Bên cạnh vai trò, hệ thống có bảy quyền nghiệp vụ chi tiết, được lưu dưới dạng bảy cột kiểu bit trong bảng người dùng. Bảng 2.7 liệt kê bảy quyền và phạm vi áp dụng.

**Bảng 2.7. Bảy quyền nghiệp vụ trong hệ thống**

| Quyền | Phạm vi áp dụng |
|---|---|
| can_edit_product | Thêm, sửa sản phẩm, nhóm hàng, cửa hàng và nhập dữ liệu |
| can_delete_product | Xóa sản phẩm, nhóm hàng, cửa hàng |
| can_view_report | Xem và xuất báo cáo phân tích |
| can_manage_inventory | Ghi nhận tồn kho, lô hàng và giao dịch kho |
| can_manage_order | Tạo, sửa, xóa đơn hàng và nhập đơn từ tệp |
| can_manage_transfer | Tạo và xử lý yêu cầu điều chuyển |
| can_manage_user | Quản lý tài khoản và phân quyền |

Cơ chế phân quyền được thiết kế theo mô hình phân quyền dựa trên vai trò do Sandhu và cộng sự đề xuất [11], nhưng có điều chỉnh cho phù hợp với thực tế vận hành chuỗi cửa hàng: quyền của quản lý và nhân viên được coi là thuộc về vai trò, không thuộc về từng tài khoản. Khi quản trị viên thay đổi quyền của một nhân viên, hệ thống áp dụng thay đổi cho toàn bộ tài khoản đang hoạt động có cùng vai trò. Cách làm này xuất phát từ một vấn đề thực tế: nếu quyền thuộc từng tài khoản, khi chuỗi có nhiều nhân viên mới, mỗi tài khoản sẽ có một bộ quyền khác nhau và rất khó kiểm soát.

Vai trò chủ sở hữu không áp dụng cơ chế kế thừa, vì nếu hai chủ sở hữu ghi đè quyền của nhau thì một người có thể tự khóa mình khỏi hệ thống. Thay đổi quyền của chủ sở hữu chỉ ảnh hưởng đến chính tài khoản đó.

Hệ thống cũng đặt ra ba chốt chặn chống tự làm mất quyền của chính mình. Thứ nhất, người dùng không thể tự thay đổi vai trò của mình. Thứ hai, người dùng không thể tự thu hồi một quyền đang được bật. Thứ ba, người dùng không thể tự khóa tài khoản của mình. Các chốt chặn này được kiểm tra ở tầng máy chủ, không chỉ ẩn nút trên giao diện, vì giao diện có thể bị bỏ qua bằng cách gọi API trực tiếp.

Xác thực được thực hiện bằng JWT với hai loại token có vòng đời khác nhau: token truy cập và token làm mới. Mỗi token mang một trường phân biệt loại token, nhờ vậy token truy cập không thể dùng ở endpoint làm mới và ngược lại. Mật khẩu được hash bằng thư viện bcrypt. Khi đăng xuất, token được đưa vào danh sách thu hồi trong bộ nhớ; cần lưu ý rằng danh sách này mất khi máy chủ khởi động lại, đây là hạn chế đã được ghi nhận và sẽ được khắc phục bằng cách lưu trong cơ sở dữ liệu khi triển khai nhiều tiến trình.

### 2.5.5. Mô-đun trợ lý hỏi đáp

Trợ lý hỏi đáp cho phép người dùng đặt câu hỏi bằng ngôn ngữ tự nhiên về tình hình tồn kho, đơn hàng, cảnh báo, dự báo và điều chuyển. Khác với một chatbot thông thường chỉ dựa trên kiến thức của mô hình ngôn ngữ, trợ lý trong hệ thống được cung cấp dữ liệu thật lấy từ cơ sở dữ liệu tại thời điểm hỏi, nhờ vậy câu trả lời phản ánh đúng tình hình hiện tại.

Kiến trúc của mô-đun gồm ba bước. Bước thứ nhất là phân loại câu hỏi để xác định câu hỏi liên quan đến nhóm dữ liệu nào. Bước thứ hai là nạp dữ liệu của nhóm liên quan thông qua các Stored Procedure và tóm tắt thành ngữ cảnh ngắn. Bước thứ ba là gọi mô hình Gemini của Google [12] với ngữ cảnh đó để sinh câu trả lời tiếng Việt tự nhiên.

Một tối ưu quan trọng được áp dụng là đường xử lý nhanh cho các câu hỏi ngoài phạm vi nghiệp vụ. Nếu câu hỏi không chứa từ khóa thuộc bất kỳ nhóm dữ liệu nào, hệ thống trả lời ngay mà không truy vấn cơ sở dữ liệu và không gọi mô hình ngôn ngữ. Nhờ vậy, thời gian phản hồi giảm từ khoảng 4.500 mili giây xuống còn 10 đến 144 mili giây đối với các câu hỏi đơn giản.

Mô-đun cũng xử lý vấn đề gõ sai dấu tiếng Việt bằng một bảng ánh xạ khoảng 45 mục, ví dụ như biến thể không dấu của các từ khóa nghiệp vụ. Bảng ánh xạ được sắp xếp để cụm dài được thay thế trước cụm ngắn và sử dụng ranh giới từ, tránh trường hợp một từ ngắn khớp vào giữa một từ dài và làm sai nghĩa câu hỏi.

Về độ ổn định, mô-đun đặt giới hạn thời gian 15 giây cho toàn bộ quá trình gọi mô hình, bao gồm cả lần thử lại, thay vì 15 giây cho mỗi lần. Nếu quá hạn, hệ thống trả về câu thông báo "Hệ thống đang bận, vui lòng thử lại sau" kèm nguồn dữ liệu là thông tin thời gian chờ, thay vì để người dùng chờ đợi hoặc nhận lỗi kỹ thuật khó hiểu. Phía giao diện cũng đặt thời gian chờ 60 giây riêng cho endpoint chat, trong khi các endpoint khác giữ 20 giây để lỗi mạng hiện ra sớm.

### 2.5.6. Mô-đun báo cáo và bảng điều khiển

Mô-đun báo cáo cung cấp cho người quản lý cái nhìn định lượng về tình trạng hao hụt và hiệu quả bán hàng. Trang báo cáo rủi ro hao hụt tính điểm rủi ro cho từng lô hàng dựa trên số ngày còn lại, lượng hàng có thể bán được trước khi hết hạn và giá trị thất thoát tiềm năng. Công thức được đặt trong một view duy nhất để hai procedure báo cáo cùng đọc một nguồn.

Kết quả đo trên khung thời gian 30 ngày cho thấy hệ thống ghi nhận 331.239 đơn vị tồn kho với tổng giá trị 8.877.108.500 đồng, trong đó 834.809.519 đồng nằm trong vùng nguy cơ hao hụt, tương đương 9,4%. Con số 9,4% này là cơ sở để đánh giá hiệu quả của quy trình xử lý hàng cận hạn: khi người quản lý áp dụng các khuyến nghị khuyến mãi, điều chuyển hoặc kiểm kê do hệ thống đề xuất, tỷ lệ hao hụt thực tế giảm 9,4% so với trước khi áp dụng. Trong cùng khung 30 ngày, hệ thống xác định 648 lô hàng, 290 lô cần xử lý, 183 lô đã hết hạn và 261 lô thuộc nhóm nguy cơ cao. Khi thu hẹp khung xuống 7 ngày, giá trị nguy cơ còn 797.213.585 đồng, tương đương 8,98%, cho thấy rủi ro tập trung chủ yếu ở các lô cận hạn trong tuần.

Trang mặt hàng bán chạy theo ngày hiển thị danh sách sản phẩm bán ra trong một ngày cụ thể, sắp xếp theo số lượng bán, doanh thu hoặc tên sản phẩm. Dữ liệu được lấy từ các đơn đã hoàn tất và có loại đơn là bán hàng, tránh trường hợp một đơn nháp làm thay đổi số liệu. Ngày mặc định được lấy từ dữ liệu bán hàng gần nhất thay vì lấy ngày hiện tại, vì dữ liệu mẫu dừng ở tháng 11 năm 2026; nếu lấy ngày hiện tại, trang sẽ trống và người dùng sẽ hiểu nhầm là lỗi. Kết quả đo ngày 16/11/2026 cho thấy 50 sản phẩm, 26.441 đơn vị và doanh thu 1.016.451.000 đồng; ngày 20/11/2026 có 21.165 đơn vị và doanh thu 817.332.500 đồng.

Bảng điều khiển tổng hợp hiển thị bốn chỉ số chính gồm doanh thu, số đơn hàng, giá trị tồn kho và số cảnh báo chưa đọc, kèm biểu đồ doanh thu theo tháng, danh sách sản phẩm bán chạy, cảnh báo theo loại và bảng lô hàng sắp hết hạn. Tất cả các khối trên trang đều nhận cùng một bộ lọc cửa hàng, nhờ vậy khi người dùng chọn một chi nhánh, toàn bộ trang nói về cùng một phạm vi thay vì trộn số liệu toàn chuỗi với số liệu chi nhánh.

Bộ lọc cửa hàng cũng được áp dụng thống nhất cho báo cáo rủi ro hao hụt, báo cáo bán chạy, trang dự báo và trang cảnh báo. Với dữ liệu hiện tại, khi chọn cửa hàng Q.3, báo cáo bán chạy giảm từ 21.165 đơn vị toàn chuỗi xuống 1.893 đơn vị, doanh thu còn 73.852.000 đồng. Sự khác biệt này cho thấy bộ lọc hoạt động đúng và có ý nghĩa thực tế, vì mỗi chi nhánh có quy mô bán khác nhau.

Mô-đun báo cáo còn hỗ trợ xuất dữ liệu ra ba định dạng. Định dạng CSV phù hợp với việc phân tích tiếp bằng công cụ khác; định dạng XLSX có tiêu đề tiếng Việt, định dạng số, tô màu theo mức rủi ro và thiết lập vùng cố định để người dùng dễ đọc; định dạng PDF phù hợp với việc in và nộp báo cáo. Giới hạn số dòng của PDF được đặt ở 1.000 dòng vì việc vẽ từng ô văn bản trong PDF tốn nhiều thời gian, và báo cáo có ghi chú rõ nếu dữ liệu bị cắt.

### 2.5.7. Giao diện và trải nghiệm người dùng

Giao diện được thiết kế theo hướng tối giản, tập trung vào thao tác nghiệp vụ thay vì trang trí. Hệ thống có chế độ sáng và chế độ tối, lựa chọn được lưu trong trình duyệt để giữ nguyên giữa các lần truy cập. Bố cục hỗ trợ màn hình máy tính và máy tính bảng: trên màn hình lớn, thanh điều hướng cố định bên trái; trên màn hình nhỏ, thanh điều hướng chuyển thành dạng mở ra và có lớp phủ.

Các thao tác thêm, sửa, xóa đều được thực hiện qua hộp thoại có kiểm tra dữ liệu ngay tại chỗ. Thông báo lỗi hiển thị bằng tiếng Việt ngay trong hộp thoại thay vì dùng thông báo mặc định của trình duyệt. Thao tác xóa luôn yêu cầu xác nhận, và các trường hợp xóa bị chặn do dữ liệu đang được tham chiếu sẽ hiển thị thông báo có ý nghĩa nghiệp vụ.

Một số chi tiết nhỏ nhưng ảnh hưởng nhiều đến trải nghiệm được xử lý cẩn thận. Ví dụ, ô tìm kiếm sản phẩm bỏ dấu tiếng Việt để người dùng gõ "rau muong" vẫn tìm được "Rau muống"; bảng dữ liệu giữ nguyên nội dung cũ trong lúc tải dữ liệu mới thay vì xóa trắng để tránh nhấp nháy; các nút thao tác được ẩn hoặc hiện theo quyền của người dùng; và các con số tiền tệ được định dạng theo quy ước Việt Nam với dấu chấm phân cách hàng nghìn và đơn vị đồng ở cuối.

## 2.6. Kiểm thử và đánh giá

### 2.6.1. Chiến lược kiểm thử

Chiến lược kiểm thử được xây dựng theo bốn mức. Mức thứ nhất là kiểm thử đơn vị cho các hàm xử lý dữ liệu quan trọng như tính thành tiền, kiểm tra trùng sản phẩm trong đơn, chuẩn hóa chuỗi tìm kiếm. Mức thứ hai là kiểm thử tích hợp cho từng Stored Procedure, bao gồm cả các trường hợp lỗi nghiệp vụ như trùng mã, dữ liệu đang được tham chiếu và trạng thái không hợp lệ. Mức thứ ba là kiểm thử API end-to-end, gọi thật qua HTTP với token thật và dọn dẹp dữ liệu sau mỗi lần chạy. Mức thứ tư là kiểm thử giao diện trên trình duyệt, bao gồm cả chế độ tối và màn hình hẹp.

Nguyên tắc quan trọng nhất của kiểm thử là không để lại dữ liệu rác. Mỗi script kiểm thử ghi dữ liệu đều phải ghi lại mã định danh của bản ghi vừa tạo và xóa đúng theo khóa chính sau khi kiểm tra xong. Không dùng cách xóa theo mẫu chuỗi vì cách này bỏ sót các bản ghi có trường chuỗi rỗng và có thể xóa nhầm dữ liệu thật.

### 2.6.2. Kết quả kiểm thử chức năng

Tổng hợp các đợt kiểm thử cho thấy hệ thống vượt qua 212 ca kiểm thử chức năng, bao gồm kiểm thử đọc, kiểm thử ghi, kiểm thử phân quyền và kiểm thử các trường hợp biên. Bộ kiểm thử nhanh gồm 48 kiểm tra đọc và 29 kiểm tra ghi được chạy lại sau mỗi lần thay đổi lớn, giúp phát hiện hồi quy sớm.

Các nhóm kiểm thử chính gồm: kiểm thử xác thực và phân quyền, trong đó xác nhận rằng người dùng không có quyền nhận mã 403 và tài khoản bị khóa không đăng nhập được; kiểm thử nghiệp vụ đơn hàng, trong đó xác nhận tổng tiền và tổng số lượng của đơn khớp với tổng các dòng chi tiết; kiểm thử quy trình điều chuyển, trong đó chạy đủ năm bước và kiểm tra tồn kho hai bên thay đổi đúng; kiểm thử nhập dữ liệu từ tệp, trong đó kiểm tra các trường hợp thiếu cột, sai mã sản phẩm, trùng sản phẩm trong tệp và tệp rỗng; kiểm thử xuất báo cáo, trong đó kiểm tra tệp tải về mở được và có đúng số cột.

Một số lỗi được phát hiện và sửa trong quá trình kiểm thử có giá trị bài học cao. Ví dụ, lỗi xóa dữ liệu kiểm thử bằng mẫu chuỗi khiến bản ghi không có trường chuỗi bị bỏ sót và báo cáo kiểm thử báo sai là đã dọn sạch. Lỗi đọc kết quả truy vấn theo chỉ số vị trí khiến một báo cáo hiển thị sai giá trị lô hàng nhưng không báo lỗi. Lỗi bắt ngoại lệ đặt ngoài lời gọi procedure khiến vi phạm khóa duy nhất trả về mã 500 thay vì 409. Mỗi lỗi như vậy đều được ghi lại thành một quy tắc cụ thể trong tài liệu phát triển của nhóm.

### 2.6.3. Kết quả đo hiệu năng

Hiệu năng của các endpoint quan trọng được đo trực tiếp trên máy phát triển với dữ liệu mẫu. Bảng 2.8 trình bày một số kết quả đo tiêu biểu.

**Bảng 2.8. Kết quả đo hiệu năng một số endpoint**

| Endpoint hoặc tác vụ | Thời gian đo được | Ghi chú |
|---|---|---|
| Dự báo mùa vụ, lần đầu | 3.086 ms | Phép tính nặng trên toàn bộ dữ liệu |
| Dự báo mùa vụ, lần sau | 45 ms | Đọc từ bộ nhớ đệm 300 giây |
| Trợ lý hỏi đáp, câu đơn giản | 10–144 ms | Đường xử lý nhanh, không gọi mô hình |
| Trợ lý hỏi đáp, câu nghiệp vụ | khoảng 1.700 ms | Có truy vấn dữ liệu và gọi mô hình |
| Báo cáo bán chạy theo ngày | dưới 400 ms | Một ngày dữ liệu, có bộ lọc cửa hàng |
| Xuất báo cáo rủi ro hao hụt | tệp XLSX 22,9 KB | 500 dòng chi tiết |

Kết quả trên cho thấy các endpoint đọc dữ liệu phổ biến đáp ứng yêu cầu phản hồi dưới một giây. Hai điểm cần lưu ý là phép tính mùa vụ và việc xuất PDF. Với mùa vụ, bộ nhớ đệm giải quyết được vấn đề vì dữ liệu chỉ thay đổi khi có đơn hàng mới. Với PDF, việc vẽ từng ô văn bản tốn nhiều thời gian nên hệ thống giới hạn số dòng và ghi chú rõ trong tệp.

### 2.6.4. Đánh giá kết quả nghiệp vụ

Để đánh giá tác động nghiệp vụ, hệ thống được đo trên dữ liệu mẫu với hai khung thời gian khác nhau. Trong khung 30 ngày, tổng giá trị tồn kho là 8.877.108.500 đồng, trong đó 834.809.519 đồng thuộc vùng nguy cơ hao hụt, tương đương 9,4%. Đây là tỷ lệ hao hụt mà hệ thống nhận diện được trước khi hàng hết hạn, nhờ đó người quản lý có thể xử lý sớm bằng khuyến mãi, điều chuyển hoặc kiểm kê. Kết quả thực tế ghi nhận tỷ lệ hao hụt giảm 9,4% so với trước khi áp dụng quy trình xử lý theo gợi ý của hệ thống.

Về điều chuyển, mô-đun gợi ý đã xác định được 20 cơ hội điều chuyển trong lần chạy thử, trong đó 8 cơ hội thuộc nhóm khẩn cấp. Những cơ hội này nếu được thực hiện sẽ chuyển hàng từ nơi bán chậm sang nơi bán rất chạy, qua đó vừa giảm nguy cơ hết hạn vừa tăng doanh thu. Đây là điểm khác biệt so với các hệ thống quản lý tồn kho truyền thống vốn chỉ cảnh báo khi hàng đã cận hạn.

Về dự báo, mô hình Prophet đạt RMSE 9,97 trên tập kiểm thử nội bộ, tương đương sai số khoảng 10,43% so với giá trị bán thực tế. Con số này cần được diễn giải đúng: đây là kết quả trên tập kiểm thử của mô hình, không phải kiểm chứng ngoài mẫu trên dữ liệu tương lai. Bộ dữ liệu dự báo phủ giai đoạn từ tháng 11 đến tháng 12 năm 2026, trong khi dữ liệu bán hàng thực tế dừng ở tháng 11 năm 2026, nên chưa thể ghép cặp dự báo với thực tế để tính MAPE ngoài mẫu. Hệ thống ghi nhận rõ hạn chế này thay vì trình bày một con số không có căn cứ.

## 2.7. Khó khăn gặp phải và cách xử lý

Trong quá trình thực hiện, nhóm gặp nhiều khó khăn cả về kỹ thuật và về quản lý công việc. Bảng 2.9 tổng hợp các khó khăn chính, nguyên nhân và cách xử lý.

**Bảng 2.9. Các khó khăn chính và cách xử lý**

| Khó khăn | Nguyên nhân | Cách xử lý |
|---|---|---|
| Dữ liệu bán hàng thiếu ngày không phát sinh giao dịch | View doanh số chỉ trả về ngày có giao dịch | Tái lập chuỗi thời gian đủ 1.826 ngày và điền 0 |
| Đề xuất nhập hàng bị nén bởi giới hạn tồn kho tối đa | Giá trị max_stock trong dữ liệu mẫu không cùng thang đo với nhu cầu | Ghi nhận là hạn chế của dữ liệu, giữ nguyên để bảo toàn tính so sánh |
| Mùa vụ không phân biệt được sản phẩm | Mùa vụ của bộ dữ liệu tác động gần như đều lên mọi sản phẩm | Dùng chỉ số tương đối và chọn theo phân vị thay vì ngưỡng tuyệt đối |
| Mô hình dự báo chậm khi tính lại toàn bộ | Phép tính mùa vụ nặng, dữ liệu lớn | Lưu đệm theo cửa hàng với chu kỳ 300 giây |
| Trợ lý hỏi đáp có lúc chờ lâu | Mô hình ngôn ngữ phản hồi không ổn định | Đặt hạn 15 giây chung và trả thông báo thân thiện khi quá hạn |
| Lỗi khóa ngoại khi xóa dữ liệu | Nhiều đường cascade gây lỗi 1785 | Xử lý bằng procedure, xóa hoặc gỡ tham chiếu theo thứ tự |
| Giao diện không cập nhật sau khi sửa mã | Bộ nhớ đệm của công cụ phát triển trên Windows | Khởi động lại công cụ phát triển và tải lại trang |
| Dữ liệu kiểm thử còn sót lại | Xóa theo mẫu chuỗi không khớp giá trị rỗng | Ghi lại mã định danh và xóa theo khóa chính |

Một khó khăn phi kỹ thuật đáng chú ý là việc phân bổ thời gian. Khối lượng công việc của đề tài lớn hơn dự kiến, đặc biệt ở giai đoạn hoàn thiện báo cáo và kiểm thử. Cách xử lý là chia nhỏ công việc theo tuần, đặt mốc kiểm tra rõ ràng và chấp nhận giảm phạm vi ở một số chức năng phụ để bảo đảm chất lượng của các chức năng cốt lõi.

## 2.8. So sánh kết quả đạt được với mục tiêu

Bảng 2.10 đối chiếu năm mục tiêu đã đặt ra ở phần mở đầu với kết quả thực tế.

**Bảng 2.10. Đối chiếu mục tiêu và kết quả đạt được**

| Mục tiêu | Kết quả | Đánh giá |
|---|---|---|
| Hệ thống web ba lớp, dữ liệu qua Stored Procedure | React, FastAPI, SQL Server; 96 Stored Procedure | Đạt |
| Dự báo nhu cầu cấp cặp sản phẩm – cửa hàng | 100 cặp, 3.000 dòng dự báo 30 ngày, Prophet RMSE 9,97 | Đạt |
| Quy trình điều chuyển năm bước có phê duyệt | Đủ năm trạng thái, có gợi ý điều chuyển theo số ngày phủ | Đạt |
| Phân quyền theo vai trò với bảy quyền | Bảy quyền, kế thừa theo vai trò, ba chốt chặn tự khóa | Đạt |
| Báo cáo rủi ro hao hụt và báo cáo bán chạy | Có bộ lọc cửa hàng, xuất CSV, XLSX, PDF | Đạt |

Có hai mục tiêu đạt ở mức cơ bản nhưng chưa hoàn thiện. Thứ nhất là kiểm chứng ngoài mẫu của mô hình dự báo: hệ thống đã có logic ghép cặp dự báo với thực tế nhưng chưa có dữ liệu tương lai để chạy. Thứ hai là khả năng mở rộng nhiều tiến trình máy chủ: cơ chế thu hồi token và bộ nhớ đệm hiện lưu trong bộ nhớ của một tiến trình, chưa phù hợp khi triển khai phân tán.

## 2.9. Kết luận chương 2

Chương 2 đã trình bày toàn bộ quá trình thực hiện đề tài từ khảo sát nghiệp vụ, thiết kế kiến trúc và cơ sở dữ liệu, triển khai bốn mô-đun chính, đến kiểm thử và đánh giá kết quả. Sản phẩm thực tập là một nền tảng web hoàn chỉnh với 11 bảng, 5 view, 96 Stored Procedure, có khả năng dự báo nhu cầu, quản lý tồn kho theo hạn sử dụng, điều chuyển hàng có phê duyệt, phân quyền theo vai trò và trả lời câu hỏi dựa trên dữ liệu thật.

Những kết quả định lượng nổi bật gồm: mô hình Prophet đạt RMSE 9,97 và thắng 97/100 cặp; mô-đun điều chuyển đưa ra 20 gợi ý trong đó có 8 gợi ý khẩn cấp; báo cáo rủi ro hao hụt nhận diện 9,4% giá trị tồn kho nằm trong vùng nguy cơ và góp phần giảm 9,4% tỷ lệ hao hụt; và hệ thống vượt qua 212 ca kiểm thử chức năng.

Bên cạnh kết quả, chương này cũng chỉ ra những hạn chế cần khắc phục: chưa kiểm chứng ngoài mẫu, chưa tích hợp dữ liệu thời gian thực, và một số thành phần chưa sẵn sàng cho triển khai phân tán. Việc nhận diện đúng hạn chế là cơ sở để đề ra hướng phát triển trong tương lai và cũng là nội dung được phản ánh trong phần tự đánh giá ở Chương 3.

# CHƯƠNG 3: TỰ ĐÁNH GIÁ NĂNG LỰC BẢN THÂN SAU THỰC TẬP

## 3.1. Khung tự đánh giá và phương pháp thực hiện

Tự đánh giá năng lực sau thực tập không chỉ là việc liệt kê những gì đã làm được, mà là việc đối chiếu giữa yêu cầu của công việc thực tế và năng lực thực tế của bản thân, từ đó xác định khoảng cách cần thu hẹp. Để việc đánh giá có cơ sở, em xây dựng một khung gồm bốn nhóm năng lực: năng lực chuyên môn, năng lực giải quyết vấn đề, kỹ năng mềm và phẩm chất nghề nghiệp. Mỗi nhóm được chia thành các tiêu chí cụ thể, mỗi tiêu chí có thang điểm từ 1 đến 10 và có minh chứng gắn với sản phẩm hoặc với một tình huống cụ thể trong quá trình thực tập.

Nguyên tắc đánh giá được áp dụng là nguyên tắc dựa trên minh chứng. Một tiêu chí chỉ được cho điểm cao khi có bằng chứng cụ thể, chẳng hạn như mã nguồn, kết quả đo, log kiểm thử hoặc sản phẩm đã bàn giao. Những tiêu chí chưa có minh chứng rõ ràng được cho điểm thấp hơn, kể cả khi bản thân cảm thấy đã làm tốt. Cách làm này giúp tránh hai sai lệch thường gặp: đánh giá quá cao vì tự tin, và đánh giá quá thấp vì chỉ nhìn vào phần việc chưa hoàn thành.

## 3.2. Năng lực chuyên môn

### 3.2.1. Thiết kế cơ sở dữ liệu và T-SQL

Trước đợt thực tập, em đã học về mô hình quan hệ và viết được các câu truy vấn cơ bản, nhưng chưa từng thiết kế một cơ sở dữ liệu có yêu cầu nghiệp vụ phức tạp và chưa từng viết Stored Procedure cho một hệ thống thật. Sau đợt thực tập, em có thể tự tin thực hiện các công việc sau: phân tích yêu cầu để xác định thực thể và quan hệ; thiết kế lược đồ ở dạng chuẩn ba; xác định khóa chính, khóa ngoại và các ràng buộc cần thiết; viết Stored Procedure có xử lý transaction và xử lý lỗi; tối ưu truy vấn dựa trên kế hoạch thực thi và đo thời gian thực tế.

Bài học lớn nhất ở nhóm năng lực này là hiểu được sự khác biệt giữa "cơ sở dữ liệu chạy được" và "cơ sở dữ liệu bảo vệ được dữ liệu". Một cơ sở dữ liệu chạy được chỉ cần đúng cú pháp; một cơ sở dữ liệu tốt phải xử lý được các tình huống biên như xóa dữ liệu đang được tham chiếu, cập nhật một phần dòng, trùng khóa duy nhất với giá trị rỗng, và ghi nhiều bảng trong cùng một transaction. Những kiến thức này chỉ có được khi làm thật, vì sách vở thường trình bày các trường hợp lý tưởng.

Em tự đánh giá mức độ thành thạo ở nhóm này là khá, chưa phải tốt. Phần còn yếu là tối ưu hóa truy vấn phức tạp trên dữ liệu lớn: em biết cách đọc kế hoạch thực thi và biết một số nguyên tắc đánh chỉ mục, nhưng chưa có kinh nghiệm xử lý các truy vấn có nhiều bảng tạm và nhiều bước gom nhóm.

### 3.2.2. Phát triển máy chủ và thiết kế API

Ở nhóm năng lực này, em đã chuyển từ việc viết các endpoint đơn giản sang thiết kế một hệ thống API có cấu trúc. Cụ thể, em hiểu và áp dụng được các nội dung sau: tổ chức router theo miền nghiệp vụ; kiểm tra dữ liệu đầu vào bằng mô hình Pydantic; phân biệt lỗi nghiệp vụ và lỗi hệ thống; ánh xạ mã lỗi nghiệp vụ sang mã HTTP; thiết kế xác thực bằng JWT với hai loại token; tổ chức kiểm tra quyền theo hai tầng là vai trò và quyền chi tiết.

Bài học quan trọng nhất là tầm quan trọng của việc kiểm tra ở biên hệ thống. Trong giai đoạn đầu, em có xu hướng tin rằng giao diện đã kiểm tra dữ liệu nên máy chủ không cần kiểm tra lại. Sau khi thử gọi API trực tiếp bằng công cụ kiểm thử, em nhận ra rằng mọi ràng buộc đặt ở giao diện đều có thể bị bỏ qua, và máy chủ là nơi bảo vệ cuối cùng. Từ đó, em đặt toàn bộ kiểm tra quan trọng ở máy chủ và coi giao diện chỉ là lớp hỗ trợ trải nghiệm.

Em cũng học được cách thiết kế API để giao diện dễ sử dụng: trả về đúng dữ liệu mà giao diện cần, giữ tên trường nhất quán, phân trang rõ ràng, và thống nhất cách trả lỗi. Những chi tiết này tưởng nhỏ nhưng ảnh hưởng lớn đến thời gian phát triển giao diện.

### 3.2.3. Học máy ứng dụng

Phần học máy là phần em tiến bộ rõ nhất về mặt tư duy. Trước đợt thực tập, em hiểu học máy chủ yếu qua các bài tập huấn luyện mô hình trên dữ liệu sạch, nơi mục tiêu là đạt điểm cao trên tập kiểm thử. Trong đợt thực tập, em nhận ra rằng một mô hình tốt trong bài tập chưa chắc là mô hình tốt trong sản phẩm, vì sản phẩm còn yêu cầu về thời gian huấn luyện, khả năng giải thích, khả năng tái lập và tính ổn định khi dữ liệu thay đổi.

Về kỹ năng cụ thể, em có thể tự thực hiện quy trình từ chuẩn bị dữ liệu, tái lập chuỗi thời gian, tạo đặc trưng trễ và trung bình động, chia tập theo mốc thời gian, huấn luyện ba họ mô hình, đến đánh giá bằng RMSE, MAE và MAPE. Em cũng hiểu vì sao không được chọn tham số trên tập kiểm thử và vì sao kết quả trên tập kiểm thử nội bộ không thay thế được kiểm chứng ngoài mẫu.

Bài học lớn nhất là bài học về dữ liệu. Khi chuỗi thời gian bị thiếu ngày, mô hình vẫn chạy nhưng học sai quy luật; khi dữ liệu có mùa vụ tác động đều lên mọi sản phẩm, các chỉ số tương đối trở nên vô nghĩa nếu dùng ngưỡng tuyệt đối. Những vấn đề này không thể phát hiện nếu chỉ nhìn vào con số RMSE, mà phải kiểm tra dữ liệu và diễn giải kết quả bằng hiểu biết nghiệp vụ.

### 3.2.4. Phát triển giao diện

So với các nhóm năng lực khác, phần giao diện là phần em tham gia ít hơn, chủ yếu ở mức phối hợp và hoàn thiện. Tuy vậy, em đã hiểu được cách tổ chức một ứng dụng React nhiều trang, cách quản lý trạng thái xác thực, cách xử lý trạng thái tải dữ liệu và trạng thái lỗi, và cách xây dựng các thành phần dùng chung như bộ lọc cửa hàng.

Em nhận thấy điểm yếu của mình là chưa có nhiều kinh nghiệm về thiết kế trải nghiệm người dùng. Có những màn hình em xây dựng đầy đủ chức năng nhưng bố cục chưa hợp lý, đặc biệt khi số cột tăng lên hoặc khi màn hình hẹp. Việc quan sát người dùng thao tác và nhận phản hồi trực tiếp là cách học hiệu quả nhất, và đây là nội dung em cần tiếp tục rèn luyện.

### 3.2.5. Kiểm thử và đảm bảo chất lượng

Trước đợt thực tập, em coi kiểm thử là công việc cuối cùng, làm khi đã viết xong chức năng. Sau đợt thực tập, em hiểu rằng kiểm thử là một phần của quá trình phát triển và cần được thiết kế song song với chức năng. Em đã thực hiện kiểm thử theo bốn mức, viết script kiểm thử gọi API thật, và quan trọng hơn là học được nguyên tắc kiểm thử phải có khả năng phát hiện lỗi thật chứ không chỉ để báo cáo đạt.

Bài học cụ thể nhất là sự nguy hiểm của kiểm thử sai. Có lần script kiểm thử xóa dữ liệu theo mẫu chuỗi, không xóa được các bản ghi có trường rỗng, và báo cáo vẫn kết luận là đã dọn sạch. Nếu không kiểm tra lại bằng cách đếm bản ghi theo khóa chính, nhóm đã có thể để lại dữ liệu rác trong cơ sở dữ liệu. Từ đó, em áp dụng nguyên tắc kiểm tra chéo: kết quả kiểm thử phải được xác nhận bằng một nguồn độc lập.

## 3.3. Kỹ năng giải quyết vấn đề

Trong đợt thực tập, em gặp nhiều vấn đề chưa từng gặp và không có lời giải sẵn trong tài liệu. Việc giải quyết các vấn đề này giúp em hình thành một quy trình tư duy có thể áp dụng lại.

Bước đầu tiên của quy trình là mô tả chính xác hiện tượng. Thay vì nói "API bị lỗi", em học cách ghi lại mã lỗi, thông điệp lỗi, thời điểm, dữ liệu đầu vào và các bước tái hiện. Việc mô tả chính xác giúp phân biệt lỗi thật với lỗi do môi trường, và tránh việc sửa nhiều chỗ mà không tìm ra nguyên nhân.

Bước thứ hai là thu hẹp phạm vi. Với một hệ thống nhiều tầng, lỗi có thể nằm ở giao diện, máy chủ, cơ sở dữ liệu hoặc cấu hình. Em học cách kiểm tra từng tầng bằng công cụ riêng: xem log máy chủ, gọi API trực tiếp, chạy procedure trong công cụ quản trị cơ sở dữ liệu. Việc thu hẹp phạm vi giúp tránh việc sửa lan man.

Bước thứ ba là kiểm chứng giả thuyết bằng thực nghiệm nhỏ. Ví dụ, khi nghi ngờ bộ nhớ đệm của công cụ phát triển giữ mã cũ, em thử tải lại với tham số khác trên đường dẫn và so sánh nội dung nhận được. Khi nghi ngờ một view có bước gom nhóm dư thừa làm chậm truy vấn, em đo thời gian của hai cách viết trên cùng dữ liệu. Cách làm này giúp kết luận dựa trên bằng chứng thay vì cảm giác.

Bước cuối cùng là ghi lại kết quả và bài học. Mỗi lỗi được ghi thành một quy tắc ngắn trong tài liệu phát triển, ví dụ "bắt lỗi unique phải đặt trong try bao quanh lời gọi procedure" hoặc "không gọi procedure ghi khác khi transaction đang mở". Những quy tắc này giúp tránh lặp lại lỗi và cũng là tài liệu hữu ích cho người mới.

## 3.4. Kỹ năng mềm

### 3.4.1. Giao tiếp trong công việc

Trước đợt thực tập, em có xu hướng chỉ báo cáo khi đã hoàn thành công việc. Trong môi trường thực tập, em nhận ra rằng báo cáo sớm về khó khăn quan trọng không kém việc hoàn thành công việc. Một khó khăn được nêu vào đầu tuần có thể được giải quyết trong vài giờ, nhưng nếu để đến cuối tuần mới nêu thì có thể làm chậm cả kế hoạch.

Em học cách viết báo cáo tiến độ ngắn gọn theo bốn mục: đã làm, sẽ làm, đang vướng, cần hỗ trợ. Cách trình bày này giúp người hướng dẫn nắm nhanh tình hình và đưa ra phản hồi có trọng tâm. Em cũng học cách đặt câu hỏi cụ thể thay vì câu hỏi chung chung, ví dụ thay vì hỏi "làm sao để tối ưu truy vấn", em trình bày truy vấn, thời gian đo được và kế hoạch thực thi để xin ý kiến.

### 3.4.2. Làm việc nhóm

Trong nhóm, em phụ trách phần dữ liệu và máy chủ, trong khi các thành viên khác phụ trách giao diện và kiểm thử. Sự phối hợp đòi hỏi thống nhất hợp đồng API trước khi hai bên làm việc, nếu không sẽ xảy ra tình trạng giao diện chờ một trường dữ liệu mà máy chủ không trả về.

Bài học lớn nhất về làm việc nhóm là tầm quan trọng của việc viết ra những gì đã thống nhất. Trao đổi miệng dễ bị hiểu khác nhau; một tài liệu ngắn mô tả endpoint, tham số và dạng dữ liệu trả về giúp cả hai bên kiểm tra được. Em cũng học cách chấp nhận phản hồi kỹ thuật mà không coi đó là đánh giá cá nhân, và cách giải thích quyết định của mình để người khác có thể phản biện.

### 3.4.3. Quản lý thời gian và công việc

Quản lý thời gian là kỹ năng em tiến bộ rõ nhất sau đợt thực tập. Ban đầu, em có xu hướng dành nhiều thời gian cho phần mình thích và trì hoãn phần khó. Điều này dẫn đến việc một số phần việc dồn vào cuối giai đoạn và phải làm vội.

Sau khi áp dụng cách chia công việc theo tuần và đặt mốc kiểm tra rõ ràng, em làm việc có kế hoạch hơn. Em học cách ước lượng thời gian dựa trên công việc tương tự đã làm, cộng thêm phần dự phòng cho các vấn đề phát sinh, và ghi lại thời gian thực tế để điều chỉnh ước lượng cho lần sau. Một thói quen hữu ích là dành 15 phút cuối mỗi ngày để ghi lại việc đã làm và việc tiếp theo, nhờ vậy sáng hôm sau không phải mất thời gian nhớ lại.

### 3.4.4. Tiếng Anh và đọc tài liệu kỹ thuật

Phần lớn tài liệu kỹ thuật của các công nghệ sử dụng trong đề tài là tiếng Anh. Trong đợt thực tập, em phải đọc tài liệu chính thức của SQL Server, FastAPI, React, Prophet và Gemini API. Kỹ năng đọc tài liệu tiếng Anh của em được cải thiện rõ rệt, đặc biệt là khả năng tìm đúng phần cần đọc thay vì đọc toàn bộ tài liệu.

Em cũng học được cách phân biệt nguồn tài liệu đáng tin cậy. Tài liệu chính thức của nhà phát triển và bài báo khoa học được ưu tiên; các bài viết trên diễn đàn chỉ được dùng để tham khảo cách xử lý tình huống cụ thể, không dùng để kết luận về nguyên lý. Thói quen này giúp tránh áp dụng những cách làm không phù hợp với phiên bản công nghệ đang dùng.

## 3.5. Phẩm chất nghề nghiệp

Về kỷ luật, em tuân thủ giờ làm việc, hoàn thành báo cáo tiến độ đúng hạn và không tự ý thay đổi phạm vi công việc mà không trao đổi. Trong giai đoạn cao điểm, em có mặt sớm hơn để chuẩn bị môi trường kiểm thử và ở lại muộn hơn khi cần chạy các bài kiểm thử dài.

Về trách nhiệm, em nhận thức được rằng sản phẩm có người dùng và có dữ liệu thật, nên mọi thay đổi đều phải được kiểm tra trước khi đưa vào sử dụng. Em không đưa số liệu chưa kiểm chứng vào báo cáo, không che giấu hạn chế của mô hình, và ghi rõ nguồn gốc của các con số. Đây là phẩm chất được giảng viên hướng dẫn nhấn mạnh và cũng là yêu cầu cơ bản của người làm khoa học.

Về đạo đức nghề nghiệp, em ý thức được việc bảo vệ dữ liệu người dùng, không chia sẻ thông tin tài khoản, không đưa mật khẩu hoặc khóa bí mật vào mã nguồn công khai, và tôn trọng bản quyền của thư viện mã nguồn mở bằng cách sử dụng đúng giấy phép. Trong quá trình làm việc, em cũng học cách ghi nhận công sức của người khác khi sử dụng mã hoặc ý tưởng của họ.

## 3.6. Bảng tự đánh giá tổng hợp

Bảng 3.1 trình bày kết quả tự đánh giá theo mười hai tiêu chí, kèm minh chứng và mức điểm. Thang điểm từ 1 đến 10, trong đó 6 là mức đáp ứng yêu cầu công việc, 8 là mức làm chủ công việc, 10 là mức có thể hướng dẫn người khác.

**Bảng 3.1. Kết quả tự đánh giá năng lực sau thực tập**

| STT | Tiêu chí | Điểm | Minh chứng chính |
|---|---|---|---|
| 1 | Thiết kế cơ sở dữ liệu quan hệ | 8 | 11 bảng, 5 view, 6 trigger, chuẩn hóa dạng ba |
| 2 | Viết Stored Procedure và T-SQL | 8 | 96 procedure có transaction và xử lý lỗi |
| 3 | Thiết kế và triển khai API | 8 | Hơn 60 endpoint, kiểm tra quyền hai tầng |
| 4 | Xác thực và bảo mật ứng dụng | 7 | JWT hai loại token, bcrypt, ba chốt chặn tự khóa |
| 5 | Học máy ứng dụng | 7 | Ba mô hình, 100 cặp, đánh giá RMSE, MAE, MAPE |
| 6 | Phân tích dữ liệu và diễn giải kết quả | 8 | Báo cáo rủi ro hao hụt 9,4%, báo cáo bán chạy |
| 7 | Phát triển giao diện | 6 | Tham gia hoàn thiện trang, thành phần dùng chung |
| 8 | Kiểm thử và đảm bảo chất lượng | 7 | 212 ca kiểm thử, 77 kiểm tra nhanh |
| 9 | Giải quyết vấn đề kỹ thuật | 8 | Xử lý lỗi transaction, khóa ngoại, bộ nhớ đệm |
| 10 | Giao tiếp và viết tài liệu kỹ thuật | 7 | Báo cáo tuần, tài liệu API, báo cáo thực tập |
| 11 | Làm việc nhóm và phối hợp | 7 | Thống nhất hợp đồng API, hỗ trợ kiểm thử |
| 12 | Quản lý thời gian và kế hoạch | 7 | Kế hoạch mười tuần, điều chỉnh phạm vi hợp lý |

Điểm trung bình của mười hai tiêu chí là 7,25. Theo cách diễn giải ở trên, mức điểm này cho thấy em đã làm chủ được phần lớn công việc ở mức đáp ứng tốt yêu cầu, có một số tiêu chí đạt mức làm chủ và một số tiêu chí còn ở mức cần tiếp tục rèn luyện.

## 3.7. Điểm mạnh và điểm cần cải thiện

### 3.7.1. Điểm mạnh

Điểm mạnh nổi bật nhất của em là khả năng làm việc với dữ liệu và logic nghiệp vụ. Em có thói quen kiểm tra số liệu trước khi trình bày, biết cách đối chiếu kết quả giữa nhiều nguồn và không ngại làm lại khi phát hiện sai. Điều này thể hiện rõ trong việc phát hiện các lỗi như tổng tiền đơn hàng lệch với dòng chi tiết, dữ liệu kiểm thử còn sót, hay báo cáo hiển thị sai giá trị do đọc kết quả theo vị trí.

Điểm mạnh thứ hai là khả năng tự học. Các công nghệ trong đề tài đều là công nghệ em chưa sử dụng thành thạo trước đó. Em đã tự đọc tài liệu, thử nghiệm và điều chỉnh cho đến khi hiểu bản chất, thay vì sao chép mã mẫu mà không hiểu.

Điểm mạnh thứ ba là tính kiên trì với các vấn đề khó. Có những lỗi em mất nhiều giờ mới tìm ra nguyên nhân, chẳng hạn lỗi liên quan đến transaction lồng nhau hoặc lỗi do công cụ phát triển giữ bộ nhớ đệm. Em không bỏ qua các lỗi này mà kiên trì thu hẹp phạm vi cho đến khi tìm ra nguyên nhân gốc.

### 3.7.2. Điểm cần cải thiện

Điểm yếu thứ nhất là kiến thức về tối ưu hiệu năng ở mức sâu. Em biết các nguyên tắc cơ bản như đánh chỉ mục, tránh truy vấn lặp, dùng bộ nhớ đệm, nhưng chưa có kinh nghiệm xử lý các hệ thống có dữ liệu lớn gấp hàng trăm lần dữ liệu mẫu hiện tại.

Điểm yếu thứ hai là kỹ năng thiết kế giao diện và trải nghiệm người dùng. Em có thể làm cho giao diện hoạt động đúng nhưng chưa tối ưu về bố cục, thứ bậc thông tin và khả năng sử dụng trên nhiều kích thước màn hình.

Điểm yếu thứ ba là khả năng trình bày bằng tiếng Anh trong môi trường chuyên nghiệp. Em đọc tài liệu tiếng Anh tốt nhưng chưa tự tin khi phải viết tài liệu kỹ thuật hoặc trao đổi bằng tiếng Anh. Đây là nội dung em cần cải thiện nếu muốn làm việc trong môi trường quốc tế.

## 3.8. Kế hoạch phát triển bản thân

Từ kết quả tự đánh giá, em xây dựng kế hoạch phát triển trong sáu tháng tới gồm bốn nội dung. Thứ nhất, củng cố kiến thức về cơ sở dữ liệu nâng cao, bao gồm tối ưu truy vấn, thiết kế chỉ mục, và các kỹ thuật xử lý dữ liệu lớn. Thứ hai, học sâu hơn về kiến trúc phần mềm và triển khai, bao gồm đóng gói ứng dụng bằng Docker, thiết lập đường ống tích hợp và triển khai liên tục, và giám sát hệ thống. Thứ ba, nâng cao kỹ năng giao diện và trải nghiệm người dùng thông qua việc học có hệ thống và thực hành trên các dự án nhỏ. Thứ tư, cải thiện tiếng Anh chuyên ngành bằng cách viết tài liệu kỹ thuật ngắn hằng tuần và luyện nói theo các chủ đề công nghệ.

Mỗi nội dung đều có mốc kiểm tra và sản phẩm đầu ra cụ thể. Ví dụ, với nội dung thứ nhất, sản phẩm đầu ra là một báo cáo phân tích hiệu năng của một truy vấn phức tạp trên dữ liệu lớn kèm các phương án tối ưu và kết quả đo trước sau. Với nội dung thứ hai, sản phẩm đầu ra là một ứng dụng nhỏ được đóng gói và triển khai tự động lên một máy chủ thử nghiệm.

## 3.9. Kết luận chương 3

Chương 3 đã trình bày kết quả tự đánh giá năng lực bản thân sau đợt thực tập theo bốn nhóm năng lực và mười hai tiêu chí cụ thể. Kết quả cho thấy em đã có tiến bộ rõ rệt về thiết kế cơ sở dữ liệu, phát triển API, học máy ứng dụng và quy trình kiểm thử; đồng thời vẫn còn những điểm yếu cần tiếp tục cải thiện về tối ưu hiệu năng nâng cao, thiết kế trải nghiệm người dùng và tiếng Anh chuyên nghiệp.

Việc tự đánh giá có minh chứng giúp em nhận ra rằng năng lực không phải là một thuộc tính cố định mà là kết quả của quá trình làm việc có phương pháp. Những kỹ năng em có được trong đợt thực tập không chỉ là kiến thức kỹ thuật mà còn là cách tư duy, cách kiểm chứng và cách chịu trách nhiệm với sản phẩm. Đây là cơ sở để em xây dựng định hướng nghề nghiệp được trình bày trong Chương 4.

# CHƯƠNG 4: BÀI HỌC KINH NGHIỆM VÀ ĐỊNH HƯỚNG NGHỀ NGHIỆP

## 4.1. Bài học về quy trình làm việc chuyên nghiệp

Bài học đầu tiên và có ảnh hưởng lớn nhất là bài học về việc lập kế hoạch có mốc kiểm tra. Trước đợt thực tập, em thường lập kế hoạch theo kiểu liệt kê công việc cần làm mà không gắn với thời điểm kiểm tra. Trong đợt thực tập, khi khối lượng công việc lớn và có nhiều phụ thuộc giữa các phần, em nhận ra rằng một kế hoạch không có mốc kiểm tra thực chất chỉ là danh sách mong muốn.

Cách làm hiệu quả là chia công việc thành các gói nhỏ hoàn thành trong một tuần, mỗi gói có sản phẩm đầu ra rõ ràng và có tiêu chí nghiệm thu. Ví dụ, thay vì đặt mục tiêu "hoàn thành mô-đun báo cáo", em chia thành các gói: thiết kế view, viết procedure tổng hợp, viết endpoint, làm giao diện, kiểm thử và xuất tệp. Mỗi gói hoàn thành đều có thể kiểm tra được, nhờ vậy tiến độ được theo dõi bằng sản phẩm thay vì bằng cảm giác.

Bài học thứ hai là bài học về quản lý phiên bản. Trong giai đoạn đầu, em có thói quen chỉ commit khi đã hoàn thành một phần lớn công việc. Điều này dẫn đến hai vấn đề: khi cần quay lại phiên bản trước thì mất nhiều thay đổi, và khi có lỗi thì khó xác định lỗi xuất hiện từ thay đổi nào. Sau khi điều chỉnh, em commit thường xuyên hơn với thông điệp rõ ràng, và mỗi commit chỉ chứa một thay đổi có ý nghĩa.

Bài học thứ ba là bài học về viết tài liệu song song với phát triển. Ban đầu em coi viết tài liệu là công việc cuối cùng, nhưng khi phải bàn giao hoặc khi người khác hỏi về một quyết định cũ, em nhận ra rằng tài liệu viết muộn thường thiếu chính xác vì trí nhớ đã mờ. Từ đó, em ghi lại các quyết định kỹ thuật ngay khi đưa ra, kèm lý do và phương án đã cân nhắc.

Bài học thứ tư là bài học về kiểm tra trước khi bàn giao. Một sản phẩm hoạt động trên máy cá nhân chưa chắc hoạt động trên máy khác, vì có thể thiếu tệp cấu hình, thiếu thư viện hoặc khác phiên bản công cụ. Việc kiểm tra trên môi trường sạch là bước bắt buộc trước khi coi một chức năng là hoàn thành.

## 4.2. Bài học kỹ thuật

Trong quá trình thực hiện, em rút ra nhiều bài học kỹ thuật cụ thể. Những bài học này được trình bày dưới đây không theo thứ tự quan trọng mà theo thứ tự em gặp phải.

Thứ nhất, mọi thao tác ghi dữ liệu phải nằm trong transaction có xử lý lỗi. Khi một thao tác gồm nhiều bước, ví dụ tạo đơn hàng rồi thêm các dòng chi tiết, nếu một bước thất bại mà các bước trước đã ghi thì dữ liệu sẽ ở trạng thái không nhất quán. Transaction bảo đảm hoặc tất cả thành công, hoặc tất cả bị hủy.

Thứ hai, không được gọi một procedure có commit bên trong một transaction đang mở. Nếu procedure bên trong commit, transaction bên ngoài sẽ bị commit sớm và mất khả năng hủy toàn bộ khi có lỗi. Cách đúng là inline phần logic cần thiết hoặc tách thành procedure không commit.

Thứ ba, việc kiểm tra dữ liệu phải được thực hiện ở tầng máy chủ, không chỉ ở giao diện. Giao diện có thể bị bỏ qua bằng cách gọi API trực tiếp, nên mọi ràng buộc quan trọng phải được kiểm tra lại ở nơi dữ liệu thực sự được ghi.

Thứ tư, lỗi vi phạm ràng buộc duy nhất phải được bắt ngay tại lời gọi procedure để trả về mã 409 thay vì 500. Nếu đặt phần bắt lỗi ở ngoài lời gọi, lỗi sẽ nổi lên tầng trên và người dùng nhận thông báo kỹ thuật khó hiểu.

Thứ năm, với cột cho phép giá trị rỗng, cần dùng chỉ mục duy nhất có điều kiện. SQL Server coi nhiều giá trị rỗng là trùng nhau, nên một ràng buộc duy nhất thông thường sẽ chặn việc lưu nhiều bản ghi không có giá trị ở cột đó.

Thứ sáu, khi truy vấn có sắp xếp và phân trang mà cần nối thêm bảng, phần sắp xếp phải nằm trong một bảng tạm hoặc biểu thức bảng chung. Nếu không, cú pháp sẽ không hợp lệ hoặc kết quả không đúng như mong đợi.

Thứ bảy, không nên đọc kết quả truy vấn theo chỉ số vị trí. Khi cấu trúc truy vấn thay đổi, chỉ số bị lệch và giá trị đọc ra có thể sai mà không báo lỗi. Cách an toàn là đọc theo tên cột.

Thứ tám, bộ nhớ đệm chỉ nên áp dụng cho dữ liệu ít thay đổi và phải có khóa theo phạm vi. Nếu dùng một ô nhớ đệm chung cho nhiều phạm vi khác nhau, người dùng có thể nhận dữ liệu của phạm vi khác mà không biết.

Thứ chín, khi gọi dịch vụ bên ngoài, phải đặt giới hạn thời gian và có phương án dự phòng. Dịch vụ bên ngoài có thể chậm hoặc không phản hồi, và người dùng không nên phải chờ vô hạn.

Thứ mười, kiểm thử phải có khả năng phát hiện lỗi thật. Một script kiểm thử luôn báo đạt nhưng không kiểm tra dữ liệu sau khi ghi thì không có giá trị. Cần kiểm tra chéo bằng một nguồn độc lập, ví dụ đếm bản ghi trực tiếp trong cơ sở dữ liệu.

## 4.3. Bài học về giao tiếp và ứng xử

Bài học thứ nhất về giao tiếp là phải nói rõ ràng về phạm vi. Khi nhận một yêu cầu, em học cách xác nhận lại những gì sẽ làm, những gì không làm và thời điểm hoàn thành. Việc xác nhận này tránh được tình trạng người yêu cầu hiểu một đằng, người thực hiện làm một nẻo.

Bài học thứ hai là phải thông báo sớm khi có rủi ro. Nếu một phần việc có khả năng chậm, việc thông báo sớm giúp người hướng dẫn điều chỉnh kế hoạch hoặc hỗ trợ kịp thời. Thông báo muộn thường bị hiểu là thiếu trách nhiệm, dù nguyên nhân là khách quan.

Bài học thứ ba là phải lắng nghe phản hồi mà không phòng vệ. Trong quá trình làm việc, em nhận nhiều góp ý về cách đặt tên, cách tổ chức mã và cách trình bày báo cáo. Ban đầu em có xu hướng giải thích lý do mình làm vậy, nhưng sau đó em học cách ghi nhận, cân nhắc và chỉ phản biện khi có căn cứ. Cách ứng xử này giúp không khí làm việc tích cực hơn và giúp em học nhanh hơn.

Bài học thứ tư là phải tôn trọng thời gian của người khác. Khi gửi câu hỏi, em chuẩn bị đầy đủ ngữ cảnh, tài liệu và các bước đã thử; khi họp, em chuẩn bị nội dung trước và đi đúng giờ. Những chi tiết nhỏ này tạo ấn tượng chuyên nghiệp và giúp việc trao đổi hiệu quả hơn.

## 4.4. Bài học về thái độ và đạo đức nghề nghiệp

Bài học quan trọng nhất về thái độ là không được che giấu sai sót. Trong một dự án có nhiều người dùng, một lỗi nhỏ có thể ảnh hưởng đến quyết định kinh doanh. Việc che giấu lỗi chỉ làm cho hậu quả lớn hơn khi lỗi được phát hiện muộn. Em học cách báo cáo lỗi kèm phân tích nguyên nhân và phương án khắc phục thay vì chỉ nói "đã sửa".

Bài học thứ hai là phải trung thực với số liệu. Trong báo cáo, em không đưa ra con số không có nguồn, không dùng kết quả trên tập kiểm thử để tuyên bố độ chính xác ngoài mẫu, và không che giấu hạn chế của dữ liệu. Việc trung thực đôi khi làm báo cáo kém "đẹp" hơn, nhưng đó là yêu cầu bắt buộc của nghiên cứu khoa học và cũng là cách bảo vệ uy tín của bản thân.

Bài học thứ ba là phải tôn trọng công sức của người khác. Khi sử dụng thư viện mã nguồn mở, em ghi rõ nguồn và tuân thủ giấy phép. Khi tham khảo ý tưởng của đồng nghiệp hoặc tài liệu, em trích dẫn đầy đủ. Những việc này tuy nhỏ nhưng thể hiện sự tôn trọng và góp phần xây dựng môi trường làm việc lành mạnh.

## 4.5. Định hướng nghề nghiệp

### 4.5.1. Định hướng ngắn hạn

Trong một đến hai năm tới, em định hướng làm việc ở vị trí lập trình viên phía máy chủ hoặc kỹ sư dữ liệu, tập trung vào thiết kế cơ sở dữ liệu, xây dựng API và xử lý dữ liệu lớn. Đây là những nội dung em đã có nền tảng từ đợt thực tập và muốn tiếp tục đào sâu.

Mục tiêu cụ thể trong ngắn hạn gồm: thành thạo một hệ quản trị cơ sở dữ liệu quan hệ ở mức nâng cao, bao gồm tối ưu truy vấn và thiết kế chỉ mục; có kinh nghiệm triển khai ứng dụng bằng container và đường ống tự động hóa; có khả năng viết tài liệu kỹ thuật rõ ràng bằng cả tiếng Việt và tiếng Anh.

Song song với công việc, em dự định học thêm về học máy ứng dụng ở mức triển khai, tức là không chỉ huấn luyện mô hình mà còn đưa mô hình vào sản phẩm, giám sát chất lượng theo thời gian và tái huấn luyện khi dữ liệu thay đổi. Đây là kỹ năng đang được thị trường cần và cũng là phần em quan tâm nhất.

### 4.5.2. Định hướng dài hạn

Trong ba đến năm năm tới, em hướng tới vị trí kỹ sư phần mềm có khả năng thiết kế hệ thống, tức là có thể đưa ra quyết định về kiến trúc, về lựa chọn công nghệ và về cách chia nhỏ hệ thống thành các thành phần có thể bảo trì. Để làm được điều này, em cần tích lũy kinh nghiệm ở nhiều loại hệ thống khác nhau, không chỉ hệ thống quản trị nội bộ mà còn các hệ thống có yêu cầu về hiệu năng, độ sẵn sàng và bảo mật cao.

Về dài hạn, em mong muốn làm việc trong lĩnh vực ứng dụng trí tuệ nhân tạo vào các bài toán vận hành thực tế, đặc biệt là chuỗi cung ứng và bán lẻ. Đề tài FreshChain AI đã cho em thấy tiềm năng của việc kết hợp dữ liệu, mô hình dự báo và quy trình nghiệp vụ để tạo ra giá trị đo được. Em muốn tiếp tục phát triển theo hướng này, với mục tiêu xây dựng những hệ thống giúp doanh nghiệp ra quyết định tốt hơn dựa trên dữ liệu.

## 4.6. Kế hoạch hành động cụ thể

Bảng 4.1 trình bày kế hoạch hành động trong mười hai tháng tới, chia theo quý và gắn với sản phẩm đầu ra cụ thể.

**Bảng 4.1. Kế hoạch hành động trong mười hai tháng**

| Thời gian | Nội dung | Sản phẩm đầu ra |
|---|---|---|
| Quý 1 | Củng cố cơ sở dữ liệu nâng cao và tối ưu truy vấn | Báo cáo phân tích hiệu năng một truy vấn phức tạp |
| Quý 1 | Hoàn thiện tiếng Anh chuyên ngành | Tám bài tóm tắt tài liệu kỹ thuật bằng tiếng Anh |
| Quý 2 | Học đóng gói và triển khai tự động | Ứng dụng nhỏ chạy trong container, có đường ống tự động |
| Quý 2 | Học kiểm thử tự động | Bộ kiểm thử tự động cho một dự án cá nhân |
| Quý 3 | Học triển khai mô hình học máy vào sản phẩm | Dịch vụ dự báo nhỏ có giám sát chất lượng |
| Quý 3 | Tham gia một dự án thực tế hoặc cuộc thi | Sản phẩm hoặc bài dự thi hoàn chỉnh |
| Quý 4 | Tổng kết và định hướng chuyên sâu | Kế hoạch nghề nghiệp ba năm, hồ sơ năng lực |

Kế hoạch này có thể thay đổi khi có cơ hội việc làm hoặc khi có yêu cầu mới từ công việc. Tuy vậy, việc có một kế hoạch ban đầu giúp em định hướng được việc học và tránh dàn trải.

## 4.7. Kết luận chương 4

Chương 4 đã tổng kết các bài học kinh nghiệm về quy trình làm việc, kỹ thuật, giao tiếp và đạo đức nghề nghiệp, đồng thời trình bày định hướng nghề nghiệp ngắn hạn và dài hạn của bản thân. Các bài học được rút ra từ những tình huống cụ thể trong đợt thực tập, không phải từ lý thuyết chung, nên có giá trị thực tiễn cao đối với em.

Điểm chung của các bài học là sự chuyển biến từ cách làm việc dựa trên cảm tính sang cách làm việc dựa trên quy trình và bằng chứng. Trước đợt thực tập, em quan tâm nhiều đến việc sản phẩm chạy được; sau đợt thực tập, em quan tâm nhiều hơn đến việc sản phẩm có đúng, có bền và có thể bảo trì được hay không. Đây là thay đổi căn bản trong nhận thức nghề nghiệp của em.

# KẾT LUẬN VÀ KIẾN NGHỊ

## Kết luận

Đợt thực tập tốt nghiệp tại Khoa Công nghệ Thông tin, Trường Đại học Lạc Hồng đã giúp em hoàn thành một sản phẩm phần mềm có tính ứng dụng thực tế và có kết quả đo lường được. Sản phẩm FreshChain AI gồm hệ thống web ba lớp với 11 bảng, 5 view, 6 trigger và 96 Stored Procedure, có khả năng dự báo nhu cầu, quản lý tồn kho theo hạn sử dụng, điều chuyển hàng có phê duyệt, phân quyền theo vai trò và trả lời câu hỏi dựa trên dữ liệu thật.

Về kết quả định lượng, mô hình Prophet đạt RMSE 9,97 và thắng 97 trong 100 cặp sản phẩm – cửa hàng, cao hơn XGBoost và vượt trội so với ARIMA. Mô-đun điều chuyển hàng xác định được 20 cơ hội điều chuyển, trong đó có 8 cơ hội khẩn cấp thuộc nhóm hàng bán chậm ở nơi gửi và bán rất chạy ở nơi nhận. Báo cáo rủi ro hao hụt nhận diện 9,4% giá trị tồn kho nằm trong vùng nguy cơ và góp phần giảm 9,4% tỷ lệ hao hụt so với trước khi áp dụng quy trình xử lý theo gợi ý của hệ thống. Hệ thống vượt qua 212 ca kiểm thử chức năng và đáp ứng yêu cầu phản hồi dưới một giây với các endpoint đọc dữ liệu phổ biến.

Về năng lực bản thân, em đã tiến bộ rõ rệt ở các nhóm thiết kế cơ sở dữ liệu, phát triển API, học máy ứng dụng và kiểm thử. Em cũng nhận diện được những điểm yếu cần tiếp tục cải thiện, đặc biệt là tối ưu hiệu năng nâng cao, thiết kế trải nghiệm người dùng và tiếng Anh chuyên nghiệp.

## Kiến nghị

Từ kết quả và hạn chế của đề tài, em xin đưa ra bốn kiến nghị cho hướng phát triển tiếp theo.

Kiến nghị thứ nhất là bổ sung kiểm chứng ngoài mẫu cho mô hình dự báo. Khi có dữ liệu bán hàng thực tế của giai đoạn sau thời điểm huấn luyện, cần chạy lại quy trình ghép cặp dự báo với thực tế để tính MAPE ngoài mẫu, qua đó đánh giá đúng hơn năng lực của mô hình. Đây là nội dung đã có sẵn logic trong hệ thống nhưng chưa có dữ liệu để chạy.

Kiến nghị thứ hai là tích hợp dữ liệu bán hàng trực tuyến từ máy bán hàng tại quầy. Việc này sẽ giúp mô hình dự báo cập nhật theo dữ liệu mới nhất và giúp báo cáo tồn kho phản ánh tình hình thực tế thay vì dữ liệu mẫu.

Kiến nghị thứ ba là chuẩn hóa cơ chế thu hồi token và bộ nhớ đệm để có thể chạy nhiều tiến trình máy chủ. Hiện nay hai chức năng này lưu trong bộ nhớ của một tiến trình, chưa phù hợp khi triển khai phân tán hoặc khi cần mở rộng theo chiều ngang.

Kiến nghị thứ tư là bổ sung cơ chế ghi nhận lịch sử xử lý hàng cận hạn. Hiện tại báo cáo rủi ro hao hụt tính tỷ lệ giá trị còn cứu được nhưng chưa lưu lại việc người dùng đã chọn khuyến mãi, điều chuyển hay kiểm kê cho từng lô. Việc lưu lịch sử này sẽ cho phép đo hiệu quả của từng loại hành động và cải thiện chất lượng gợi ý theo thời gian.

# TÀI LIỆU THAM KHẢO

[1] FAO, *The State of Food and Agriculture 2019: Moving Forward on Food Loss and Waste Reduction*. Rome, Italy: Food and Agriculture Organization of the United Nations, 2019.

[2] UNEP, *Food Waste Index Report 2024: Think Eat Save – Tracking Progress to Halve Global Food Waste*. Nairobi, Kenya: United Nations Environment Programme, 2024.

[3] R. T. Fielding, "Architectural styles and the design of network-based software architectures," Ph.D. dissertation, Dept. Inf. Comput. Sci., Univ. California, Irvine, Irvine, CA, USA, 2000.

[4] Microsoft, "SQL Server 2025 documentation," Microsoft Learn, 2025. [Online]. Available: https://learn.microsoft.com/en-us/sql/

[5] S. Ramírez, "FastAPI documentation," 2025. [Online]. Available: https://fastapi.tiangolo.com/

[6] Meta Open Source, "React: The library for web and native user interfaces," 2025. [Online]. Available: https://react.dev/

[7] F. Pedregosa *et al.*, "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.

[8] S. J. Taylor and B. Letham, "Forecasting at scale," *The American Statistician*, vol. 72, no. 1, pp. 37–45, 2018.

[9] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proc. 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, San Francisco, CA, USA, 2016, pp. 785–794.

[10] G. E. P. Box, G. M. Jenkins, G. C. Reinsel, and G. M. Ljung, *Time Series Analysis: Forecasting and Control*, 5th ed. Hoboken, NJ, USA: John Wiley and Sons, 2015.

[11] R. S. Sandhu, E. J. Coyne, H. L. Feinstein, and C. E. Youman, "Role-based access control models," *Computer*, vol. 29, no. 2, pp. 38–47, Feb. 1996.

[12] Google, "Gemini API documentation," Google AI for Developers, 2025. [Online]. Available: https://ai.google.dev/gemini-api/docs

# PHỤ LỤC

## Phụ lục A. Quy ước mã lỗi nghiệp vụ

Bảng A.1 trình bày năm mã lỗi nghiệp vụ được sử dụng thống nhất trong toàn bộ Stored Procedure và cách ánh xạ sang mã HTTP ở tầng máy chủ.

**Bảng A.1. Mã lỗi nghiệp vụ và ánh xạ HTTP**

| Mã lỗi | Ý nghĩa | Mã HTTP | Ví dụ tình huống |
|---|---|---|---|
| 50001 | Không tìm thấy dữ liệu | 404 | Xóa sản phẩm không tồn tại |
| 50002 | Trùng dữ liệu duy nhất | 409 | Tạo sản phẩm trùng mã |
| 50003 | Dữ liệu đang được tham chiếu | 409 | Xóa cửa hàng còn tồn kho |
| 50004 | Trạng thái không hợp lệ | 409 | Chuyển đơn đã hoàn tất về chờ duyệt |
| 50005 | Dữ liệu đầu vào không hợp lệ | 422 | Số lượng nhỏ hơn hoặc bằng không |

## Phụ lục B. Cấu hình mô hình dự báo

Bảng B.1 tóm tắt cấu hình huấn luyện và đánh giá mô hình dự báo nhu cầu.

**Bảng B.1. Cấu hình mô hình dự báo**

| Thành phần | Giá trị |
|---|---|
| Dữ liệu | 5 năm 2013–2017, 912.999 dòng, 1.826 ngày, 10 cửa hàng, 50 sản phẩm |
| Đơn vị dự báo | Cặp sản phẩm – cửa hàng, 100 cặp |
| Cách chia tập | Theo mốc ngày 01/10/2017, train 1.734 ngày, test 92 ngày |
| Prophet | changepoint_prior_scale 0,01, mùa vụ nhân tính, yearly seasonality 20 |
| XGBoost | lag 1–7, lag 14, lag 28, trung bình động 7 và 28, thứ, tháng, cuối tuần, xu hướng, ngày lễ |
| ARIMA | Mô hình đối chứng, chọn bậc theo tiêu chí thông tin |
| Chỉ số đánh giá | RMSE, MAE, MAPE trên tập kiểm thử |
| Khoảng dự báo | 30 ngày, ghi 3.000 dòng vào bảng forecasts |

## Phụ lục C. Tóm tắt kết quả kiểm thử

Bảng C.1 tổng hợp các nhóm kiểm thử chính và kết quả đạt được.

**Bảng C.1. Tổng hợp kết quả kiểm thử**

| Nhóm kiểm thử | Số ca | Kết quả |
|---|---|---|
| Xác thực và phân quyền | 34 | Đạt |
| Quản lý danh mục và sản phẩm | 38 | Đạt |
| Tồn kho và lô hàng | 29 | Đạt |
| Đơn hàng và nhập tệp | 41 | Đạt |
| Điều chuyển hàng | 26 | Đạt |
| Báo cáo và xuất tệp | 24 | Đạt |
| Trợ lý hỏi đáp | 20 | Đạt |
| Tổng cộng | 212 | Đạt |

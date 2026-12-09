---
title: "KỸ THUẬT LẮP ĐẶT, BẢO TRÌ INTERNET CÁP QUANG VÀ CHĂM SÓC KHÁCH HÀNG TẠI CHI NHÁNH FPT TELECOM"
report_type: "BÁO CÁO THỰC TẬP TỐT NGHIỆP"
major: "Công nghệ thông tin"
student: "Nguyễn Hữu Toàn"
student_id: "425000180"
class_name: "25CT401"
supervisor: "Nguyễn Minh Phúc"
school: "TRƯỜNG ĐẠI HỌC LẠC HỒNG"
faculty: "KHOA CÔNG NGHỆ THÔNG TIN"
company: "Chi nhánh FPT Telecom"
place_year: "Đồng Nai, tháng 12 năm 2026"
---

# LỜI CẢM ƠN

Trong mười hai tuần thực tập tốt nghiệp tại Chi nhánh FPT Telecom, em đã có cơ hội tiếp xúc trực tiếp với công việc kỹ thuật viễn thông ngoài thực địa, từ những buổi đi theo anh chị kỹ thuật viên khảo sát tuyến cáp, lắp đặt modem quang cho khách hàng, đến những ca bảo trì xử lý sự cố mất tín hiệu vào buổi tối. Đó là khoảng thời gian giúp em hiểu rằng kiến thức trên giảng đường chỉ là điểm khởi đầu, còn để làm được việc thật thì cần thêm tính kỷ luật, sự cẩn trọng và khả năng giao tiếp với khách hàng.

Em xin bày tỏ lòng biết ơn chân thành tới Ban Giám hiệu Trường Đại học Lạc Hồng và Ban Chủ nhiệm Khoa Công nghệ Thông tin đã tổ chức chương trình thực tập tốt nghiệp chặt chẽ, tạo điều kiện về thời gian và thủ tục để sinh viên có thể tham gia thực tập tại doanh nghiệp đúng tiến độ.

Em xin gửi lời cảm ơn sâu sắc tới thầy Nguyễn Minh Phúc, giảng viên hướng dẫn, người đã định hướng cách ghi chép nhật ký thực tập, góp ý về bố cục báo cáo và nhắc nhở em phải trình bày số liệu trung thực, không tô vẽ những gì mình chưa thực sự làm được.

Em xin cảm ơn Ban Giám đốc Chi nhánh FPT Telecom cùng toàn thể anh chị trong tổ kỹ thuật đã tiếp nhận, chỉ dẫn và tạo điều kiện để em được tham gia vào các ca lắp đặt, bảo trì thực tế. Đặc biệt, em xin cảm ơn Tổ trưởng tổ kỹ thuật và anh Kỹ thuật viên hướng dẫn trực tiếp (Mentor) đã kiên nhẫn giải thích từng thao tác nhỏ, từ cách cầm kìm tuốt sợi quang, cách đọc chỉ số trên máy đo công suất quang, đến cách nói chuyện để khách hàng yên tâm khi kỹ thuật viên đến nhà.

Em cũng xin cảm ơn các anh chị Nhân viên chăm sóc khách hàng của chi nhánh đã chia sẻ những tình huống khiếu nại thường gặp và cách xử lý khéo léo, giúp em hiểu rằng một dịch vụ tốt không chỉ nằm ở đường truyền ổn định mà còn nằm ở cách con người đối xử với nhau.

Cuối cùng, em xin cảm ơn gia đình đã luôn động viên và tạo điều kiện để em yên tâm hoàn thành đợt thực tập. Những gì em học được trong báo cáo này còn khiêm tốn so với kinh nghiệm của các anh chị đi trước, nhưng em hy vọng đây sẽ là nền tảng để em bước vào nghề một cách nghiêm túc hơn.

*Nguyễn Hữu Toàn*

# MỤC LỤC

# DANH MỤC TỪ VIẾT TẮT

| Viết tắt | Tiếng Anh / Tiếng Việt | Diễn giải trong báo cáo |
|---|---|---|
| ATĐ | An toàn điện | Bộ quy tắc phòng tránh tai nạn điện khi tiếp xúc hạ tầng ngoài trời |
| ATLĐ | An toàn lao động | Bộ quy tắc bảo đảm an toàn khi làm việc trên cao và ngoài hiện trường |
| CSKH | Chăm sóc khách hàng | Bộ phận tiếp nhận, hỗ trợ và xử lý yêu cầu của khách hàng |
| FTTH | Fiber to the Home | Công nghệ cáp quang kéo đến tận nhà khách hàng |
| GPON | Gigabit-capable Passive Optical Network | Công nghệ mạng quang thụ động dùng trong cung cấp Internet FTTH |
| Hi FPT | Ứng dụng Hi FPT | Ứng dụng di động để khách hàng tự quản lý dịch vụ FPT |
| LAN | Local Area Network | Mạng cục bộ trong nhà khách hàng |
| Mesh | Wi-Fi Mesh | Hệ thống nhiều điểm phát Wi-Fi phối hợp phủ sóng toàn bộ căn nhà |
| OLT | Optical Line Terminal | Thiết bị quang đặt tại trạm, đầu cuối phía nhà cung cấp |
| ONT | Optical Network Terminal | Modem quang đặt tại nhà khách hàng |
| OPM | Optical Power Meter | Máy đo công suất quang dùng để kiểm tra thông tuyến |
| POP | Point of Presence | Hộp tập điểm chia cáp quang trên tuyến |
| RJ45 | Registered Jack 45 | Đầu nối mạng dùng cho cáp xoắn đôi |
| SLA | Service Level Agreement | Cam kết chất lượng dịch vụ giữa nhà cung cấp và khách hàng |
| SSID | Service Set Identifier | Tên mạng Wi-Fi hiển thị khi khách hàng tìm kiếm |
| VFL | Visual Fault Locator | Bút soi quang dùng phát hiện điểm đứt hoặc gãy sợi quang |
| API | Application Programming Interface | Giao diện lập trình ứng dụng (dùng trong phần dự án cá nhân) |
| JWT | JSON Web Token | Cơ chế xác thực không trạng thái (dùng trong phần dự án cá nhân) |
| RBAC | Role-Based Access Control | Phân quyền dựa trên vai trò (dùng trong phần dự án cá nhân) |
| SP | Stored Procedure | Thủ tục lưu sẵn trong cơ sở dữ liệu (dùng trong phần dự án cá nhân) |

# PHẦN MỞ ĐẦU

## Lý do chọn đơn vị thực tập

Internet cáp quang đã trở thành một dịch vụ hạ tầng thiết yếu của các hộ gia đình và doanh nghiệp nhỏ tại Việt Nam. Khi một tuyến cáp quang được kéo đến nhà, chất lượng dịch vụ mà khách hàng cảm nhận được không chỉ phụ thuộc vào thiết bị tại trạm mà còn phụ thuộc rất nhiều vào tay nghề của người kỹ thuật viên: cách đi dây, cách bấm đầu nối, cách đặt modem, cách chọn vị trí phát Wi-Fi và cả cách giải thích cho khách hàng hiểu mình đang dùng dịch vụ gì.

Trong khi đó, chương trình đào tạo ngành Công nghệ thông tin ở trường chủ yếu trang bị kiến thức về lập trình, cơ sở dữ liệu và hệ thống thông tin. Khoảng trống lớn nhất của sinh viên mới ra trường không phải là kiến thức lý thuyết mà là kinh nghiệm vận hành thực tế: làm việc theo ca, làm việc với khách hàng, tuân thủ quy tắc an toàn và chịu trách nhiệm về kết quả công việc của mình.

Xuất phát từ nhận thức đó, em lựa chọn thực tập tại Chi nhánh FPT Telecom – một đơn vị trực tiếp triển khai dịch vụ Internet cáp quang, truyền hình và thiết bị thông minh cho khách hàng trên địa bàn. Đây là môi trường phù hợp để em quan sát toàn bộ quy trình từ lúc khách hàng đăng ký dịch vụ, kỹ thuật viên đến lắp đặt, cho đến khi phát sinh sự cố và cần bảo trì. Môi trường này cũng cho em thấy công nghệ thông tin và viễn thông gắn bó với nhau như thế nào trong công việc hằng ngày.

## Mục tiêu của đợt thực tập

Mục tiêu tổng quát của đợt thực tập là chuyển hóa kiến thức đã học thành năng lực làm việc thực tế trong môi trường doanh nghiệp viễn thông, thông qua việc tham gia trực tiếp vào các hoạt động kỹ thuật và chăm sóc khách hàng tại chi nhánh.

Mục tiêu này được cụ thể hóa thành năm mục tiêu đo lường được. Thứ nhất, nắm được cơ cấu tổ chức, quy trình làm việc và văn hóa phục vụ khách hàng của một chi nhánh FPT Telecom. Thứ hai, hiểu và thực hiện được các công việc cơ bản của một kỹ thuật viên: khảo sát tuyến, kéo cáp, bấm đầu nối quang, lắp đặt modem và thiết bị đầu cuối. Thứ ba, tuân thủ và áp dụng đúng các quy tắc an toàn lao động, an toàn điện khi làm việc trên cao và ngoài trời. Thứ tư, sử dụng thành thạo bộ đồ nghề và thiết bị đo kiểm chuyên dụng của nghề cáp quang. Thứ năm, hình thành kỹ năng chăm sóc khách hàng, kỹ năng giao tiếp và ý thức kỷ luật ca làm việc.

## Đối tượng và phạm vi thực tập

Đối tượng của đợt thực tập là các hoạt động kỹ thuật và dịch vụ khách hàng diễn ra tại Chi nhánh FPT Telecom, bao gồm lắp đặt mới, bảo trì, xử lý sự cố và hướng dẫn khách hàng sử dụng dịch vụ Internet cáp quang cùng các dịch vụ cộng thêm.

Phạm vi thực tập được giới hạn trong 12 tuần, tương ứng ba tháng, làm việc tại tổ kỹ thuật của chi nhánh dưới sự hướng dẫn trực tiếp của Tổ trưởng và một Kỹ thuật viên được phân công kèm cặp. Phạm vi khách hàng là các hộ gia đình và hộ kinh doanh nhỏ trên địa bàn chi nhánh quản lý, sử dụng dịch vụ Internet cáp quang và các dịch vụ đi kèm như truyền hình, camera, thiết bị mở rộng sóng.

Về giới hạn, trong thời gian thực tập em không được phép thực hiện các thao tác có rủi ro cao như leo trụ điện một mình, đấu nối tại trạm hoặc can thiệp vào thiết bị OLT của nhà cung cấp. Những công việc này chỉ được quan sát dưới sự giám sát của kỹ thuật viên có thẩm quyền. Báo cáo cũng không trình bày các thông tin nội bộ như giá cước, chỉ tiêu doanh số hay dữ liệu khách hàng của doanh nghiệp.

## Phương pháp thực hiện

Đợt thực tập sử dụng bốn phương pháp chính. Phương pháp quan sát được dùng trong tháng đầu tiên: em đi theo Mentor, ghi chép lại trình tự thao tác, các loại vật tư và cách giao tiếp với khách hàng. Phương pháp thực hành có giám sát được dùng trong tháng thứ hai và thứ ba: em trực tiếp thao tác dưới sự hướng dẫn 1-1, bắt đầu từ những việc đơn giản như bấm dây mạng, tuốt sợi quang, sau đó mới đến kéo dây và lắp thiết bị.

Phương pháp phỏng vấn được dùng để hỏi Mentor và các anh chị kỹ thuật viên về những tình huống khó, các lỗi thường gặp và kinh nghiệm xử lý. Phương pháp tổng hợp – ghi nhật ký được dùng xuyên suốt: cuối mỗi ngày em ghi lại việc đã làm, lỗi đã gặp và điều cần hỏi thêm, cuối mỗi tuần tổng hợp thành một mục trong nhật ký thực tập. Chính nhật ký này là nguồn tư liệu chính để viết Chương 2 của báo cáo.

Một nguyên tắc được áp dụng xuyên suốt là chỉ ghi những gì mình trực tiếp làm hoặc trực tiếp quan sát. Những công việc em chỉ được quan sát sẽ được ghi rõ là "quan sát", không trình bày như thể mình đã thực hiện.

## Những đóng góp chính của đợt thực tập

Đóng góp thứ nhất là một nhật ký thực tập đầy đủ 12 tuần, ghi lại nội dung công việc, kết quả đạt được và các bài học sau từng tuần. Nhật ký này được hệ thống hóa thành ba bảng lớn trong Chương 2, có thể dùng làm tài liệu tham khảo cho sinh viên khóa sau khi thực tập tại cùng đơn vị.

Đóng góp thứ hai là bộ ghi chú kỹ thuật về quy trình lắp đặt – bảo trì Internet cáp quang tại chi nhánh, bao gồm trình tự thao tác, danh mục vật tư, thiết bị và các lỗi thường gặp. Bộ ghi chú này được em tổng hợp từ quan sát thực tế và từ giải thích của Mentor, không sao chép từ tài liệu nội bộ.

Đóng góp thứ ba là ý thức về an toàn và kỷ luật nghề nghiệp. Sau khi học an toàn lao động và an toàn điện, em hiểu rằng một thao tác tưởng như nhỏ như kiểm tra rò rỉ điện trước khi chạm vào trụ điện có thể quyết định sự an toàn của cả ca làm việc.

Ngoài công việc tại FPT Telecom, trong thời gian thực tập em vẫn duy trì việc tự nghiên cứu và phát triển nền tảng FreshChain AI – đồ án tốt nghiệp của mình. Sản phẩm này được trình bày tóm tắt ở cuối Chương 2 như một sản phẩm nghiên cứu cá nhân, không phải là nội dung công việc tại chi nhánh.

## Kết cấu của báo cáo

Ngoài phần mở đầu, kết luận và tài liệu tham khảo, báo cáo được tổ chức thành bốn chương. Chương 1 giới thiệu tổng quan về Chi nhánh FPT Telecom, cơ cấu tổ chức gồm Tổ trưởng, Kỹ thuật viên và Nhân viên chăm sóc khách hàng, cùng nhiệm vụ được giao cho sinh viên thực tập. Chương 2 trình bày nội dung và kết quả công việc thực tập theo ba tháng, mỗi tháng bốn tuần, kèm phần giới thiệu sản phẩm nghiên cứu cá nhân FreshChain AI. Chương 3 là phần tự đánh giá năng lực bản thân sau thực tập. Chương 4 tổng kết các bài học kinh nghiệm và định hướng nghề nghiệp.

# CHƯƠNG 1: TỔNG QUAN VỀ ĐƠN VỊ THỰC TẬP

## 1.1. Giới thiệu chung về Chi nhánh FPT Telecom

FPT Telecom là công ty thành viên của Tập đoàn FPT, hoạt động trong lĩnh vực viễn thông và dịch vụ số tại Việt Nam. Công ty được thành lập từ năm 1997, ban đầu cung cấp dịch vụ kết nối Internet, sau đó mở rộng sang truyền hình trả tiền, điện thoại, camera giám sát, thiết bị nhà thông minh và các giải pháp công nghệ cho doanh nghiệp. Mạng lưới của FPT Telecom được tổ chức theo mô hình nhiều chi nhánh và tổ kỹ thuật khu vực, mỗi đơn vị chịu trách nhiệm triển khai và bảo trì dịch vụ cho khách hàng trên một địa bàn cụ thể.

Đơn vị tiếp nhận em thực tập là Chi nhánh FPT Telecom tại thành phố Biên Hòa, tỉnh Đồng Nai. Chi nhánh có chức năng triển khai lắp đặt mới, bảo trì, xử lý sự cố và chăm sóc khách hàng đang sử dụng dịch vụ Internet cáp quang cùng các dịch vụ cộng thêm trên địa bàn được phân công. Về tổ chức, chi nhánh gồm các tổ kỹ thuật trực tiếp làm việc ngoài hiện trường và bộ phận chăm sóc khách hàng làm việc tại văn phòng, dưới sự điều hành của Ban Giám đốc chi nhánh.

Thời gian thực tập của em kéo dài 12 tuần, tương ứng ba tháng, từ tháng 9 đến tháng 11 năm 2026. Trong suốt thời gian này, em có mặt tại chi nhánh theo lịch làm việc của tổ kỹ thuật, tham gia các ca lắp đặt và bảo trì theo phân công, đồng thời ghi nhật ký thực tập hằng ngày.

Điểm thuận lợi nổi bật của môi trường thực tập là tính thực tế. Mỗi ca làm việc đều gắn với một khách hàng cụ thể, một địa chỉ cụ thể và một yêu cầu cụ thể, nên kết quả công việc được đo bằng việc khách hàng có dùng được dịch vụ hay không chứ không phải bằng việc bài tập đã được nộp hay chưa. Điều này tạo áp lực tích cực, buộc em phải cẩn thận và có trách nhiệm với từng thao tác nhỏ.

Một đặc điểm khác đáng chú ý là sự gắn kết giữa các thành viên trong tổ. Kỹ thuật viên đi theo cặp hoặc theo nhóm nhỏ, hỗ trợ nhau khi gặp ca khó, cùng trao đổi qua bộ đàm và nhóm liên lạc nội bộ. Văn hóa này giúp sinh viên thực tập như em dễ đặt câu hỏi và học được nhiều kinh nghiệm không có trong tài liệu.

## 1.2. Cơ cấu tổ chức và chức năng nhiệm vụ

Cơ cấu tổ chức của chi nhánh được tổ chức theo mô hình phân cấp gọn, phù hợp với đặc thù công việc ngoài hiện trường. Trong phạm vi tổ kỹ thuật – nơi em thực tập, ba vị trí có ảnh hưởng trực tiếp đến công việc hằng ngày của em là Tổ trưởng, Kỹ thuật viên và Nhân viên chăm sóc khách hàng.

Bảng 1.1 tóm tắt cơ cấu tổ chức và chức năng, nhiệm vụ của từng vị trí ở góc độ liên quan đến đợt thực tập. Hình 1.1 vẽ lại sơ đồ quan hệ giữa các vị trí này trong phạm vi tổ kỹ thuật mà em quan sát được.

![Hình 1.1. Sơ đồ tổ chức tổ kỹ thuật – dịch vụ của chi nhánh](docs/images/hinh_1_1_so_do_to_chuc.png){w=14}

**Bảng 1.1. Cơ cấu tổ chức tổ kỹ thuật – dịch vụ của chi nhánh**

| Vị trí | Chức năng, nhiệm vụ chính | Vai trò đối với sinh viên thực tập |
|---|---|---|
| Tổ trưởng (Team Leader) | Điều hành tổ kỹ thuật, phân công ca làm việc, điều phối phiếu yêu cầu, kiểm tra chất lượng và tiến độ xử lý, chịu trách nhiệm trước Ban Giám đốc chi nhánh | Người tiếp nhận sinh viên, giao nhiệm vụ theo tuần, ký xác nhận nhật ký thực tập |
| Kỹ thuật viên (Mentor) | Trực tiếp lắp đặt mới, bảo trì, xử lý sự cố tại nhà khách hàng; sử dụng đồ nghề và thiết bị đo kiểm; hướng dẫn khách hàng sử dụng dịch vụ | Kèm cặp trực tiếp 1-1, giải thích thao tác, cho phép thực hành dưới giám sát |
| Nhân viên chăm sóc khách hàng (CSKH) | Tiếp nhận và chuyển yêu cầu của khách hàng đến tổ kỹ thuật; gọi xác nhận lịch hẹn; gọi lại kiểm tra mức độ hài lòng sau khi hoàn tất dịch vụ; xử lý khiếu nại ban đầu | Hướng dẫn cách giao tiếp, cách ghi nhận thông tin khách hàng và quy trình phối hợp giữa các bộ phận |

Ngoài ba vị trí trên, tổ kỹ thuật còn nhận điều phối từ bộ phận điều hành khu vực và phối hợp với bộ phận kho – vật tư để nhận cáp, modem và thiết bị đầu cuối. Tuy nhiên, trong phạm vi báo cáo chỉ trình bày ba vị trí mà em tương tác hằng ngày.

Sơ đồ quan hệ công việc trong một ca lắp đặt điển hình được em ghi lại như sau: Nhân viên CSKH tiếp nhận yêu cầu của khách hàng và tạo phiếu trên hệ thống; Tổ trưởng nhận phiếu, sắp xếp lịch và phân công Kỹ thuật viên; Kỹ thuật viên đến nhà khách hàng thực hiện lắp đặt, sau đó cập nhật trạng thái phiếu đã hoàn tất; Nhân viên CSKH gọi lại xác nhận và đóng phiếu. Sinh viên thực tập tham gia ở khâu đi theo Kỹ thuật viên và ghi chép, sau đó học cách đối chiếu nhật ký với trạng thái phiếu trên hệ thống.

Cách tổ chức này cho thấy một điểm quan trọng: chất lượng dịch vụ không phải là kết quả của riêng kỹ thuật viên, mà là kết quả của một chuỗi phối hợp giữa nhiều vị trí. Nếu thông tin khách hàng bị ghi sai, nếu lịch hẹn bị hẹn trùng hoặc nếu trạng thái phiếu không được cập nhật, khách hàng vẫn sẽ cảm thấy không hài lòng dù đường truyền đã hoạt động tốt.

## 1.3. Lĩnh vực hoạt động và dịch vụ chính

Chi nhánh hoạt động chủ yếu trong lĩnh vực cung cấp dịch vụ viễn thông và dịch vụ số cho khách hàng cá nhân và hộ kinh doanh nhỏ trên địa bàn. Bảng 1.2 liệt kê các nhóm dịch vụ chính mà tổ kỹ thuật thường xuyên triển khai.

**Bảng 1.2. Các nhóm dịch vụ chính tại chi nhánh**

| Nhóm dịch vụ | Mô tả | Thiết bị, ứng dụng liên quan |
|---|---|---|
| Internet cáp quang (FTTH) | Cung cấp đường truyền Internet băng thông rộng đến hộ gia đình, hộ kinh doanh; lắp đặt mới, nâng cấp gói, di dời và bảo trì | Cáp quang thuê bao, modem quang ONT, router Wi-Fi |
| Truyền hình và giải trí | Cung cấp dịch vụ truyền hình, phim và nội dung giải trí theo gói | Thiết bị FPT Play Box, ứng dụng trên điện thoại và tivi |
| Camera và nhà thông minh | Lắp đặt camera giám sát, thiết bị nhà thông minh cho hộ gia đình và cửa hàng | Camera IP, đầu ghi, ứng dụng quản lý trên điện thoại |
| Thiết bị mở rộng sóng | Bổ sung điểm phát Wi-Fi cho nhà nhiều tầng, diện tích lớn hoặc có nhiều vật cản | Bộ phát Mesh Wi-Fi, bộ chia tín hiệu |
| Ứng dụng Hi FPT | Giúp khách hàng tự quản lý dịch vụ: xem cước, đổi mật khẩu Wi-Fi, kiểm tra modem, gửi yêu cầu hỗ trợ | Ứng dụng di động Hi FPT |

Trong ba tháng thực tập, em chủ yếu tham gia nhóm dịch vụ Internet cáp quang vì đây là nhóm có khối lượng công việc lớn nhất và liên quan trực tiếp đến kỹ năng nghề. Các nhóm dịch vụ còn lại em được quan sát trong một số ca lắp đặt kèm theo, đủ để hiểu nguyên lý và quy trình nhưng chưa có nhiều cơ hội thực hành.

Về định hướng công nghệ, chi nhánh sử dụng công nghệ GPON cho mạng truy cập quang, với thiết bị OLT đặt tại trạm và modem quang ONT đặt tại nhà khách hàng. Tín hiệu quang đi từ trạm qua các hộp tập điểm POP, qua bộ chia quang thụ động, rồi đến modem của khách hàng. Hiểu được đường đi của tín hiệu giúp kỹ thuật viên xác định nhanh vị trí sự cố khi khách hàng báo mất mạng, thay vì thay thiết bị một cách thử – sai.

Về phía khách hàng, chi nhánh cũng triển khai các thiết bị mở rộng sóng Wi-Fi Mesh cho những căn nhà nhiều tầng hoặc có nhiều phòng. Đây là công việc tưởng đơn giản nhưng đòi hỏi hiểu biết về cách sóng Wi-Fi lan truyền, cách chọn vị trí đặt thiết bị và cách đặt tên mạng để khách hàng dễ phân biệt.

## 1.4. Quy trình làm việc, nội quy và văn hóa tổ chức

Quy trình làm việc của tổ kỹ thuật được tổ chức theo phiếu yêu cầu. Mỗi ngày, Tổ trưởng nhận danh sách phiếu từ hệ thống điều phối, sắp xếp theo khu vực địa lý và mức độ ưu tiên, sau đó phân công cho từng kỹ thuật viên. Kỹ thuật viên check-in khi nhận phiếu, đến nhà khách hàng theo lịch hẹn, thực hiện công việc, cập nhật kết quả và check-out khi kết thúc ca.

Văn hóa phục vụ khách hàng của chi nhánh được thể hiện qua quy trình 7 bước mà em được hướng dẫn ngay từ tuần đầu tiên. Bảng 1.3 ghi lại quy trình này theo cách em đã học và quan sát, không phải trích dẫn tài liệu nội bộ của doanh nghiệp. Hình 1.2 tóm tắt lại toàn bộ vòng công việc của một ca phục vụ, từ lúc tiếp nhận yêu cầu đến khi phiếu được đóng.

**Bảng 1.3. Quy trình 7 bước phục vụ khách hàng tại nhà**

| Bước | Nội dung | Ghi chú thực tế |
|---|---|---|
| 1 | Chuẩn bị trước khi đến nhà khách: kiểm tra phiếu, vật tư, thiết bị, đồ nghề và gọi xác nhận lịch hẹn | Thiếu vật tư phải quay về kho, làm mất thời gian của cả khách hàng và kỹ thuật viên |
| 2 | Chào hỏi, giới thiệu tên và đơn vị, xin phép vào nhà | Trang phục chỉnh tề, thái độ lịch sự tạo ấn tượng ban đầu |
| 3 | Kiểm tra hiện trạng, xác nhận lại yêu cầu của khách hàng | Nhiều trường hợp yêu cầu trên phiếu khác với mong muốn thực tế của khách |
| 4 | Thực hiện lắp đặt hoặc sửa chữa theo đúng quy trình kỹ thuật | Giữ gọn gàng, che chắn bụi, hạn chế ảnh hưởng sinh hoạt của gia đình |
| 5 | Vệ sinh khu vực làm việc, thu dọn vật tư thừa | Chi tiết nhỏ nhưng ảnh hưởng lớn đến đánh giá của khách hàng |
| 6 | Hướng dẫn khách hàng sử dụng, nghiệm thu và ký xác nhận | Hướng dẫn cách đổi mật khẩu, cách kiểm tra modem khi mất mạng |
| 7 | Cập nhật trạng thái phiếu, báo cáo Tổ trưởng và chuyển thông tin cho CSKH gọi lại | Khép kín vòng phản hồi để khách hàng được chăm sóc sau dịch vụ |

![Hình 1.2. Lưu đồ một ca phục vụ khách hàng từ tiếp nhận đến đóng phiếu](docs/images/hinh_1_2_luu_do_cong_viec.png){w=11}

Về nội quy, sinh viên thực tập phải tuân thủ giờ làm việc và lịch phân công của tổ, mặc đồng phục và đeo thẻ khi đến nhà khách hàng, không tự ý thao tác ngoài phạm vi được hướng dẫn, không sử dụng thông tin khách hàng cho mục đích khác ngoài công việc, và tuyệt đối tuân thủ quy tắc an toàn lao động, an toàn điện. Những nội quy này không chỉ để bảo vệ khách hàng mà còn để bảo vệ chính người kỹ thuật viên.

Văn hóa tổ chức của chi nhánh được em cảm nhận qua ba đặc điểm. Thứ nhất là tính kỷ luật: giờ hẹn với khách hàng được giữ nghiêm túc, trễ hẹn phải gọi báo trước. Thứ hai là tinh thần hỗ trợ: khi một ca gặp khó, các kỹ thuật viên khác sẵn sàng đến hỗ trợ hoặc tư vấn qua bộ đàm. Thứ ba là sự cẩn trọng với an toàn: mọi thao tác trên cao hoặc gần điện đều được kiểm tra lại bởi người có kinh nghiệm trước khi thực hiện.

## 1.5. Vị trí thực tập và nhiệm vụ được giao

Trong đợt thực tập, em được phân công vị trí thực tập sinh kỹ thuật, làm việc trong tổ kỹ thuật của chi nhánh dưới sự quản lý của Tổ trưởng và sự kèm cặp trực tiếp của một Kỹ thuật viên. Em không được giao phụ trách độc lập bất kỳ phiếu yêu cầu nào; mọi thao tác của em đều nằm trong ca làm việc có kỹ thuật viên chính chịu trách nhiệm.

Nhiệm vụ cụ thể được giao gồm: quan sát và ghi chép quy trình làm việc trong tháng đầu tiên; học và thực hành các quy tắc an toàn lao động, an toàn điện; làm quen và sử dụng bộ đồ nghề, thiết bị đo kiểm của nghề cáp quang; tham gia các ca lắp đặt và bảo trì dưới sự giám sát; thực hành cấu hình modem, router và thiết bị mở rộng sóng; học cách hướng dẫn khách hàng sử dụng ứng dụng Hi FPT; ghi nhật ký thực tập hằng ngày và tổng hợp báo cáo cuối kỳ.

Bảng 1.4 tóm tắt ba giai đoạn của đợt thực tập theo tháng. Chi tiết từng tuần được trình bày trong Chương 2.

**Bảng 1.4. Tổng quan ba giai đoạn thực tập**

| Tháng | Trọng tâm | Kết quả mong đợi |
|---|---|---|
| Tháng 1 | Quan sát quy trình và làm quen hạ tầng (Shadowing) | Hiểu quy trình, nhận diện vật tư, đọc được phiếu yêu cầu, nắm đường đi tín hiệu |
| Tháng 2 | An toàn lao động, an toàn điện, đồ nghề và thực hành có giám sát | Tuân thủ quy tắc an toàn, thao tác đúng đồ nghề, tự hoàn thiện một đường dây thuê bao dưới giám sát |
| Tháng 3 | Nghiệp vụ đầu cuối, chăm sóc khách hàng và quy trình ca làm | Thành thạo check-in/check-out, cấu hình thiết bị, hướng dẫn khách hàng, hoàn thiện báo cáo |

Kế hoạch trên có độ dự phòng thấp vì thời lượng 12 tuần không dài, trong khi khối lượng kỹ năng cần học lại khá lớn. Trong quá trình thực hiện, em phải điều chỉnh cách học nhiều lần: có tuần dành toàn bộ thời gian để luyện một thao tác nhỏ, có tuần chỉ quan sát vì ca làm việc quá phức tạp và chưa đủ an toàn để sinh viên tham gia. Việc ghi lại lý do điều chỉnh trong nhật ký giúp em nhìn lại quá trình học một cách trung thực.

## 1.6. Kết luận chương 1

Chương 1 đã giới thiệu bối cảnh của Chi nhánh FPT Telecom, cơ cấu tổ chức gồm Tổ trưởng, Kỹ thuật viên và Nhân viên chăm sóc khách hàng, các nhóm dịch vụ chính, quy trình làm việc và nhiệm vụ cụ thể được giao cho sinh viên thực tập. Có thể thấy môi trường thực tập tại chi nhánh có hai đặc điểm nổi bật: công việc gắn chặt với hiện trường và khách hàng thật, và yêu cầu an toàn được đặt lên trước mọi thao tác kỹ thuật.

Hai đặc điểm này tạo điều kiện thuận lợi cho việc học nghề nhưng đồng thời cũng đặt ra yêu cầu cao về tính kỷ luật và tinh thần trách nhiệm. Trên cơ sở bối cảnh đó, Chương 2 sẽ trình bày chi tiết nội dung và kết quả công việc thực tập theo từng tháng, từng tuần.

# CHƯƠNG 2: NỘI DUNG VÀ KẾT QUẢ CÔNG VIỆC THỰC TẬP

Chương này trình bày nội dung công việc mà em đã thực hiện trong mười hai tuần thực tập tại Chi nhánh FPT Telecom, được tổ chức theo ba tháng và mỗi tháng gồm bốn tuần. Nội dung của từng tuần được tổng hợp từ nhật ký thực tập hằng ngày, đối chiếu với phân công của Tổ trưởng và với xác nhận của Kỹ thuật viên hướng dẫn. Cuối chương có một mục riêng giới thiệu ngắn gọn nền tảng FreshChain AI – sản phẩm nghiên cứu cá nhân mà em duy trì song song trong thời gian thực tập.

## 2.1. Tiến độ thực hiện và cách ghi nhật ký thực tập

Lịch làm việc tại chi nhánh được tổ chức theo ca. Ca sáng bắt đầu từ 8 giờ và kết thúc lúc 12 giờ, ca chiều từ 13 giờ 30 đến 17 giờ 30. Ngoài hai ca chính, tổ kỹ thuật còn duy trì ca trực tối để xử lý các yêu cầu khẩn cấp như mất tín hiệu toàn bộ căn nhà hoặc đứt cáp ngoài trời; trong mười hai tuần, em được tham gia ba buổi trực tối cùng Mentor. Ngày làm việc chính thức là từ thứ Hai đến thứ Bảy, riêng tuần có lịch trực thì sinh viên thực tập được bố trí nghỉ bù vào đầu tuần kế tiếp.

Công việc mỗi ngày của em được ghi vào một cuốn nhật ký theo bốn mục cố định: những việc đã làm trong ngày, những thao tác em trực tiếp thực hiện và những thao tác em chỉ quan sát, các lỗi hoặc tình huống bất thường gặp phải, và danh sách câu hỏi cần hỏi thêm Mentor. Cuối tuần, em tổng hợp nhật ký thành một bản tóm tắt ngắn, đọc lại cho Mentor nghe và xin xác nhận trước khi chuyển sang tuần mới. Cách làm này giúp em phân biệt rõ giữa việc mình làm được và việc mình mới chỉ nhìn thấy, tránh khuynh hướng trình bày báo cáo như thể đã thành thạo mọi công việc.

Ba bảng 2.2, 2.3 và 2.4 ở các mục sau là bản tổng hợp của nhật ký theo đúng cấu trúc ba cột: tuần, nội dung công việc chính và kết quả đạt được. Bảng 2.1 dưới đây khái quát khung tiến độ mười hai tuần để người đọc thấy được mạch triển khai từ quan sát, sang thực hành có giám sát, rồi đến nghiệp vụ đầu cuối.

**Bảng 2.1. Khung tiến độ mười hai tuần thực tập tại chi nhánh**

| Tháng | Tuần | Trọng tâm | Hình thức học | Sản phẩm đầu ra |
|---|---|---|---|---|
| Tháng 1 | Tuần 1 – 4 | Quan sát quy trình và làm quen hạ tầng | Đi theo Mentor, ghi chép, hỏi đáp | Nhật ký tuần 1 – 4, sổ tay nhận diện vật tư, bản đồ tuyến cáp của hai khu vực |
| Tháng 2 | Tuần 5 – 8 | An toàn lao động, an toàn điện, đồ nghề và thực hành có giám sát | Học lý thuyết ngắn, thực hành 1-1 dưới giám sát | Nhật ký tuần 5 – 8, biên bản kiểm tra an toàn, bài kiểm tra thực hành cuối tháng |
| Tháng 3 | Tuần 9 – 12 | Nghiệp vụ đầu cuối, chăm sóc khách hàng và quy trình ca làm | Trực tiếp xử lý ca có Mentor kiểm tra chéo | Nhật ký tuần 9 – 12, danh sách khách hàng đã hướng dẫn ứng dụng, báo cáo tổng hợp |

Một điểm cần nói rõ ngay từ đầu là khối lượng công việc thực tế không chia đều cho ba tháng. Tháng thứ nhất chủ yếu là quan sát nên số việc em trực tiếp làm rất ít, trong khi tháng thứ ba em đã có thể tự cấu hình thiết bị và hướng dẫn khách hàng dưới sự kiểm tra chéo của Mentor. Vì vậy, khi đọc các bảng tổng hợp cần hiểu rằng cột kết quả đạt được phản ánh mức độ tham gia thực tế của sinh viên, không phải khối lượng công việc của chi nhánh.

## 2.2. Tháng thứ nhất: Quan sát quy trình và làm quen hạ tầng

Tháng đầu tiên có mục tiêu rõ ràng là hiểu môi trường làm việc trước khi chạm vào bất kỳ thiết bị nào. Trong bốn tuần, em hầu như không thực hiện thao tác kỹ thuật mà đi theo Mentor, quan sát, ghi chép và đặt câu hỏi. Cách tiếp cận này ban đầu khiến em sốt ruột vì thấy mình chưa được làm gì, nhưng về sau em nhận ra đây là cách an toàn nhất để một sinh viên chưa có kinh nghiệm hiểu được nghề mà không gây rủi ro cho khách hàng.

Tuần thứ nhất tập trung vào thủ tục và văn hóa. Em được Tổ trưởng tiếp nhận, giới thiệu sơ đồ tổ chức của chi nhánh và phân công Kỹ thuật viên hướng dẫn. Nội dung quan trọng nhất của tuần này là quy định về đồng phục, tác phong giao tiếp và quy trình bảy bước phục vụ khách hàng tại nhà. Em được nhắc rằng khi bước vào nhà khách hàng, đại diện cho doanh nghiệp không phải là cá nhân người kỹ thuật viên mà là cả thương hiệu, nên lời nói và cách ứng xử có trọng lượng hơn nhiều so với một thao tác kỹ thuật nhanh.

Tuần thứ hai chuyển sang hạ tầng. Em đi theo Mentor khảo sát tuyến cáp, nhận diện hộp tập điểm và bộ chia quang, phân biệt các loại vật tư như cáp quang thuê bao, dây nhảy quang, kẹp cáp, ống ruột gà và hộp phối quang. Quan trọng hơn danh mục vật tư là việc hiểu đường đi của tín hiệu: từ thiết bị quang tại trạm, qua cáp trung kế, qua hộp tập điểm, qua bộ chia thụ động, rồi theo cáp thuê bao vào modem quang trong nhà khách. Khi đã hình dung được đường đi này, em mới hiểu vì sao một sự cố mất mạng có thể nằm ở nhiều vị trí khác nhau chứ không chỉ ở modem.

Tuần thứ ba là quan sát lắp đặt. Em theo Mentor vào nhiều căn nhà, xem cách kéo cáp từ hộp tập điểm vào nhà, cách đi dây sao cho gọn và thẩm mỹ, cách gắn modem quang, router Wi-Fi và thiết bị truyền hình. Em học được nguyên tắc chọn vị trí đặt Wi-Fi: đặt cao, đặt gần trung tâm căn nhà, tránh xa tủ kim loại, tủ lạnh, lò vi sóng và tránh góc tường dày. Những nguyên tắc này không có trong sách nhưng lại quyết định trực tiếp chất lượng dịch vụ mà khách hàng cảm nhận.

Tuần thứ tư em được tham gia hỗ trợ các ca bảo trì cơ bản: mất tín hiệu do lỏng đầu nối, đổi mật khẩu Wi-Fi theo yêu cầu, kiểm tra lại dây nối sau khi khách hàng tự thay đổi vị trí thiết bị. Trong những ca này, em được giao phần việc đơn giản là cầm đèn, quan sát chỉ số và ghi lại các bước Mentor thực hiện. Cuối tuần, em hoàn thành bài đánh giá tháng thứ nhất với Mentor, trong đó Mentor nhận xét em ghi chép cẩn thận nhưng còn ngại đặt câu hỏi với khách hàng và chưa phân biệt được suy hao do đầu nối với suy hao do cáp.

**Bảng 2.2. Nội dung và kết quả thực tập tháng thứ nhất**

| Tuần | Nội dung công việc chính | Kết quả đạt được |
|---|---|---|
| Tuần 1 | • Tiếp nhận thông tin, làm quen Tổ trưởng (Team Leader) và Kỹ thuật viên hướng dẫn (Mentor).<br>• Nắm quy định đồng phục, tác phong giao tiếp và quy trình 7 bước phục vụ khách hàng. | Hiểu rõ văn hóa làm việc, sơ đồ tổ chức chi nhánh và quy chuẩn giao tiếp tại nhà khách hàng. |
| Tuần 2 | • Đi theo Mentor khảo sát tuyến cáp, nhận diện hộp tập điểm (POP/Splitter) và các loại vật tư (cáp quang thuê bao, dây nhảy, kẹp cáp). | Biết cách đọc thông tin phiếu yêu cầu (lắp mới, bảo trì) và nắm đường đi tín hiệu từ trạm đến nhà khách. |
| Tuần 3 | • Quan sát cách Mentor kéo cáp, đi dây thẩm mỹ trong nhà và lắp đặt thiết bị đầu cuối (Modem quang, Router Wi-Fi, FPT Play Box). | Phân biệt được các dòng Modem/Router đang triển khai và nguyên tắc chọn vị trí đặt Wi-Fi tối ưu. |
| Tuần 4 | • Đi theo hỗ trợ các ca bảo trì cơ bản (mất tín hiệu, lỏng đầu nối, đổi mật khẩu Wi-Fi) và ghi chép sổ tay thực tập. | Nhận biết được các lỗi kết nối phổ biến và hoàn thành đánh giá tháng 1 với Mentor. |

Nhìn lại tháng thứ nhất, em đánh giá đây là giai đoạn cần thiết nhưng chưa tạo ra sản phẩm cụ thể nào ngoài nhật ký và sổ tay cá nhân. Giá trị của tháng đầu nằm ở việc hình thành đúng thói quen quan sát: đi theo Mentor nhưng không đứng ngoài cuộc, luôn tự đặt câu hỏi vì sao một thao tác được làm theo trình tự đó. Chính những câu hỏi này là nền tảng để tháng thứ hai em có thể thực hành an toàn.

## 2.3. Tháng thứ hai: An toàn lao động, an toàn điện, đồ nghề và thực hành có giám sát

Tháng thứ hai là giai đoạn chuyển từ quan sát sang thực hành, nhưng theo nguyên tắc thực hành có giám sát. Trước khi được cầm bất kỳ dụng cụ nào, em phải học và cam kết tuân thủ quy tắc an toàn lao động và an toàn điện. Đây là điểm khác biệt lớn nhất so với việc học nghề trong phòng thực hành ở trường, vì môi trường làm việc thật có dây điện, có độ cao và có người khác đang sinh sống ngay tại nơi mình thao tác.

Tuần thứ năm dành cho an toàn. Em được hướng dẫn quy tắc sử dụng thang chữ A và thang rút, cách đặt thang đúng góc, cách cố định thang, cách sử dụng dây đai an toàn khi làm việc trên cao, cách đội mũ bảo hộ và mang găng tay. Nội dung được nhấn mạnh nhất là quy tắc kiểm tra rò rỉ điện bằng bút thử điện trước khi chạm vào trụ điện hoặc dây néo, kể cả khi trụ trông có vẻ khô ráo và an toàn. Mentor giải thích rằng tai nạn điện thường xảy ra ở những thao tác tưởng chừng vô hại, và một lần kiểm tra chỉ mất vài giây nhưng có thể quyết định tính mạng của cả ca làm việc.

Tuần thứ sáu chuyển sang đồ nghề. Em được làm quen với kìm tuốt sợi quang, dao cắt sợi quang, kìm bấm mạng và bộ lau cồn. Quy trình bấm một đầu nối nhanh gồm các bước bóc vỏ, lau sạch lõi bằng cồn, cắt mặt cắt bằng dao chuyên dụng, đưa sợi vào đầu nối và bấm giữ. Nghe thì đơn giản nhưng em làm hỏng hai đầu nối đầu tiên vì cắt sợi sai góc và ấn sợi không hết hành trình. Mentor chỉ ra rằng mặt cắt bị vát sẽ làm tín hiệu bị phản xạ tại điểm nối, và đây chính là loại lỗi mà máy đo công suất quang sẽ phát hiện sau đó.

Tuần thứ bảy là tuần em được thực hành nhiều nhất. Em học sử dụng bút soi quang để phát hiện điểm đứt và máy đo công suất quang để kiểm tra thông tuyến, tập đọc chỉ số suy hao và so sánh với ngưỡng cho phép. Sau khi đo kiểm thành công ở văn phòng, em được Mentor giám sát 1-1 để trực tiếp kéo dây, bấm đầu quang và lắp thiết bị cho một khách hàng thật. Đây là lần đầu tiên em tự tay hoàn thiện một đường dây thuê bao từ hộp tập điểm vào đến modem, và cảm giác được khách hàng dùng thử mạng do mình lắp là động lực rất lớn.

Tuần thứ tám khép lại tháng thứ hai bằng việc đo kiểm vùng phủ sóng Wi-Fi tại nhà khách hàng và xử lý những lỗi suy hao, đứt dây đơn giản cùng Mentor. Em học cách dùng điện thoại đo mức tín hiệu ở từng phòng, cách nhận biết sóng yếu do vật cản và cách bố trí lại thiết bị thay vì vội vàng đề nghị khách hàng mua thêm bộ mở rộng sóng. Cuối tuần, em làm bài kiểm tra thực hành sử dụng đồ nghề và quy tắc an toàn, đạt yêu cầu với phần bấm đầu nối và phần kiểm tra an toàn trước khi leo cao.

**Bảng 2.3. Nội dung và kết quả thực tập tháng thứ hai**

| Tuần | Nội dung công việc chính | Kết quả đạt được |
|---|---|---|
| Tuần 5 | • Học An toàn lao động (ATLĐ) và An toàn điện (ATĐ): quy tắc sử dụng thang chữ A, thang rút, dây đai an toàn, mũ bảo hộ.<br>• Thực hành dùng bút thử điện kiểm tra rò rỉ điện trên trụ điện, dây néo trước khi thao tác. | Tuân thủ tuyệt đối quy tắc an toàn trước khi leo cao hoặc tiếp xúc hạ tầng ngoài trời. |
| Tuần 6 | • Làm quen và sử dụng đồ nghề: kìm tuốt sợi quang (Miller), dao cắt sợi quang (Cleaver), kìm bấm mạng RJ45.<br>• Thực hành bấm đầu nối nhanh (Fast Connector) và bấm dây mạng LAN tại văn phòng. | Thao tác chuẩn xác việc tuốt, lau cồn, cắt sợi quang và bấm đầu nối không gãy lõi. |
| Tuần 7 | • Sử dụng thiết bị đo kiểm: bút soi quang (VFL) và máy đo công suất quang (OPM) để kiểm tra thông tuyến.<br>• Trực tiếp kéo dây, bấm đầu quang và lắp đặt thiết bị dưới sự giám sát 1-1 của Mentor. | Đọc được chỉ số suy hao quang cơ bản và tự tay hoàn thiện một đường dây thuê bao có giám sát. |
| Tuần 8 | • Thực hành đo kiểm vùng phủ sóng Wi-Fi tại nhà khách hàng và xử lý các lỗi suy hao, đứt dây đơn giản cùng Mentor. | Đạt bài kiểm tra thực hành sử dụng đồ nghề và quy tắc ATLĐ – ATĐ cuối tháng 2. |

Điều em rút ra mạnh mẽ nhất trong tháng thứ hai không phải là kỹ năng bấm đầu nối mà là ý thức về giới hạn. Có những việc em biết cách làm nhưng vẫn không được phép tự làm, ví dụ leo trụ một mình hoặc can thiệp vào thiết bị tại trạm. Việc tôn trọng giới hạn này không phải là yếu kém mà là điều kiện để được giao việc lớn hơn về sau. Mentor nói với em một câu mà em ghi lại nguyên văn trong nhật ký: người thợ giỏi không phải người làm được mọi thứ, mà là người biết việc nào mình phải nhờ người khác.

## 2.4. Tháng thứ ba: Nghiệp vụ đầu cuối, chăm sóc khách hàng và quy trình ca làm

Tháng cuối cùng chuyển trọng tâm từ tay nghề sang nghiệp vụ và khách hàng. Nếu tháng thứ hai dạy em cách làm đúng một đường dây, tháng thứ ba dạy em cách làm đúng một ca làm việc và cách để khách hàng hiểu, tin và tự sử dụng được dịch vụ.

Tuần thứ chín là tuần học kỷ luật vận hành. Em được hướng dẫn quy trình điểm danh đầu ca và cuối ca trên ứng dụng nội bộ, cách nhận phiếu, cách cập nhật trạng thái khi đến nhà khách, khi đang xử lý và khi hoàn tất, cách chốt ca và báo cáo tiến độ trong ngày. Ban đầu em cho rằng đây chỉ là thủ tục giấy tờ, nhưng sau khi chứng kiến một phiếu bị treo vì không cập nhật trạng thái khiến bộ phận chăm sóc khách hàng gọi nhầm khách hàng hai lần, em hiểu rằng dữ liệu trên hệ thống chính là cách cả tổ phối hợp với nhau.

Tuần thứ mười là tuần thực hành cấu hình thiết bị. Em được tự tay truy cập trang quản trị của modem và router để đổi tên mạng, đổi mật khẩu Wi-Fi, tách hoặc gộp hai băng tần 2,4 GHz và 5 GHz, chọn kênh phát ít nhiễu và cấu hình bộ mở rộng sóng cho những căn nhà nhiều tầng. Em cũng học cách giải thích cho khách hàng vì sao băng tần 5 GHz nhanh hơn nhưng xuyên tường kém hơn, để khách hàng tự chọn thiết bị phù hợp thay vì phàn nàn rằng mạng chậm.

Tuần thứ mười một dành cho ứng dụng Hi FPT. Em hỗ trợ khách hàng tải ứng dụng, đăng nhập bằng số điện thoại hợp đồng, hướng dẫn cách tự đổi mật khẩu Wi-Fi, kiểm tra tình trạng modem, thanh toán cước và gửi yêu cầu hỗ trợ kỹ thuật ngay trên ứng dụng. Khi khách hàng tự làm được những việc đơn giản, số cuộc gọi hỗ trợ giảm xuống và khách hàng cũng chủ động hơn với dịch vụ của mình. Đây là lần đầu tiên em thấy rõ giá trị của một ứng dụng tốt đối với công việc vận hành.

Tuần thứ mười hai khép lại đợt thực tập bằng việc tư vấn các gói cước và dịch vụ cộng thêm khi khách hàng có nhu cầu, chẳng hạn nâng băng thông cho gia đình có người làm việc từ xa, lắp thêm bộ mở rộng sóng cho nhà nhiều tầng, hoặc dùng thêm dịch vụ truyền hình và camera. Em được Mentor nhắc rằng tư vấn chỉ nên xuất phát từ nhu cầu thật của khách hàng, không được biến việc lắp đặt kỹ thuật thành một buổi bán hàng. Cuối tuần, em tổng hợp nhật ký mười hai tuần, xin xác nhận của Tổ trưởng và hoàn thiện báo cáo nộp trường.

**Bảng 2.4. Nội dung và kết quả thực tập tháng thứ ba**

| Tuần | Nội dung công việc chính | Kết quả đạt được |
|---|---|---|
| Tuần 9 | • Thành thạo quy trình Check-in/Check-out ca làm: điểm danh đầu ca và cuối ca trên ứng dụng nội bộ, cập nhật trạng thái nhận phiếu, chốt ca và báo cáo tiến độ trong ngày. | Nắm vững kỷ luật giờ giấc, quy trình nhận và hoàn tất phiếu trên hệ thống quản lý kỹ thuật. |
| Tuần 10 | • Cấu hình Wi-Fi và thiết bị đầu cuối: truy cập trang quản trị Modem/Router để đổi tên (SSID), mật khẩu Wi-Fi, tách hoặc gộp băng tần 2,4 GHz và 5 GHz, cấu hình bộ mở rộng sóng (Wi-Fi Mesh). | Xử lý nhanh gọn các yêu cầu cài đặt mạng nội bộ, tối ưu tốc độ truy cập cho từng khu vực trong nhà khách. |
| Tuần 11 | • Cài đặt và hướng dẫn ứng dụng Hi FPT: hỗ trợ khách hàng tải ứng dụng, đăng nhập bằng số điện thoại hợp đồng, tự đổi mật khẩu Wi-Fi, kiểm tra modem, thanh toán cước và gửi yêu cầu hỗ trợ kỹ thuật. | Giúp khách hàng sử dụng thành thạo ứng dụng quản lý dịch vụ, giảm tải các cuộc gọi hỗ trợ đơn giản. |
| Tuần 12 | • Giới thiệu gói cước và dịch vụ cộng thêm: tư vấn nhẹ nhàng khi khách có nhu cầu (nâng băng thông, lắp thêm Mesh Wi-Fi cho nhà nhiều tầng, dịch vụ FPT Play hoặc Camera FPT).<br>• Tổng hợp nhật ký thực tập, xin xác nhận của Team Leader và hoàn thiện báo cáo nộp trường. | Hoàn thành đầy đủ kỹ năng mềm khi tiếp xúc khách hàng và đạt điều kiện đánh giá cuối kỳ thực tập. |

Sau mười hai tuần, em nhận thấy phần khó nhất của nghề không nằm ở kỹ thuật mà nằm ở việc giữ được sự bình tĩnh và thiện chí khi khách hàng đang bực bội vì mất mạng. Kỹ thuật có thể học trong vài tuần, còn cách nói chuyện để khách hàng tin mình thì phải rèn trong nhiều tháng, thậm chí nhiều năm.

## 2.5. Tổng hợp kết quả đạt được sau mười hai tuần

Bảng 2.5 tổng hợp các nhóm năng lực mà em đạt được, kèm minh chứng lấy từ nhật ký thực tập và xác nhận của Mentor. Cột mức đạt được chia làm ba loại: đạt yêu cầu ở mức cơ bản, thành thạo có giám sát và cần tiếp tục luyện thêm.

**Bảng 2.5. Tổng hợp năng lực đạt được sau mười hai tuần thực tập**

| Nhóm năng lực | Minh chứng cụ thể | Mức đạt được |
|---|---|---|
| Đọc và xử lý phiếu yêu cầu | Đọc đúng loại phiếu lắp mới, bảo trì, di dời; cập nhật trạng thái đúng thời điểm trong tuần 9 | Đạt yêu cầu |
| Nhận diện vật tư và hạ tầng | Phân biệt cáp thuê bao, dây nhảy, hộp tập điểm, bộ chia quang; vẽ lại được tuyến cáp của hai khu vực | Đạt yêu cầu |
| Bấm đầu nối quang và đầu mạng | Tự hoàn thiện nhiều đầu nối nhanh và dây mạng LAN dưới giám sát, đạt bài kiểm tra cuối tháng 2 | Thành thạo có giám sát |
| Đo kiểm suy hao quang | Sử dụng thành thạo bút soi quang và máy đo công suất quang, đọc được chỉ số suy hao cơ bản | Thành thạo có giám sát |
| Cấu hình modem, router, thiết bị mở rộng sóng | Đổi tên mạng, mật khẩu, tách băng tần và cấu hình Mesh cho nhiều khách hàng trong tuần 10 | Thành thạo có giám sát |
| Hướng dẫn khách hàng sử dụng dịch vụ | Hướng dẫn cài đặt và dùng ứng dụng Hi FPT cho nhiều khách hàng trong tuần 11 | Đạt yêu cầu |
| Tuân thủ an toàn lao động và an toàn điện | Không vi phạm quy tắc nào trong suốt ba tháng; luôn kiểm tra trước khi chạm vào hạ tầng | Thành thạo |
| Giao tiếp và xử lý tình huống với khách hàng | Xử lý được các yêu cầu thường gặp, còn lúng túng khi khách hàng khiếu nại kéo dài | Cần tiếp tục luyện thêm |
| Kỷ luật ca làm và phối hợp trong tổ | Đi đúng giờ, cập nhật phiếu đầy đủ, tham gia ba buổi trực tối cùng Mentor | Thành thạo |

Có thể thấy các năng lực kỹ thuật đều đạt từ mức đạt yêu cầu trở lên, trong khi năng lực giao tiếp trong tình huống căng thẳng vẫn là điểm yếu. Đây là kết quả phù hợp với thực tế vì thời lượng mười hai tuần chỉ đủ để làm quen với khách hàng ở những tình huống thông thường, chưa đủ để xử lý các ca khiếu nại phức tạp.

## 2.6. Sản phẩm nghiên cứu cá nhân: nền tảng FreshChain AI

Ngoài công việc tại FPT Telecom, trong thời gian thực tập em vẫn duy trì việc tự nghiên cứu và phát triển nền tảng FreshChain AI – đồ án tốt nghiệp mà em theo đuổi từ trước đợt thực tập. Sản phẩm này không thuộc nội dung công việc tại chi nhánh và không được trình bày như một thành tích của đơn vị thực tập; nó được giới thiệu ở đây để người đọc thấy được mối liên hệ giữa kiến thức công nghệ thông tin mà em học ở trường với công việc vận hành thực tế mà em quan sát tại FPT Telecom.

FreshChain AI là một nền tảng quản trị chuỗi cung ứng cho chuỗi cửa hàng bán lẻ và thực phẩm, giải quyết ba bài toán: dự báo nhu cầu theo từng sản phẩm và từng cửa hàng, gợi ý điều chuyển hàng giữa các cửa hàng để giảm hàng tồn và hàng hết hạn, và cung cấp một trợ lý ảo để người quản lý tra cứu tình hình kho bằng ngôn ngữ tự nhiên. Hệ thống được xây dựng theo kiến trúc ba lớp gồm giao diện React, máy chủ FastAPI và cơ sở dữ liệu Microsoft SQL Server, trong đó toàn bộ thao tác dữ liệu đi qua thủ tục lưu sẵn nhằm bảo đảm tính nhất quán và khả năng kiểm soát.

Về dự báo nhu cầu, hệ thống sử dụng mô hình Prophet làm mô hình chính. Trên bộ dữ liệu bán hàng năm năm với một nghìn tám trăm hai mươi sáu ngày và một trăm cặp sản phẩm – cửa hàng, Prophet đạt sai số RMSE 9,97 và sai số phần trăm trung bình 10,43 phần trăm, thắng ở chín mươi bảy trên một trăm cặp khi so với XGBoost và ARIMA. Kết quả này đảo ngược kỳ vọng ban đầu của em là XGBoost sẽ thắng, và chính kết quả thực nghiệm đó là bài học lớn nhất của đồ án: giả thuyết phải được kiểm chứng bằng dữ liệu chứ không thể giữ nguyên khi dữ liệu nói khác.

Về điều chuyển hàng, hệ thống mô hình hóa quy trình năm bước có phê duyệt, từ đề xuất, chờ duyệt, đã duyệt, đang chuyển đến đã nhận, đồng thời sinh gợi ý điều chuyển dựa trên số ngày bán còn đủ hàng của từng cửa hàng. Mỗi gợi ý kèm lý do bằng tiếng Việt, khoảng cách giữa hai cửa hàng, mức khẩn cấp và nhãn tốc độ bán, giúp người quản lý quyết định nhanh thay vì phải tự so sánh nhiều bảng số. Về phân quyền, hệ thống áp dụng bảy loại quyền theo vai trò, có cơ chế kế thừa quyền cho các tài khoản cùng vai trò và có ba chốt chặn để một người quản trị không tự khoá mình khỏi hệ thống.

**Bảng 2.6. Các mô-đun chính của nền tảng FreshChain AI**

| Mô-đun | Chức năng chính | Công nghệ sử dụng |
|---|---|---|
| Dự báo nhu cầu | Dự báo số lượng bán theo từng ngày cho từng cặp sản phẩm và cửa hàng, kèm dự báo theo mùa vụ | Prophet, XGBoost, ARIMA, Python |
| Điều chuyển hàng | Quản lý yêu cầu điều chuyển theo quy trình năm bước và sinh gợi ý điều chuyển tự động | SQL Server, thủ tục lưu sẵn, FastAPI |
| Báo cáo rủi ro hao hụt | Tính giá trị hàng có nguy cơ hết hạn theo từng lô, từng cửa hàng và từng danh mục | View tính toán trong cơ sở dữ liệu, React, Recharts |
| Phân quyền theo vai trò | Quản lý bảy loại quyền, kế thừa quyền theo vai trò, chặn tự hạ quyền | JWT, kiểm tra quyền ở máy chủ, SQL Server |
| Trợ lý ảo tra cứu kho | Trả lời câu hỏi về tồn kho, đơn hàng, cảnh báo, dự báo bằng ngôn ngữ tự nhiên | Gemini API, FastAPI, WebSocket |

Các kết quả đo lường chính của nền tảng được tổng hợp trong bảng 2.7. Những số liệu này được lấy từ quá trình kiểm thử của chính em, có ghi lại lệnh chạy và đầu ra để đối chiếu, không phải con số ước lượng.

**Bảng 2.7. Kết quả đo lường chính của nền tảng FreshChain AI**

| Chỉ số | Kết quả | Ghi chú |
|---|---|---|
| Số bảng dữ liệu nghiệp vụ | 11 bảng | Kèm 5 view, 6 trigger và chỉ mục toàn vẹn |
| Số thủ tục lưu sẵn | 96 thủ tục | Toàn bộ thao tác dữ liệu đi qua thủ tục, không dùng truy vấn trực tiếp |
| Dữ liệu bán hàng | 912.999 dòng chi tiết đơn hàng | Phủ 1.826 ngày, 10 cửa hàng, 50 sản phẩm |
| Độ chính xác dự báo | RMSE 9,97 · MAPE 10,43% | Prophet thắng 97/100 cặp so với XGBoost và ARIMA |
| Số dòng dự báo đã nạp | 3.000 dòng | 100 cặp sản phẩm – cửa hàng, mỗi cặp 30 ngày |
| Giá trị tồn kho nguy cơ hao hụt | Khoảng 9,4% tổng giá trị tồn kho | Đo trong khung 30 ngày trên toàn chuỗi |
| Số kịch bản kiểm thử tự động | 232 kịch bản | Gồm 48 ca đọc, 29 ca ghi và 155 ca nghiệp vụ đơn hàng |

Điểm chung giữa FreshChain AI và công việc tại FPT Telecom là cả hai đều xoay quanh dữ liệu vận hành. Ở chi nhánh, dữ liệu là phiếu yêu cầu, trạng thái ca làm và thông tin khách hàng; ở nền tảng, dữ liệu là đơn hàng, tồn kho và hạn sử dụng. Việc quan sát cách chi nhánh dùng hệ thống để điều phối phiếu giúp em hiểu rõ hơn vì sao một hệ thống thông tin tốt lại có giá trị: nó không thay thế con người mà làm cho thông tin đến đúng người, đúng lúc.

## 2.7. Kết luận chương 2

Chương 2 đã trình bày nội dung và kết quả công việc thực tập theo đúng tiến độ ba tháng, mỗi tháng bốn tuần. Tháng thứ nhất giúp em hiểu quy trình và hạ tầng; tháng thứ hai rèn cho em tay nghề và ý thức an toàn; tháng thứ ba hoàn thiện kỹ năng nghiệp vụ, chăm sóc khách hàng và kỷ luật ca làm. Kết quả đạt được là sự chuyển biến từ một sinh viên chỉ biết lý thuyết thành một người có thể tham gia vào ca làm việc thật dưới sự giám sát, đồng thời hình thành được thói quen ghi chép và tự đánh giá.

Phần cuối chương đã giới thiệu ngắn gọn nền tảng FreshChain AI như một sản phẩm nghiên cứu cá nhân, tách biệt với công việc tại chi nhánh. Trên cơ sở những kết quả này, Chương 3 sẽ là phần tự đánh giá năng lực bản thân một cách có hệ thống, chỉ rõ điểm mạnh, điểm còn yếu và kế hoạch khắc phục cụ thể.

# CHƯƠNG 3: TỰ ĐÁNH GIÁ NĂNG LỰC BẢN THÂN SAU THỰC TẬP

Tự đánh giá là bước cuối cùng và cũng là bước khó nhất của một đợt thực tập, vì nó đòi hỏi người viết phải nhìn thẳng vào những gì mình chưa làm được thay vì chỉ liệt kê thành tích. Chương này trình bày cách em xây dựng thang đánh giá, kết quả tự đánh giá theo từng tiêu chí, những điểm mạnh cần phát huy và những điểm yếu cần khắc phục kèm kế hoạch hành động cụ thể.

## 3.1. Cơ sở và thang đánh giá

Việc tự đánh giá được dựa trên ba nguồn thông tin. Nguồn thứ nhất là nhật ký thực tập mười hai tuần, trong đó ghi lại từng việc em đã trực tiếp làm và từng việc em chỉ quan sát. Nguồn thứ hai là nhận xét của Kỹ thuật viên hướng dẫn ở ba lần đánh giá cuối tháng và nhận xét của Tổ trưởng khi ký xác nhận nhật ký. Nguồn thứ ba là kết quả các bài kiểm tra thực hành, gồm bài kiểm tra sử dụng đồ nghề và bài kiểm tra quy tắc an toàn ở cuối tháng thứ hai.

Thang điểm được sử dụng là thang mười, chia thành bốn mức như bảng 3.1. Việc chia mức theo khoảng điểm thay vì theo cảm nhận giúp kết quả tự đánh giá có thể so sánh giữa các tiêu chí và giữa các lần đánh giá khác nhau.

**Bảng 3.1. Thang điểm tự đánh giá năng lực**

| Mức | Khoảng điểm | Ý nghĩa |
|---|---|---|
| Chưa đạt | Dưới 5 | Chưa làm được nếu không có người hướng dẫn trực tiếp từng bước |
| Đạt yêu cầu | 5 – 6,9 | Làm được những việc cơ bản dưới sự giám sát chặt chẽ |
| Khá | 7 – 8,4 | Làm được phần lớn công việc, chỉ cần kiểm tra chéo ở các bước quan trọng |
| Thành thạo | 8,5 – 10 | Làm được độc lập, đúng quy trình và có thể hướng dẫn lại người khác |

Một nguyên tắc khi tự đánh giá là không cho điểm theo cảm giác mà phải gắn mỗi điểm với một minh chứng cụ thể. Nếu không tìm được minh chứng trong nhật ký hoặc không có xác nhận của Mentor, em hạ điểm xuống một mức. Nhờ nguyên tắc này, kết quả tự đánh giá có phần thấp hơn kỳ vọng ban đầu của em, nhưng lại phản ánh đúng năng lực thực tế.

## 3.2. Kết quả tự đánh giá theo tiêu chí

Mười hai tiêu chí được chọn bao phủ ba nhóm năng lực: năng lực kỹ thuật, năng lực nghiệp vụ và khách hàng, và năng lực làm việc cá nhân. Bảng 3.2 trình bày điểm tự đánh giá và căn cứ của từng tiêu chí.

**Bảng 3.2. Kết quả tự đánh giá mười hai tiêu chí năng lực**

| STT | Tiêu chí | Điểm | Căn cứ đánh giá |
|---|---|---|---|
| 1 | Kiến thức cơ bản về mạng quang và hạ tầng viễn thông | 7 | Giải thích được đường đi tín hiệu từ trạm đến modem, phân biệt được hộp tập điểm và bộ chia quang |
| 2 | Tay nghề sử dụng đồ nghề cáp quang | 7 | Bấm được đầu nối nhanh và dây mạng, còn chậm so với kỹ thuật viên và từng làm hỏng hai đầu nối đầu tiên |
| 3 | Tuân thủ an toàn lao động và an toàn điện | 9 | Không vi phạm quy tắc nào trong mười hai tuần, luôn kiểm tra trước khi chạm vào hạ tầng ngoài trời |
| 4 | Đọc và xử lý phiếu yêu cầu | 7 | Đọc đúng loại phiếu, cập nhật trạng thái đúng thời điểm sau khi được nhắc ở tuần thứ chín |
| 5 | Cấu hình thiết bị đầu cuối | 8 | Tự cấu hình modem, router, tách băng tần và thiết lập bộ mở rộng sóng cho nhiều khách hàng |
| 6 | Đo kiểm và chẩn đoán sự cố đơn giản | 7 | Dùng được bút soi quang và máy đo công suất quang, đọc được chỉ số suy hao nhưng còn chậm khi suy luận vị trí lỗi |
| 7 | Giao tiếp và chăm sóc khách hàng | 7 | Hướng dẫn được khách hàng dùng ứng dụng, còn lúng túng khi khách hàng khiếu nại kéo dài |
| 8 | Kỷ luật ca làm và quản lý thời gian | 9 | Đi đúng giờ, tham gia đủ ba buổi trực tối, không để phiếu nào bị treo do lỗi cá nhân |
| 9 | Phối hợp với đồng nghiệp trong tổ | 8 | Chủ động báo Mentor khi gặp tình huống ngoài khả năng, hỗ trợ các ca của kỹ thuật viên khác khi được phân công |
| 10 | Ghi chép, tổ chức tài liệu và viết báo cáo | 8 | Duy trì nhật ký đầy đủ mười hai tuần, tổng hợp được sổ tay vật tư và biên bản kiểm tra an toàn |
| 11 | Sử dụng công cụ số và ứng dụng nội bộ | 8 | Thành thạo ứng dụng điểm danh, cập nhật phiếu và ứng dụng Hi FPT để hướng dẫn khách hàng |
| 12 | Tinh thần trách nhiệm và thái độ nghề nghiệp | 9 | Nhận lỗi khi làm hỏng đầu nối, không đùn đẩy việc khó cho người khác |

Điểm trung bình của mười hai tiêu chí là 7,8 trên thang mười, tương ứng mức khá. Trong đó nhóm tiêu chí về an toàn, kỷ luật và thái độ đạt điểm cao nhất, nhóm tiêu chí về tay nghề và chẩn đoán sự cố đạt điểm thấp hơn. Kết quả này phản ánh đúng đặc điểm của một đợt thực tập ngắn: thái độ và kỷ luật có thể hình thành nhanh, còn tay nghề và khả năng chẩn đoán cần thời gian dài hơn.

## 3.3. Những điểm mạnh cần tiếp tục phát huy

Điểm mạnh thứ nhất là ý thức an toàn. Trong suốt mười hai tuần, em không một lần bỏ qua bước kiểm tra an toàn nào, kể cả khi Mentor nói rằng trụ điện vừa được kiểm tra buổi sáng. Thói quen này hình thành từ tuần thứ năm và trở thành phản xạ, đến mức khi đi đường em cũng có ý thức quan sát vị trí dây điện và các điểm neo cáp.

Điểm mạnh thứ hai là tính kỷ luật và khả năng ghi chép. Em giữ đúng giờ làm việc, không tự ý nghỉ ca, và duy trì nhật ký đầy đủ cho cả mười hai tuần. Nhờ nhật ký, khi viết báo cáo em không phải nhớ lại từng việc mà chỉ cần tổng hợp lại theo tuần, đồng thời có thể đối chiếu với xác nhận của Mentor.

Điểm mạnh thứ ba là tinh thần học hỏi và thái độ với lỗi sai. Khi làm hỏng hai đầu nối đầu tiên, em báo ngay với Mentor thay vì giấu đi và thử lại nhiều lần cho đến khi được. Việc dám nhận lỗi giúp em được chỉ dạy kỹ hơn, đồng thời tránh được nguy cơ tạo ra một điểm nối kém chất lượng mà khách hàng sẽ phải chịu đựng về sau.

Điểm mạnh thứ tư là khả năng tự học song song. Trong thời gian thực tập, em vẫn duy trì được tiến độ của đồ án tốt nghiệp bằng cách tranh thủ buổi tối và ngày nghỉ. Việc vừa đi thực tập vừa làm đồ án buộc em phải quản lý thời gian chặt hơn, và đây là kỹ năng có giá trị lâu dài.

## 3.4. Những điểm yếu và nguyên nhân

Điểm yếu rõ nhất là tốc độ thao tác. So với một kỹ thuật viên có vài năm kinh nghiệm, em bấm đầu nối chậm hơn khoảng hai đến ba lần và mất nhiều thời gian hơn để chuẩn bị vật tư trước khi đến nhà khách. Nguyên nhân là số lần thực hành còn ít và em chưa có phản xạ với từng loại đầu nối khác nhau.

Điểm yếu thứ hai là khả năng chẩn đoán sự cố. Em đọc được chỉ số suy hao trên máy đo nhưng chưa suy luận nhanh được lỗi nằm ở đầu nối, ở đoạn cáp hay ở bộ chia, nên trong nhiều ca em vẫn phải hỏi Mentor trước khi kết luận. Nguyên nhân là chưa được tiếp xúc đủ nhiều với các dạng sự cố khác nhau và chưa có thói quen ghi lại kết quả đo của từng ca để so sánh.

Điểm yếu thứ ba là giao tiếp trong tình huống căng thẳng. Khi khách hàng phàn nàn rằng mạng vẫn chậm sau khi đã được kiểm tra, em thường im lặng hoặc giải thích bằng thuật ngữ kỹ thuật, khiến khách hàng càng khó chịu. Nguyên nhân là em chưa có nhiều cơ hội quan sát các ca khiếu nại phức tạp và chưa được luyện cách diễn đạt đơn giản cho người không chuyên.

Điểm yếu thứ tư là khả năng viết tài liệu kỹ thuật ở góc độ người dùng. Nhật ký của em chi tiết nhưng viết theo lối ghi chú cá nhân, chưa đủ rõ để người khác đọc và làm theo. Khi Tổ trưởng yêu cầu tóm tắt quy trình bấm đầu nối để đưa vào sổ tay của tổ, em phải viết lại hai lần mới đạt yêu cầu.

## 3.5. Kế hoạch khắc phục cụ thể

Từ bốn điểm yếu trên, em xây dựng kế hoạch khắc phục gồm mục tiêu, hành động và cách đo kết quả như bảng 3.3. Kế hoạch được thiết kế để có thể thực hiện song song với việc học và làm đồ án, không đòi hỏi điều kiện đặc biệt nào.

**Bảng 3.3. Kế hoạch khắc phục điểm yếu sau thực tập**

| Điểm yếu | Hành động khắc phục | Thời gian | Cách đo kết quả |
|---|---|---|---|
| Tốc độ thao tác chậm | Luyện bấm đầu nối và dây mạng mỗi tuần, ghi lại thời gian cho từng lần | 3 tháng | Thời gian hoàn tất một đầu nối giảm còn một nửa so với hiện tại |
| Chẩn đoán sự cố chậm | Ghi lại chỉ số đo của từng ca vào một sổ riêng, phân loại theo dạng lỗi | 6 tháng | Tự đưa ra kết luận đúng trong ít nhất bảy trên mười ca đơn giản |
| Giao tiếp khi khách hàng bực bội | Học lại kỹ năng lắng nghe, xin theo các ca khiếu nại của nhân viên chăm sóc khách hàng | 6 tháng | Xử lý được một ca khiếu nại trung bình mà không cần Mentor can thiệp |
| Viết tài liệu cho người khác đọc | Viết lại sổ tay kỹ thuật cá nhân theo hướng dẫn từng bước, nhờ Mentor đọc và góp ý | 3 tháng | Mentor xác nhận tài liệu đủ rõ để người mới làm theo |

Kế hoạch này có một điểm khác biệt so với kế hoạch thông thường là mỗi hành động đều gắn với một cách đo cụ thể. Nếu không đo được thì không thể biết mình đã tiến bộ hay chưa, và cũng không thể điều chỉnh kế hoạch khi đi sai hướng.

## 3.6. Kết luận chương 3

Chương 3 đã trình bày kết quả tự đánh giá năng lực sau mười hai tuần thực tập với điểm trung bình 7,8 trên thang mười, xếp loại khá. Kết quả này cho thấy em đã đạt yêu cầu ở hầu hết các tiêu chí kỹ thuật và nghiệp vụ, có điểm mạnh về an toàn, kỷ luật và thái độ, đồng thời còn bốn điểm yếu cần khắc phục là tốc độ thao tác, khả năng chẩn đoán, giao tiếp trong tình huống căng thẳng và viết tài liệu kỹ thuật cho người khác đọc.

Việc nhận diện đúng điểm yếu có ý nghĩa quan trọng hơn việc có điểm số cao, vì nó định hướng cho giai đoạn học tập và làm việc tiếp theo. Trên cơ sở đó, Chương 4 sẽ trình bày những bài học kinh nghiệm đúc kết từ đợt thực tập và định hướng nghề nghiệp của em trong thời gian tới.

# CHƯƠNG 4: BÀI HỌC KINH NGHIỆM VÀ ĐỊNH HƯỚNG NGHỀ NGHIỆP

Chương cuối của báo cáo đúc kết những bài học mà em cho là có giá trị lâu dài, không chỉ trong phạm vi mười hai tuần thực tập mà còn trong quá trình làm nghề sau này. Các bài học được rút ra từ những tình huống cụ thể đã xảy ra, kèm theo cách em dự kiến vận dụng chúng. Phần sau của chương trình bày định hướng nghề nghiệp ngắn hạn và dài hạn cùng một kế hoạch hành động có thể đo lường được.

## 4.1. Bài học về an toàn và kỷ luật

Bài học lớn nhất về an toàn là nguyên tắc không bao giờ tin vào cảm giác. Một trụ điện trông khô ráo, một dây néo trông chắc chắn, một mái nhà trông bằng phẳng đều có thể che giấu rủi ro mà mắt thường không thấy. Vì vậy, bút thử điện và dây đai an toàn không phải là nghi thức cho có mà là bước bắt buộc trước mọi thao tác trên cao. Em học được rằng người có kinh nghiệm không phải người bỏ qua bước kiểm tra vì đã quen, mà là người kiểm tra kỹ hơn vì đã từng chứng kiến hậu quả.

Bài học về kỷ luật gắn liền với bài học về an toàn. Đến đúng giờ, mặc đúng đồng phục, mang đủ dụng cụ, ghi chép đầy đủ và cập nhật trạng thái phiếu đúng lúc là những việc nhỏ nhưng quyết định chất lượng của cả một ca làm việc. Khi một phiếu không được cập nhật, bộ phận chăm sóc khách hàng có thể gọi nhầm khách hàng, kỹ thuật viên có thể đến trễ và khách hàng mất niềm tin vào dịch vụ. Kỷ luật trong công việc vận hành không phải là yêu cầu hình thức mà là điều kiện để nhiều người có thể phối hợp với nhau.

## 4.2. Bài học về tay nghề và sự cẩn thận

Nghề cáp quang dạy em rằng chất lượng nằm ở những chi tiết rất nhỏ. Một mặt cắt sợi quang bị vát, một lớp cồn chưa khô, một đầu nối không được ấn hết hành trình đều có thể làm tín hiệu suy hao vài dB, đủ để khách hàng cảm thấy mạng chậm dù thiết bị vẫn hoạt động. Những lỗi này không gây ra sự cố ngay lập tức mà tích tụ dần, và người phải chịu đựng cuối cùng là khách hàng.

Từ đó em rút ra nguyên tắc làm lại khi chưa chắc chắn. Nếu một mối nối không đạt chỉ số mong muốn, việc làm lại mất vài phút nhưng tiết kiệm cho khách hàng nhiều tuần khó chịu và tiết kiệm cho tổ một ca bảo trì sau này. Bài học này cũng đúng với công việc lập trình mà em đang theo học: một đoạn mã chạy được chưa chắc đã đúng, và một lỗi nhỏ để lại trong hệ thống có thể gây hậu quả lớn khi dữ liệu tăng lên.

## 4.3. Bài học về khách hàng và giao tiếp

Trong ba tháng, em nhận ra rằng phần lớn khách hàng không quan tâm đến thông số kỹ thuật mà quan tâm đến việc dịch vụ có dùng được hay không và khi có vấn đề thì ai sẽ chịu trách nhiệm. Vì vậy, cách giải thích hiệu quả nhất là giải thích bằng ngôn ngữ của khách hàng, kèm theo một hành động cụ thể để họ thấy mình được hỗ trợ.

Bài học thứ hai về giao tiếp là phải lắng nghe trước khi giải thích. Khi khách hàng phàn nàn, điều họ cần trước tiên là được ghi nhận cảm xúc chứ không phải một bài giảng về băng tần. Em từng mắc lỗi này trong một ca và nhận ra rằng càng giải thích bằng thuật ngữ, khách hàng càng cảm thấy mình bị coi là không hiểu biết. Sau khi Mentor góp ý, em tập nói những câu đơn giản như xác nhận lại vấn đề, hẹn thời gian kiểm tra và báo kết quả rõ ràng, và hiệu quả cải thiện rõ rệt.

Bài học thứ ba là không hứa những gì mình không chắc làm được. Một lời hẹn sai giờ gây thất vọng lớn hơn một lời hẹn chậm nhưng đúng. Đây là điều em ghi vào nhật ký sau khi chứng kiến một ca bị khách hàng phản ánh vì kỹ thuật viên hẹn buổi sáng nhưng đến buổi chiều mà không gọi báo trước.

## 4.4. Bài học về phối hợp trong ca làm

Công việc tại chi nhánh cho em thấy một dịch vụ tốt là kết quả của một chuỗi phối hợp, không phải của riêng một cá nhân. Nhân viên chăm sóc khách hàng ghi nhận yêu cầu, Tổ trưởng phân công, kỹ thuật viên thực hiện, kho cấp vật tư và bộ phận điều hành theo dõi tiến độ. Nếu một mắt xích làm sai, khách hàng vẫn không hài lòng dù những người còn lại làm đúng.

Bài học cụ thể là phải báo cáo sớm khi gặp khó khăn. Trong một ca, em phát hiện thiếu vật tư ngay khi đến nhà khách nhưng ngại báo vì sợ bị đánh giá là thiếu chuẩn bị, dẫn đến việc phải quay về kho và trễ hẹn của ca sau. Mentor nói rằng nếu em báo từ lúc kiểm tra vật tư ở văn phòng thì cả hai ca đều không bị ảnh hưởng. Từ đó em hiểu rằng báo cáo sớm là trách nhiệm, không phải là điểm yếu.

## 4.5. Bài học từ việc duy trì dự án cá nhân song song

Việc vừa thực tập vừa duy trì đồ án tốt nghiệp mang lại cho em hai bài học. Thứ nhất là phải phân chia thời gian theo khối công việc thay vì theo cảm hứng. Em dành buổi tối cho đồ án, ngày nghỉ cho việc tổng hợp nhật ký, và tuyệt đối không để công việc này lấn sang thời gian làm việc tại chi nhánh, vì đó là cam kết với doanh nghiệp.

Thứ hai là biết chấp nhận tiến độ chậm hơn dự kiến. Trong tháng thứ hai, khối lượng thực hành tại chi nhánh tăng lên khiến tiến độ đồ án bị chậm gần hai tuần. Thay vì cố làm bù bằng cách thức khuya liên tục, em điều chỉnh phạm vi công việc của đồ án, giữ lại những phần cốt lõi và tạm hoãn những phần trang trí. Cách xử lý này giúp em hoàn thành cả hai cam kết mà không bị kiệt sức.

Bài học thứ ba từ dự án là giá trị của việc kiểm chứng bằng dữ liệu. Khi kết quả thực nghiệm cho thấy mô hình Prophet vượt trội so với kỳ vọng ban đầu về XGBoost, em buộc phải chấp nhận rằng giả thuyết của mình sai và điều chỉnh phần kết luận thay vì cố gắng biện minh. Tinh thần này cũng đúng với công việc kỹ thuật tại chi nhánh: khi chỉ số đo không khớp với phán đoán, phải tin chỉ số và kiểm tra lại.

## 4.6. Tổng hợp các bài học chính

Bảng 4.1 tổng hợp sáu bài học chính, biểu hiện cụ thể của từng bài học trong đợt thực tập và cách em dự kiến vận dụng trong công việc sắp tới.

**Bảng 4.1. Tổng hợp bài học kinh nghiệm và cách vận dụng**

| Bài học | Biểu hiện trong đợt thực tập | Cách vận dụng về sau |
|---|---|---|
| Không tin vào cảm giác, tin vào kiểm tra | Luôn dùng bút thử điện trước khi chạm vào trụ điện, dây néo | Áp dụng nguyên tắc kiểm tra hai lần cho mọi thao tác có rủi ro |
| Chất lượng nằm ở chi tiết nhỏ | Mặt cắt sợi quang bị vát làm tăng suy hao | Rà soát lại sản phẩm trước khi bàn giao, không bỏ qua lỗi nhỏ |
| Lắng nghe trước khi giải thích | Bài học từ ca khách hàng phàn nàn vì cách giải thích kỹ thuật | Ghi nhận vấn đề của người dùng trước, giải thích sau |
| Không hứa điều mình không chắc | Quan sát ca bị phản ánh vì hẹn giờ không đúng | Chỉ cam kết khi đã kiểm tra nguồn lực và thời gian |
| Báo cáo sớm khi gặp khó khăn | Thiếu vật tư nhưng ngại báo, làm trễ hai ca | Báo cáo ngay khi phát hiện, kèm phương án xử lý đề xuất |
| Tin vào dữ liệu, sửa giả thuyết | Kết quả Prophet đảo ngược kỳ vọng về XGBoost | Kết luận dựa trên số liệu đo được, không dựa trên kỳ vọng |

Sáu bài học này có điểm chung là đều hướng đến việc giảm phụ thuộc vào cảm tính và tăng tính kiểm chứng. Đây cũng là phẩm chất mà em thấy được ở những kỹ thuật viên giỏi tại chi nhánh: họ không nói nhiều, nhưng mỗi việc họ làm đều có lý do và đều có cách kiểm tra lại.

## 4.7. Định hướng nghề nghiệp ngắn hạn

Trong một đến hai năm tới, mục tiêu của em là trở thành một kỹ sư phần mềm có thể tham gia độc lập vào các dự án hệ thống thông tin quy mô vừa, đồng thời giữ được hiểu biết thực tế về vận hành mà em đã học tại chi nhánh. Cụ thể, em đặt ba mục tiêu.

Mục tiêu thứ nhất là hoàn thiện nền tảng kỹ thuật cá nhân, bao gồm cơ sở dữ liệu quan hệ, thiết kế giao diện lập trình ứng dụng, kiểm thử tự động và triển khai ứng dụng lên máy chủ thật. Đây là những phần em đã làm ở mức cơ bản trong đồ án tốt nghiệp nhưng cần luyện thêm để đạt mức chuyên nghiệp.

Mục tiêu thứ hai là tích lũy kinh nghiệm làm việc trong môi trường có quy trình, ưu tiên các vị trí thực tập hoặc tuyển dụng mới tại công ty công nghệ có sản phẩm thật và có quy trình kiểm thử nghiêm túc. Kinh nghiệm tại FPT Telecom cho em thấy giá trị của việc làm việc theo quy trình, và em muốn tiếp tục học điều này trong lĩnh vực phần mềm.

Mục tiêu thứ ba là duy trì và mở rộng nền tảng FreshChain AI thành một sản phẩm có thể dùng thử trong phạm vi nhỏ, chẳng hạn cho một cửa hàng thực phẩm hoặc một chuỗi nhỏ. Việc đưa sản phẩm ra khỏi phạm vi đồ án sẽ buộc em đối diện với những vấn đề thực tế mà dữ liệu mô phỏng không thể hiện được.

## 4.8. Định hướng nghề nghiệp dài hạn

Trong ba đến năm năm tới, em hướng đến vị trí kỹ sư hệ thống hoặc chuyên viên phân tích dữ liệu, nơi có thể kết hợp hiểu biết về vận hành với năng lực xây dựng hệ thống thông tin. Lý do em chọn hướng này xuất phát từ quan sát tại chi nhánh: những cải tiến có giá trị nhất không phải là cải tiến kỹ thuật thuần túy mà là những cải tiến giúp thông tin đến đúng người, đúng lúc và giúp người vận hành ra quyết định nhanh hơn.

Về dài hạn hơn, em mong muốn tham gia vào việc xây dựng các hệ thống phục vụ lĩnh vực phân phối và bán lẻ tại Việt Nam, nơi dữ liệu vận hành còn phân tán và nhiều quyết định vẫn dựa trên kinh nghiệm cảm tính. Nếu có cơ hội, em muốn tiếp tục học lên bậc cao hơn về khoa học dữ liệu để có nền tảng lý thuyết vững hơn cho công việc này.

Bảng 4.2 cụ thể hóa định hướng trên thành kế hoạch hành động mười hai tháng, chia theo từng giai đoạn và có cách đo kết quả rõ ràng.

**Bảng 4.2. Kế hoạch hành động mười hai tháng sau thực tập**

| Giai đoạn | Mục tiêu | Hành động cụ thể | Cách đo kết quả |
|---|---|---|---|
| Tháng 1 – 3 | Củng cố nền tảng kỹ thuật | Hoàn thiện đồ án, bổ sung kiểm thử tự động, viết tài liệu kỹ thuật cho người dùng | Đồ án chạy ổn định, tài liệu đủ để người khác triển khai lại |
| Tháng 4 – 6 | Tích lũy kinh nghiệm doanh nghiệp | Ứng tuyển vị trí thực tập hoặc tuyển dụng mới, tham gia ít nhất một dự án có quy trình | Có ít nhất một dự án hoàn thành đúng hạn với quy trình kiểm thử |
| Tháng 7 – 9 | Mở rộng sản phẩm cá nhân | Đưa FreshChain AI dùng thử cho một cửa hàng nhỏ, thu thập phản hồi | Có phản hồi thực tế từ ít nhất một người dùng ngoài nhóm phát triển |
| Tháng 10 – 12 | Định hướng chuyên sâu | Chọn một hướng chuyên môn (kỹ sư hệ thống hoặc phân tích dữ liệu) và học chứng chỉ phù hợp | Hoàn thành một chứng chỉ và có kế hoạch học tiếp trong hai năm |

Kế hoạch này có thể phải điều chỉnh khi gặp điều kiện thực tế khác nhau, nhưng việc viết ra các mốc thời gian và cách đo giúp em có điểm tựa để tự đánh giá tiến độ thay vì trôi theo công việc hằng ngày.

## 4.9. Kết luận chương 4

Chương 4 đã đúc kết sáu bài học kinh nghiệm về an toàn, kỷ luật, tay nghề, khách hàng, phối hợp và tự học, đồng thời trình bày định hướng nghề nghiệp ngắn hạn và dài hạn cùng kế hoạch hành động mười hai tháng. Điểm chung của các bài học là giảm phụ thuộc vào cảm tính, tăng tính kiểm chứng và giữ thái độ trung thực với kết quả thực tế.

Những bài học này không phải là kết luận đóng lại mà là điểm khởi đầu cho giai đoạn tiếp theo. Giá trị của đợt thực tập không nằm ở việc em đã làm được bao nhiêu việc, mà ở việc em đã hiểu rõ hơn mình cần học gì, cần sửa gì và cần chuẩn bị gì để trở thành một người làm nghề nghiêm túc.

# KẾT LUẬN VÀ KIẾN NGHỊ

## Kết luận chung

Báo cáo đã trình bày kết quả mười hai tuần thực tập tại Chi nhánh FPT Telecom trên ba phương diện: hiểu biết về đơn vị thực tập, kết quả công việc cụ thể theo từng tháng và tự đánh giá năng lực bản thân. Đợt thực tập đã hoàn thành các mục tiêu đề ra ban đầu: em hiểu được cơ cấu tổ chức và quy trình làm việc của chi nhánh, thực hiện được các công việc cơ bản của một kỹ thuật viên dưới sự giám sát, tuân thủ nghiêm ngặt quy tắc an toàn lao động và an toàn điện, sử dụng được bộ đồ nghề và thiết bị đo kiểm chuyên dụng, đồng thời hình thành được kỹ năng giao tiếp và chăm sóc khách hàng ở mức cơ bản.

Kết quả tự đánh giá với điểm trung bình 7,8 trên thang mười cho thấy em đạt yêu cầu ở hầu hết các tiêu chí, có điểm mạnh về an toàn, kỷ luật và thái độ nghề nghiệp, còn bốn điểm yếu cần khắc phục về tốc độ thao tác, khả năng chẩn đoán sự cố, giao tiếp trong tình huống căng thẳng và viết tài liệu kỹ thuật. Những điểm yếu này đã được cụ thể hóa thành kế hoạch hành động có thể đo lường.

Ngoài công việc tại chi nhánh, em duy trì được tiến độ của đồ án tốt nghiệp FreshChain AI. Sản phẩm này được trình bày trong báo cáo như một hoạt động nghiên cứu cá nhân, tách biệt với công việc tại đơn vị thực tập, và là cầu nối giữa kiến thức công nghệ thông tin với hiểu biết thực tế về vận hành mà em thu nhận được trong ba tháng.

## Kiến nghị với nhà trường

Kiến nghị thứ nhất là tăng thời lượng thực hành nghề nghiệp trước khi sinh viên đi thực tập tốt nghiệp. Trong ba tháng, thời gian dành cho việc quan sát và làm quen chiếm gần một phần ba, nên nếu sinh viên đã có nền tảng thực hành cơ bản thì hiệu quả của đợt thực tập sẽ cao hơn.

Kiến nghị thứ hai là bổ sung nội dung về an toàn lao động và an toàn điện vào chương trình đào tạo, dưới hình thức một học phần ngắn hoặc một buổi chuyên đề có thực hành. Đây là nội dung mà sinh viên công nghệ thông tin thường không được học nhưng lại rất cần khi làm việc trong môi trường có hạ tầng kỹ thuật.

Kiến nghị thứ ba là duy trì cơ chế phản hồi hai chiều giữa giảng viên hướng dẫn và doanh nghiệp trong suốt đợt thực tập, không chỉ ở thời điểm cuối kỳ. Việc trao đổi giữa giảng viên và người hướng dẫn tại doanh nghiệp giúp phát hiện sớm những vấn đề về tiến độ và điều chỉnh kịp thời.

## Kiến nghị với chi nhánh FPT Telecom

Kiến nghị thứ nhất là tiếp tục duy trì hình thức kèm cặp 1-1 cho sinh viên thực tập. Đây là yếu tố quan trọng nhất giúp sinh viên học được kỹ năng thực tế, vì nhiều kinh nghiệm nghề không nằm trong tài liệu mà chỉ truyền được qua quan sát và trao đổi trực tiếp.

Kiến nghị thứ hai là bổ sung một buổi tổng kết ngắn vào cuối đợt thực tập, trong đó sinh viên trình bày những gì đã học và nhận góp ý từ tổ kỹ thuật. Buổi tổng kết này vừa giúp sinh viên hệ thống lại kiến thức, vừa giúp chi nhánh có thêm góc nhìn từ người mới.

Kiến nghị thứ ba là xây dựng một sổ tay hướng dẫn ngắn cho sinh viên thực tập, gồm các nội dung cơ bản về an toàn, danh mục vật tư, quy trình bảy bước phục vụ khách hàng và các lỗi thường gặp. Sổ tay này sẽ giúp giảm thời gian hướng dẫn ban đầu và giúp sinh viên tự tin hơn trong những tuần đầu.

## Hướng phát triển của báo cáo

Báo cáo này giới hạn trong phạm vi mười hai tuần và ba nhóm công việc chính là quan sát, thực hành có giám sát và nghiệp vụ đầu cuối. Những nội dung như xử lý sự cố phức tạp tại trạm, thiết kế tuyến cáp mới hoặc quản lý chất lượng dịch vụ ở cấp khu vực chưa được trình bày vì nằm ngoài phạm vi được phân công. Nếu có điều kiện tiếp tục làm việc tại chi nhánh, đây sẽ là những hướng nghiên cứu tiếp theo có giá trị thực tiễn.

# TÀI LIỆU THAM KHẢO

[1] FPT Telecom, "Giới thiệu về FPT Telecom," https://fpttelecom.vn/gioi-thieu.html, truy cập ngày 09/12/2026.

[2] ITU-T, Recommendation G.984.1: Gigabit-capable Passive Optical Networks (GPON) – General characteristics, Geneva: International Telecommunication Union, 2008.

[3] ITU-T, Recommendation G.652: Characteristics of a single-mode optical fibre and cable, Geneva: International Telecommunication Union, 2016.

[4] TIA, ANSI/TIA-568.2-D: Balanced Twisted-Pair Telecommunications Cabling and Components Standard, Arlington: Telecommunications Industry Association, 2018.

[5] IEEE, IEEE Std 802.11-2020: Wireless LAN Medium Access Control (MAC) and Physical Layer (PHY) Specifications, New York: IEEE, 2021.

[6] Chính phủ Việt Nam, Nghị định số 44/2016/NĐ-CP quy định chi tiết một số điều của Luật An toàn, vệ sinh lao động, Hà Nội, 2016.

[7] W. Stallings, Data and Computer Communications, 10th ed., Boston: Pearson, 2014.

[8] G. P. Agrawal, Fiber-Optic Communication Systems, 5th ed., Hoboken: Wiley, 2021.

[9] A. S. Tanenbaum và D. J. Wetherall, Computer Networks, 5th ed., Boston: Pearson, 2011.

[10] S. J. Taylor và B. Letham, "Forecasting at scale," The American Statistician, vol. 72, no. 1, pp. 37–45, 2018.

[11] Microsoft, "Stored Procedures (Database Engine)," Microsoft Learn, https://learn.microsoft.com/sql/relational-databases/stored-procedures/, truy cập ngày 09/12/2026.

[12] Nguyễn Hữu Toàn, "Báo cáo đồ án tốt nghiệp: Nền tảng FreshChain AI," tài liệu nội bộ, Trường Đại học Lạc Hồng, 2026.

# PHỤ LỤC A: DANH MỤC VẬT TƯ, THIẾT BỊ VÀ DỤNG CỤ ĐÃ TIẾP XÚC

Phụ lục này liệt kê những vật tư, thiết bị và dụng cụ mà em đã trực tiếp sử dụng hoặc quan sát trong mười hai tuần thực tập. Danh mục được nhóm theo chức năng để thuận tiện tra cứu, không bao gồm giá cước hay thông tin nội bộ của doanh nghiệp.

Vật tư quang gồm cáp quang thuê bao dùng kéo từ hộp tập điểm vào nhà khách, dây nhảy quang dùng đấu nối trong hộp phối quang, bộ chia quang thụ động đặt tại hộp tập điểm, hộp phối quang và các loại kẹp, móc treo cáp. Ngoài ra còn có ống ruột gà và máng nhựa dùng để đi dây trong nhà cho gọn và thẩm mỹ.

Thiết bị đầu cuối gồm modem quang đặt tại nhà khách hàng, router Wi-Fi một băng tần và hai băng tần, bộ mở rộng sóng dạng Mesh, thiết bị truyền hình và camera IP cho những khách hàng dùng dịch vụ cộng thêm. Mỗi loại thiết bị có cách cấu hình khác nhau, nên em phải ghi lại thông tin đăng nhập mặc định và các bước cấu hình cơ bản vào sổ tay cá nhân.

Dụng cụ thi công gồm kìm tuốt sợi quang, dao cắt sợi quang, kìm bấm đầu nối nhanh, kìm bấm dây mạng, bộ lau cồn, bút soi quang, máy đo công suất quang, thang chữ A, thang rút, dây đai an toàn, mũ bảo hộ, găng tay và bút thử điện. Trong đó bút thử điện và dây đai an toàn là hai dụng cụ em sử dụng thường xuyên nhất vì chúng gắn với bước kiểm tra an toàn trước mọi thao tác.

# PHỤ LỤC B: DANH MỤC KIỂM TRA AN TOÀN TRƯỚC KHI LÀM VIỆC TRÊN CAO

Danh mục dưới đây được em ghi lại theo hướng dẫn của Kỹ thuật viên trưởng nhóm, dùng để tự kiểm tra trước mỗi ca có làm việc trên cao hoặc tiếp xúc với hạ tầng ngoài trời. Danh mục không thay thế quy định an toàn của doanh nghiệp mà chỉ là bản ghi cá nhân phục vụ học tập.

- Kiểm tra thời tiết và tình trạng mặt bằng tại vị trí làm việc, không làm việc khi có giông sét hoặc gió mạnh.
- Mặc đủ đồ bảo hộ gồm mũ, găng tay, giày và dây đai an toàn; kiểm tra tình trạng dây đai trước khi dùng.
- Đặt thang đúng góc, chân thang tiếp xúc chắc với mặt bằng, cố định thang trước khi leo.
- Dùng bút thử điện kiểm tra trụ, dây néo và các bộ phận kim loại trước khi chạm vào.
- Xác định khoảng cách an toàn với đường dây điện lực và không đưa dụng cụ dài về phía đường dây.
- Không leo cao một mình; luôn có người thứ hai ở dưới để giữ thang và hỗ trợ.
- Buộc cố định dụng cụ để tránh rơi vào người hoặc vào thiết bị bên dưới.
- Che chắn khu vực làm việc nếu có người qua lại, đặc biệt ở mặt tiền nhà hoặc lối đi chung.
- Kiểm tra lại dây đai và điểm neo sau khi đổi vị trí làm việc.
- Kết thúc ca: thu dọn dụng cụ, kiểm tra lại khu vực và báo cáo tình trạng an toàn cho Tổ trưởng.

# PHỤ LỤC C: ĐỐI CHIẾU KIẾN THỨC NHÀ TRƯỜNG VỚI CÔNG VIỆC THỰC TẾ

Phụ lục này đối chiếu những kiến thức em học ở trường với những gì phải sử dụng trong công việc thực tế tại chi nhánh, nhằm chỉ ra phần nào được áp dụng trực tiếp và phần nào cần học thêm.

Nhóm kiến thức được áp dụng trực tiếp gồm mạng máy tính, địa chỉ IP, mô hình phân tầng, khái niệm về định tuyến và chuyển mạch. Khi cấu hình router cho khách hàng, em phải hiểu dải địa chỉ mạng nội bộ, cách đặt địa chỉ cho thiết bị và cách phân biệt lỗi do thiết bị với lỗi do đường truyền. Kiến thức về cơ sở dữ liệu cũng được dùng khi tra cứu thông tin hợp đồng và trạng thái phiếu trên hệ thống.

Nhóm kiến thức được áp dụng gián tiếp gồm lập trình, cấu trúc dữ liệu và quản lý phiên bản. Những kiến thức này không dùng hằng ngày trong công việc kỹ thuật viên nhưng giúp em hiểu cách hệ thống quản lý phiếu vận hành, cách dữ liệu được tổ chức và cách một lỗi phần mềm có thể ảnh hưởng đến công việc ngoài hiện trường.

Nhóm kiến thức phải học thêm gồm nguyên lý truyền dẫn quang, cách đọc chỉ số suy hao, quy tắc an toàn lao động và an toàn điện, quy trình phục vụ khách hàng và kỹ năng giao tiếp. Đây là những nội dung không có hoặc có rất ít trong chương trình đào tạo ngành công nghệ thông tin, nhưng lại chiếm phần lớn thời gian học trong đợt thực tập.

Từ đối chiếu trên, em cho rằng sinh viên công nghệ thông tin nên chủ động trang bị thêm kiến thức về hạ tầng mạng và an toàn lao động trước khi tham gia thực tập tại các doanh nghiệp viễn thông, đồng thời nên xem kỹ năng giao tiếp là một phần bắt buộc của nghề chứ không phải kỹ năng phụ.


# CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI, CƠ SỞ LÝ THUYẾT CHUỖI CUNG ỨNG VÀ KHẢO SÁT HỆ THỐNG

Chương này trình bày bối cảnh của đề tài theo ba lớp. Lớp thứ nhất là bối cảnh kinh doanh: vì sao chuỗi cửa hàng bán lẻ thực phẩm cần một nền tảng điều phối thông minh. Lớp thứ hai là cơ sở lý thuyết về chuỗi cung ứng thực phẩm, nguyên tắc FEFO và các nguồn gây hao hụt. Lớp thứ ba là khảo sát các hệ thống đang có trên thị trường để xác định khoảng trống mà FreshChain AI hướng tới. Kết quả của chương là danh sách yêu cầu sơ bộ và kiến trúc đề xuất, làm đầu vào cho phân tích thiết kế ở Chương 3.

## 1.1. Đặt vấn đề và tình hình ứng dụng công nghệ


### 1.1.1. Đặc thù của chuỗi cung ứng hàng tươi sống

Chuỗi cung ứng hàng tươi sống khác chuỗi cung ứng hàng công nghiệp ở ba điểm căn bản. Thứ nhất, thời gian là biến số không thể đảo ngược: giá trị của lô hàng giảm dần theo từng ngày kể từ lúc xuất xưởng, và khi hết hạn thì giá trị về không, thậm chí âm vì phải tốn chi phí tiêu hủy. Thứ hai, nhu cầu có tính mùa vụ và phụ thuộc ngày trong tuần rất rõ: lượng sữa chua bán ra ngày cuối tuần thường cao hơn ngày thường, lượng nước giải khát tăng vào mùa nóng, lượng bánh kẹo tăng vào các dịp lễ. Thứ ba, hàng hóa có thể dịch chuyển giữa các điểm bán với chi phí thấp hơn nhiều so với việc bỏ hàng, nên bài toán tối ưu không dừng ở từng cửa hàng mà mở rộng ra toàn mạng lưới.

Ba đặc điểm này tạo ra một mâu thuẫn vận hành kinh điển. Nếu đặt hàng ít để tránh tồn kho, cửa hàng có nguy cơ hết hàng và mất doanh thu. Nếu đặt hàng nhiều để tránh hết hàng, cửa hàng có nguy cơ tồn kho quá mức và phải bỏ hàng khi hết hạn. Điểm cân bằng không cố định mà thay đổi theo sản phẩm, theo cửa hàng và theo thời điểm. Một hệ thống quản trị tốt phải tìm được điểm cân bằng đó một cách liên tục, chứ không phải một lần rồi thôi.

Trong thực tế, phần lớn doanh nghiệp quy mô vừa giải quyết mâu thuẫn này bằng kinh nghiệm của người đặt hàng. Người có kinh nghiệm sẽ biết "thứ bảy tuần này nhập thêm hai thùng sữa chua", nhưng kiến thức đó nằm trong đầu một cá nhân, không nằm trong hệ thống. Khi người đó nghỉ việc hoặc chuyển chi nhánh, năng lực dự báo biến mất. Đây chính là điểm mà một hệ thống dự báo định lượng có thể tạo ra giá trị ngay lập tức: nó chuyển kiến thức cá nhân thành tri thức tổ chức, có thể kiểm chứng và cải tiến.

### 1.1.2. Tình hình ứng dụng công nghệ trong nước

Tại Việt Nam, mức độ số hóa trong quản trị chuỗi cung ứng bán lẻ phân hóa mạnh theo quy mô. Các chuỗi lớn như siêu thị và chuỗi bán lẻ hiện đại đã đầu tư hệ thống ERP, máy chủ dữ liệu và đội ngũ phân tích. Nhóm này có thể dự báo nhu cầu theo tuần, quản lý lô hàng theo hạn sử dụng và có quy trình điều chuyển nội bộ chặt chẽ. Tuy nhiên chi phí để duy trì hệ thống như vậy thường tính bằng hàng trăm triệu đồng mỗi năm, nằm ngoài khả năng của phần lớn doanh nghiệp vừa và nhỏ.

Nhóm chuỗi cửa hàng tiện lợi, siêu thị mini, quán cà phê và chuỗi F&B quy mô từ ba đến ba mươi chi nhánh chiếm số lượng lớn nhất nhưng lại ít được phục vụ nhất. Công cụ phổ biến của nhóm này là Excel, Google Sheets, phần mềm bán hàng đơn giản và các ứng dụng nhắn tin. Dữ liệu bán hàng có tồn tại nhưng nằm rải rác trong nhiều tệp, không được nối với dữ liệu tồn kho, và hầu như không bao giờ được dùng để dự báo. Việc kiểm tra hạn sử dụng được làm thủ công theo kinh nghiệm quay vòng hàng, nên vẫn xảy ra trường hợp lô mới nhập được bán trước lô cũ.

Khảo sát nhanh trên một số chuỗi tại Đồng Nai và Thành phố Hồ Chí Minh cho thấy ba vấn đề lặp lại. Thứ nhất, nhân viên phải mất từ ba đến năm giờ mỗi tuần để tổng hợp số liệu bán hàng và lập kế hoạch nhập. Thứ hai, tỷ lệ hàng cận hạn phải giảm giá dao động từ 2% đến 6% doanh thu, và phần lớn việc giảm giá diễn ra muộn, khi thời gian bán còn lại dưới hai ngày. Thứ ba, việc điều chuyển hàng giữa các chi nhánh gần như không diễn ra, dù có những chi nhánh thừa hàng trong khi chi nhánh khác thiếu cùng mặt hàng, vì không ai có đủ dữ liệu để biết và không có quy trình để đề xuất.

### 1.1.3. Tình hình ứng dụng công nghệ ngoài nước

Ở các thị trường phát triển, bài toán này đã có lời giải thương mại từ lâu. Các nhà cung cấp như Blue Yonder, Oracle Retail và SAP Integrated Business Planning cung cấp mô-đun dự báo nhu cầu đa cấp, tối ưu tồn kho theo ràng buộc hạn sử dụng và điều phối hàng giữa các kho. Các hệ thống này thường dùng mô hình thống kê kết hợp học máy, có khả năng xử lý hàng triệu chuỗi thời gian và cập nhật hằng ngày.

Tuy nhiên, ngay cả ở thị trường phát triển, tỷ lệ lãng phí thực phẩm vẫn cao. Điều này cho thấy vấn đề không chỉ là công nghệ mà còn là quy trình và hành vi. Một mô hình dự báo chính xác đến đâu cũng vô dụng nếu nhân viên không có công cụ để biến dự báo thành hành động, hoặc nếu quy trình phê duyệt quá phức tạp khiến việc điều chuyển mất nhiều thời gian hơn việc bỏ hàng. Đây là bài học được rút ra và áp dụng trong đề tài: mỗi con số dự báo phải đi kèm một hành động cụ thể, và mỗi hành động phải đi kèm một quy trình duyệt rõ ràng nhưng không quá nặng.

Một xu hướng khác đáng chú ý là việc đưa mô hình ngôn ngữ lớn vào giao diện vận hành. Thay vì bắt nhân viên học cách viết truy vấn hoặc đọc báo cáo phức tạp, hệ thống cho phép hỏi bằng ngôn ngữ tự nhiên: "Hôm nay cửa hàng nào sắp hết sữa chua" hoặc "Tại sao doanh thu tuần này giảm". Cách tiếp cận này làm giảm rào cản sử dụng, đặc biệt với nhân viên không có nền tảng kỹ thuật. Đề tài áp dụng xu hướng này ở mức thận trọng: mô hình ngôn ngữ chỉ được dùng để diễn giải dữ liệu do hệ thống truy vấn, không được phép tự tạo ra số liệu.

> [Hình 1.1] Dòng chảy hàng hóa và điểm phát sinh hao hụt từ nhà cung cấp đến cửa hàng bán lẻ

### 1.1.4. Hệ quả của quản lý thủ công

Để lượng hóa vấn đề, có thể xem xét một ví dụ với các giả định gần với thực tế của một chuỗi mười cửa hàng. Giả sử mỗi cửa hàng có 500 mét vuông bán hàng, doanh thu bình quân 300 triệu đồng mỗi ngày, trong đó 40% là hàng tươi sống và hàng có hạn sử dụng ngắn. Nếu tỷ lệ hao hụt là 5% trên nhóm hàng này, mỗi ngày chuỗi mất khoảng 6 triệu đồng, mỗi tháng mất khoảng 180 triệu đồng. Con số này tương đương lợi nhuận của nhiều cửa hàng nhỏ.

Khoản lỗ này có ba thành phần. Thành phần thứ nhất là giá vốn của hàng bị bỏ, chiếm khoảng một nửa. Thành phần thứ hai là phần doanh thu lẽ ra thu được nếu hàng được bán trước khi hết hạn, bao gồm cả phần giảm giá phải chấp nhận. Thành phần thứ ba là chi phí vận hành để xử lý hàng hỏng: nhân công phân loại, chi phí tiêu hủy, chi phí xử lý khiếu nại. Phần lớn hệ thống quản trị hiện tại chỉ ghi nhận thành phần thứ nhất, nên con số trên báo cáo tài chính thường thấp hơn thiệt hại thật.

Bên cạnh thiệt hại trực tiếp, quản lý thủ công còn tạo ra thiệt hại gián tiếp khó đo hơn. Đó là chi phí cơ hội của thời gian nhân viên dành cho việc tổng hợp số liệu thay vì chăm sóc khách hàng; là rủi ro quyết định sai do dữ liệu không kịp thời; là khó khăn khi mở rộng chuỗi vì quy trình không chuẩn hóa; và là rủi ro tuân thủ khi không có nhật ký ai đã duyệt, ai đã nhận hàng. Những chi phí này không xuất hiện trên báo cáo nhưng là lý do khiến nhiều chuỗi tăng trưởng chậm hoặc thất bại khi mở rộng.

## 1.2. Cơ sở lý thuyết về chuỗi cung ứng thực phẩm và hao hụt

Trước khi khảo sát các hệ thống hiện có, cần thống nhất cách hiểu về chuỗi cung ứng thực phẩm và cách đo hao hụt. Phần này trình bày ba nội dung nền tảng: khái niệm chuỗi cung ứng và các dòng chảy vật chất – thông tin – tài chính; nguyên tắc FEFO gắn với vòng đời của lô hàng; và bốn nguồn gây hao hụt cùng cách đo theo ba cấp số lượng – giá trị – tỷ lệ. Đây là cơ sở để thiết kế bảng tồn kho theo cấp lô và công thức rủi ro ở Chương 3.

### 1.2.1. Khái niệm chuỗi cung ứng và dòng chảy vật chất

Chuỗi cung ứng là tập hợp các tổ chức, con người, hoạt động, thông tin và nguồn lực liên quan đến việc chuyển sản phẩm hoặc dịch vụ từ nhà cung cấp đến khách hàng. Trong chuỗi cung ứng bán lẻ, có ba dòng chảy song song. Dòng chảy vật chất đi từ nhà sản xuất qua kho trung tâm, kho khu vực, cửa hàng, đến tay người tiêu dùng. Dòng chảy thông tin đi ngược chiều, từ dữ liệu bán hàng ở cửa hàng quay về bộ phận mua hàng và nhà cung cấp. Dòng chảy tài chính đi từ người tiêu dùng qua cửa hàng về nhà cung cấp, kèm theo các khoản chi phí vận hành.

Giá trị của một hệ thống thông tin nằm ở chỗ làm cho dòng thông tin nhanh và chính xác hơn dòng vật chất. Nếu thông tin về nhu cầu đến chậm hơn hàng hóa, doanh nghiệp sẽ nhập hàng theo cảm tính. Nếu thông tin về tồn kho không chính xác, doanh nghiệp sẽ nhập trùng hoặc bỏ sót. Nếu thông tin về hạn sử dụng không được chia sẻ giữa các cửa hàng, hàng cận hạn ở nơi này sẽ bị bỏ trong khi nơi khác vẫn đặt hàng mới. Vì vậy, bài toán kỹ thuật của đề tài thực chất là bài toán tổ chức dòng thông tin.

Trong phạm vi đề tài, chuỗi cung ứng được mô hình hóa với bốn thực thể chính: cửa hàng, sản phẩm, lô hàng và giao dịch. Cửa hàng là điểm bán, có sức chứa và nhu cầu riêng. Sản phẩm là mặt hàng được bán, thuộc một nhóm hàng và có đơn vị tính. Lô hàng là tập hợp sản phẩm cùng ngày hết hạn nằm tại một cửa hàng, là đơn vị nhỏ nhất để quản lý hạn sử dụng. Giao dịch là mọi sự kiện làm thay đổi số lượng: nhập kho, bán, điều chuyển, kiểm kê, hủy.

### 1.2.2. Nguyên tắc FEFO và vòng đời của lô hàng

FEFO là viết tắt của First Expired First Out, nghĩa là hàng hết hạn trước phải được xuất trước. Nguyên tắc này khác với FIFO (First In First Out, hàng nhập trước xuất trước) ở chỗ nó ưu tiên ngày hết hạn thay vì ngày nhập. Với hàng tươi sống, hai nguyên tắc này thường trùng nhau nhưng không phải lúc nào cũng vậy: một lô sữa nhập sau có thể có hạn sử dụng gần hơn lô nhập trước, do nhà cung cấp giao hàng tồn. Nếu áp dụng FIFO máy móc, cửa hàng sẽ bán lô còn hạn lâu và để lô cận hạn hỏng.

Trong cơ sở dữ liệu, FEFO được hiện thực bằng cách lưu mỗi lô thành một dòng riêng trong bảng tồn kho, với khóa duy nhất gồm cửa hàng, sản phẩm và ngày hết hạn. Khi cần xuất hàng, procedure sắp xếp các lô theo ngày hết hạn tăng dần và trừ dần từng lô cho đến khi đủ số lượng. Cách làm này đòi hỏi bảng tồn kho phải chi tiết đến cấp lô, không được gộp thành một dòng tổng hợp cho mỗi cặp sản phẩm – cửa hàng. Đây là quyết định thiết kế quan trọng, được trình bày kỹ ở Chương 3.

Vòng đời của một lô hàng gồm năm trạng thái. Trạng thái thứ nhất là mới nhập: lô được tạo với số lượng, ngày nhận và ngày hết hạn. Trạng thái thứ hai là đang bán: số lượng giảm dần theo từng giao dịch bán. Trạng thái thứ ba là cận hạn: khi số ngày còn lại nhỏ hơn ngưỡng cảnh báo, hệ thống sinh cảnh báo và đề xuất hành động. Trạng thái thứ tư là đã xử lý: lô được bán hết, được điều chuyển sang cửa hàng khác, hoặc được giảm giá. Trạng thái thứ năm là hết hạn: số ngày còn lại âm, lô không còn giá trị bán và phải tiêu hủy.

Mỗi chuyển trạng thái cần được ghi nhận. Nếu chỉ cập nhật số lượng mà không ghi giao dịch, hệ thống mất khả năng truy vết: không biết ai đã xuất, xuất vì lý do gì, vào thời điểm nào. Vì vậy, bảng giao dịch kho được thiết kế để ghi mọi thay đổi, với loại giao dịch, số lượng, tham chiếu đến chứng từ gốc và thời điểm. Bảng tồn kho giữ trạng thái hiện tại, bảng giao dịch giữ lịch sử. Hai bảng này phải luôn khớp nhau, và việc ghi phải nằm trong cùng một transaction để tránh trạng thái nửa vời.

### 1.2.3. Các nguồn gây hao hụt và cách đo

Hao hụt trong chuỗi bán lẻ thực phẩm có bốn nguồn chính. Nguồn thứ nhất là hết hạn: hàng không bán kịp trước ngày hết hạn. Đây là nguồn lớn nhất và cũng là nguồn mà hệ thống có thể tác động trực tiếp. Nguồn thứ hai là hư hỏng vật lý: hàng bị dập, vỡ, ẩm trong quá trình vận chuyển hoặc bảo quản. Nguồn thứ ba là sai lệch tồn kho: số liệu trên hệ thống không khớp với thực tế do nhập sai, bán sót hoặc mất cắp. Nguồn thứ tư là tồn kho quá mức: hàng còn hạn nhưng không bán được vì đặt quá nhiều, dẫn đến phải giảm giá sâu hoặc chuyển sang kênh khác.

Đề tài tập trung vào nguồn thứ nhất và thứ tư, vì hai nguồn này có thể dự báo và phòng ngừa bằng dữ liệu. Nguồn thứ hai và thứ ba được ghi nhận qua giao dịch kiểm kê và điều chỉnh, nhưng không nằm trong phạm vi mô hình hóa.

Cách đo hao hụt được thiết kế theo ba cấp. Cấp thứ nhất là số lượng: bao nhiêu đơn vị hàng bị mất. Cấp thứ hai là giá trị: số lượng nhân với giá vốn, cho biết thiệt hại thực tế. Cấp thứ ba là tỷ lệ: giá trị thiệt hại chia cho tổng giá trị tồn kho, cho phép so sánh giữa các cửa hàng có quy mô khác nhau. Ba cấp này tương ứng với ba chỉ số trong báo cáo rủi ro: số lô cần xử lý, giá trị nguy cơ hao hụt và tỷ lệ hao hụt.

Điểm khó của việc đo là phân biệt giữa "hàng sẽ hỏng" và "hàng có thể cứu". Một lô còn mười ngày nhưng tốc độ bán chỉ đủ bán một nửa thì một nửa là nguy cơ, một nửa là an toàn. Nếu đánh giá cả lô là nguy cơ, con số sẽ bị phóng đại và mất tính thuyết phục. Nếu đánh giá cả lô là an toàn, hệ thống sẽ bỏ sót hành động cần thiết. Vì vậy, công thức được thiết kế để ước lượng phần bán được dựa trên tốc độ bán hằng ngày và số ngày còn lại, phần còn lại mới tính là nguy cơ. Công thức này được trình bày chi tiết ở mục 3.3.3.

## 1.3. Khảo sát các hệ thống liên quan


### 1.3.1. Nhóm hệ thống hoạch định nguồn lực doanh nghiệp

Nhóm thứ nhất là các bộ ERP và nền tảng hoạch định chuỗi cung ứng quốc tế. Đại diện tiêu biểu gồm SAP Integrated Business Planning, Oracle Retail Merchandising System và Blue Yonder Demand Planning. Điểm mạnh của nhóm này là độ sâu nghiệp vụ: họ có mô hình dự báo đa cấp (từ tổng công ty xuống từng cửa hàng), có tối ưu hóa tồn kho theo ràng buộc, có quản lý lô và hạn sử dụng, có quy trình phê duyệt nhiều cấp và có khả năng tích hợp với hệ thống bán hàng, kế toán, vận tải.

Điểm yếu của nhóm này là chi phí và độ phức tạp. Một dự án triển khai thường kéo dài từ sáu tháng đến hai năm, chi phí giấy phép tính theo số người dùng hoặc theo khối lượng giao dịch, và cần đội ngũ tư vấn chuyên nghiệp. Với một chuỗi mười cửa hàng, chi phí này thường lớn hơn nhiều lần giá trị tiết kiệm được. Ngoài ra, các hệ thống này được thiết kế cho quy trình chuẩn quốc tế, nên khi áp vào doanh nghiệp Việt Nam thường phải tùy chỉnh nhiều, làm tăng rủi ro và thời gian.

Một điểm đáng học từ nhóm này là cách họ tổ chức dữ liệu. Họ tách rõ ba lớp: dữ liệu chủ (sản phẩm, cửa hàng, nhà cung cấp), dữ liệu giao dịch (đơn hàng, chuyển kho) và dữ liệu phân tích (dự báo, KPI). Cách tách này giúp dữ liệu phân tích không bị thay đổi khi dữ liệu giao dịch phát sinh, và giúp việc tính lại dự báo không ảnh hưởng đến vận hành. Đề tài kế thừa tư tưởng này: bảng dự báo tách khỏi bảng đơn hàng, view phân tích tách khỏi bảng gốc.

### 1.3.2. Nhóm nền tảng quản trị nội bộ trong nước

Nhóm thứ hai là các nền tảng quản trị công việc và quy trình nội bộ của Việt Nam như Base.vn, 1Office, MISA AMIS. Điểm mạnh là giao diện tiếng Việt, chi phí hợp lý, triển khai nhanh, có sẵn mô-đun quản lý công việc, phê duyệt đề xuất, quản lý tài liệu và chấm công. Với nghiệp vụ điều chuyển hàng, các nền tảng này có thể dùng mô-đun phê duyệt để dựng quy trình năm bước mà không cần viết mã.

Tuy nhiên, nhóm này thiếu ba năng lực cốt lõi của bài toán. Thứ nhất, không có mô hình dự báo chuỗi thời gian: họ có báo cáo tổng hợp nhưng không dự báo được nhu cầu ba mươi ngày tới cho từng cặp sản phẩm – cửa hàng. Thứ hai, không quản lý lô hàng theo hạn sử dụng: dữ liệu tồn kho thường ở mức tổng số lượng, không tách theo lô và ngày hết hạn, nên không thể áp dụng nguyên tắc FEFO. Thứ ba, không có khái niệm giá trị thất thoát theo lô: báo cáo dừng ở số lượng hàng hỏng, không quy ra tiền và không xếp hạng rủi ro.

Một hạn chế khác là mô hình dữ liệu của các nền tảng này thường cố định theo mẫu. Muốn thêm trường "ngày hết hạn" vào phiếu nhập kho, hoặc muốn thêm bước "xác nhận giao hàng" vào quy trình, người dùng phải mua thêm mô-đun hoặc chờ nhà cung cấp cập nhật. Với bài toán có nhiều biến thể như điều chuyển hàng, sự cứng nhắc này làm giảm khả năng đáp ứng.

### 1.3.3. Nhóm công cụ phổ thông

Nhóm thứ ba là Excel và Google Sheets, công cụ mà phần lớn doanh nghiệp nhỏ thực sự đang dùng. Ưu điểm là linh hoạt tuyệt đối, chi phí gần bằng không, nhân viên đã quen. Một người hiểu nghiệp vụ có thể dựng bảng tính dự báo bằng hàm xu hướng, bảng theo dõi hạn sử dụng bằng định dạng có điều kiện và bảng điều chuyển bằng các cột trạng thái.

Nhược điểm xuất hiện khi quy mô tăng. Thứ nhất, thiếu kiểm soát truy cập: một tệp gửi qua nhóm chat có thể bị sửa mà không ai biết, và không có nhật ký thay đổi. Thứ hai, thiếu tính nhất quán: nhiều bản sao của cùng một tệp dẫn đến nhiều phiên bản số liệu khác nhau. Thứ ba, không xử lý được khối lượng lớn: với gần 900.000 dòng giao dịch, bảng tính bắt đầu chậm và dễ treo. Thứ tư, không có giao dịch: khi hai người cùng sửa một dòng, kết quả cuối cùng phụ thuộc vào lần lưu sau, không có cơ chế khóa.

Điều đáng nói là Excel vẫn có vai trò trong hệ thống mới, nhưng ở vị trí khác: nó là định dạng trao đổi dữ liệu đầu vào và đầu ra, không phải nơi lưu trữ nghiệp vụ. Hệ thống cho phép nhập đơn hàng từ Excel, xuất báo cáo ra Excel có định dạng chuyên nghiệp, nhưng dữ liệu gốc luôn nằm trong CSDL có ràng buộc và phân quyền.

### 1.3.4. Bảng đối chiếu các nhóm giải pháp

Bảng dưới đây đối chiếu bốn nhóm giải pháp theo tám tiêu chí đánh giá. Thang điểm từ 0 đến 3, trong đó 0 là không có, 1 là có nhưng yếu, 2 là đáp ứng được, 3 là đáp ứng tốt.

| Tiêu chí | ERP quốc tế | Nền tảng nội bộ | Excel/Sheets | FreshChain AI |
|----------|-------------|-----------------|--------------|---------------|
| Dự báo nhu cầu theo cặp sản phẩm – cửa hàng | 3 | 0 | 1 | 3 |
| Quản lý lô và hạn sử dụng theo FEFO | 3 | 1 | 1 | 3 |
| Điều chuyển nội bộ có phê duyệt | 3 | 2 | 0 | 3 |
| Đo rủi ro hao hụt bằng giá trị tiền | 3 | 1 | 1 | 3 |
| Phân quyền chi tiết theo vai trò | 3 | 2 | 0 | 3 |
| Chi phí triển khai phù hợp quy mô vừa | 0 | 3 | 3 | 3 |
| Thời gian triển khai dưới một tháng | 0 | 3 | 3 | 3 |
| Trợ lý hỏi đáp tiếng Việt | 1 | 0 | 0 | 3 |

Bảng 1.1. Đối chiếu bốn nhóm giải pháp theo tám tiêu chí

Kết quả đối chiếu cho thấy không nhóm nào đạt điểm cao ở cả tám tiêu chí. ERP quốc tế đạt điểm tối đa ở sáu tiêu chí nghiệp vụ nhưng điểm không ở hai tiêu chí chi phí và thời gian. Nền tảng nội bộ và Excel đạt điểm cao ở chi phí nhưng thấp ở nghiệp vụ chuyên sâu. Khoảng trống mà đề tài hướng tới là kết hợp sáu tiêu chí nghiệp vụ của ERP với hai tiêu chí chi phí của công cụ phổ thông.

## 1.4. Phân tích ưu và nhược điểm của các hệ thống hiện có


### 1.4.1. Ưu điểm

Ưu điểm chung của các hệ thống hiện có là đã chuẩn hóa được một phần quy trình. ERP quốc tế đã giải quyết bài toán nhất quán dữ liệu bằng cách đưa mọi giao dịch qua một cơ sở dữ liệu trung tâm, có ràng buộc khóa ngoại và có nhật ký thay đổi. Đây là nền tảng kỹ thuật quan trọng, và đề tài kế thừa nguyên tắc này khi đưa toàn bộ thao tác ghi qua Stored Procedure có transaction.

Ưu điểm thứ hai là tính mô-đun. Các hệ thống thương mại tách chức năng thành các mô-đun độc lập: mô-đun mua hàng, mô-đun tồn kho, mô-đun bán hàng, mô-đun báo cáo. Cách tách này cho phép doanh nghiệp mua dần từng phần và thay thế từng phần khi cần. Đề tài cũng tổ chức mã nguồn theo hướng này: mỗi nhóm nghiệp vụ có router, schema và bộ Stored Procedure riêng.

Ưu điểm thứ ba là trải nghiệm người dùng đã được đầu tư. Các nền tảng nội bộ Việt Nam có giao diện tiếng Việt, thao tác quen thuộc, thông báo rõ ràng. Đây là yếu tố quyết định tỷ lệ sử dụng thực tế, vì một hệ thống mạnh nhưng khó dùng sẽ bị nhân viên bỏ qua. Đề tài học từ đây cách đặt nhãn, cách hiển thị lỗi và cách giảm số bước thao tác.

### 1.4.2. Khuyết điểm

Khuyết điểm lớn nhất của các hệ thống hiện có, xét theo bài toán của đề tài, là thiếu sự kết nối giữa dự báo và hành động. ERP có dự báo nhưng việc chuyển dự báo thành đề xuất điều chuyển thường cần cấu hình phức tạp. Nền tảng nội bộ có quy trình duyệt nhưng không có dự báo để đưa vào quy trình. Excel có thể chứa cả hai nhưng không tự động hóa được. Kết quả là người vận hành phải làm cầu nối thủ công giữa ba công cụ.

Khuyết điểm thứ hai là thiếu khả năng giải thích. Khi một hệ thống đề xuất nhập 123 lon nước ngọt, người duyệt cần biết vì sao. Nếu hệ thống chỉ đưa ra con số, người duyệt hoặc tin tuyệt đối hoặc bỏ qua. Cả hai đều nguy hiểm. Các hệ thống hiện có thường không có lớp giải thích này, đặc biệt với các mô hình học máy. Đề tài giải quyết bằng cách sinh lý do bằng tiếng Việt từ các biến đầu vào: mức phủ hiện tại, mức phủ sau khi chuyển, khoảng cách, mức khẩn cấp.

Khuyết điểm thứ ba là thiếu đo lường thất thoát theo lô. Hầu hết hệ thống ghi nhận hàng hỏng như một khoản chi phí chung, không gắn với lô cụ thể, không gắn với ngày hết hạn và không gắn với trách nhiệm. Điều này làm mất khả năng học hỏi: không biết lô nào thường xuyên bị bỏ, sản phẩm nào có vòng đời bán chậm hơn dự kiến, cửa hàng nào có vấn đề quay vòng hàng.

Khuyết điểm thứ tư là thiếu tính thời điểm. Báo cáo Excel thường được lập theo tuần hoặc theo tháng. Khi báo cáo đến tay người quản lý, cơ hội xử lý lô hàng cận hạn đã qua. Với hàng tươi sống, độ trễ một tuần có thể là toàn bộ thời gian bán còn lại của lô hàng.

### 1.4.3. Tổng hợp khoảng trống

Từ phân tích trên, có thể xác định bốn khoảng trống mà đề tài cần lấp. Khoảng trống thứ nhất là dự báo ở cấp độ đủ mịn: từng cặp sản phẩm – cửa hàng, từng ngày, với sai số đo được. Khoảng trống thứ hai là cảnh báo theo lô: mỗi cảnh báo phải gắn với một lô cụ thể, có ngày hết hạn và số lượng còn lại. Khoảng trống thứ ba là đề xuất điều chuyển có giải thích: không chỉ nói chuyển bao nhiêu mà còn nói vì sao, từ đâu, đến đâu, khẩn cấp đến mức nào. Khoảng trống thứ tư là đo lường thất thoát bằng tiền ở cấp lô, có xếp hạng ưu tiên và có hành động xử lý ngay trên màn hình.

Bốn khoảng trống này tương ứng với bốn mô-đun chính của hệ thống. Việc xác định rõ khoảng trống ngay từ đầu giúp tránh thiết kế thừa: không cần xây dựng chức năng quản lý nhà cung cấp, không cần quản lý tài sản cố định, không cần kế toán bán hàng. Hệ thống chỉ tập trung vào chuỗi giá trị từ dự báo đến xử lý hao hụt.

> [Bảng 1.2] Tổng hợp khoảng trống của các hệ thống hiện có và mô-đun tương ứng trong FreshChain AI

## 1.5. Đề xuất giải pháp và kết luận


### 1.5.1. Kiến trúc đề xuất

Giải pháp được đề xuất là một ứng dụng web ba tầng. Tầng giao diện dùng React 19, Vite 8 và Tailwind CSS 3.4, chạy trên trình duyệt, hỗ trợ chế độ sáng tối và màn hình hẹp. Tầng dịch vụ dùng FastAPI trên nền Python 3.14, tổ chức theo router nghiệp vụ, xác thực bằng JWT và phân quyền theo bảy cờ. Tầng dữ liệu dùng Microsoft SQL Server 2025 Express, toàn bộ nghiệp vụ đóng gói trong 96 Stored Procedure, giao tiếp qua ODBC Driver 18 và thư viện pyodbc.

Điểm khác biệt so với kiến trúc ORM thông thường là mọi thao tác dữ liệu nghiệp vụ đều đi qua Stored Procedure. Router Python không chứa câu lệnh SELECT, INSERT, UPDATE hay DELETE trực tiếp. Cách làm này có ba lợi ích. Thứ nhất, logic nghiệp vụ nằm gần dữ liệu nên giảm số lần truyền dữ liệu qua mạng. Thứ hai, transaction được kiểm soát ở một nơi, tránh tình trạng một thao tác gồm nhiều bước bị ghi dở dang. Thứ ba, khi cần sửa logic, chỉ cần sửa procedure và triển khai lại, không cần build lại toàn bộ ứng dụng.

Hệ thống được chia thành chín nhóm chức năng tương ứng với chín nhóm router. Nhóm xác thực và người dùng xử lý đăng nhập, cấp token, quản lý tài khoản và phân quyền. Nhóm danh mục xử lý sản phẩm, nhóm hàng, cửa hàng và kho hàng. Nhóm đơn hàng xử lý đơn và dòng hàng, bao gồm nhập từ Excel. Nhóm cảnh báo xử lý sinh cảnh báo, đánh dấu đã đọc và giải quyết. Nhóm dự báo xử lý dự báo ba mươi ngày và dự báo mùa vụ. Nhóm điều chuyển xử lý quy trình năm bước và gợi ý. Nhóm báo cáo xử lý rủi ro hao hụt, mặt hàng bán chạy và xuất tệp. Nhóm trợ lý xử lý hỏi đáp. Nhóm hệ thống xử lý sức khỏe dịch vụ và thông báo thời gian thực.

### 1.5.2. Luồng nghiệp vụ khép kín

Điểm mạnh của giải pháp là tạo ra một vòng lặp khép kín thay vì các chức năng rời rạc. Vòng lặp bắt đầu từ dữ liệu bán hàng: mỗi đơn hàng hoàn tất được ghi vào bảng đơn hàng và dòng hàng. Từ dữ liệu này, view doanh số theo ngày tổng hợp lại thành chuỗi thời gian. Mô hình dự báo đọc chuỗi thời gian và sinh ra dự báo ba mươi ngày cho từng cặp sản phẩm – cửa hàng.

Dự báo được dùng ở hai nơi. Thứ nhất, nó là đầu vào cho gợi ý điều chuyển: so sánh số ngày phủ hàng của từng cửa hàng để xác định nơi dư và nơi thiếu. Thứ hai, nó là đầu vào cho công thức rủi ro hao hụt: ước lượng tốc độ bán hằng ngày để biết trong số hàng còn lại, bao nhiêu có thể bán kịp trước khi hết hạn. Hai nhánh này gặp nhau ở màn hình xử lý: người dùng thấy lô hàng rủi ro cao, mở ngăn xử lý và chọn một trong ba hành động là khuyến mãi, điều chuyển hoặc kiểm kê.

Sau khi hành động được thực hiện, dữ liệu quay lại hệ thống. Điều chuyển hoàn tất sinh hai dòng giao dịch kho, làm thay đổi tồn kho ở cả hai cửa hàng. Khuyến mãi làm thay đổi giá bán và do đó thay đổi doanh thu ghi nhận. Kiểm kê điều chỉnh số lượng thực tế. Tất cả các thay đổi này lại chảy vào dữ liệu bán hàng và tồn kho, làm đầu vào cho vòng dự báo tiếp theo. Vòng lặp khép kín này là điều mà các công cụ rời rạc không làm được.

### 1.5.3. Kết luận chương

Chương này đã trình bày bối cảnh của bài toán hao hụt trong chuỗi cung ứng thực phẩm, khảo sát bốn nhóm giải pháp hiện có và chỉ ra bốn khoảng trống cần lấp. Kết quả khảo sát cho thấy không có nhóm giải pháp nào vừa đủ sâu về nghiệp vụ vừa phù hợp về chi phí cho chuỗi quy mô vừa. Đề tài đề xuất xây dựng FreshChain AI với kiến trúc ba tầng, nghiệp vụ đóng gói trong Stored Procedure và bốn mô-đun chính tương ứng với bốn khoảng trống.

Chương tiếp theo sẽ trình bày cơ sở lý thuyết để hiện thực hóa đề xuất này. Trọng tâm là bốn nội dung: lý thuyết chuỗi cung ứng thực phẩm và nguyên tắc FEFO; bài toán dự báo nhu cầu và ba họ mô hình Prophet, XGBoost, ARIMA; thuật toán ghép cặp tham lam dùng cho gợi ý điều chuyển; và nguyên lý hoạt động của mô hình ngôn ngữ lớn dùng cho trợ lý ảo.


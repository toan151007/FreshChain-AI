# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ SỬ DỤNG

## 2.1. Chuỗi cung ứng thực phẩm và bài toán hao hụt

### 2.1.1. Khái niệm chuỗi cung ứng và dòng chảy vật chất

Chuỗi cung ứng là tập hợp các tổ chức, con người, hoạt động, thông tin và nguồn lực liên quan đến việc chuyển sản phẩm hoặc dịch vụ từ nhà cung cấp đến khách hàng. Trong chuỗi cung ứng bán lẻ, có ba dòng chảy song song. Dòng chảy vật chất đi từ nhà sản xuất qua kho trung tâm, kho khu vực, cửa hàng, đến tay người tiêu dùng. Dòng chảy thông tin đi ngược chiều, từ dữ liệu bán hàng ở cửa hàng quay về bộ phận mua hàng và nhà cung cấp. Dòng chảy tài chính đi từ người tiêu dùng qua cửa hàng về nhà cung cấp, kèm theo các khoản chi phí vận hành.

Giá trị của một hệ thống thông tin nằm ở chỗ làm cho dòng thông tin nhanh và chính xác hơn dòng vật chất. Nếu thông tin về nhu cầu đến chậm hơn hàng hóa, doanh nghiệp sẽ nhập hàng theo cảm tính. Nếu thông tin về tồn kho không chính xác, doanh nghiệp sẽ nhập trùng hoặc bỏ sót. Nếu thông tin về hạn sử dụng không được chia sẻ giữa các cửa hàng, hàng cận hạn ở nơi này sẽ bị bỏ trong khi nơi khác vẫn đặt hàng mới. Vì vậy, bài toán kỹ thuật của đề tài thực chất là bài toán tổ chức dòng thông tin.

Trong phạm vi đề tài, chuỗi cung ứng được mô hình hóa với bốn thực thể chính: cửa hàng, sản phẩm, lô hàng và giao dịch. Cửa hàng là điểm bán, có sức chứa và nhu cầu riêng. Sản phẩm là mặt hàng được bán, thuộc một nhóm hàng và có đơn vị tính. Lô hàng là tập hợp sản phẩm cùng ngày hết hạn nằm tại một cửa hàng, là đơn vị nhỏ nhất để quản lý hạn sử dụng. Giao dịch là mọi sự kiện làm thay đổi số lượng: nhập kho, bán, điều chuyển, kiểm kê, hủy.

### 2.1.2. Nguyên tắc FEFO và vòng đời của lô hàng

FEFO là viết tắt của First Expired First Out, nghĩa là hàng hết hạn trước phải được xuất trước. Nguyên tắc này khác với FIFO (First In First Out, hàng nhập trước xuất trước) ở chỗ nó ưu tiên ngày hết hạn thay vì ngày nhập. Với hàng tươi sống, hai nguyên tắc này thường trùng nhau nhưng không phải lúc nào cũng vậy: một lô sữa nhập sau có thể có hạn sử dụng gần hơn lô nhập trước, do nhà cung cấp giao hàng tồn. Nếu áp dụng FIFO máy móc, cửa hàng sẽ bán lô còn hạn lâu và để lô cận hạn hỏng.

Trong cơ sở dữ liệu, FEFO được hiện thực bằng cách lưu mỗi lô thành một dòng riêng trong bảng tồn kho, với khóa duy nhất gồm cửa hàng, sản phẩm và ngày hết hạn. Khi cần xuất hàng, procedure sắp xếp các lô theo ngày hết hạn tăng dần và trừ dần từng lô cho đến khi đủ số lượng. Cách làm này đòi hỏi bảng tồn kho phải chi tiết đến cấp lô, không được gộp thành một dòng tổng hợp cho mỗi cặp sản phẩm – cửa hàng. Đây là quyết định thiết kế quan trọng, được trình bày kỹ ở Chương 3.

Vòng đời của một lô hàng gồm năm trạng thái. Trạng thái thứ nhất là mới nhập: lô được tạo với số lượng, ngày nhận và ngày hết hạn. Trạng thái thứ hai là đang bán: số lượng giảm dần theo từng giao dịch bán. Trạng thái thứ ba là cận hạn: khi số ngày còn lại nhỏ hơn ngưỡng cảnh báo, hệ thống sinh cảnh báo và đề xuất hành động. Trạng thái thứ tư là đã xử lý: lô được bán hết, được điều chuyển sang cửa hàng khác, hoặc được giảm giá. Trạng thái thứ năm là hết hạn: số ngày còn lại âm, lô không còn giá trị bán và phải tiêu hủy.

Mỗi chuyển trạng thái cần được ghi nhận. Nếu chỉ cập nhật số lượng mà không ghi giao dịch, hệ thống mất khả năng truy vết: không biết ai đã xuất, xuất vì lý do gì, vào thời điểm nào. Vì vậy, bảng giao dịch kho được thiết kế để ghi mọi thay đổi, với loại giao dịch, số lượng, tham chiếu đến chứng từ gốc và thời điểm. Bảng tồn kho giữ trạng thái hiện tại, bảng giao dịch giữ lịch sử. Hai bảng này phải luôn khớp nhau, và việc ghi phải nằm trong cùng một transaction để tránh trạng thái nửa vời.

### 2.1.3. Các nguồn gây hao hụt và cách đo

Hao hụt trong chuỗi bán lẻ thực phẩm có bốn nguồn chính. Nguồn thứ nhất là hết hạn: hàng không bán kịp trước ngày hết hạn. Đây là nguồn lớn nhất và cũng là nguồn mà hệ thống có thể tác động trực tiếp. Nguồn thứ hai là hư hỏng vật lý: hàng bị dập, vỡ, ẩm trong quá trình vận chuyển hoặc bảo quản. Nguồn thứ ba là sai lệch tồn kho: số liệu trên hệ thống không khớp với thực tế do nhập sai, bán sót hoặc mất cắp. Nguồn thứ tư là tồn kho quá mức: hàng còn hạn nhưng không bán được vì đặt quá nhiều, dẫn đến phải giảm giá sâu hoặc chuyển sang kênh khác.

Đề tài tập trung vào nguồn thứ nhất và thứ tư, vì hai nguồn này có thể dự báo và phòng ngừa bằng dữ liệu. Nguồn thứ hai và thứ ba được ghi nhận qua giao dịch kiểm kê và điều chỉnh, nhưng không nằm trong phạm vi mô hình hóa.

Cách đo hao hụt được thiết kế theo ba cấp. Cấp thứ nhất là số lượng: bao nhiêu đơn vị hàng bị mất. Cấp thứ hai là giá trị: số lượng nhân với giá vốn, cho biết thiệt hại thực tế. Cấp thứ ba là tỷ lệ: giá trị thiệt hại chia cho tổng giá trị tồn kho, cho phép so sánh giữa các cửa hàng có quy mô khác nhau. Ba cấp này tương ứng với ba chỉ số trong báo cáo rủi ro: số lô cần xử lý, giá trị nguy cơ hao hụt và tỷ lệ hao hụt.

Điểm khó của việc đo là phân biệt giữa "hàng sẽ hỏng" và "hàng có thể cứu". Một lô còn mười ngày nhưng tốc độ bán chỉ đủ bán một nửa thì một nửa là nguy cơ, một nửa là an toàn. Nếu đánh giá cả lô là nguy cơ, con số sẽ bị phóng đại và mất tính thuyết phục. Nếu đánh giá cả lô là an toàn, hệ thống sẽ bỏ sót hành động cần thiết. Vì vậy, công thức được thiết kế để ước lượng phần bán được dựa trên tốc độ bán hằng ngày và số ngày còn lại, phần còn lại mới tính là nguy cơ. Công thức này được trình bày chi tiết ở mục 3.6.1.

## 2.2. Bài toán dự báo nhu cầu

### 2.2.1. Định nghĩa và ký hiệu

Bài toán dự báo nhu cầu được phát biểu như sau. Cho chuỗi quan sát y_1, y_2, …, y_T là số lượng bán của một cặp sản phẩm – cửa hàng theo từng ngày, cần tìm hàm f sao cho dự báo y_{T+1}, …, y_{T+H} có sai số nhỏ nhất theo một độ đo cho trước, với H là khoảng dự báo (horizon). Trong đề tài, H bằng 30 ngày, T tương ứng với toàn bộ giai đoạn 2022–2026 và số cặp là 100.

Có hai cách tiếp cận. Cách thứ nhất là dự báo trực tiếp: huấn luyện một mô hình cho từng khoảng cách dự báo, tức là 30 mô hình cho 30 ngày. Cách thứ hai là dự báo đệ quy: huấn luyện một mô hình cho một bước, sau đó dùng dự báo của bước trước làm đầu vào cho bước sau. Prophet thuộc nhóm thứ nhất vì nó mô hình hóa hàm của thời gian và có thể sinh giá trị cho bất kỳ ngày nào. XGBoost với đặc trưng trễ thuộc nhóm thứ hai, vì muốn dự báo ngày mai cần biết hôm nay, muốn dự báo ngày kia cần biết ngày mai – mà ngày mai lại là dự báo.

Sự khác biệt này có hệ quả lớn về sai số. Với dự báo đệ quy, sai số của bước trước được đưa vào làm đầu vào cho bước sau, nên sai số tích lũy theo cấp số nhân. Với dự báo trực tiếp bằng hàm thời gian, không có tích lũy sai số kiểu đó, nhưng mô hình phải đủ linh hoạt để nắm được xu hướng và mùa vụ. Đây là lý do cốt lõi khiến Prophet vượt XGBoost trong bài toán ba mươi ngày, dù XGBoost thường mạnh hơn ở dự báo một bước.

### 2.2.2. Các thành phần của chuỗi thời gian

Một chuỗi thời gian bán lẻ thường được phân rã thành bốn thành phần. Thành phần xu hướng (trend) là chiều biến động dài hạn, có thể tăng, giảm hoặc phẳng. Thành phần mùa vụ (seasonality) là dao động lặp lại theo chu kỳ cố định: theo tuần, theo tháng, theo quý hoặc theo năm. Thành phần ngày lễ (holiday) là ảnh hưởng của các ngày đặc biệt không lặp lại theo chu kỳ đều. Thành phần nhiễu (noise) là phần còn lại, không giải thích được bằng ba thành phần trên.

Việc phân rã có ý nghĩa thực tiễn. Nếu biết doanh số tăng chủ yếu do xu hướng, nhà quản lý nên tăng lượng đặt hàng dài hạn. Nếu biết doanh số tăng do mùa vụ, nhà quản lý nên điều chỉnh theo mùa chứ không thay đổi chính sách tồn kho. Nếu biết doanh số tăng do một ngày lễ cụ thể, nhà quản lý nên chuẩn bị riêng cho ngày đó. Mô hình Prophet được thiết kế chính xác để tách ba thành phần đầu tiên một cách tường minh, nhờ vậy kết quả không chỉ là con số dự báo mà còn là lời giải thích.

Trong bộ dữ liệu Walmart, thành phần mùa vụ theo tuần rất rõ: lượng bán cuối tuần cao hơn ngày thường. Thành phần mùa vụ theo năm cũng rõ nhưng tác động tương đối đồng đều giữa các sản phẩm, nên không dùng được để phân biệt sản phẩm nào có mùa vụ mạnh. Thành phần ngày lễ có ảnh hưởng nhưng không lớn bằng hai thành phần trên. Đặc điểm này được phát hiện trong quá trình phân tích dữ liệu và ảnh hưởng đến cách chọn sản phẩm huấn luyện: chọn theo doanh số năm và độ đa dạng nhóm hàng, không chọn theo hệ số biến động mùa vụ.

### 2.2.3. Chia tập huấn luyện và kiểm thử

Có ba cách chia dữ liệu phổ biến. Cách thứ nhất là chia ngẫu nhiên theo tỷ lệ, ví dụ 80% huấn luyện và 20% kiểm thử. Cách này phù hợp với dữ liệu không có thứ tự thời gian, nhưng sai lầm với chuỗi thời gian vì dữ liệu tương lai có thể rơi vào tập huấn luyện, gây rò rỉ thông tin. Cách thứ hai là chia theo mốc ngày: huấn luyện trên giai đoạn trước mốc, kiểm thử trên giai đoạn sau mốc. Cách này phản ánh đúng tình huống thực tế là dự báo tương lai từ quá khứ. Cách thứ ba là kiểm thử cuốn (rolling origin), huấn luyện lại nhiều lần với các mốc khác nhau.

Đề tài chọn cách thứ hai với mốc ngày 01/10/2017 theo lịch gốc, tương đương 01/10/2026 sau khi dời lịch. Cụ thể, dữ liệu từ 2013 đến hết tháng 9/2017 dùng để huấn luyện (1.734 ngày), dữ liệu tháng 10 đến tháng 12/2017 dùng để kiểm thử (92 ngày). Cách chia này có hai lợi ích. Thứ nhất, tập kiểm thử rơi vào quý bốn, là giai đoạn có mùa vụ lễ hội mạnh, nên đánh giá được khả năng bắt mùa vụ của mô hình. Thứ hai, mốc ngày dễ giải thích với người đọc báo cáo, không cần trình bày quy trình ngẫu nhiên hóa.

Một chi tiết kỹ thuật quan trọng là phải tái lập chỉ mục chuỗi thời gian trước khi huấn luyện. View doanh số theo ngày chỉ có dòng cho những ngày phát sinh giao dịch. Nếu một ngày không có giao dịch, ngày đó không xuất hiện, làm cho các hàm trễ và trung bình động bị lệch. Vì vậy, mỗi chuỗi được tái lập chỉ mục về đủ 1.826 ngày và những ngày thiếu được điền bằng 0. Việc điền 0 là quyết định có chủ ý: nó phản ánh sự thật là ngày đó không bán được, chứ không phải dữ liệu bị thiếu. Đây cũng là nơi hiện tượng nhu cầu bị kiểm duyệt (censored demand) xuất hiện trong thực tế, dù bộ dữ liệu Kaggle không có hiện tượng này.

### 2.2.4. Các độ đo sai số

Ba độ đo được dùng trong đề tài là RMSE, MAE và MAPE. RMSE (Root Mean Squared Error) là căn bậc hai của trung bình bình phương sai số. Công thức: RMSE = căn bậc hai của (1/n) nhân tổng từ i bằng 1 đến n của (y_i trừ ŷ_i) bình phương. RMSE phạt nặng các sai số lớn vì bình phương làm tăng trọng số của chúng. Độ đo này phù hợp khi chi phí của một sai số lớn cao hơn nhiều lần chi phí của nhiều sai số nhỏ, ví dụ khi dự báo sai một ngày bán cao điểm có thể dẫn đến hết hàng.

MAE (Mean Absolute Error) là trung bình trị tuyệt đối của sai số. Công thức: MAE = (1/n) nhân tổng từ i bằng 1 đến n của trị tuyệt đối của (y_i trừ ŷ_i). MAE dễ hiểu vì cùng đơn vị với dữ liệu: nếu MAE bằng 7,94 thì trung bình mỗi dự báo lệch 7,94 đơn vị. MAE ít bị ảnh hưởng bởi ngoại lai hơn RMSE, nên hữu ích khi dữ liệu có nhiều ngày bất thường.

MAPE (Mean Absolute Percentage Error) là trung bình tỷ lệ sai số tuyệt đối. Công thức: MAPE = (100/n) nhân tổng từ i bằng 1 đến n của trị tuyệt đối của ((y_i trừ ŷ_i) chia y_i). MAPE có ưu điểm là không phụ thuộc đơn vị, cho phép so sánh giữa các sản phẩm có quy mô khác nhau. Nhược điểm là không xác định khi y_i bằng 0 và bị phóng đại khi y_i rất nhỏ. Với bộ dữ liệu Walmart, đã kiểm tra có 0 ngày bán bằng 0, nên MAPE tính được an toàn. Đây là lý do đề tài vẫn báo cáo MAPE dù biết nhược điểm của nó.

Ngoài ba độ đo trên, đề tài còn dùng số cặp thắng để đánh giá. Với mỗi cặp sản phẩm – cửa hàng, so sánh RMSE của ba mô hình và ghi nhận mô hình nào thấp nhất. Cách đánh giá này bổ sung cho trung bình, vì một mô hình có thể có trung bình tốt nhưng thua ở nhiều cặp do một vài cặp sai số rất thấp kéo trung bình xuống. Kết quả 97/100 của Prophet cho thấy ưu thế không chỉ ở trung bình mà ở hầu hết các cặp.

> [Hình 2.1] Phân rã chuỗi thời gian thành xu hướng, mùa vụ và phần dư

## 2.3. Mô hình Prophet

### 2.3.1. Nguồn gốc và triết lý thiết kế

Prophet được phát triển tại Facebook và công bố năm 2017, sau đó công bố chi tiết trong bài báo "Forecasting at Scale" của Taylor và Letham trên The American Statistician năm 2018. Mục tiêu của mô hình không phải là đạt sai số thấp nhất trên các cuộc thi dự báo, mà là cung cấp một công cụ dự báo tự động, dễ hiểu và có thể vận hành ở quy mô lớn với hàng triệu chuỗi thời gian.

Triết lý thiết kế của Prophet xuất phát từ quan sát thực tế: phần lớn chuỗi thời gian trong doanh nghiệp có ba đặc điểm. Thứ nhất, chúng có xu hướng dài hạn với những điểm thay đổi đột ngột. Thứ hai, chúng có mùa vụ lặp lại theo nhiều chu kỳ. Thứ ba, chúng chịu ảnh hưởng của các sự kiện đặc biệt. Thay vì dùng một mô hình tổng quát phức tạp, Prophet xây dựng một mô hình cộng có cấu trúc rõ ràng, trong đó mỗi thành phần tương ứng với một đặc điểm trên. Nhờ vậy, người dùng có thể hiểu và điều chỉnh từng thành phần.

Một khác biệt quan trọng so với ARIMA là Prophet không yêu cầu chuỗi phải dừng. ARIMA cần lấy sai phân để loại xu hướng, và việc chọn bậc sai phân là một bước thủ công. Prophet mô hình hóa xu hướng trực tiếp bằng hàm tuyến tính có điểm thay đổi, nên không cần biến đổi chuỗi. Điều này làm giảm rào cản sử dụng và giảm rủi ro chọn sai bậc.

### 2.3.2. Công thức phân rã

Prophet giả định giá trị quan sát tại thời điểm t là tổng của bốn thành phần:

y(t) = g(t) + s(t) + h(t) + ε_t

Trong đó g(t) là hàm xu hướng, s(t) là hàm mùa vụ, h(t) là hàm ảnh hưởng của ngày lễ và ε_t là sai số ngẫu nhiên. Giả định cộng này có nghĩa là ảnh hưởng của mùa vụ không phụ thuộc vào độ lớn của xu hướng. Với dữ liệu bán lẻ có biên độ mùa vụ tăng theo quy mô, giả định cộng không phù hợp; khi đó Prophet hỗ trợ chế độ nhân, trong đó các thành phần được nhân thay vì cộng.

Trong đề tài, chế độ được chọn là nhân (multiplicative). Lý do là doanh số của các sản phẩm có quy mô rất khác nhau: có sản phẩm bán gần 1.000 đơn vị mỗi ngày, có sản phẩm chỉ vài trăm. Nếu dùng chế độ cộng, biên độ mùa vụ sẽ giống nhau cho mọi sản phẩm, điều này không đúng với thực tế. Chế độ nhân cho phép biên độ mùa vụ tỷ lệ với mức doanh số, phù hợp hơn với dữ liệu bán lẻ.

### 2.3.3. Hàm xu hướng và điểm thay đổi

Hàm xu hướng tuyến tính có điểm thay đổi được viết như sau:

g(t) = (k + a(t)^T δ) · t + (m + a(t)^T γ)

Trong đó k là tốc độ tăng cơ sở, δ là vector điều chỉnh tốc độ tại các điểm thay đổi, m là giao điểm cơ sở, γ là vector điều chỉnh giao điểm, và a(t) là vector chỉ báo cho biết thời điểm t nằm sau những điểm thay đổi nào. Khi thời điểm t vượt qua một điểm thay đổi, tốc độ tăng được cộng thêm một lượng δ_j và giao điểm được điều chỉnh tương ứng để hàm liên tục.

Điểm thay đổi (changepoint) là thời điểm mà xu hướng thay đổi đột ngột. Prophet đặt trước một số lượng điểm thay đổi tiềm năng, mặc định là 25 điểm phân bố đều trong giai đoạn huấn luyện. Mỗi điểm có một tham số δ_j được điều chỉnh trong quá trình huấn luyện. Để tránh mô hình bám nhiễu, Prophet đặt tiên nghiệm Laplace lên δ_j, với độ rộng do tham số changepoint_prior_scale điều khiển.

Tham số changepoint_prior_scale (viết tắt cps) quyết định độ linh hoạt của xu hướng. Giá trị lớn cho phép xu hướng thay đổi mạnh, dễ bám nhiễu. Giá trị nhỏ làm xu hướng mượt, có thể bỏ sót thay đổi thật. Trong đề tài, giá trị được chọn là 0,01 sau quá trình thử nghiệm. Giá trị này nhỏ hơn mặc định 0,05, nghĩa là mô hình được yêu cầu giữ xu hướng ổn định hơn. Lý do là dữ liệu bán lẻ có nhiều biến động ngắn hạn không phản ánh thay đổi cấu trúc, nên cần giảm độ nhạy.

Việc chọn cps được thực hiện trên tập validation, không trên tập test. Cụ thể, dữ liệu huấn luyện được chia tiếp thành hai phần: phần đầu để huấn luyện và phần cuối để validation. Các giá trị cps được thử từ 0,001 đến 0,5, sau đó chọn giá trị cho RMSE validation thấp nhất. Chỉ sau khi chọn xong mới đánh giá trên tập test. Nguyên tắc này quan trọng vì nếu chọn trên test, con số báo cáo sẽ đẹp hơn nhưng không còn trung thực.

### 2.3.4. Hàm mùa vụ và chuỗi Fourier

Hàm mùa vụ được biểu diễn bằng chuỗi Fourier:

s(t) = tổng từ n bằng 1 đến N của (a_n · cos(2πnt/P) + b_n · sin(2πnt/P))

Trong đó P là chu kỳ (7 cho tuần, 365,25 cho năm) và N là bậc Fourier, quyết định độ mịn của đường cong mùa vụ. Với N bằng 1, mùa vụ chỉ là một sóng sin đơn giản. Với N bằng 10, mùa vụ có thể mô tả được các đỉnh và đáy phức tạp hơn. Với N quá lớn, mô hình có thể bám nhiễu.

Tham số yearly_seasonality trong Prophet nhận ba dạng giá trị: True, False hoặc một số nguyên. Khi đặt True, Prophet dùng bậc mặc định là 10. Khi đặt một số nguyên, đó chính là bậc Fourier. Trong đề tài, giá trị được đặt là 20, tức là bậc Fourier cao gấp đôi mặc định. Lý do là dữ liệu bán lẻ có nhiều đỉnh mùa vụ trong năm, đặc biệt quanh các dịp lễ, nên cần độ phân giải cao hơn.

Một bài học quan trọng được rút ra trong quá trình thử nghiệm: yearly_seasonality=True chính là yearly_seasonality=10, nên 18 lần chạy tham số chỉ cho ra 12 kết quả khác nhau. Điều này cho thấy cần hiểu rõ ngữ nghĩa của tham số thay vì thử mù. Bài học này được ghi lại trong tài liệu dự án và trình bày ở Chương 5.

Ngoài mùa vụ năm, Prophet tự động bật mùa vụ tuần khi dữ liệu có ít nhất hai tuần. Mùa vụ tuần có bậc Fourier mặc định là 3, đủ để mô tả sự khác biệt giữa các ngày trong tuần. Với dữ liệu Walmart, mùa vụ tuần đóng vai trò quan trọng vì lượng bán cuối tuần cao hơn rõ rệt. Mùa vụ ngày (daily) không được bật vì dữ liệu là theo ngày, không có giờ.

### 2.3.5. Thành phần ngày lễ

Thành phần ngày lễ được viết:

h(t) = tổng từ i của (κ_i · 1(t thuộc D_i))

Trong đó D_i là tập các ngày thuộc dịp lễ thứ i và κ_i là mức ảnh hưởng của dịp lễ đó. Hàm chỉ báo 1(t thuộc D_i) bằng 1 nếu ngày t thuộc dịp lễ và bằng 0 nếu không. Mỗi dịp lễ có thể kéo dài nhiều ngày, ví dụ lễ Tạ ơn kéo dài bốn ngày, lễ Giáng sinh kéo dài vài ngày.

Đề tài sử dụng bộ ngày lễ Hoa Kỳ vì dữ liệu gốc là dữ liệu bán lẻ Walmart. Bộ ngày lễ này được dùng chung cho cả Prophet và XGBoost để bảo đảm so sánh công bằng. Nếu Prophet được dùng ngày lễ còn XGBoost thì không, kết quả so sánh sẽ không còn ý nghĩa. Đây là nguyên tắc kiểm soát biến trong thực nghiệm.

Một điểm cần lưu ý là ngày lễ Việt Nam khác ngày lễ Hoa Kỳ. Khi triển khai thực tế tại Việt Nam, bộ ngày lễ cần được thay bằng Tết Nguyên Đán, Giỗ Tổ, Quốc khánh, cùng các dịp mua sắm như Black Friday, 8/3, 20/10. Việc này không ảnh hưởng đến kiến trúc hệ thống, chỉ cần thay tệp cấu hình ngày lễ. Đây là hướng phát triển được nêu ở Chương 5.

### 2.3.6. Ước lượng tham số và khoảng tin cậy

Prophet ước lượng tham số bằng phương pháp cực đại hóa tiên nghiệm (MAP), không phải ước lượng hợp lý cực đại thuần túy. Cụ thể, hàm mục tiêu là tổng của log hợp lý và log tiên nghiệm:

log p(θ | y) tỷ lệ với log p(y | θ) + log p(θ)

Việc thêm tiên nghiệm giúp ổn định hóa ước lượng khi dữ liệu ít hoặc khi có nhiều tham số. Tiên nghiệm được đặt trên các tham số xu hướng và mùa vụ, với độ rộng do các tham số prior_scale điều khiển. Quá trình tối ưu được thực hiện bằng Stan, một ngôn ngữ lập trình xác suất dùng phương pháp biến phân hoặc Markov chain Monte Carlo. Prophet dùng phương pháp tối ưu L-BFGS để tìm điểm MAP, nhanh hơn MCMC và đủ tốt cho bài toán dự báo.

Khoảng tin cậy được sinh bằng cách mô phỏng: Prophet lấy mẫu từ phân phối hậu nghiệm của các tham số, sau đó sinh nhiều chuỗi dự báo và lấy phân vị. Mặc định khoảng tin cậy là 80%, có thể đổi bằng tham số interval_width. Trong đề tài, khoảng tin cậy được dùng để hiển thị dải mờ quanh đường dự báo trên biểu đồ, giúp người dùng thấy được mức độ không chắc chắn. Tuy nhiên, khoảng này chỉ phản ánh bất định của mô hình, không bao gồm bất định do thay đổi cấu trúc thị trường.

### 2.3.7. Ưu điểm và nhược điểm

Ưu điểm thứ nhất của Prophet là khả năng xử lý mùa vụ nhiều chu kỳ một cách tự nhiên. Không cần cấu hình thủ công bậc sai phân mùa vụ như SARIMA, chỉ cần bật mùa vụ tuần và năm. Ưu điểm thứ hai là khả năng chịu dữ liệu thiếu và ngoại lai tốt hơn ARIMA, nhờ cơ chế ước lượng MAP và tiên nghiệm. Ưu điểm thứ ba là khả năng diễn giải: từng thành phần có thể vẽ riêng, giúp giải thích vì sao dự báo tăng hoặc giảm. Ưu điểm thứ tư là tốc độ huấn luyện nhanh, phù hợp khi cần huấn luyện lại hàng trăm chuỗi.

Nhược điểm thứ nhất là giả định về cấu trúc: Prophet giả định xu hướng tuyến tính từng khúc và mùa vụ lặp lại ổn định. Với dữ liệu có xu hướng phi tuyến mạnh hoặc mùa vụ thay đổi theo thời gian, mô hình có thể kém chính xác. Nhược điểm thứ hai là không tận dụng được các biến ngoại sinh như giá, khuyến mãi, thời tiết, trừ khi đưa vào thành phần hồi quy bổ sung. Nhược điểm thứ ba là khoảng tin cậy có thể hẹp hơn thực tế khi có thay đổi cấu trúc. Nhược điểm thứ tư là việc chọn tham số vẫn cần thử nghiệm, chưa hoàn toàn tự động.

Với bài toán của đề tài, các ưu điểm vượt trội hơn các nhược điểm. Dữ liệu bán lẻ Walmart có xu hướng tương đối ổn định, mùa vụ rõ và không có biến ngoại sinh. Đây chính là điều kiện lý tưởng cho Prophet, và kết quả thực nghiệm 97/100 cặp xác nhận điều đó.

> [Hình 2.2] Các thành phần của mô hình Prophet: xu hướng, mùa vụ tuần, mùa vụ năm và ngày lễ

## 2.4. Mô hình XGBoost

### 2.4.1. Nguyên lý gradient boosting

XGBoost (Extreme Gradient Boosting) là một hiện thực hóa của phương pháp gradient boosting, được Tianqi Chen và Carlos Guestrin công bố năm 2016. Ý tưởng cơ bản là xây dựng một mô hình mạnh bằng cách cộng dồn nhiều mô hình yếu, trong đó mỗi mô hình mới được huấn luyện để sửa sai số của các mô hình trước. Mô hình yếu ở đây là cây quyết định nông.

Về mặt toán học, mục tiêu của XGBoost là tối thiểu hóa:

L(φ) = tổng từ i của l(y_i, ŷ_i) + tổng từ k của Ω(f_k)

Trong đó l là hàm mất mát đo sai số giữa giá trị thật và dự báo, Ω là hàm phạt độ phức tạp của cây. Hàm phạt được định nghĩa:

Ω(f) = γT + ½λ||w||²

Trong đó T là số lá của cây, w là vector trọng số tại các lá, γ là tham số phạt số lá và λ là tham số phạt độ lớn trọng số. Việc thêm hàm phạt giúp mô hình không quá khớp dữ liệu huấn luyện.

XGBoost sử dụng xấp xỉ bậc hai của hàm mất lát để tìm cây tối ưu. Cụ thể, với mỗi lần chia nhánh, mô hình tính độ lợi (gain) dựa trên đạo hàm bậc một và bậc hai của hàm mất mát. Công thức độ lợi có dạng:

Gain = ½ · [G_L²/(H_L + λ) + G_R²/(H_R + λ) − (G_L + G_R)²/(H_L + H_R + λ)] − γ

Trong đó G_L, G_R là tổng đạo hàm bậc một của các mẫu bên trái và bên phải, H_L, H_R là tổng đạo hàm bậc hai. Công thức này cho phép đánh giá chất lượng của mỗi lần chia mà không cần huấn luyện lại toàn bộ cây, nhờ vậy XGBoost rất nhanh.

### 2.4.2. Đặc trưng trễ và đặc trưng cuốn

Với bài toán chuỗi thời gian, XGBoost không tự hiểu thứ tự thời gian. Thứ tự phải được mã hóa thành đặc trưng. Đề tài sử dụng nhóm đặc trưng sau:

- Đặc trưng trễ: lag_1 đến lag_7, lag_14, lag_28 là số lượng bán của 1, 2, …, 7, 14 và 28 ngày trước.
- Đặc trưng trung bình động: roll_mean_7 và roll_mean_28 là trung bình số lượng bán trong 7 và 28 ngày gần nhất.
- Đặc trưng lịch: dow là thứ trong tuần, month là tháng, is_weekend là cờ cuối tuần.
- Đặc trưng xu hướng: trend là chỉ số thời gian tăng dần, giúp mô hình nắm được xu hướng dài hạn.
- Đặc trưng ngày lễ: is_holiday là cờ ngày lễ, dùng cùng bộ ngày lễ với Prophet.

Với các đặc trưng này, mô hình học được quy luật: nếu bảy ngày trước bán nhiều và thứ trong tuần là thứ bảy thì hôm nay có thể bán nhiều. Cách học này rất hiệu quả khi dự báo một bước, vì các đặc trưng trễ đều là dữ liệu thật.

### 2.4.3. Vì sao XGBoost suy giảm khi dự báo ba mươi ngày

Vấn đề xuất hiện khi dự báo nhiều bước. Muốn dự báo ngày T+1, mô hình cần lag_1 là giá trị ngày T, có thật. Muốn dự báo ngày T+2, mô hình cần lag_1 là giá trị ngày T+1, nhưng giá trị này chưa có, phải dùng dự báo. Muốn dự báo ngày T+3, mô hình cần lag_1 là dự báo ngày T+2 và lag_2 là dự báo ngày T+1. Cứ như vậy, đến ngày T+30, toàn bộ đầu vào đều là dự báo.

Sai số tích lũy theo cơ chế sau. Gọi e_t là sai số ở bước t. Vì đầu vào của bước t+1 chứa dự báo của bước t, sai số e_t được truyền vào và có thể bị khuếch đại bởi hệ số học được. Nếu hệ số này lớn hơn 1, sai số tăng theo cấp số nhân. Trong thực tế, hệ số thường nhỏ hơn 1 nhưng vẫn đủ để sau ba mươi bước, sai số lớn hơn nhiều so với một bước. Đây là hiện tượng quen thuộc trong lý thuyết chuỗi thời gian, gọi là error accumulation.

Có ba cách giảm vấn đề. Cách thứ nhất là dự báo trực tiếp: huấn luyện 30 mô hình, mỗi mô hình dự báo một khoảng cách, đầu vào chỉ dùng dữ liệu thật. Cách này tốn 30 lần thời gian huấn luyện và không chia sẻ thông tin giữa các khoảng cách. Cách thứ hai là dùng mô hình lai: dùng XGBoost dự báo phần dư sau khi đã loại xu hướng và mùa vụ bằng phương pháp thống kê. Cách thứ ba là chấp nhận sai số và chỉ dùng XGBoost cho dự báo ngắn.

Đề tài chọn cách thứ ba trong phạm vi so sánh, vì mục tiêu là đánh giá trung thực ba họ mô hình trong điều kiện tiêu chuẩn, không phải tối ưu riêng cho XGBoost. Kết quả là XGBoost thắng 3/100 cặp, đều là những cặp có chuỗi tương đối ổn định và ít mùa vụ. Đây là kết quả phù hợp với lý thuyết và được phân tích kỹ ở Chương 4.

### 2.4.4. Ưu điểm và nhược điểm

Ưu điểm của XGBoost là khả năng tận dụng nhiều loại đặc trưng, kể cả đặc trưng ngoại sinh; khả năng xử lý dữ liệu thiếu; tốc độ huấn luyện nhanh nhờ tối ưu hóa cây; và độ chính xác cao trong nhiều bài toán dự báo một bước. Nhược điểm là không hiểu thời gian một cách tự nhiên, cần tạo đặc trưng thủ công; suy giảm khi dự báo nhiều bước; và khó diễn giải hơn Prophet khi có hàng trăm cây.

Trong bối cảnh đề tài, XGBoost là mô hình đối chứng quan trọng. Nếu chỉ chạy Prophet, người đọc không biết Prophet có thực sự tốt hay chỉ là lựa chọn duy nhất. Việc chạy thêm XGBoost và ARIMA, với cùng dữ liệu và cùng cách chia tập, tạo ra bằng chứng so sánh. Kết quả đảo ngược kỳ vọng ban đầu là một phát hiện có giá trị, được trình bày trung thực.

## 2.5. Mô hình ARIMA

### 2.5.1. Cấu trúc và công thức

ARIMA là viết tắt của AutoRegressive Integrated Moving Average, gồm ba thành phần: tự hồi quy (AR), lấy sai phân (I) và trung bình động (MA). Mô hình được ký hiệu ARIMA(p, d, q), trong đó p là bậc tự hồi quy, d là bậc sai phân và q là bậc trung bình động.

Công thức tổng quát:

φ(B) · (1 − B)^d · y_t = θ(B) · ε_t

Trong đó B là toán tử lùi (B·y_t = y_{t−1}), φ(B) = 1 − φ_1·B − … − φ_p·B^p là đa thức tự hồi quy, θ(B) = 1 + θ_1·B + … + θ_q·B^q là đa thức trung bình động, và ε_t là nhiễu trắng. Thành phần (1 − B)^d thực hiện lấy sai phân bậc d để loại xu hướng.

Ý nghĩa của ba thành phần như sau. Thành phần AR nói rằng giá trị hôm nay phụ thuộc vào các giá trị quá khứ. Thành phần I nói rằng chuỗi cần được biến đổi để trở nên dừng trước khi mô hình hóa. Thành phần MA nói rằng giá trị hôm nay phụ thuộc vào các sai số quá khứ. Với dữ liệu bán lẻ có xu hướng, thường cần d bằng 1. Với dữ liệu có mùa vụ, cần thêm thành phần mùa vụ, tạo thành SARIMA.

### 2.5.2. Tính dừng và kiểm định

Tính dừng (stationarity) là điều kiện quan trọng của ARIMA. Một chuỗi được gọi là dừng nếu trung bình và phương sai không đổi theo thời gian, và tự hiệp phương sai chỉ phụ thuộc vào khoảng cách giữa hai thời điểm, không phụ thuộc vào vị trí. Chuỗi có xu hướng không dừng vì trung bình thay đổi. Chuỗi có phương sai tăng dần cũng không dừng.

Để kiểm tra tính dừng, có thể dùng kiểm định Augmented Dickey-Fuller (ADF). Giả thuyết không của kiểm định là chuỗi có nghiệm đơn vị, tức là không dừng. Nếu p-value nhỏ hơn 0,05, bác bỏ giả thuyết không và kết luận chuỗi dừng. Trong thực hành, quy trình thường là: kiểm định chuỗi gốc, nếu không dừng thì lấy sai phân bậc 1, kiểm định lại, lặp cho đến khi dừng.

Việc chọn bậc p và q thường dựa trên biểu đồ tự tương quan (ACF) và tự tương quan riêng (PACF), hoặc dùng tiêu chí thông tin như AIC, BIC. Cách làm thủ công này tốn thời gian và đòi hỏi kinh nghiệm. Với 100 chuỗi, việc chọn thủ công là không khả thi, nên đề tài dùng cấu hình đơn giản và cố định cho mọi chuỗi. Đây là một hạn chế của ARIMA trong bài toán này, và cũng là lý do ARIMA có sai số cao nhất.

### 2.5.3. Hạn chế với dữ liệu bán lẻ

ARIMA có ba hạn chế chính với bài toán của đề tài. Thứ nhất, ARIMA tuyến tính và giả định quan hệ giữa các thời điểm là tuyến tính. Với dữ liệu bán lẻ có mùa vụ phức tạp, quan hệ này thường phi tuyến. Thứ hai, ARIMA không xử lý tốt mùa vụ dài. SARIMA có thành phần mùa vụ nhưng cần chọn thêm ba bậc (P, D, Q) và chu kỳ, làm tăng độ phức tạp. Thứ ba, ARIMA nhạy với ngoại lai: một ngày bán đột biến có thể làm lệch tham số của toàn chuỗi.

Kết quả thực nghiệm phản ánh đúng ba hạn chế này. ARIMA có RMSE 20,20, gấp đôi Prophet, và không thắng cặp nào. Điều này không có nghĩa ARIMA là mô hình kém; nó chỉ có nghĩa ARIMA không phù hợp với dữ liệu có mùa vụ mạnh và không được tinh chỉnh riêng cho từng chuỗi. Trong báo cáo, ARIMA được trình bày như mốc đối chứng thống kê cổ điển, giúp thấy rõ giá trị của các mô hình hiện đại.

## 2.6. Thuật toán ghép cặp tham lam trong điều chuyển hàng

### 2.6.1. Phát biểu bài toán

Bài toán điều chuyển hàng có thể phát biểu như sau. Cho một sản phẩm cụ thể và một tập cửa hàng. Mỗi cửa hàng có tồn kho hiện tại và nhu cầu dự báo trong H ngày tới. Cần xác định cặp (cửa hàng nguồn, cửa hàng đích) và số lượng chuyển sao cho cửa hàng đích có đủ hàng, cửa hàng nguồn không bị thiếu hàng sau khi chuyển, và tổng số lượng chuyển là hợp lý.

Đây là một biến thể của bài toán vận tải (transportation problem). Bài toán vận tải tổng quát có thể giải bằng quy hoạch tuyến tính, nhưng yêu cầu hàm mục tiêu tuyến tính và ràng buộc tuyến tính. Trong thực tế vận hành, có nhiều mục tiêu không tuyến tính: ưu tiên cửa hàng khẩn cấp, ưu tiên khoảng cách gần, tránh chuyển quá ít gây lãng phí chuyến. Vì vậy, một thuật toán tham lam có thể cho kết quả đủ tốt và dễ giải thích hơn.

### 2.6.2. Số ngày phủ hàng

Khái niệm trung tâm của thuật toán là số ngày phủ (days of cover). Công thức:

days_cover = current_stock / (predicted_qty / horizon_days)

Trong đó current_stock là tồn kho hiện tại, predicted_qty là tổng nhu cầu dự báo trong horizon_days ngày. Thương số predicted_qty / horizon_days là nhu cầu trung bình mỗi ngày. Số ngày phủ cho biết với tốc độ bán dự báo, lượng hàng hiện tại đủ bán trong bao nhiêu ngày.

Cách đo này có ưu điểm so với so sánh tồn kho tuyệt đối. Nếu so sánh tuyệt đối, cửa hàng có 1.000 đơn vị sẽ được coi là nhiều hơn cửa hàng có 500 đơn vị, bất kể nhu cầu. Nhưng nếu cửa hàng thứ nhất bán 200 đơn vị mỗi ngày, nó chỉ đủ năm ngày; cửa hàng thứ hai bán 20 đơn vị mỗi ngày, nó đủ hai mươi lăm ngày. Rõ ràng cửa hàng thứ nhất mới là nơi thiếu hàng. Số ngày phủ chuẩn hóa theo nhu cầu nên phản ánh đúng tình trạng.

Trong đề tài, ngưỡng mục tiêu mặc định là 14 ngày. Cửa hàng có days_cover lớn hơn 14 được coi là dư, nhỏ hơn 14 được coi là thiếu. Ngưỡng này được chọn sau khi thử nghiệm: với ngưỡng 30 ngày, toàn bộ 100 cặp đều dưới ngưỡng nên không có cửa hàng nào dư, thuật toán trả về danh sách rỗng. Với ngưỡng 14 ngày, danh sách có ý nghĩa thực tiễn. Giao diện cho phép chọn 7, 14, 21 hoặc 30 ngày để người dùng thấy ngưỡng ảnh hưởng đến kết quả như thế nào.

### 2.6.3. Ghép cặp theo hạng

Thuật toán thực hiện theo các bước sau. Bước một, với mỗi sản phẩm, tính days_cover cho từng cửa hàng. Bước hai, tách thành hai danh sách: danh sách dư gồm các cửa hàng có days_cover lớn hơn ngưỡng, danh sách thiếu gồm các cửa hàng có days_cover nhỏ hơn ngưỡng. Bước ba, với mỗi cửa hàng dư, tính surplus_qty là số lượng dư so với mức cần cho ngưỡng; với mỗi cửa hàng thiếu, tính shortage_qty là số lượng còn thiếu để đạt ngưỡng. Bước bốn, sắp xếp danh sách dư theo surplus_qty giảm dần, danh sách thiếu theo shortage_qty giảm dần. Bước năm, ghép cửa hàng dư thứ i với cửa hàng thiếu thứ i, số lượng chuyển bằng giá trị nhỏ hơn giữa surplus và shortage.

Cách ghép theo hạng có hai tính chất quan trọng. Tính chất thứ nhất là không bao giờ chuyển quá lượng dư thật. Vì số lượng chuyển bằng min(surplus, shortage), nên luôn nhỏ hơn hoặc bằng surplus. Điều này bảo đảm cửa hàng nguồn không bị thiếu hàng sau khi chuyển, trừ trường hợp dự báo sai. Tính chất thứ hai là ưu tiên mức thiếu lớn nhất. Cửa hàng thiếu nhiều nhất được ghép với cửa hàng dư nhiều nhất, nên lượng hàng lớn được giải quyết trước. Đây là chiến lược hợp lý khi nguồn lực vận chuyển có hạn.

Thuật toán không bảo đảm tối ưu toàn cục. Trong một số trường hợp, cách ghép khác có thể giảm tổng quãng đường hoặc giảm số chuyến. Tuy nhiên, thuật toán có ba ưu điểm thực dụng: chạy nhanh, kết quả ổn định, và giải thích được. Với bài toán vận hành hằng ngày, ba ưu điểm này quan trọng hơn vài phần trăm tối ưu. Nếu cần tối ưu hơn, có thể thay bằng quy hoạch tuyến tính hoặc thuật toán Hungarian, nhưng chi phí triển khai và giải thích tăng lên.

### 2.6.4. Hàm xếp hạng ưu tiên

Sau khi có danh sách cặp, cần sắp xếp để người dùng thấy cặp quan trọng nhất trước. Đề tài dùng ba khóa sắp xếp theo thứ tự ưu tiên. Khóa thứ nhất là mức khẩn cấp (urgency), được tính theo cửa hàng nhận: nếu days_cover nhỏ hơn 3 thì CRITICAL, từ 3 đến 7 thì WARNING, còn lại NORMAL. Khóa thứ hai là shortage_qty giảm dần. Khóa thứ ba là distance_km tăng dần.

Thứ tự này có lý do nghiệp vụ. Mức khẩn cấp đứng đầu vì cửa hàng sắp hết hàng trong ba ngày cần được xử lý trước, dù số lượng thiếu ít. Nếu sắp theo số lượng, một cặp thiếu 900 đơn vị nhưng còn hai mươi ngày sẽ đứng trên một cặp thiếu 5 đơn vị nhưng chỉ còn một ngày, dẫn đến quyết định sai. Khoảng cách đứng cuối vì nó chỉ ảnh hưởng chi phí vận chuyển, không ảnh hưởng mức độ cấp bách.

Một điểm cần lưu ý là khoảng cách trong hệ thống là số mô phỏng, không phải tọa độ thật. Hàm tính khoảng cách dựng một lưới 5 cột với bước 6 km và 2 hàng với bước 9 km, sau đó cộng một offset nhỏ theo mã cửa hàng. Hàm có tính xác định: cùng một cặp mã luôn cho cùng một khoảng cách, nên giao diện không nhảy số mỗi lần tải lại. Việc dùng số mô phỏng là hạn chế đã biết, được nêu rõ trong báo cáo và trong hướng phát triển.

### 2.6.5. Độ phức tạp và khả năng mở rộng

Với một sản phẩm và S cửa hàng, bước tính days_cover tốn O(S). Bước sắp xếp tốn O(S log S). Bước ghép tốn O(S). Vậy độ phức tạp tổng là O(S log S) cho mỗi sản phẩm. Với P sản phẩm, độ phức tạp là O(P · S log S). Trong đề tài, P bằng 50 và S bằng 10, nên số phép tính rất nhỏ, thời gian chạy dưới một giây.

Khả năng mở rộng bị giới hạn bởi số cặp sản phẩm – cửa hàng, không bởi số giao dịch. Nếu chuỗi tăng lên 100 cửa hàng và 1.000 sản phẩm, số cặp là 100.000, vẫn xử lý được trong vài giây nếu dữ liệu dự báo được đánh chỉ mục tốt. Điểm nghẽn có thể là bảng dự báo, vì mỗi cặp có 30 dòng. Với 100.000 cặp, bảng có 3 triệu dòng, cần đánh chỉ mục theo cửa hàng, sản phẩm và ngày.

## 2.7. Mô hình ngôn ngữ lớn và Gemini API

### 2.7.1. Kiến trúc Transformer

Mô hình ngôn ngữ lớn hiện đại dựa trên kiến trúc Transformer, được Vaswani và cộng sự công bố năm 2017. Thành phần cốt lõi là cơ chế tự chú ý (self-attention), cho phép mô hình khi xử lý một từ đánh giá mức độ liên quan của nó với mọi từ khác trong câu, thay vì chỉ các từ lân cận như mạng hồi quy.

Công thức của attention:

Attention(Q, K, V) = softmax(Q · K^T / căn bậc hai của d_k) · V

Trong đó Q là ma trận truy vấn, K là ma trận khóa, V là ma trận giá trị, d_k là số chiều của khóa. Phép nhân Q·K^T cho ra ma trận điểm tương đồng giữa các cặp từ. Chia cho căn bậc hai của d_k để ổn định gradient. Hàm softmax chuyển điểm thành trọng số có tổng bằng 1. Nhân với V cho ra biểu diễn mới của từng từ, đã tổng hợp thông tin từ các từ liên quan.

Transformer gồm nhiều lớp xếp chồng, mỗi lớp có một khối attention và một mạng truyền thẳng. Mô hình lớn có hàng chục đến hàng trăm lớp, hàng tỷ tham số. Nhờ cơ chế attention, mô hình nắm được ngữ cảnh xa và xử lý song song, nên huấn luyện hiệu quả hơn mạng hồi quy.

### 2.7.2. Prompt và hiện tượng ảo giác

Mô hình ngôn ngữ lớn không được lập trình để trả lời đúng; nó được huấn luyện để dự đoán từ tiếp theo trong ngữ cảnh. Vì vậy, chất lượng câu trả lời phụ thuộc rất nhiều vào cách đặt câu hỏi, gọi là prompt. Một prompt tốt thường có bốn phần: vai trò của mô hình, ngữ cảnh dữ liệu, yêu cầu cụ thể và ràng buộc định dạng.

Trong đề tài, prompt cho trợ lý ảo có cấu trúc sau. Phần vai trò nói rõ mô hình là trợ lý chuỗi cung ứng, xưng "Tôi" và gọi người dùng là "Bạn", trả lời ba đến năm câu. Phần ngữ cảnh chứa dữ liệu thật do hệ thống truy vấn: tồn kho, cảnh báo, đơn hàng, dự báo, điều chuyển, mùa vụ. Phần yêu cầu nói rõ cần trả lời câu hỏi nào. Phần ràng buộc cấm bịa số liệu, cấm dùng ký hiệu viết tắt nội bộ như SP# hay CH#, và yêu cầu dùng tên sản phẩm, tên cửa hàng.

Hiện tượng ảo giác (hallucination) xảy ra khi mô hình tạo ra thông tin không có trong ngữ cảnh nhưng nghe có vẻ hợp lý. Với hệ thống nghiệp vụ, ảo giác là nguy hiểm vì người dùng có thể ra quyết định dựa trên số liệu sai. Đề tài giảm ảo giác bằng ba cách. Thứ nhất, chỉ đưa vào ngữ cảnh dữ liệu đã được truy vấn từ CSDL, không để mô hình tự suy. Thứ hai, yêu cầu mô hình nói rõ khi không có dữ liệu. Thứ ba, với các câu hỏi ngoài nghiệp vụ, hệ thống trả lời bằng đường nhanh mà không gọi mô hình, tránh việc mô hình bịa ra câu trả lời không cần thiết.

### 2.7.3. Tích hợp Gemini API và kiểm soát thời gian

Gemini là họ mô hình ngôn ngữ của Google, truy cập qua API. Trong đề tài, mô hình được dùng cho hai việc: trả lời câu hỏi vận hành và tóm tắt khuyến nghị cho báo cáo hao hụt. Việc gọi API được thực hiện từ máy chủ, không từ trình duyệt, để bảo vệ khóa API.

Vấn đề kỹ thuật chính là thời gian phản hồi không ổn định. Trong điều kiện mạng bình thường, một câu trả lời mất khoảng 1,7 đến 4,5 giây. Khi dịch vụ quá tải, thời gian có thể vượt 30 giây hoặc treo. Nếu để mặc định, người dùng sẽ chờ rất lâu và tưởng hệ thống bị lỗi. Đề tài giải quyết bằng ba lớp.

Lớp thứ nhất là giới hạn thời gian ở phía máy chủ. Việc gọi mô hình được chạy trong một luồng riêng, và luồng chính chờ tối đa 15 giây. Nếu hết hạn, hệ thống trả về câu "Hệ thống đang bận, vui lòng thử lại sau" kèm nguồn là timeout, thay vì trả lỗi 500. Hạn 15 giây là hạn chung cho cả hai lần thử, không phải 15 giây mỗi lần, để tránh trường hợp người dùng chờ hơn 30 giây.

Lớp thứ hai là giới hạn thời gian ở phía trình duyệt. Cấu hình Axios đặt timeout 20 giây cho các API thông thường, nhưng 60 giây cho các URL chứa /chat. Lý do là chatbot có thể cần nhiều thời gian hơn, trong khi các API đọc ghi khác cần báo lỗi sớm nếu mạng có vấn đề.

Lớp thứ ba là đường nhanh cho câu hỏi ngoài nghiệp vụ. Hệ thống kiểm tra câu hỏi có chứa từ khóa nghiệp vụ hay không. Nếu không, trả lời ngay bằng một câu cố định, không truy vấn CSDL và không gọi mô hình. Thời gian giảm từ khoảng 4.500 mili giây xuống 10 đến 144 mili giây. Cách làm này vừa nhanh vừa tránh ảo giác.

## 2.8. Công nghệ triển khai

### 2.8.1. FastAPI và xác thực JWT

FastAPI là framework web của Python, nổi bật ở ba điểm: khai báo kiểu dữ liệu dùng chuẩn Python type hints, tự sinh tài liệu OpenAPI, và hỗ trợ lập trình bất đồng bộ. Trong đề tài, FastAPI 0.143 kết hợp Pydantic 2.14 để kiểm tra dữ liệu đầu vào. Mỗi request được kiểm tra kiểu, miền giá trị và ràng buộc trước khi vào router, giảm số lỗi phải xử lý thủ công.

Xác thực dùng JWT (JSON Web Token). Khi đăng nhập, máy chủ kiểm tra tên đăng nhập và mật khẩu, sau đó phát hai token: access token có thời hạn ngắn và refresh token có thời hạn dài. Mỗi token chứa claim type để phân biệt access và refresh. Nếu thiếu claim này, một access token có thể dùng ở endpoint refresh và ngược lại, làm vô nghĩa việc có hai vòng đời. Đây là lỗi thiết kế đã được phát hiện và sửa trong quá trình phát triển.

Mật khẩu được băm bằng thư viện bcrypt trực tiếp, không dùng passlib. Lý do là passlib 1.7.4 không tương thích với bcrypt 5.0: nó đọc thuộc tính đã bị xóa và báo sai hoàn toàn về độ dài mật khẩu. Dùng bcrypt trực tiếp tránh được lớp trung gian có lỗi này. Đây là bài học thực tế được ghi lại trong tài liệu dự án.

Phân quyền được thực hiện ở hai tầng. Tầng thứ nhất là kiểm tra vai trò ở cấp router, ví dụ toàn bộ router người dùng yêu cầu vai trò owner. Tầng thứ hai là kiểm tra cờ quyền ở cấp endpoint, ví dụ endpoint xóa sản phẩm yêu cầu cờ can_delete_product. Cờ quyền được đọc lại từ CSDL mỗi request, nên khi quản trị viên thay đổi quyền, hiệu lực có ngay với token đang dùng, không cần đăng nhập lại.

### 2.8.2. React, Vite và Tailwind

Giao diện dùng React 19 với Vite 8 và Tailwind CSS 3.4. React tổ chức giao diện thành component, mỗi component quản lý trạng thái riêng và nhận dữ liệu qua props. Cách tổ chức này giúp tái sử dụng các thành phần như bảng, hộp thoại, thông báo. Vite là công cụ build, cung cấp máy chủ phát triển với thay thế nóng và build production tối ưu. Tailwind cung cấp lớp tiện ích để tạo giao diện nhất quán mà không cần viết nhiều CSS.

Chế độ tối được hiện thực bằng class dark trên thẻ gốc, kết hợp cấu hình darkMode là class trong Tailwind. Lựa chọn chế độ được lưu trong localStorage và áp dụng trước khi React khởi động, nhờ một đoạn script nhỏ trong tệp HTML. Cách làm này tránh hiện tượng nháy trắng khi tải trang.

Biểu đồ dùng Recharts, một thư viện biểu đồ dựa trên React và SVG. Recharts phù hợp vì cho phép tùy biến màu, chú thích và chồng nhiều chuỗi dữ liệu. Trong đề tài, biểu đồ cột chồng dùng để hiển thị phân bố an toàn, cảnh báo và nguy cơ cao theo danh mục; biểu đồ đường dùng để hiển thị xu hướng thất thoát theo ngày.

### 2.8.3. SQL Server và Stored Procedure

SQL Server 2025 Express là hệ quản trị cơ sở dữ liệu quan hệ của Microsoft. Đề tài chọn SQL Server vì yêu cầu của giảng viên hướng dẫn và vì tính năng Stored Procedure mạnh, phù hợp với nguyên tắc đóng gói nghiệp vụ trong cơ sở dữ liệu.

Stored Procedure là tập lệnh T-SQL được lưu trong CSDL và gọi bằng EXEC. Ưu điểm là giảm lưu lượng mạng, tăng bảo mật vì mã không nằm ở ứng dụng, và cho phép tái sử dụng giữa nhiều ứng dụng. Trong đề tài, mỗi procedure tuân thủ cấu trúc: kiểm tra tham số, mở transaction nếu chưa có, thực hiện nghiệp vụ trong khối TRY, commit nếu thành công, rollback và ném lại lỗi trong khối CATCH.

Mã lỗi nghiệp vụ được quy ước từ 50001 đến 50005. 50001 là không tìm thấy, ánh xạ sang HTTP 404. 50002 là trùng lặp, ánh xạ sang 409. 50003 là đang được tham chiếu, ánh xạ sang 409. 50004 là trạng thái không hợp lệ, ánh xạ sang 409. 50005 là dữ liệu đầu vào không hợp lệ, ánh xạ sang 422. Quy ước này giúp router phân biệt lỗi nghiệp vụ với lỗi hệ thống, và trả thông báo phù hợp cho người dùng.

Một số ràng buộc đặc thù của SQL Server cần xử lý. SQL Server coi nhiều giá trị NULL là trùng nhau trong unique index, khác với PostgreSQL, nên các cột cho phép NULL như ngày hết hạn hay email phải dùng filtered unique index. Không thể đặt nhiều đường cascade dẫn đến cùng một bảng, nên các khóa ngoại của bảng điều chuyển đến bảng người dùng đều đặt NO ACTION. Không thể cascade trên khóa tự tham chiếu, nên xóa nhóm hàng cha phải set NULL cho các con trước.

### 2.8.4. WebSocket và email

WebSocket là giao thức cho phép máy chủ chủ động đẩy dữ liệu xuống trình duyệt, khác với HTTP chỉ cho phép trình duyệt hỏi và máy chủ trả lời. Trong đề tài, WebSocket được dùng để đẩy cảnh báo mới. Khi procedure sinh cảnh báo, máy chủ gửi sự kiện đến các kết nối đang mở, giao diện hiện thông báo mà không cần tải lại trang.

Email được gửi qua fastapi-mail và Gmail SMTP. Chức năng chính là gửi thông tin tài khoản khi quản trị viên tạo người dùng mới. Việc gửi được thiết kế theo hướng nỗ lực tối đa: tài khoản được tạo trong CSDL trước, sau đó mới gửi email. Nếu SMTP lỗi, tài khoản vẫn tồn tại và phản hồi có trường cho biết email chưa gửi được. Cách làm này tránh việc mất tài khoản chỉ vì lỗi mạng.

Mật khẩu ứng dụng Gmail (App Password) là chuỗi 16 ký tự, khác với mật khẩu đăng nhập. Để tạo, người dùng phải bật xác thực hai bước và tạo tại trang quản lý tài khoản Google. Đề tài coi các giá trị mẫu trong tệp cấu hình là chưa cấu hình, nhờ vậy khi trình diễn không bị treo chờ SMTP với thông tin giả.

## 2.9. Tổng kết chương

Chương này đã trình bày nền tảng lý thuyết cho toàn bộ hệ thống. Bốn nội dung chính đã được làm rõ. Thứ nhất là đặc thù của chuỗi cung ứng thực phẩm, nguyên tắc FEFO và cách đo hao hụt theo ba cấp. Thứ hai là bài toán dự báo nhu cầu, cách chia tập theo mốc ngày và ba độ đo sai số. Thứ ba là ba họ mô hình: Prophet với phân rã xu hướng, mùa vụ, ngày lễ; XGBoost với đặc trưng trễ và vấn đề tích lũy sai số; ARIMA với điều kiện dừng và hạn chế mùa vụ. Thứ tư là thuật toán ghép cặp tham lam với khái niệm số ngày phủ và hàm xếp hạng ưu tiên, cùng nguyên lý mô hình ngôn ngữ lớn và cách kiểm soát thời gian khi gọi Gemini.

Những nội dung này là cơ sở để chương tiếp theo trình bày phân tích và thiết kế. Cụ thể, Chương 3 sẽ chỉ ra cách các khái niệm lý thuyết được chuyển thành bảng dữ liệu, view, Stored Procedure và giao diện. Ví dụ, nguyên tắc FEFO trở thành cách sắp xếp trong procedure hoàn tất điều chuyển; khái niệm số ngày phủ trở thành cột days_cover trong procedure gợi ý; công thức rủi ro trở thành một view duy nhất; và nguyên tắc phân quyền theo vai trò trở thành một procedure lan tỏa quyền.

# 🎓 BỘ CÂU HỎI & HƯỚNG DẪN TRẢ LỜI BẢO VỆ ĐỒ ÁN / DỰ ÁN
**Đề tài:** Hệ Thống Dự Báo Nhu Cầu & Tối Ưu Hóa Kho Chuỗi Nhà Hàng K-BBQ (1 Bếp Trung Tâm + 4 Chi Nhánh)  
**Ngày lập tài liệu:** 28/10/2026  
**Cập nhật:** 31/12/2026. Bản đầy đủ 14 câu: `Bo_Cau_Hoi_Va_Tra_Loi_Bao_Ve_Do_An_KBBQ.html`

---

## MỤC LỤC
* [PHẦN 1: CÁC CÂU HỎI VỀ BẢN CHẤT TOÁN HỌC & THỐNG KÊ](#phần-1-các-câu-hỏi-về-bản-chất-toán-học--thống-kê)
* [PHẦN 2: CÁC CÂU HỎI VỀ CỐT LÕI CODE & THUẬT TOÁN VẬN HÀNH](#phần-2-các-câu-hỏi-về-cốt-lõi-code--thuật-toán-vận-hành)
* [PHẦN 3: CÁC CÂU HỎI VỀ MÔ PHỎNG MONTE CARLO & DỮ LIỆU](#phần-3-các-câu-hỏi-về-mô-phỏng-monte-carlo--dữ-liệu)
* [PHẦN 4: CÁC CÂU HỎI VỀ KIẾN TRÚC HỆ THỐNG & TÍNH KHẢ THI THỰC TẾ](#phần-4-các-câu-hỏi-về-kiến-trúc-hệ-thống--tính-khả-thi-thực-tế)
* [PHẦN 5: BÍ QUYẾT BẢO VỆ ĐẠT ĐIỂM XUẤT SẮC (PRO-TIPS)](#phần-5-bí-quyết-bảo-vệ-đạt-điểm-xuất-sắc-pro-tips)

---

## PHẦN 1: CÁC CÂU HỎI VỀ BẢN CHẤT TOÁN HỌC & THỐNG KÊ

### ❓ CÂU HỎI 1:
> **Giảng viên hỏi:** *"Tại sao trong công thức tính Tồn kho an toàn ($SS = Z \times \sqrt{L \times \sigma^2}$), em lại chọn $Z = 2.33$? Số $2.33$ này lấy từ đâu ra và tại sao không dùng $1.65$ hay $1.96$?"*

* **🎯 Ý đồ của Giảng viên:** Kiểm tra xem sinh viên có hiểu bản chất của **Phân phối Chuẩn (Standard Normal Distribution)** và khái niệm **Mức độ phục vụ (Service Level - $SL$)** trong Quản trị chuỗi cung ứng hay chỉ copy công thức từ sách.
* **🗣️ Cách trả lời chuẩn:**
  1. **Nguồn gốc số 2.33:** Trong phân phối chuẩn tắc $\mathcal{N}(0, 1)$, giá trị $Z = 2.33$ tương ứng với diện tích dưới đường cong tích lũy xác suất là **$99\%$** (nghĩa là mức độ đáp ứng dịch vụ $\text{Service Level} = 99\%$, xác suất cạn kho chỉ có $1\%$). Đây là xác suất **một phía**: $Z = 1.65$ ứng với $95\%$, $Z = 1.96$ ứng với $97{,}5\%$ (con số 95% quen thuộc của 1.96 là khoảng tin cậy hai phía).
  2. **Lý do chọn $99\%$:** Trong nhà hàng K-BBQ, Than mùn cưa và Cồn thạch là **vật tư vận hành bắt buộc (Operational Critical Items)**. Khách ăn lẩu có thể đổi món, nhưng khách vào quán nướng BBQ mà hết than thì bàn ăn phải dừng hoạt động ngay lập tức, quán phải đuổi khách về. Hậu quả của việc đứt than lớn hơn nhiều chi phí lưu kho vài thùng than, do đó em đặt ngưỡng an toàn cao nhất là $99\%$ ($Z = 2.33$).
  3. Với các mặt hàng có thể thay thế (ví dụ Nước ngọt Fanta hết thì mời khách uống Mirinda/Coca), có thể chọn mức thấp hơn như $Z = 1.65$ ($95\%$).
  4. **Phạm vi:** công thức này chỉ nằm trong phần phân tích. App đặt hàng theo lịch giao: rau, thịt về hàng ngày, hàng khô về hàng tuần, đều trong khoảng nghỉ 14h–18h. Chỉ than, cồn thạch có dự trữ (100% nhu cầu ngày đông nhất trong kỳ, là giả định vận hành). Hàng khác không có dự trữ nên có thể hết khi khách đông hơn dự báo; Tab 2 báo món dễ hết và món cần upsale.
* **💡 Code:** [generate_kbbq_analytics.py](../analytics_engine/generate_kbbq_analytics.py).

---

### ❓ CÂU HỎI 2:
> **Giảng viên hỏi:** *"Mô hình lượng đặt hàng kinh tế EOQ (Wilson) có giả định là nhu cầu hàng năm không đổi. Nhưng nhà hàng F&B lại có tính mùa vụ rất mạnh (cuối tuần khách đông gấp đôi ngày thường, ngày lễ tăng đột biến). Việc em áp dụng công thức EOQ ở đây có bị mâu thuẫn lý thuyết không?"*

* **🎯 Ý đồ của Giảng viên:** Bắt bẻ giả định ngặt nghèo của mô hình EOQ cổ điển (Deterministic Demand) khi áp dụng vào môi trường thực tế biến thiên (Stochastic Environment).
* **🗣️ Cách trả lời chuẩn:**
  1. **Thừa nhận hạn chế lý thuyết:** Em hoàn toàn đồng ý với Thầy/Cô rằng EOQ thuần túy giả định nhu cầu tĩnh ($D = \text{const}$).
  2. **Phạm vi:** app **không dùng EOQ để đặt hàng**, vì lịch giao đã cố định (rau, thịt hàng ngày; hàng khô hàng tuần) nên không cần tìm chu kỳ đặt tối ưu. EOQ chỉ được khảo sát trong phần phân tích, đi cùng **Mô hình Hỗn hợp (Hybrid Inventory Control: ROP + Safety Stock + EOQ)**:
     * **EOQ ($Q^* = \sqrt{\frac{2DS}{H}}$):** Đóng vai trò làm **kích thước lô hàng chuẩn (Batch Sizing)** để tối ưu chi phí vận chuyển ($S$) và chi phí lưu kho ($H$).
     * **ROP (Reorder Point) & Safety Stock ($SS$):** Đóng vai trò làm **bộ đệm chống rung lắc ngẫu nhiên (Buffer against Demand Volatility)**. Khi rơi vào cuối tuần hay lễ tết, tốc độ tiêu thụ nhanh hơn sẽ kéo tồn kho chạm ngưỡng ROP sớm hơn, kích hoạt lệnh đặt hàng sớm hơn thay vì đặt theo chu kỳ ngày cố định.
  3. Phần app dùng thật là hàm làm tròn theo nguyên quy cách đóng gói (thùng $10\text{ kg}$, thùng $24\text{ lon}$) để khớp hoàn toàn với thực tế chuỗi cung ứng.
* **💡 Code:** [generate_kbbq_analytics.py](../analytics_engine/generate_kbbq_analytics.py).

---

### ❓ CÂU HỎI 3:
> **Giảng viên hỏi:** *"Trong ma trận Menu Engineering (Kasavana & Smith), tại sao em lại chia nhóm dựa vào Contribution Margin (Lợi nhuận đóng góp bằng tiền tuyệt đối) mà không dùng Tỷ suất lợi nhuận gộp (Gross Margin %)? Món lãi 70% chưa chắc đã tốt hơn món lãi 50% sao?"*

* **🎯 Ý đồ của Giảng viên:** Đánh giá tư duy tài chính vi mô trong F&B. Rất nhiều người nhầm lẫn giữa tỷ lệ % và số tiền thực thu về két sắt.
* **🗣️ Cách trả lời chuẩn:**
  * **Lý do cốt lõi:** *"Nhà hàng trả tiền thuê mặt bằng, tiền điện và lương nhân viên bằng TIỀN MẶT (VNĐ), chứ không trả bằng PHẦN TRĂM (%)"*.
  * **Ví dụ đối chiếu cụ thể:**
    * **Món A (Nước ngọt lon):** Giá vốn $9.500$đ, bán $25.000$đ $\rightarrow$ Tỷ suất Margin lên tới **$62\%$**, nhưng lãi thực thu chỉ có **$15.500$đ/lon**.
    * **Món B (Dẻ sườn bò xốt Galbi, bộ mô phỏng tháng 9):** Margin $65\%$, gần bằng món A, nhưng lãi khoảng **$69.500$đ/đĩa**.
  * Bán 1 đĩa Dẻ sườn bò đóng góp lợi nhuận bằng bán **4,5 lon nước ngọt**. Nếu chỉ nhìn vào % Margin thì hai món trông như nhau.
* **💡 Code:** [generate_kbbq_analytics.py](../analytics_engine/generate_kbbq_analytics.py).

---

## PHẦN 2: CÁC CÂU HỎI VỀ CỐT LÕI CODE & THUẬT TOÁN VẬN HÀNH

### ❓ CÂU HỎI 4:
> **Giảng viên hỏi:** *"Thuật toán rã đông 2 pha giải quyết bài toán gì? Em đo hiệu quả bằng cách nào?"*

* **🗣️ Cách trả lời chuẩn:**
  1. Thịt đã rã đông chỉ giữ được khoảng 24h. Rã hết từ sáng theo mức cao thì ngày vắng sẽ dư nhiều.
  2. Chỉ thịt buffet cần rã; thịt gọi món giữ lạnh −2 đến 2°C, lấy ra khi khách gọi. **Pha 1 (09:00)** rã 75% nhu cầu theo dự báo sáng. **Pha 2 (15:00)** tính lại theo số khách đã đặt rồi rã phần còn thiếu. Có đệm 10%.
  3. **Backtest trên dữ liệu mô phỏng 17–31/12/2026** (48 ngày-chi nhánh, không tính lễ, mỗi dự báo chỉ học từ các ngày trước): so với rã đông cố định mức cao (P95), lượng thịt dư giảm từ **1.009,4 kg xuống 250,5 kg (−75,2%)**, lượng thiếu giảm từ 25,4 kg xuống 0. Phần lớn lợi ích đến từ việc dự báo theo số khách đặt: cùng dự báo đó mà chỉ rã đông 1 pha cũng cho 242,6 kg dư và 0,5 kg thiếu.
  4. **Nói thẳng:** bản đầu của đồ án giả lập dự báo bằng *thực tế × (0,97–1,03)* và tính tỷ lệ hỏng 70% cho cách cũ, 20% cho cách mới. Cách đó để lộ đáp án và thiên vị, nên các con số 68,7%, 90,9% và 99,1% đã bị bỏ. Thử nghiệm mới chỉ dùng dữ liệu quá khứ và cùng một tỷ lệ hỏng.
  5. **Giới hạn:** dữ liệu là mô phỏng; pha 2 gần như chưa thêm lợi ích so với 1 pha trong bộ dữ liệu này; mức đệm được chọn sau khi đã xem kết quả đánh giá.
* **💡 Code:** [backtest_defrost.py](../analytics_engine/backtest_defrost.py).

---

### ❓ CÂU HỎI 5:
> **Giảng viên hỏi:** *"Em dự báo số khách bằng công thức nào? Vì sao không dùng `net_booked / (1 - walk_in_ratio)` nữa?"*

* **🗣️ Cách trả lời chuẩn:**
  * Công thức hiện tại: $P = B(1-\alpha) + a + bB + 0{,}98G$, sau đó chặn trần. $B$ là khách đặt lẻ, $G$ là khách đoàn, $a + bB$ là khách vãng lai.
  * Công thức chia cho $(1-\beta)$ coi khách vãng lai tỷ lệ thuận với khách đặt: 0 người đặt thì ra 0 khách, và sai số của $\beta$ bị khuếch đại. Trên dữ liệu tháng 12 nó lệch +15,1% vào cuối tuần và +35,7% vào ngày lễ.
  * $a, b, \alpha$ học bằng hồi quy tuyến tính, tách ngày thường, cuối tuần và ngày lễ. Sai số trung bình khi thử trên 17–31/12 (không tính lễ) là 4,9% lúc sáng, 4,7% lúc 15h.
  * Lễ chỉ có 3 ngày dữ liệu nên hệ số ngày lễ có độ tin cậy thấp.
* **💡 Code:** [forecast_core.py](../server/forecast_core.py), [fit_parameters.py](../analytics_engine/fit_parameters.py).

---

### ❓ CÂU HỎI 6:
> **Giảng viên hỏi:** *"Hệ thống của em giải quyết bài toán chống thất thoát kho (Loss Prevention) như thế nào lúc 22h30?"*

* **🎯 Ý đồ của Giảng viên:** Kiểm tra quy trình kiểm toán kho và tính toàn vẹn của phương trình kế toán.
* **🗣️ Cách trả lời chuẩn:**
  * Hệ thống áp dụng **Phương trình cân bằng vật chất bảo toàn kho (Mass-Balance Equation)** lúc 22h30:
    $$\text{Tồn Lý Thuyết} = \text{Tồn Đầu} + \text{Nhập Bếp TT} + \text{Mượn Chi Nhánh Khác} - \text{Cho Mượn} - \text{Lượng Dùng Thật}$$
  * Độ lệch kiểm kê: $\Delta = \text{Tồn Thực Tế Kiểm Đếm} - \text{Tồn Lý Thuyết}$. Hàng hỏng tính là thất thoát, nằm trong độ lệch này.
  * Lệch âm là có thể thất thoát hoặc quên bấm bill; lệch dương là có thể cắt non định lượng hoặc ghi thiếu hàng nhận. Hệ thống chỉ nêu dấu hiệu, người quản lý phải kiểm tra.
  * Lượng bán được nhập tay hoặc từ CSV. Chưa có thì để trống, không lấy số dự trù thay thế.
  * Khóa sổ xong không sửa được; mở khóa cần quyền quản lý và lý do, có ghi nhật ký.
* **💡 Code:** [inventory.js](../frontend/inventory.js), [service.py](../server/service.py).

---

## PHẦN 3: CÁC CÂU HỎI VỀ MÔ PHỎNG MONTE CARLO & DỮ LIỆU

### ❓ CÂU HỎI 7:
> **Giảng viên hỏi:** *"Dữ liệu 30 ngày bán hàng trong file `generate_kbbq_analytics.py` là dữ liệu giả lập. Làm sao em chứng minh được dữ liệu này phản ánh đúng thực tế của một nhà hàng nướng BBQ chứ không phải các con số ngẫu nhiên vô nghĩa?"*

* **🎯 Ý đồ của Giảng viên:** Kiểm tra tính khoa học của mô hình mô phỏng (Simulation Validity).
* **🗣️ Cách trả lời chuẩn:**
  * Dữ liệu mô phỏng được xây dựng trên **hệ thống phân phối xác suất có điều kiện (Conditional Probability Distributions)** với các tỷ lệ do nhóm giả định:
    1. **Quy mô nhóm khách (Party Size):** Phân phối xác suất rời rạc theo bàn chuẩn: bàn 2 người ($25\%$), 3 người ($25\%$), 4 người ($30\%$), 5-6 người ($20\%$). Khớp hoàn toàn với cơ cấu bàn 4 và bàn 6 của nhà hàng.
    2. **Hành vi tiêu dùng theo ca:** 
       * Buổi tối khách uống bia/rượu đạt xác suất $48\%$, doanh thu trung bình ca tối cao gấp 2.5 lần ca trưa.
       * Buổi trưa khách chủ yếu dùng nước ngọt/trà ($67\%$), tỷ lệ uống rượu chỉ có $0.5\%$.
    3. **Định mức tiêu thụ thịt:** Khách ăn gói Buffet Standard tiêu thụ bình quân $480\text{g thịt/người}$; gói VIP ăn các phần bò cao cấp tiêu thụ $580\text{g thịt/người}$.
    4. **Tỷ lệ hao hụt sơ chế (Yield Waste):** Mỗi món đều gán trực tiếp theo bảng BOM chuẩn ERP (ví dụ: Dẻ sườn bò rút gân hao $8\%$, Ba chỉ bò bào hao $3\%$).
  * **Giới hạn:** đây là dữ liệu mô phỏng. Nó đủ để kiểm tra phần mềm và so sánh các cách làm trên cùng một mặt bằng, nhưng **không chứng minh** hiệu quả ở nhà hàng thật. Bước tiếp theo là chạy thử với số bán thật của một chi nhánh.
* **💡 Code:** [generate_kbbq_analytics.py](../analytics_engine/generate_kbbq_analytics.py).

---

## PHẦN 4: CÁC CÂU HỎI VỀ KIẾN TRÚC HỆ THỐNG & TÍNH KHẢ THI THỰC TẾ

### ❓ CÂU HỎI 8:
> **Giảng viên hỏi:** *"Nếu hệ thống mở rộng từ 4 chi nhánh lên 50 chi nhánh với hàng trăm nghìn giao dịch mỗi ngày, kiến trúc hiện tại sẽ gặp vấn đề gì và em sẽ nâng cấp như thế nào?"*

* **🎯 Ý đồ của Giảng viên:** Đánh giá tầm nhìn kiến trúc phần mềm và khả năng mở rộng hệ thống (Scalability).
* **🗣️ Cách trả lời chuẩn:**
  1. **Nút thắt hiện tại:** SQLite chỉ cho một luồng ghi tại một thời điểm, và mọi chi nhánh phụ thuộc một máy chủ ([chain_server.py](../server/chain_server.py)). Với 4 chi nhánh thì đủ; với 50 chi nhánh thao tác ghi sẽ phải chờ nhau, và một máy hỏng là cả chuỗi dừng.
  2. **Giải pháp nâng cấp doanh nghiệp:**
     * **Cơ sở dữ liệu:** Chuyển sang **PostgreSQL** kết hợp phân vùng dữ liệu theo Chi nhánh và Thời gian (Partitioning by Branch ID & Month). Giữ cách ghi sổ giao dịch và nhật ký như hiện nay.
     * **Backend API:** Xây dựng bằng **FastAPI** hoặc **Node.js (NestJS)** theo kiến trúc microservices không lưu trạng thái (Stateless), có cơ chế phân tầng bộ nhớ đệm (Caching) bằng **Redis** để lưu trữ bảng dự trù ca của từng chi nhánh.
     * **Message Broker:** Sử dụng **RabbitMQ** hoặc **Kafka** để truyền nhận các phiếu điều chuyển khẩn cấp (IST) và đơn đặt hàng Bếp Trung Tâm theo thời gian thực (Event-Driven Architecture).

---

### ❓ CÂU HỎI 9:
> **Giảng viên hỏi:** *"Dự án của em có gì khác biệt và vượt trội hơn so với các phần mềm POS đang bán phổ biến trên thị trường như KiotViet, iPOS hay Sapo?"*

* **🎯 Ý đồ của Giảng viên:** Khẳng định giá trị thực tiễn và tính mới (Novelty) của đề tài.
* **🗣️ Cách trả lời chuẩn:**
  * Các phần mềm POS hiện nay (KiotViet, iPOS, CukCuk) chỉ là hệ thống **Ghi nhận giao dịch quá khứ (Descriptive - Ghi nhận cái đã xảy ra)**: khách gọi món gì thì trừ kho món đó. Đồ án tập trung vào phần **Dự báo chủ động tương lai (Predictive & Prescriptive - Dự báo cái sắp xảy ra và ra lệnh hành động)**.
  * **3 điểm vượt trội của đồ án:**
    1. **Khả năng dự báo nhu cầu theo công suất và lễ tết:** Tự động quy đổi từ số lượng khách và lịch lễ tết sang số kg thịt cần rã đông, số bao than cần xuất, số vỉ cần rửa trước khi ca làm việc bắt đầu.
    2. **Thuật toán rã đông 2 pha:** Giảm thịt dư bằng cách tính lượng rã theo số khách đặt và cập nhật lại lúc 15h.
    3. **Tự động hóa chuỗi cung ứng đa chi nhánh:** Tự đề xuất số kiện đặt Bếp Trung Tâm theo dự báo, tồn đầu và quy cách; phiếu vay mượn phải được quản lý hai chi nhánh cùng duyệt.

---

## PHẦN 5: BÍ QUYẾT BẢO VỆ ĐẠT ĐIỂM XUẤT SẮC (PRO-TIPS)

1. **Phong thái tự tin & Có số liệu chứng minh:** Khi trả lời, luôn gắn liền với số liệu cụ thể: *"Trên dữ liệu mô phỏng nửa cuối tháng 12, lượng thịt dư giảm 75,2% so với rã cố định mức cao, và không có lượt thiếu nào"*. Luôn nói kèm mốc so sánh và chữ "mô phỏng".
2. **Luôn dẫn chứng dòng code cụ thể:** Hãy mở sẵn các file [forecast.js](../frontend/forecast.js), [inventory.js](../frontend/inventory.js), [service.py](../server/service.py) và [backtest_defrost.py](../analytics_engine/backtest_defrost.py). Khi thầy cô hỏi câu nào, bấm đúng vào dòng code minh họa câu đó.
3. **Thái độ lắng nghe:** Khi giảng viên phản biện, hãy mở đầu bằng: *"Em rất cảm ơn câu hỏi của Thầy/Cô, đây là một điểm rất thực tế trong bài toán vận hành..."* trước khi giải thích logic của mình.

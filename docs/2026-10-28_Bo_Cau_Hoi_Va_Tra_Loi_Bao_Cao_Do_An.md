# 🎓 BỘ CÂU HỎI & HƯỚNG DẪN TRẢ LỜI BẢO VỆ ĐỒ ÁN / DỰ ÁN
**Đề tài:** Hệ Thống Dự Báo Nhu Cầu & Tối Ưu Hóa Kho Chuỗi Nhà Hàng K-BBQ (1 Bếp Trung Tâm + 4 Chi Nhánh)  
**Ngày lập tài liệu:** 28/10/2026  
**Lưu trữ tại:** `c:\Project 1\docs\2026-10-28_Bo_Cau_Hoi_Va_Tra_Loi_Bao_Cao_Do_An.md`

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
  1. **Nguồn gốc số 2.33:** Trong phân phối chuẩn tắc $\mathcal{N}(0, 1)$, giá trị $Z = 2.33$ tương ứng với diện tích dưới đường cong tích lũy xác suất là **$99\%$** (nghĩa là mức độ đáp ứng dịch vụ $\text{Service Level} = 99\%$, xác suất cạn kho chỉ có $1\%$). Nếu chọn $Z = 1.65$ thì Service Level chỉ đạt $90\%$; nếu chọn $Z = 1.96$ thì đạt $95\%$.
  2. **Lý do chọn $99\%$:** Trong nhà hàng K-BBQ, Than mùn cưa và Cồn thạch là **vật tư vận hành bắt buộc (Operational Critical Items)**. Khách ăn lẩu có thể đổi món, nhưng khách vào quán nướng BBQ mà hết than thì bàn ăn phải dừng hoạt động ngay lập tức, quán phải đuổi khách về. Hậu quả của việc đứt than lớn hơn nhiều chi phí lưu kho vài thùng than, do đó em đặt ngưỡng an toàn cao nhất là $99\%$ ($Z = 2.33$).
  3. Với các mặt hàng có thể thay thế (ví dụ Nước ngọt Fanta hết thì mời khách uống Mirinda/Coca), hệ thống chỉ đặt $Z = 1.65$ ($90\%$) để tối ưu vốn tồn kho.
* **💡 Dòng code chứng minh:** [generate_kbbq_analytics.py: dòng 396 - 401](file:///c:/Project%201/generate_kbbq_analytics.py#L396-L401).

---

### ❓ CÂU HỎI 2:
> **Giảng viên hỏi:** *"Mô hình lượng đặt hàng kinh tế EOQ (Wilson) có giả định là nhu cầu hàng năm không đổi. Nhưng nhà hàng F&B lại có tính mùa vụ rất mạnh (cuối tuần khách đông gấp đôi ngày thường, ngày lễ tăng đột biến). Việc em áp dụng công thức EOQ ở đây có bị mâu thuẫn lý thuyết không?"*

* **🎯 Ý đồ của Giảng viên:** Bắt bẻ giả định ngặt nghèo của mô hình EOQ cổ điển (Deterministic Demand) khi áp dụng vào môi trường thực tế biến thiên (Stochastic Environment).
* **🗣️ Cách trả lời chuẩn:**
  1. **Thừa nhận hạn chế lý thuyết:** Em hoàn toàn đồng ý với Thầy/Cô rằng EOQ thuần túy giả định nhu cầu tĩnh ($D = \text{const}$).
  2. **Cách giải quyết của hệ thống:** Vì vậy, trong đồ án này, em **không dùng EOQ độc lập**, mà tích hợp theo kiến trúc **Mô hình Hỗn hợp (Hybrid Inventory Control: ROP + Safety Stock + EOQ)**:
     * **EOQ ($Q^* = \sqrt{\frac{2DS}{H}}$):** Đóng vai trò làm **kích thước lô hàng chuẩn (Batch Sizing)** để tối ưu chi phí vận chuyển ($S$) và chi phí lưu kho ($H$).
     * **ROP (Reorder Point) & Safety Stock ($SS$):** Đóng vai trò làm **bộ đệm chống rung lắc ngẫu nhiên (Buffer against Demand Volatility)**. Khi rơi vào cuối tuần hay lễ tết, tốc độ tiêu thụ nhanh hơn sẽ kéo tồn kho chạm ngưỡng ROP sớm hơn, kích hoạt lệnh đặt hàng sớm hơn thay vì đặt theo chu kỳ ngày cố định.
  3. Đồng thời, hệ thống áp dụng hàm làm tròn theo nguyên quy cách đóng gói (thùng $10\text{ kg}$, thùng $24\text{ lon}$) để khớp hoàn toàn với thực tế chuỗi cung ứng.
* **💡 Dòng code chứng minh:** [generate_kbbq_analytics.py: dòng 402 - 406](file:///c:/Project%201/generate_kbbq_analytics.py#L402-L406).

---

### ❓ CÂU HỎI 3:
> **Giảng viên hỏi:** *"Trong ma trận Menu Engineering (Kasavana & Smith), tại sao em lại chia nhóm dựa vào Contribution Margin (Lợi nhuận đóng góp bằng tiền tuyệt đối) mà không dùng Tỷ suất lợi nhuận gộp (Gross Margin %)? Món lãi 70% chưa chắc đã tốt hơn món lãi 50% sao?"*

* **🎯 Ý đồ của Giảng viên:** Đánh giá tư duy tài chính vi mô trong F&B. Rất nhiều người nhầm lẫn giữa tỷ lệ % và số tiền thực thu về két sắt.
* **🗣️ Cách trả lời chuẩn:**
  * **Lý do cốt lõi:** *"Nhà hàng trả tiền thuê mặt bằng, tiền điện và lương nhân viên bằng TIỀN MẶT (VNĐ), chứ không trả bằng PHẦN TRĂM (%)"*.
  * **Ví dụ đối chiếu cụ thể:**
    * **Món A (Nước ngọt lon):** Giá vốn $9.500$đ, bán $25.000$đ $\rightarrow$ Tỷ suất Margin lên tới **$62\%$**, nhưng lãi thực thu chỉ có **$15.500$đ/lon**.
    * **Món B (Dẻ sườn bò xốt Galbi):** Giá vốn $110.000$đ, bán $219.000$đ $\rightarrow$ Tỷ suất Margin chỉ **$49.8\%$**, nhưng lãi thực thu về két là **$109.000$đ/đĩa**.
  * Bán 1 đĩa Dẻ sườn bò đóng góp lợi nhuận bằng bán **7 lon nước ngọt**. Nếu chỉ nhìn vào % Margin, nhà hàng sẽ ưu tiên đẩy món A và cắt giảm món B, dẫn tới sụt giảm nghiêm trọng tổng lợi nhuận gộp ròng. Do đó, thuật toán Kasavana & Smith bắt buộc phải dùng **Contribution Margin tuyệt đối (CM)** để phân loại nhóm STAR, PLOWHORSE, PUZZLE, DOG.
* **💡 Dòng code chứng minh:** [generate_kbbq_analytics.py: dòng 540 - 558](file:///c:/Project%201/generate_kbbq_analytics.py#L540-L558).

---

## PHẦN 2: CÁC CÂU HỎI VỀ CỐT LÕI CODE & THUẬT TOÁN VẬN HÀNH

### ❓ CÂU HỎI 4:
> **Giảng viên chiếu đoạn code dòng 348-353 trong file `generate_kbbq_analytics.py` và hỏi:**
> ```python
> predicted_meat = actual_meat * np.random.uniform(0.97, 1.03)
> phase1_prep = predicted_meat * 0.75 # 75% rã đông sáng
> phase2_prep = (predicted_meat - phase1_prep) * 1.02 # 25% kích hoạt chiều
> ```
> *"Tại sao ở đây em lại nhân với `np.random.uniform(0.97, 1.03)`? Thuật toán rã đông 2 pha này giải quyết bài toán gì của nhà bếp?"*

* **🎯 Ý đồ của Giảng viên:** Xem sinh viên có hiểu quy trình khoa học thực phẩm trong bếp nướng và mục đích của hàm mô phỏng sai số dự báo hay không.
* **🗣️ Cách trả lời chuẩn:**
  1. **Về đoạn `np.random.uniform(0.97, 1.03)`:** Đây là hàm mô phỏng **sai số dự báo thực tế (Forecast Error Margin)** dao động trong biên độ $\pm 3\%$. Trong thực tế, không có thuật toán dự báo nào chuẩn xác $100\%$, nên em đưa phương sai $\pm 3\%$ vào mô hình Monte Carlo để đánh giá xem thuật toán rã đông 2 pha có đủ độ bền vững (robust) khi thực tế có sai lệch nhẹ hay không.
  2. **Bản chất bài toán rã đông 2 pha:**
     * **Đặc thù thực phẩm:** Thịt bò/heo nướng sau khi xả đông chỉ để tủ mát $0-4^\circ\text{C}$ được trong 24 giờ. Nếu xả đông hết $100\%$ từ 7h sáng theo cách cũ, gặp hôm vắng khách, thịt thừa qua đêm sẽ bị thâm đen, oxy hóa mỡ và vi sinh phân hủy, bắt buộc phải cắt tỉa bỏ (tỷ lệ hao hụt $10-15\%$).
     * **Cơ chế 2 pha:**
       * **Pha 1 (75% lúc 07:00):** Đủ phục vụ $100\%$ ca trưa và $50\%$ ca tối (vùng an toàn).
       * **Pha 2 (25% lúc 15:00):** Đúng 15:00, phần mềm đọc số lượng bàn đặt trước (Booking lúc 16h) của ca tối. Nếu khách đông mới kích hoạt tủ rã đông nhanh pha 2; nếu khách vắng thì giữ nguyên thịt đông lạnh trong kho $-18^\circ\text{C}$.
  3. **Kết quả:** Tiết kiệm được **$68.7\%$ chi phí thịt hỏng** so với cách cũ (giảm từ 135kg thịt thừa/tháng xuống mức không đáng kể).
* **💡 Dòng code chứng minh:** [generate_kbbq_analytics.py: dòng 331 - 380](file:///c:/Project%201/generate_kbbq_analytics.py#L331-L380).

---

### ❓ CÂU HỎI 5:
> **Giảng viên hỏi:** *"Trong hàm `forecast_demand()` của file `kbbq_forecast_calculator.py`, công thức tính lượng khách thực tế đón là: `estimated_pax = net_booked / (1 - walk_in_ratio)`. Dựa trên cơ sở logic nào để em đưa ra công thức này?"*

* **🎯 Ý đồ của Giảng viên:** Kiểm tra tư duy biến đổi đại số từ bài toán xác suất tổng thể.
* **🗣️ Cách trả lời chuẩn:**
  * Tổng lượng khách thực tế đón ($T$) gồm 2 thành phần loại trừ lẫn nhau:
    $$T = \text{Khách Đặt Hữu Hiệu (Net Booked)} + \text{Khách Vãng Lai (Walk-in)}$$
  * Mà Khách vãng lai chiếm tỷ lệ $\beta$ trên tổng lượng khách ($\text{Walk-in} = \beta \times T$). Thay vào ta có:
    $$T = \text{Net Booked} + (\beta \times T) \iff T \times (1 - \beta) = \text{Net Booked} \iff T = \frac{\text{Net Booked}}{1 - \beta}$$
  * Trong đó:
    * $\text{Net Booked} = \text{Booked Pax} \times (1 - \text{No-Show Rate})$.
    * Vào ngày thường: $\text{No-Show} = 8\%$, $\text{Walk-in} = 55\%$.
    * Vào ngày lễ: Khách bắt buộc phải đặt bàn trước để có chỗ, nên $\text{No-Show}$ giảm còn $5\%$, $\text{Walk-in}$ giảm còn $35\%$.
  * Sau đó giá trị $T$ được chặn trần bằng công suất phục vụ tối đa của mặt bằng 24 bàn để không bị tràn trần vật lý.
* **💡 Dòng code chứng minh:** [kbbq_forecast_calculator.py: dòng 147 - 160](file:///c:/Project%201/kbbq_forecast_calculator.py#L147-L160).

---

### ❓ CÂU HỎI 6:
> **Giảng viên hỏi:** *"Hệ thống của em giải quyết bài toán chống thất thoát kho (Loss Prevention) như thế nào trong hàm `generate_eod_stocktake()`?"*

* **🎯 Ý đồ của Giảng viên:** Kiểm tra quy trình kiểm toán kho và tính toàn vẹn của phương trình kế toán.
* **🗣️ Cách trả lời chuẩn:**
  * Hệ thống áp dụng **Phương trình cân bằng vật chất bảo toàn kho (Mass-Balance Equation)** lúc 22h30:
    $$\text{Tồn Lý Thuyết} = \text{Tồn Đầu} + \text{Nhập Bếp TT} + \text{Mượn Chi Nhánh Khác} - \text{Cho Mượn} - \text{Bán POS} - \text{Hủy Biên Bản}$$
  * Độ lệch kiểm kê: $\Delta = \text{Tồn Thực Tế Kiểm Đếm} - \text{Tồn Lý Thuyết}$.
  * Thuật toán phân ngưỡng rủi ro 3 mức:
    1. $|\Delta \times \text{Đơn giá}| \le 20.000$đ: **Chuẩn khớp** (sai số tự nhiên do dao động cắt thái $\pm 1.5\%$).
    2. $\Delta \times \text{Đơn giá} < -50.000$đ: **Cảnh báo đỏ (Thất thoát)**. Thường xảy ra ở nhóm Đồ uống (Bia/Rượu), phát hiện ngay trường hợp nhân viên phục vụ bê bia cho khách nhưng không bấm hóa đơn máy POS để lấy tiền riêng.
    3. $\Delta \times \text{Đơn giá} > +50.000$đ: **Cảnh báo vàng (Thừa kho)**. Cảnh báo nhân viên cắt thịt non tay làm đĩa thịt bị vơi định lượng, ảnh hưởng uy tín thương hiệu.
* **💡 Dòng code chứng minh:** [multi_branch_kbbq_system.py: dòng 90 - 118](file:///c:/Project%201/multi_branch_kbbq_system.py#L90-L118).

---

## PHẦN 3: CÁC CÂU HỎI VỀ MÔ PHỎNG MONTE CARLO & DỮ LIỆU

### ❓ CÂU HỎI 7:
> **Giảng viên hỏi:** *"Dữ liệu 30 ngày bán hàng trong file `generate_kbbq_analytics.py` là dữ liệu giả lập. Làm sao em chứng minh được dữ liệu này phản ánh đúng thực tế của một nhà hàng nướng BBQ chứ không phải các con số ngẫu nhiên vô nghĩa?"*

* **🎯 Ý đồ của Giảng viên:** Kiểm tra tính khoa học của mô hình mô phỏng (Simulation Validity).
* **🗣️ Cách trả lời chuẩn:**
  * Dữ liệu mô phỏng được xây dựng trên **hệ thống phân phối xác suất có điều kiện (Conditional Probability Distributions)** lấy từ thực tế ngành F&B nướng:
    1. **Quy mô nhóm khách (Party Size):** Phân phối xác suất rời rạc theo bàn chuẩn: bàn 2 người ($25\%$), 3 người ($25\%$), 4 người ($30\%$), 5-6 người ($20\%$). Khớp hoàn toàn với cơ cấu bàn 4 và bàn 6 của nhà hàng.
    2. **Hành vi tiêu dùng theo ca:** 
       * Buổi tối khách uống bia/rượu đạt xác suất $48\%$, doanh thu trung bình ca tối cao gấp 2.5 lần ca trưa.
       * Buổi trưa khách chủ yếu dùng nước ngọt/trà ($67\%$), tỷ lệ uống rượu chỉ có $0.5\%$.
    3. **Định mức tiêu thụ thịt:** Khách ăn gói Buffet Standard tiêu thụ bình quân $480\text{g thịt/người}$; gói VIP ăn các phần bò cao cấp tiêu thụ $580\text{g thịt/người}$.
    4. **Tỷ lệ hao hụt sơ chế (Yield Waste):** Mỗi món đều gán trực tiếp theo bảng BOM chuẩn ERP (ví dụ: Dẻ sườn bò rút gân hao $8\%$, Ba chỉ bò bào hao $3\%$).
  * Vì vậy, dữ liệu Monte Carlo bảo toàn đầy đủ các quy luật kinh tế và hành vi tiêu dùng thực tế.
* **💡 Dòng code chứng minh:** [generate_kbbq_analytics.py: dòng 186 - 280](file:///c:/Project%201/generate_kbbq_analytics.py#L186-L280).

---

## PHẦN 4: CÁC CÂU HỎI VỀ KIẾN TRÚC HỆ THỐNG & TÍNH KHẢ THI THỰC TẾ

### ❓ CÂU HỎI 8:
> **Giảng viên hỏi:** *"Nếu hệ thống mở rộng từ 4 chi nhánh lên 50 chi nhánh với hàng trăm nghìn giao dịch mỗi ngày, kiến trúc hiện tại sẽ gặp vấn đề gì và em sẽ nâng cấp như thế nào?"*

* **🎯 Ý đồ của Giảng viên:** Đánh giá tầm nhìn kiến trúc phần mềm và khả năng mở rộng hệ thống (Scalability).
* **🗣️ Cách trả lời chuẩn:**
  1. **Nút thắt cổ chai hiện tại:** Hiện tại hệ thống đang chạy prototype dạng tệp (Excel, JSON) và xử lý in-memory trên server HTTP đơn luồng ([chain_server.py](file:///c:/Project%201/chain_server.py)). Khi lên 50 chi nhánh sẽ bị xung đột ghi tệp đồng thời (Race Condition), nghẽn I/O và không đảm bảo tính toàn vẹn dữ liệu (ACID).
  2. **Giải pháp nâng cấp doanh nghiệp:**
     * **Cơ sở dữ liệu:** Chuyển sang **PostgreSQL** kết hợp phân vùng dữ liệu theo Chi nhánh và Thời gian (Partitioning by Branch ID & Month). Sử dụng bảng Audit Log `tbl_forecast_adjustments` để lưu vết.
     * **Backend API:** Xây dựng bằng **FastAPI** hoặc **Node.js (NestJS)** theo kiến trúc microservices không lưu trạng thái (Stateless), có cơ chế phân tầng bộ nhớ đệm (Caching) bằng **Redis** để lưu trữ bảng dự trù ca của từng chi nhánh.
     * **Message Broker:** Sử dụng **RabbitMQ** hoặc **Kafka** để truyền nhận các phiếu điều chuyển khẩn cấp (IST) và đơn đặt hàng Bếp Trung Tâm theo thời gian thực (Event-Driven Architecture).

---

### ❓ CÂU HỎI 9:
> **Giảng viên hỏi:** *"Dự án của em có gì khác biệt và vượt trội hơn so với các phần mềm POS đang bán phổ biến trên thị trường như KiotViet, iPOS hay Sapo?"*

* **🎯 Ý đồ của Giảng viên:** Khẳng định giá trị thực tiễn và tính mới (Novelty) của đề tài.
* **🗣️ Cách trả lời chuẩn:**
  * Các phần mềm POS hiện nay (KiotViet, iPOS, CukCuk) chỉ là hệ thống **Ghi nhận giao dịch quá khứ (Descriptive - Ghi nhận cái đã xảy ra)**: khách gọi món gì thì trừ kho món đó. Họ thiếu hoàn toàn năng lực **Dự báo chủ động tương lai (Predictive & Prescriptive - Dự báo cái sắp xảy ra và ra lệnh hành động)**.
  * **3 điểm vượt trội của đồ án:**
    1. **Khả năng dự báo nhu cầu theo công suất và lễ tết:** Tự động quy đổi từ số lượng khách và lịch lễ tết sang số kg thịt cần rã đông, số bao than cần xuất, số vỉ cần rửa trước khi ca làm việc bắt đầu.
    2. **Thuật toán rã đông 2 pha:** Triệt tiêu lãng phí thực phẩm hư hỏng (bài toán nhức nhối nhất của các chuỗi BBQ mà POS thông thường không giải quyết được).
    3. **Tự động hóa chuỗi cung ứng đa chi nhánh:** Tự động tính toán Reorder Point (ROP), tự gom đơn xuất kho Bếp Trung Tâm và làm tròn theo quy cách đóng gói chuỗi lạnh.

---

## PHẦN 5: BÍ QUYẾT BẢO VỆ ĐẠT ĐIỂM XUẤT SẮC (PRO-TIPS)

1. **Phong thái tự tin & Có số liệu chứng minh:** Khi trả lời, luôn gắn liền với số liệu cụ thể: *"Sau khi chạy mô hình 30 ngày, hệ thống giúp tiết kiệm 68.7% chi phí thịt thừa, tương đương hơn 15 triệu VNĐ/tháng cho 1 chi nhánh"* $\rightarrow$ Thuyết phục hơn rất nhiều so với nói chung chung.
2. **Luôn dẫn chứng dòng code cụ thể:** Hãy mở sẵn file [generate_kbbq_analytics.py](file:///c:/Project%201/generate_kbbq_analytics.py) và [kbbq_forecast_calculator.py](file:///c:/Project%201/kbbq_forecast_calculator.py). Khi thầy cô hỏi câu nào, bấm đúng vào dòng code minh họa câu đó.
3. **Thái độ lắng nghe:** Khi giảng viên phản biện, hãy mở đầu bằng: *"Em rất cảm ơn câu hỏi của Thầy/Cô, đây là một điểm rất thực tế trong bài toán vận hành..."* trước khi giải thích logic của mình.

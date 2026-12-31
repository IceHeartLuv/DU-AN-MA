# BÁO CÁO TỔNG HỢP TIẾN ĐỘ ĐỒ ÁN (ĐÁNH GIÁ ĐIỂM QUÁ TRÌNH - QT)

**Học phần:** Project 1 (Đồ Án 1) | **Quy mô báo cáo:** Chuẩn 4 Trang A4 (Mô tả nội dung • Phân tích lý thuyết • Hình ảnh minh họa)  
**Tên đề tài:** Xây Dựng Hệ Thống Hoạch Định Nguồn Lực, Dự Trù Nguyên Vật Liệu Thông Minh & Quản Trị Kho Bếp Chuỗi Nhà Hàng Nướng Hàn Quốc (K-BBQ Smart Kitchen ERP)  
**Mô hình triển khai:** 1 Bếp Trung Tâm & 4 Chi Nhánh Nhà Hàng (24 bàn / 118 ghế mỗi chi nhánh)  
**Cập nhật 31/12/2026:** nội dung và số liệu đã sửa theo mã nguồn hiện tại. Mọi số vận hành trong báo cáo là **dữ liệu mô phỏng**, không phải số đo tại nhà hàng.

---

## TRANG 1 — PHẦN 1: TỔNG QUAN ĐỀ TÀI, KIẾN TRÚC 4 TẦNG & QUẢN TRỊ CÔNG SUẤT PHÂN KHU 24 BÀN

### 1.1. Mô Tả Nội Dung Đã Thực Hiện (Content & Implementation Description)
Trong giai đoạn 1 của đồ án, nhóm đã mô hình hóa quy trình vận hành của một chuỗi nhà hàng nướng Hàn Quốc (phục vụ kết hợp **Buffet Standard 299k**, **Buffet VIP 399k** và **À la carte**), chuẩn hóa bộ danh mục **167 mã nguyên vật liệu** từ các file Excel gốc ([Danh_Muc_NVL_Chuan_ERP.xlsx](../data/Danh_Muc_NVL_Chuan_ERP.xlsx), [Bang_BOM_Chi_Tiet_ALC_BF.xlsx](../data/Bang_BOM_Chi_Tiet_ALC_BF.xlsx), [BOM_Do_Uong_Pha_Che_Chuan.xlsx](../data/BOM_Do_Uong_Pha_Che_Chuan.xlsx)) và xây dựng thành công **Kiến trúc phần mềm 4 tầng (4-Tier Architecture)** tích hợp bộ điều khiển đóng/mở động mặt bằng **24 bàn (118 ghế)** chia làm 3 phân khu:
* **Khu A (10 bàn 4 ghế = 40 ghế)** và **Khu B (8 bàn 6 ghế = 48 ghế)**: Mở thường trực (18 bàn / 88 ghế).
* **Khu C (3 bàn 4 ghế + 3 bàn 6 ghế = 30 ghế)**: Tự động đóng vào ngày thường vắng khách để tiết kiệm điện điều hòa, hút khói âm bàn và nhân sự; tự động mở khi khách đặt lẻ từ 50, khách đoàn từ 20, hoặc vào cuối tuần/lễ tết.

### 1.2. Phân Tích Cơ Sở Lý Thuyết & Mô Hình Toán Học (Theoretical Analysis)
Khách trong ngày gồm khách đặt lẻ $B$ (trừ tỷ lệ không đến $\alpha$), khách đoàn $G$ và khách vãng lai. Khách vãng lai được dự báo bằng hồi quy tuyến tính theo số khách đặt, học riêng cho từng loại ngày từ dữ liệu mô phỏng tháng 12/2026:

$$P = \min\Big(\text{round}\big(B(1-\alpha) + a + b\,B + 0{,}98\,G\big),\; P_{\max}\Big), \qquad P_{\max} = \min\big(\text{ghế} \times R,\; 3{,}6 \times \text{round}(\text{bàn} \times R)\big)$$

| Loại ngày | $\alpha$ | $a$ | $b$ | $R$ (lượt/ngày) | Số ngày học |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Ngày thường | 7,0% | 10,03 | 0,693 | 1,7 (2,2 khi đoàn từ 30) | 20 |
| Cuối tuần (T7, CN) | 5,7% | 3,22 | 1,407 | 2,5 | 8 |
| Ngày lễ | 5,0% | 21,29 | 1,288 | 2,8 | 3 (độ tin cậy thấp) |

* Chưa có số đặt thì dùng trung bình cùng loại ngày và ghi rõ "chưa có booking".
* Trần khách lấy trần thấp hơn giữa ghế và bàn. Ngày thường đóng Khu C, trần là 111 khách chứ không phải 150.
* Bản đầu dùng $B(1-\alpha)/(1-\beta)$: ước 0 khách khi chưa có ai đặt và lệch +15,1% vào cuối tuần, +35,7% vào ngày lễ trên dữ liệu tháng 12. Sai số trung bình của cách mới trên 17–31/12 (không tính lễ) là 4,9% lúc sáng và 4,7% lúc 15h.
* Khu C mở khi: cuối tuần, ngày lễ, $G \ge 20$ hoặc $B \ge 50$.

### 1.3. Hình Ảnh Minh Họa Phần 1 (Kiến Trúc Hệ Thống & Công Suất Phân Khu 24 Bàn)
![Hình 1: Kiến trúc hệ thống 4 tầng và Cơ chế đóng mở động mặt bằng 24 bàn](figures/fig1_architecture_zoning.png)

---

## TRANG 2 — PHẦN 2: CƠ SỞ DỮ LIỆU 19 BẢNG SQLITE & MÁY CHỦ NHIỀU MÁY CÙNG MẠNG

### 2.1. Mô Tả Nội Dung Đã Thực Hiện (Content & Implementation Description)
1. **Cơ sở dữ liệu SQLite 19 bảng** ([database.py](../server/database.py)): trung tâm là sổ giao dịch kho `tbl_stock_moves`. Tồn kho không được gõ trực tiếp mà bằng tổng các giao dịch: tồn đầu, nhập, tiêu thụ, vay mượn, chênh lệch kiểm kê.
2. **Máy chủ HTTP và API** ([chain_server.py](../server/chain_server.py)): mở 6 cổng, `8080` (toàn chuỗi), `8000` (Bếp Trung Tâm), `8001`–`8004` (4 chi nhánh). Các máy trong cùng mạng truy cập bằng địa chỉ IP của máy chủ.
3. **Đăng nhập và phân quyền ở máy chủ** ([auth.py](../server/auth.py)): mật khẩu băm PBKDF2, phiên lưu bằng cookie `HttpOnly`. Mỗi thao tác đều kiểm tra trạm và chi nhánh của tài khoản.

### 2.2. Toàn vẹn dữ liệu và làm việc khi mất mạng
* **Giao dịch và ràng buộc:** mỗi thao tác chạy trong một giao dịch SQLite; khóa ngoại và ràng buộc `CHECK` chặn số âm, mã lạ. Dữ liệu sai trả mã 400, thiếu quyền 401/403, bản ghi cũ hơn trả 409 để không đè số của người khác.
* **Mất mạng:** thao tác nằm trong hàng đợi của trình duyệt, mỗi thao tác có mã riêng. Khi có mạng lại, hàng đợi được gửi hết rồi mới tải dữ liệu về; gửi lặp không bị ghi hai lần.
* **Đồng bộ:** thao tác ghi được gửi ngay; mỗi 5 giây trình duyệt hỏi máy chủ có gì mới không, có thì tải về, nên số của máy khác hiện sau khoảng 5 giây.

| Nhóm | Bảng | Vai trò |
| :--- | :--- | :--- |
| Danh mục | `tbl_outlets`, `tbl_items` | 5 điểm vận hành, 167 mã hàng, định mức, giá vốn, quy cách |
| Kế hoạch, đặt hàng (Tab 1, 2) | `tbl_daily_forecast`, `tbl_forecast_details`, `tbl_ck_orders`, `tbl_ck_order_lines` | Khách đặt, số bếp trưởng sửa, đơn gửi Bếp Trung Tâm, lượng nhận thực tế |
| Kho (Tab 3, 4) | `tbl_stock_moves`, `tbl_lot_marks`, `tbl_consumption`, `tbl_ist`, `tbl_receipts`, `tbl_eod_counts`, `tbl_eod_locks` | Sổ giao dịch, lượng dùng thật, vay mượn, kiểm kê, khóa sổ |
| Hiệu chỉnh (Tab 5) | `tbl_calibrations`, `tbl_calibration_samples` | Định mức cũ và mới, mẫu đã dùng |
| Tài khoản, kiểm soát | `tbl_users`, `tbl_sessions`, `tbl_ops`, `tbl_audit_log` | Đăng nhập, chống gửi lặp, nhật ký thay đổi |

### 2.3. Hình Ảnh Minh Họa Phần 2
![Hình 2: 19 bảng SQLite và sổ giao dịch kho](figures/fig2_erd_database.png)

---

## TRANG 3 — PHẦN 3: BÓC TÁCH ĐỊNH MỨC, RÃ ĐÔNG 2 PHA & ĐẶT HÀNG BẾP TRUNG TÂM

### 3.1. Mô Tả Nội Dung Đã Thực Hiện (Content & Implementation Description)
Lượng dự trù được tính từ khách dự báo và định mức, lịch rã đông chia hai pha, hàng đếm chiếc (`QUẢ`, `LON`, `CHAI`, `CỐC`) làm tròn số nguyên, số kiện đặt làm tròn lên theo quy cách. Hiệu quả rã đông được đo bằng [backtest_defrost.py](../analytics_engine/backtest_defrost.py) trên bộ dữ liệu mô phỏng tháng 12/2026 (31 ngày × 4 chi nhánh).

### 3.2. Phân Tích Cơ Sở Lý Thuyết & Hệ Phương Trình Tối Ưu Kho Bếp
1. **Lý thuyết Bóc tách định mức MRP-I (BOM Explosion):**
   * *Theo đầu khách (mọi mã hàng trong app):* Có tính đến tỷ lệ hao hụt sơ chế $w_i$ (cắt gân, lọc mỡ $5\% \div 12\%$):
     $$D_{i,\text{gross}} = \frac{P_{\text{final}} \times \text{NetPortion}_i}{1 - w_i} = P_{\text{final}} \times r_i, \quad \text{với } D_i = \begin{cases} \text{round}(D_{i,\text{gross}}), & \text{nếu } \text{UoM}_i \in \{\text{QUẢ, LON, CHAI, CỐC...}\} \\ \text{round}(D_{i,\text{gross}}, 1), & \text{nếu } \text{UoM}_i \in \{\text{KG, LÍT...}\} \end{cases}$$
   * *Than, cồn thạch:* định mức gốc theo lượt bàn ($0.45\text{ kg}$, $1.5\text{ cốc}$) được chia cho $3{,}6$ khách/lượt bàn thành $0.125\text{ kg}$ và $0.42\text{ cốc}$ mỗi khách, để dùng chung công thức trên. Ngày có nhiều bàn 2 người thì cần nhiều hơn mức này; phần dự trữ ở mục 3 bù cho sai lệch đó. Riêng lượt thay vỉ inox ($3.5\text{ lượt/bàn}$) tính theo số lượt bàn $T_{\text{served}} = \lceil P_{\text{final}}/3{,}6 \rceil$.
2. **Mô hình Lập lịch Rã đông Thịt 2 Pha (Two-Stage Stochastic Defrosting):**
   * **Hai phân khúc:** thịt buffet rã đông theo hai pha; thịt gọi món giữ ở −2 đến 2°C, chỉ lấy ra khi khách gọi, không rã trước và không cộng đệm. Backtest bên dưới tính trên toàn bộ thịt vì dữ liệu mô phỏng không tách hai loại.
   * **Pha 1 lúc 09:00**: $Q_1 = 0{,}75 \times 1{,}1 \times D_{\text{sáng}}$, theo dự báo buổi sáng. **Pha 2 lúc 15:00**: $Q_2 = \max(0,\; 1{,}1 \times D_{15h} - Q_1)$, theo số khách đặt đến 15h. Hệ số 1,1 là mức đệm 10%.
   * **Backtest trên dữ liệu mô phỏng 17–31/12/2026** (48 ngày-chi nhánh, không tính lễ, mỗi dự báo chỉ học từ các ngày trước): so với rã đông cố định mức cao (P95), lượng thịt dư giảm từ **1.009,4 kg xuống 250,5 kg (−75,2%)**, lượng thiếu giảm từ 25,4 kg xuống 0. Phần lớn lợi ích đến từ việc dự báo theo số khách đặt: cùng dự báo đó mà chỉ rã đông 1 pha cũng cho 242,6 kg dư và 0,5 kg thiếu.
   * **Giới hạn:** mọi cách làm được tính cùng tỷ lệ hỏng giả định 70% trên phần dư. Mức đệm 10% được chọn trên 08–16/12, nhưng tiêu chí chọn đã đổi sau khi xem kết quả 17–31/12, nên phần đánh giá không độc lập hoàn toàn. Dữ liệu mô phỏng cũng không phân biệt được tỷ lệ pha 1 nào tốt nhất trong khoảng 50–95%.
3. **Đặt hàng Bếp Trung Tâm và dự trữ hàng bắt buộc:**
   $$N_{\text{kiện}} = \left\lceil \frac{\max(0,\; D_{\text{tới lần giao sau}} + s_i D_{\max} - I_{\text{tồn đầu}})}{\text{Quy cách}} \right\rceil$$
   Ca trưa 11h–14h, ca tối 18h–22h, hàng về trong khoảng nghỉ 14h–18h: rau, thịt hàng ngày, hàng khô hàng tuần. Nhu cầu tới lần giao sau gồm hôm nay, các ngày ở giữa và ca trưa của ngày giao kế tiếp. Dự trữ $s_i = 1$ (100% nhu cầu $D_{\max}$ của ngày đông nhất trong kỳ) với than và cồn thạch, vì thiếu một trong hai là phải ngừng bán; bia Tiger Bạc và Soju nhập thêm 20% nhu cầu cả kỳ vào Thứ Hai; $s_i = 0$ với hàng còn lại, nên hàng đó có thể hết khi khách đông hơn dự báo. Tab 2 báo món *thiếu ca trưa* (tồn đầu ngày không đủ bán trưa), món *dễ hết* (có dưới 1 lần nhu cầu) và món *cần upsale* (có từ 2 lần nhu cầu). Các mức này là **giả định vận hành**, chưa tính từ dữ liệu thật. Các công thức $SS = Z\sigma\sqrt{L}$, $ROP$ và $EOQ$ chỉ được khảo sát trong phần phân tích, app không dùng để đặt hàng vì lịch giao đã cố định.

### 3.3. Hình Ảnh Minh Họa Phần 3 (Backtest Rã Đông)
![Hình 3: Thịt dư và thiếu theo cách rã đông, và ảnh hưởng của mức đệm](figures/fig3_defrost_backtest.png)

---

## TRANG 4 — PHẦN 4: LIÊN THÔNG 6 PHÂN HỆ WEB ERP, ĐỐI SOÁT EOD 22H30, MENU ENGINEERING & HIỆU CHỈNH ĐỊNH MỨC

### 4.1. Mô Tả Nội Dung Đã Thực Hiện (Content & Implementation Description)
Nhóm đã hoàn thiện toàn bộ giao diện Web ERP ([index.html](../frontend/index.html), [styles.css](../frontend/styles.css), [ui.js](../frontend/ui.js)) gồm **6 Tab nghiệp vụ liên thông**, hệ thống **phân quyền 7 trạm** (thịt, bếp nóng, bếp lạnh, bar, than và sảnh, rửa bát, tổng bếp trưởng) và **xuất báo cáo Excel** (`SpreadsheetML .xls`; quản lý chi nhánh 6 trang, nhân viên 4 trang không có giá vốn, Bếp Trung Tâm 3 trang):
* **Vòng lặp tồn kho 24h:** dự trù Tab 1 sinh đơn đề xuất ở Tab 2; hàng nhận, vay mượn (Tab 3) và lượng dùng thật ghi vào sổ giao dịch; khóa sổ 22h30 ở Tab 4 chuyển số đếm thành tồn đầu ngày hôm sau, đúng một lần. Chỉ quản lý được mở khóa và phải ghi lý do.
* Chưa có số bán thì Tab 4 ghi "Chưa có số bán", không thay bằng số dự trù.
* **Tab 5:** ma trận thực đơn 12 món (khách gọi món, ước tính từ tỷ lệ gọi giả định), lãi vé buffet 299.000đ và 399.000đ, và đề xuất hiệu chỉnh định mức từ lượng dùng thật.
* **Tab 6:** nhật ký thao tác cho quản lý: ai sửa, lúc nào, số cũ và số mới.
* **Vay mượn (Tab 3):** quản lý hai chi nhánh cùng duyệt thì hai kho đổi cùng lúc; hết ngày chưa duyệt đủ thì phiếu hết hiệu lực.

### 4.2. Phân Tích Cơ Sở Lý Thuyết: Phương Trình Cân Bằng Vật Chất, Ma Trận Kasavana & Smith & San Bằng Mũ
1. **Phương trình Cân bằng Vật chất & Kiểm toán Hao hụt Cuối ngày (EOD Mass Balance Equation):**
   Tại thời điểm chốt ca 22h30, tồn kho lý thuyết ($I_{\text{theo}}$) và giá trị sai lệch kiểm toán ($\Delta_{\text{VNĐ}}$) của từng chi nhánh $k \in \{\text{CN1..CN4}\}$ được xác định bởi:
   $$I_{\text{theo}}^{(k)} = I_{\text{đầu ca}}^{(k)} + Q_{\text{nhập CK}}^{(k)} + \sum_{j \neq k} Q_{\text{mượn IST}}^{(j \to k)} - \sum_{j \neq k} Q_{\text{cho mượn IST}}^{(k \to j)} - Q_{\text{dùng thật}}^{(k)}, \quad \Delta_{\text{VNĐ}}^{(k)} = \left(I_{\text{đếm thực tế}}^{(k)} - I_{\text{theo}}^{(k)}\right) \times C_{\text{unit}}$$
2. **Lý thuyết Ma trận Kỹ thuật Thực đơn 4 Góc phần tư (Kasavana & Smith Menu Engineering Matrix):**
   Gọi $Q_i$ là số đĩa bán của món $i$ và $CM_i = P_{\text{bán}, i} - C_{\text{vốn}, i}$ là lãi gộp đóng góp mỗi đĩa. So sánh với ngưỡng $\overline{Q} = 0{,}7 \cdot \frac{1}{N}\sum Q_i$ và $\overline{CM} = \frac{\sum Q_i CM_i}{\sum Q_i}$ (tính riêng món ăn và đồ uống), mỗi món được phân vào 4 nhóm chiến lược:
   * **`[1] STAR` ($Q_i \ge \overline{Q}, CM_i \ge \overline{CM}$):** Món chủ lực sinh lời cao nhất $\rightarrow$ không để đứt hàng.
   * **`[2] PLOWHORSE` ($Q_i \ge \overline{Q}, CM_i < \overline{CM}$):** Món hút khách nhưng lãi mỏng $\rightarrow$ Kiểm soát định lượng cắt thái.
   * **`[3] PUZZLE` ($Q_i < \overline{Q}, CM_i \ge \overline{CM}$):** Lãi cao nhưng ít khách gọi $\rightarrow$ Đẩy mạnh nhân viên tư vấn Upsell.
   * **`[4] DOG` ($Q_i < \overline{Q}, CM_i < \overline{CM}$):** Bán chậm, lãi thấp $\rightarrow$ Giảm lượng rã đông ca sáng.
3. **Hiệu chỉnh định mức bằng san bằng mũ ($\alpha = 0{,}30$):**
   $$r_{\text{mới}} = (1-\alpha)\,r_{\text{cũ}} + \alpha\,r_{\text{qs}}, \qquad r_{\text{qs}} = \frac{\sum \text{lượng dùng thật}}{\sum \text{khách thực tế}}$$
   Đây là công thức thống kê đơn giản, không phải học máy. Mỗi ngày của mỗi chi nhánh chỉ được dùng một lần, cần tối thiểu 7 mẫu và mỗi lần đổi tối đa ±10%.

### 4.3. Hình Ảnh Minh Họa Phần 4 (Ma Trận Thực Đơn & Hiệu Chỉnh Định Mức)
![Hình 4: Ma trận thực đơn và hiệu chỉnh định mức trên dữ liệu mô phỏng](figures/fig4_menu_calibration.png)

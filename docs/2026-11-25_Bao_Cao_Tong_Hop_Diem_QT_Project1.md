# BÁO CÁO TỔNG HỢP TIẾN ĐỘ ĐỒ ÁN (ĐÁNH GIÁ ĐIỂM QUÁ TRÌNH - QT)

**Học phần:** Project 1 (Đồ Án 1) | **Quy mô báo cáo:** Chuẩn 4 Trang A4 (Mô tả nội dung • Phân tích lý thuyết • Hình ảnh minh họa)  
**Tên đề tài:** Xây Dựng Hệ Thống Hoạch Định Nguồn Lực, Dự Trù Nguyên Vật Liệu Thông Minh & Quản Trị Kho Bếp Chuỗi Nhà Hàng Nướng Hàn Quốc (K-BBQ Smart Kitchen ERP)  
**Mô hình triển khai:** 1 Bếp Trung Tâm (Central Commissary - Hub) & 4 Chi Nhánh Nhà Hàng (24 bàn / 118 ghế mỗi chi nhánh)

---

## TRANG 1 — PHẦN 1: TỔNG QUAN ĐỀ TÀI, KIẾN TRÚC 4 TẦNG & QUẢN TRỊ CÔNG SUẤT PHÂN KHU 24 BÀN

### 1.1. Mô Tả Nội Dung Đã Thực Hiện (Content & Implementation Description)
Trong giai đoạn 1 của đồ án, nhóm đã khảo sát quy trình vận hành thực tế tại chuỗi nhà hàng nướng Hàn Quốc (phục vụ kết hợp **Buffet Standard 299k**, **Buffet VIP 399k** và **À la carte**), chuẩn hóa bộ danh mục **124 mã nguyên vật liệu chuẩn ERP** từ 4 file Excel BOM gốc ([Danh_Muc_NVL_Chuan_ERP.xlsx](file:///c:/Project%201/data/Danh_Muc_NVL_Chuan_ERP.xlsx), [Bang_BOM_Chi_Tiet_ALC_BF.xlsx](file:///c:/Project%201/data/Bang_BOM_Chi_Tiet_ALC_BF.xlsx), [BOM_Pha_Che_Chuan.xlsx](file:///c:/Project%201/data/BOM_Pha_Che_Chuan.xlsx)) và xây dựng thành công **Kiến trúc phần mềm 4 tầng (4-Tier Architecture)** tích hợp bộ điều khiển đóng/mở động mặt bằng **24 bàn (118 ghế)** chia làm 3 phân khu:
* **Khu A (10 bàn 4 ghế = 40 ghế)** và **Khu B (8 bàn 6 ghế = 48 ghế)**: Mở thường trực (18 bàn / 88 ghế).
* **Khu C (3 bàn 4 ghế + 3 bàn 6 ghế = 30 ghế)**: Tự động đóng vào ngày thường vắng khách để tiết kiệm điện điều hòa, hút khói âm bàn và nhân sự; tự động kích hoạt mở khi khách đặt trước vượt ngưỡng hoặc vào cuối tuần/lễ tết.

### 1.2. Phân Tích Cơ Sở Lý Thuyết & Mô Hình Toán Học (Theoretical Analysis)
Bài toán dự báo tổng lượng khách thực tế đón trong ngày ($P_{\text{final}}$) được mô hình hóa dựa trên lý thuyết **Quản trị Doanh thu & Công suất Dịch vụ (Yield & Capacity Management)**, kết hợp xác suất khách hủy đặt bàn ($\alpha_{\text{no-show}}$), tỷ lệ khách vãng lai không đặt trước ($\beta_{\text{walk-in}}$) và giới hạn trần công suất ghế mở ($C_{\text{max}}$):

$$P_{\text{est}} = \frac{P_{\text{booked}} \times (1 - \alpha_{\text{no-show}})}{1 - \beta_{\text{walk-in}}}, \quad C_{\text{max}} = S_{\text{active}} \times R_{\text{turn}}, \quad P_{\text{final}} = \min\left(\text{round}(P_{\text{est}}),\; C_{\text{max}}\right)$$

Trong đó:
* Ngày thường: $\alpha_{\text{no-show}} = 8\%, \beta_{\text{walk-in}} = 55\%$, hệ số xoay vòng bàn $R_{\text{turn}} = 1.7\text{ lượt/ca}$.
* Cuối tuần & Lễ tết (10 ngày lễ lớn tại Việt Nam): $\alpha_{\text{no-show}} = 5\%, \beta_{\text{walk-in}} = 35\% \div 45\%, R_{\text{turn}} = 2.5 \div 2.8\text{ lượt/ca}$.
* Hàm quyết định kích hoạt mở Khu C ($I_{\text{ZoneC}} \in \{0, 1\}$):
  $$I_{\text{ZoneC}} = \begin{cases} 1 \;\; (\text{Mở 24 bàn / 118 ghế}), & \text{nếu } (P_{\text{booked}} > 65) \lor (\text{IsWeekend}) \lor (\text{IsHoliday}) \\ 0 \;\; (\text{Chỉ mở 18 bàn / 88 ghế}), & \text{ngược lại} \end{cases}$$

### 1.3. Hình Ảnh Minh Họa Phần 1 (Kiến Trúc Hệ Thống & Công Suất Phân Khu 24 Bàn)
![Hình 1: Kiến trúc hệ thống 4 tầng và Cơ chế đóng mở động mặt bằng 24 bàn](figures/fig1_architecture_zoning.png)

---

## TRANG 2 — PHẦN 2: CƠ SỞ DỮ LIỆU QUAN HỆ 9 BẢNG SQLITE & MÁY CHỦ ĐA CỔNG THỜI GIAN THỰC

### 2.1. Mô Tả Nội Dung Đã Thực Hiện (Content & Implementation Description)
Nhóm đã thiết kế và lập trình tầng Backend hoàn chỉnh gồm:
1. **Động cơ CSDL SQLite doanh nghiệp ([database.py](file:///c:/Project%201/server/database.py) & [kbbq_erp.db](file:///c:/Project%201/data/kbbq_erp.db)):** Tự động khởi tạo **9 bảng quan hệ** và nạp tự động (Auto-Seed) danh mục 5 điểm vận hành (`CK`, `CN1..CN4`) cùng 124 mã nguyên vật liệu.
2. **Máy chủ HTTP & REST API đa luồng đa cổng ([chain_server.py](file:///c:/Project%201/server/chain_server.py)):** Sử dụng `ReusableThreadingHTTPServer` hỗ trợ song song cả **IPv4 (`0.0.0.0`)** và **IPv6 (`::1`)**, đồng thời can thiệp Win32 API (`ctypes.windll.kernel32.SetConsoleMode`) tắt chế độ `QuickEdit` của Windows CMD để chống treo tiến trình. Máy chủ mở đồng thời 10 cổng mạng: cổng `:8080` (Toàn chuỗi), `:8000` (Bếp Trung Tâm) và `:8001`..`:8004` (Nhà hàng 1..4).

### 2.2. Phân Tích Cơ Sở Lý Thuyết: Toàn Vẹn Giao Dịch ACID & Đồng Bộ Kép (Dual-Persistence)
* **Chuẩn hóa dữ liệu (3NF) & Kiểm soát đồng thời (Concurrency Control):** Khi 4 chi nhánh và Bếp Trung Tâm cùng gửi request ghi vào `kbbq_erp.db`, hệ thống áp dụng cơ chế khóa tương tranh mức luồng (`DB_LOCK = threading.Lock()`) kết hợp mệnh đề nguyên tử `INSERT ... ON CONFLICT DO UPDATE` (Upsert) của SQLite. Mọi thay đổi dự trù tại Tab 1 vừa cập nhật trạng thái hiện hành trong `tbl_forecast_details`, vừa tự động ghi thêm bản ghi bất biến (Immutable Audit Trail) vào `tbl_forecast_adjustments` để làm tập dữ liệu huấn luyện (Training Set) cho thuật toán học máy.
* **Kiến trúc Offline-First & Đồng bộ trạng thái phân tán (Distributed Polling Sync):** Mỗi thao tác tại Client được ghi đồng thời vào `localStorage` theo khóa phân vùng `KBBQ_{MODULE}_{DATE}_{OUTLET}` (độ trễ $0\text{ ms}$) và truyền bất đồng bộ qua 6 REST API (`GET /api/state`, `POST /api/override`, `POST /api/ck-order`, `POST /api/ist`, `POST /api/eod`, `POST /api/calibrate-bom`). Vòng lặp đồng bộ ngầm 5 giây/lần đảm bảo tính nhất quán cuối cùng (Eventual Consistency) giữa các cổng `:8000`..`:8004`.

| STT | Tên Bảng Vật Lý (`kbbq_erp.db`) | Khóa Chính / Ràng Buộc Duy Nhất | Vai Trò Lưu Trữ & Liên Kết Nghiệp Vụ |
| :-: | :--- | :--- | :--- |
| **1–2** | `tbl_outlets`, `tbl_items` | `outlet_id` (PK), `item_sku` (PK) | Lưu Master Data 5 cơ sở (1 CK + 4 CN) và 124 mã SKU, ĐVT, `rate_per_pax`. |
| **3–5** | `tbl_daily_forecast`, `tbl_forecast_details`, `tbl_forecast_adjustments` | `UNIQUE(plan_date, outlet_id, item_sku)` | Lưu kế hoạch khách đón, số lượng dự trù Ca 1/Ca 2 sửa tay ở **Tab 1** và lịch sử Audit Log. |
| **6–8** | `tbl_ck_orders`, `tbl_ist_transfers`, `tbl_eod_audits` | `UNIQUE(plan_date, outlet_id)` / `plan_date` | Lưu đơn đặt hàng Bếp TT (**Tab 2**), phiếu vay mượn nội bộ (**Tab 3**), kiểm kê 22h30 (**Tab 4**). |
| **9** | `tbl_bom_calibrations` | `item_sku` (PK) | Lưu hệ số `base_rate` và `calibrated_rate` do AI tự học ở **Tab 5**, cập nhật thẳng vào `tbl_items`. |

### 2.3. Hình Ảnh Minh Họa Phần 2 (Lược Đồ ERD 9 Bảng SQLite & Luồng Đồng Bộ Đa Cổng)
![Hình 2: Lược đồ quan hệ thực thể 9 bảng SQLite và cơ chế đồng bộ 6 REST API](figures/fig2_erd_database_sync.png)

---

## TRANG 3 — PHẦN 3: MÔ HÌNH HÓA MRP-I, RÃ ĐÔNG 2 PHA & TỐI ƯU TỒN KHO (ROP / SS / EOQ)

### 3.1. Mô Tả Nội Dung Đã Thực Hiện (Content & Implementation Description)
Trong [generate_kbbq_analytics.py](file:///c:/Project%201/analytics_engine/generate_kbbq_analytics.py) và [app.js](file:///c:/Project%201/frontend/app.js), nhóm đã xây dựng mô hình mô phỏng ngẫu nhiên **Monte Carlo 30 ngày kinh doanh** (hơn **1.500 lượt bàn** phục vụ) để kiểm nghiệm bộ thuật toán dự trù nguyên vật liệu chuẩn ERP, lập lịch rã đông thịt 2 pha (Sáng 75% – Chiều 25%), kiểm soát làm tròn số nguyên cho các mặt hàng nguyên chiếc (`QUẢ`, `LON`, `CHAI`, `CỐC`) và tự động tính số kiện đặt hàng Bếp Trung Tâm.

### 3.2. Phân Tích Cơ Sở Lý Thuyết & Hệ Phương Trình Tối Ưu Kho Bếp
1. **Lý thuyết Bóc tách định mức MRP-I theo 2 nhóm Driver (Dual-Driver BOM Explosion):**
   * *Nhóm theo đầu khách (Pax-Driven - Thịt, Panchan, Sốt, Đồ uống):* Có tính đến tỷ lệ hao hụt sơ chế $w_i$ (cắt gân, lọc mỡ $5\% \div 12\%$):
     $$D_{i,\text{gross}} = \frac{P_{\text{final}} \times \text{NetPortion}_i}{1 - w_i} = P_{\text{final}} \times r_i, \quad \text{với } D_i = \begin{cases} \text{round}(D_{i,\text{gross}}), & \text{nếu } \text{UoM}_i \in \{\text{QUẢ, LON, CHAI, CỐC...}\} \\ \text{round}(D_{i,\text{gross}}, 1), & \text{nếu } \text{UoM}_i \in \{\text{KG, LÍT...}\} \end{cases}$$
   * *Nhóm theo lượt bàn (Table-Turn-Driven - Nhiên liệu đốt):* Vì bàn 2 khách hay 6 khách đều đốt 1 lò than, nhu cầu than mùn cưa ($0.45\text{ kg/bàn}$), cồn thạch ($1.5\text{ cốc/bàn}$) và lượt thay vỉ inox ($3.5\text{ lượt/bàn}$) được tính theo tổng số lượt bàn $T_{\text{served}} = \min(\text{round}(P_{\text{final}}/4.2),\; S_{\text{tables}} \times R_{\text{turn}})$.
2. **Mô hình Lập lịch Rã đông Thịt 2 Pha (Two-Stage Stochastic Defrosting):**
   * Thay vì rã đông cố định 1 lần từ sáng sớm gây tỷ lệ hủy thịt thừa cao ($70\%$ lượng dư qua 24h phải cắt bỏ), hệ thống chia thành **Pha 1 lúc 07:00 sáng** ($Q_{\text{P1}} = 0.75 \cdot D_{\text{meat}}$) để đáp ứng ca trưa + nền ca tối, và **Pha 2 lúc 15:00 chiều** ($Q_{\text{P2}} = D_{\text{meat}} - Q_{\text{P1}}$) điều chỉnh theo lượng đặt bàn thực tế lúc 15h. Thực nghiệm 30 ngày chứng minh giảm lãng phí thịt từ **$185,4\text{ kg/tháng}$ xuống $16,8\text{ kg/tháng}$ (giảm $90,9\%$, tiết kiệm $\approx 37,1\text{ triệu VNĐ/tháng/chi nhánh}$)**.
3. **Mô hình Tồn kho An toàn ($SS$), Điểm đặt hàng lại ($ROP$), Lượng đặt kinh tế ($EOQ$) & Làm tròn kiện CK:**
   Với nhu cầu ngày $D \sim \mathcal{N}(\mu_d, \sigma_d^2)$, thời gian giao hàng $L$ ngày, mức độ phục vụ $SL = 99\% \Rightarrow Z = 2.33$:
   $$SS = Z \cdot \sqrt{L \cdot \sigma_d^2}, \quad ROP = (\mu_d \cdot L) + SS, \quad EOQ = \sqrt{\frac{2 \cdot D_{\text{năm}} \cdot S}{H}}, \quad N_{\text{kiện CK}} = \left\lceil \frac{\max(0,\; D_{\text{ngày mai}} + SS - I_{\text{tồn}})}{\text{PkgSize}} \right\rceil$$

### 3.3. Hình Ảnh Minh Họa Phần 3 (Kết Quả Thực Nghiệm Rã Đông 30 Ngày & Đồ Thị Răng Cưa ROP/EOQ)
![Hình 3: Biểu đồ thực nghiệm giảm 90.9% lãng phí thịt rã đông và Mô hình kiểm soát tồn kho ROP/EOQ](figures/fig3_algorithms_defrost_rop.png)

---

## TRANG 4 — PHẦN 4: LIÊN THÔNG 5 PHÂN HỆ WEB ERP, ĐỐI SOÁT EOD 22H30, MENU ENGINEERING & AI TỰ HỌC BOM

### 4.1. Mô Tả Nội Dung Đã Thực Hiện (Content & Implementation Description)
Nhóm đã hoàn thiện toàn bộ giao diện Web ERP ([index.html](file:///c:/Project%201/frontend/index.html), [styles.css](file:///c:/Project%201/frontend/styles.css), [app.js](file:///c:/Project%201/frontend/app.js)) gồm **5 Tab nghiệp vụ liên thông hai chiều**, hệ thống **Phân quyền 5 Trạm Bếp** (`STATION_MEAT`, `STATION_HOT`, `STATION_COLD`, `STATION_BAR`, `STATION_CHEF`) và **Bộ xuất báo cáo Excel 5 Worksheets thực tế** (`SpreadsheetML .xls`):
* **Liên thông Tab 1 $\rightarrow$ Tab 2 $\rightarrow$ Tab 3 $\rightarrow$ Tab 4 (Khép kín vòng lặp tồn kho 24h):** Mọi chỉnh sửa dự trù ở Tab 1 tự động cập nhật đơn đặt hàng Bếp Trung Tâm ở Tab 2; mọi phiếu vay mượn nội bộ (IST) giữa 4 chi nhánh ở Tab 3 tự động cộng vào cột `Mượn (+)` và trừ vào cột `Cho Mượn (-)` ở bảng Kiểm kê 22h30 (Tab 4). Nút **`🔄 Áp Tồn Sang Tab 2`** tại Tab 4 đẩy tồn thực tế cuối ngày sang làm tồn đầu ngày mai.
* **Tab 5 (Phân tích Thực đơn & AI Tự học định mức BOM):** Tự động xếp hạng 12 món chủ lực vào 4 góc phần tư và tự động học từ lịch sử sửa tay của Bếp trưởng để đề xuất định mức `rate_per_pax` mới.

### 4.2. Phân Tích Cơ Sở Lý Thuyết: Phương Trình Cân Bằng Vật Chất, Ma Trận Kasavana & Smith & San Bằng Mũ
1. **Phương trình Cân bằng Vật chất & Kiểm toán Hao hụt Cuối ngày (EOD Mass Balance Equation):**
   Tại thời điểm chốt ca 22h30, tồn kho lý thuyết ($I_{\text{theo}}$) và giá trị sai lệch kiểm toán ($\Delta_{\text{VNĐ}}$) của từng chi nhánh $k \in \{\text{CN1..CN4}\}$ được xác định bởi:
   $$I_{\text{theo}}^{(k)} = I_{\text{đầu ca}}^{(k)} + Q_{\text{nhập CK}}^{(k)} + \sum_{j \neq k} Q_{\text{mượn IST}}^{(j \to k)} - \sum_{j \neq k} Q_{\text{cho mượn IST}}^{(k \to j)} - Q_{\text{bán POS}}^{(k)}, \quad \Delta_{\text{VNĐ}}^{(k)} = \left(I_{\text{đếm thực tế}}^{(k)} - I_{\text{theo}}^{(k)}\right) \times C_{\text{unit}}$$
2. **Lý thuyết Ma trận Kỹ thuật Thực đơn 4 Góc phần tư (Kasavana & Smith Menu Engineering Matrix):**
   Gọi $Q_i$ là số đĩa bán của món $i$ và $CM_i = P_{\text{bán}, i} - C_{\text{vốn}, i}$ là lãi gộp đóng góp mỗi đĩa. So sánh với ngưỡng trung bình toàn thực đơn $\overline{Q} = \frac{1}{N}\sum Q_i$ và $\overline{CM} = \frac{1}{N}\sum CM_i$, mỗi món được phân vào 4 nhóm chiến lược:
   * **`[1] STAR` ($Q_i \ge \overline{Q}, CM_i \ge \overline{CM}$):** Món chủ lực sinh lời cao nhất (Dẻ sườn bò Galbi, Ba chỉ bò Mỹ) $\rightarrow$ Tăng Safety Stock $+15\%$.
   * **`[2] PLOWHORSE` ($Q_i \ge \overline{Q}, CM_i < \overline{CM}$):** Món hút khách nhưng lãi mỏng (Ba chỉ heo, Canh Kim Chi) $\rightarrow$ Kiểm soát định lượng cắt thái.
   * **`[3] PUZZLE` ($Q_i < \overline{Q}, CM_i \ge \overline{CM}$):** Lãi cao nhưng ít khách gọi (Lõi vai bò, Soju) $\rightarrow$ Đẩy mạnh nhân viên tư vấn Upsell.
   * **`[4] DOG` ($Q_i < \overline{Q}, CM_i < \overline{CM}$):** Bán chậm, lãi thấp (Bạch tuộc sốt cay) $\rightarrow$ Giảm lượng rã đông ca sáng.
3. **Thuật toán AI Tự học Định mức BOM bằng San bằng mũ (Exponential Smoothing Calibration, $\alpha = 0.30$):**
   Khi Bếp trưởng điều chỉnh lượng thực tế sử dụng $Q_{\text{manual}}$ cho $P_{\text{final}}$ khách, định mức quan sát được là $r_{\text{obs}} = Q_{\text{manual}} / P_{\text{final}}$. Hệ thống cập nhật định mức chuẩn mới $r_{\text{new}}$ theo bộ lọc thông thấp San bằng mũ để vừa thích nghi với xu hướng mới vừa chống nhiễu đột biến:
   $$r_{\text{new}} = (1 - \alpha)\cdot r_{\text{old}} + \alpha \cdot r_{\text{obs}} = 0.70 \cdot r_{\text{old}} + 0.30 \cdot \left(\frac{Q_{\text{manual}}}{P_{\text{final}}}\right)$$

### 4.3. Hình Ảnh Minh Họa Phần 4 (Ma Trận Thực Đơn Kasavana & Smith & Biểu Đồ AI Tự Học BOM)
![Hình 4: Ma trận thực đơn Kasavana & Smith 4 góc phần tư và Thuật toán AI tự học định mức BOM](figures/fig4_erp_ui_menu_matrix.png)

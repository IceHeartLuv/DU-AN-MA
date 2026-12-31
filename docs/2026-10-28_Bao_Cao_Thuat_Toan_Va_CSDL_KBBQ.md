# BÁO CÁO TOÀN DIỆN: CƠ SỞ DỮ LIỆU, CƠ CHẾ ĐIỀU CHỈNH DỰ TRÙ & HỆ THỐNG THUẬT TOÁN K-BBQ
**Ngày lập báo cáo:** 28/10/2026  
**Dự án:** Hệ Thống Quản Trị Kho & Dự Trù Bếp K-BBQ Prime Chain (1 Bếp Trung Tâm + 4 Chi Nhánh)  
**Cập nhật:** 31/12/2026, theo mã nguồn hiện tại. Mọi số vận hành là dữ liệu mô phỏng.

---

## MỤC LỤC
1. [CƠ CHẾ LƯU TRỮ & THAY ĐỔI DỮ LIỆU KHI DỰ TRÙ CHƯA ĐÚNG](#1-cơ-chế-lưu-trữ--thay-đổi-dữ-liệu-khi-dự-trù-chưa-đúng)
2. [THIẾT KẾ CƠ SỞ DỮ LIỆU CHUẨN DOANH NGHIỆP (DATABASE ERD & SCHEMA)](#2-thiết-kế-cơ-sở-dữ-liệu-chuẩn-doanh-nghiệp-database-erd--schema)
3. [CAM KẾT QUY CHUẨN GIẢI THÍCH MÃ NGUỒN KHI SINH CODE](#3-cam-kết-quy-chuẩn-giải-thích-mã-nguồn-khi-sinh-code)
4. [THỐNG KÊ CHI TIẾT 9 THUẬT TOÁN ĐANG VẬN HÀNH TRONG HỆ THỐNG](#4-thống-kê-chi-tiết-9-thuật-toán-đang-vận-hành-trong-hệ-thống)

---

## 1. CƠ CHẾ LƯU TRỮ & THAY ĐỔI DỮ LIỆU KHI DỰ TRÙ CHƯA ĐÚNG

### 1.1. Dữ liệu nằm ở đâu
* **Danh mục và định mức:** bảng `tbl_items` trong `data/kbbq_erp.db`, nạp lần đầu từ [Danh_Muc_NVL_Chuan_ERP.xlsx](../data/Danh_Muc_NVL_Chuan_ERP.xlsx) và [key_items.json](../config/key_items.json).
* **Tham số tính toán:** [params.json](../config/params.json), dùng chung cho giao diện, máy chủ và phân tích.
* **Trình duyệt** chỉ giữ hàng đợi các thao tác chưa gửi được khi mất mạng.

### 1.2. Khi dự trù sai thì sửa ở đâu
* **Sửa trong ca:** bếp trưởng gõ lại số pha 1 hoặc pha 2 ở Tab 1. Số này lưu vào `tbl_forecast_details`, chỉ áp dụng cho ngày và chi nhánh đó. Ai sửa, số cũ và số mới được ghi vào `tbl_audit_log`.
* **Sửa định mức:** Tab 5 so lượng dùng thật với số khách thực tế rồi đề xuất định mức mới. Quản lý bấm áp dụng; có thể hoàn lại. Số bếp trưởng gõ trong ca **không** dùng để học định mức.

---

## 2. THIẾT KẾ CƠ SỞ DỮ LIỆU CHUẨN DOANH NGHIỆP (DATABASE ERD & SCHEMA)

![19 bảng SQLite và sổ giao dịch kho](figures/fig2_erd_database.png)

Nguyên tắc chính: **tồn kho là tổng các dòng trong `tbl_stock_moves`**, không có ô "tồn hiện tại" nào được ghi đè. Mỗi dòng thuộc một loại: `TON_DAU`, `NHAP_CK`, `TIEU_THU`, `IST_XUAT`, `IST_NHAN`, `HUY`, `DIEU_CHINH`, và hai loại của Bếp Trung Tâm: `NHAP_NCC` (nhập), `XUAT_CN` (giao chi nhánh). Lô hàng được tính lại từ sổ này theo nguyên tắc nhập trước dùng trước ([lots.py](../server/lots.py)), nên tổng các lô luôn bằng tồn; cột `lots` giữ ngày nhập gốc của hàng mượn và hàng Bếp Trung Tâm giao. Cặp (ngày, chi nhánh, mã, loại, chứng từ) là duy nhất nên không ghi trùng.

Số liệu thật chỉ ghi cho hôm nay (ngày làm việc kéo tới 4h sáng), khách đặt và dự trù thì ghi trước được. Chi nhánh chỉ khóa hoặc mở sổ hôm nay; ngày cũ do quản lý toàn chuỗi nhập bù và khóa bù, có lý do. Ngày trước chưa khóa thì hôm nay chưa bán, chưa cho mượn được, nhờ vậy khóa bù không làm kho âm. Khóa sổ 22h30 ghi chênh lệch kiểm kê của 15 mã trọng yếu thành `DIEU_CHINH`; 152 mã còn lại không có số bán nên phần giảm được ghi là lượng đã dùng (`TIEU_THU`). Số đếm trở thành tồn đầu ngày sau. Muốn khóa phải đếm đủ 167 mã, và 15 mã trọng yếu phải có đủ tồn đầu, lượng bán, số nhận của các dòng có đặt hàng. Khóa xong máy chủ sao lưu CSDL, giữ 24 giờ. Ngày đã khóa không sửa được khách đặt, dự trù, đơn hàng và số liệu kho, trừ khi quản lý mở khóa và ghi lý do; riêng khách thực tế vẫn nhập được để hiệu chỉnh định mức. Câu lệnh tạo bảng đầy đủ nằm trong [database.py](../server/database.py).

---

## 3. CAM KẾT QUY CHUẨN GIẢI THÍCH MÃ NGUỒN KHI SINH CODE

Từ thời điểm này, mọi đoạn code sinh ra hoặc chỉnh sửa đều tuân thủ cấu trúc 4 phần bắt buộc:

```markdown
### 1. Mục Đích & Phạm Vi (Scope & Purpose)
- Phục vụ chức năng gì, màn hình/tab nào, đối tượng người dùng nào thao tác.

### 2. Vị Trí Lưu Trữ (File Path & Location)
- File cụ thể: [tên_file](file:///đường_dẫn_tuyệt_đối)
- Dòng bắt đầu - kết thúc hoặc tên hàm/component.

### 3. Cơ Chế Biến Đổi Dữ Liệu (Data Flow & State Lifecycle)
- Luồng dữ liệu khi User thao tác: Input -> Event Handler -> State Update -> DOM Re-render / API call.
- Dữ liệu trước và sau khi biến đổi.

### 4. Kiểu & Định Dạng Dữ Liệu Lưu Trữ (Data Types & Storage Format)
- Kiểu dữ liệu: Float, Integer, JSON Object, Array, SQL schema.
- Cơ chế lưu: Biến nhớ RAM / LocalStorage / Tệp JSON / Database Table.
```

---

## 4. THỐNG KÊ CHI TIẾT 9 THUẬT TOÁN ĐANG VẬN HÀNH TRONG HỆ THỐNG

### Thuật toán 1: Dự Báo Khách & Quản Trị Công Suất Phân Khu (Dynamic Zoning & Capacity)
* **Vị trí code:** [kbbq_forecast_calculator.py](../analytics_engine/kbbq_forecast_calculator.py), [ui.js](../frontend/ui.js).
* **Cơ sở kiến thức:**
  * $P = B(1-\alpha) + a + bB + 0{,}98G$, với $a, b, \alpha$ học riêng cho ngày thường, cuối tuần (T7, CN) và ngày lễ từ dữ liệu mô phỏng tháng 12/2026.
  * Khu C mở vào cuối tuần, ngày lễ, khi khách đoàn từ 20 hoặc khách đặt lẻ từ 50.
  * Trần khách là trần thấp hơn giữa ghế và bàn (3,6 khách/lượt bàn).
  * Sai số trung bình khi thử trên 17–31/12, không tính lễ: 4,9% lúc sáng, 4,7% lúc 15h.
* **Vì sao áp dụng:** Tránh việc chuẩn bị nguyên liệu thiếu/thừa và tiết kiệm chi phí điện, hút khói, nhân sự phục vụ ở khu vực chưa cần mở.

---

### Thuật toán 2: Bóc Tách Định Mức Nguyên Vật Liệu (BOM Explosion - MRP I)
* **Vị trí code:** [kbbq_forecast_calculator.py](../analytics_engine/kbbq_forecast_calculator.py), [ui.js](../frontend/ui.js).
* **Cơ sở kiến thức:**
  * Áp dụng nguyên lý MRP-I bóc tách theo 2 nhóm Driver:
    * **Pax-Driven (Theo đầu khách):** $\text{Gross Requirement} = \frac{\text{Pax} \times \text{BOM Net}}{1 - \text{Hao Hụt Sơ Chế \%}}$. (Thịt, panchan, đồ uống, sốt).
    * **Table-Turn-Driven (Theo lượt bàn):** Than mùn cưa ($0.45\text{ kg/bàn}$), cồn thạch ($1.5\text{ cốc/bàn}$), lượt đổi vỉ ($3.5\text{ lượt/bàn}$).
* **Vì sao áp dụng:** Bàn ăn 2 người hay 4 người đều đốt 1 bầu than. Nếu gộp chung tính than theo đầu người sẽ sai lệch rất lớn.

---

### Thuật toán 3: Lập Lịch Rã Đông Thịt 2 Pha (2-Phase Defrost Scheduling)
* **Vị trí code:** [kbbq_forecast_calculator.py](../analytics_engine/kbbq_forecast_calculator.py), [generate_kbbq_analytics.py](../analytics_engine/generate_kbbq_analytics.py).
* **Cơ sở kiến thức:**
  * Thịt đã rã đông chỉ giữ được khoảng 24h ở $0 - 4^\circ\text{C}$, nên rã dư là mất.
  * **Hai phân khúc:** thịt buffet rã đông theo hai pha dưới đây. Thịt gọi món (7 mã "thịt lạnh" và "ALC" trong danh mục) giữ ở −2 đến 2°C, chỉ lấy ra khi khách gọi, nên không rã trước và không cộng đệm; danh sách nằm ở `defrost.chilledSkus`.
  * **Pha 1 (09:00):** 75% nhu cầu theo dự báo sáng. **Pha 2 (15:00):** phần còn lại, tính lại theo khách đặt lẻ và khách đoàn lúc 15h, không làm đổi pha 1. Pha 1 không vượt tồn đầu ngày; phần thiếu chuyển sang pha 2, sau giờ nhập hàng, tổng cả ngày không đổi. Nhu cầu được cộng đệm 10%; đệm này không tính vào đơn hàng, kể cả khi bếp sửa tay.
* **Kết quả** (tính trên toàn bộ thịt, vì dữ liệu mô phỏng không tách buffet và gọi món)**:** **Backtest trên dữ liệu mô phỏng 17–31/12/2026** (48 ngày-chi nhánh, không tính lễ, mỗi dự báo chỉ học từ các ngày trước): so với rã đông cố định mức cao (P95), lượng thịt dư giảm từ **1.009,4 kg xuống 250,5 kg (−75,2%)**, lượng thiếu giảm từ 25,4 kg xuống 0. Phần lớn lợi ích đến từ việc dự báo theo số khách đặt: cùng dự báo đó mà chỉ rã đông 1 pha cũng cho 242,6 kg dư và 0,5 kg thiếu. Xem [backtest_defrost.json](results/backtest_defrost.json).

---

### Thuật toán 4: Điểm Đặt Hàng Lại ROP & Tồn Kho An Toàn (Safety Stock)
* **Vị trí code:** [generate_kbbq_analytics.py](../analytics_engine/generate_kbbq_analytics.py).
* **Cơ sở kiến thức:**
  * Nhu cầu tiêu thụ ngẫu nhiên tuân theo phân phối chuẩn $D \sim \mathcal{N}(\mu_D, \sigma_D^2)$.
  * Với vật tư trọng yếu (Than, Cồn, Bia), chọn mức phục vụ $SL = 99\% \Rightarrow Z = 2.33$.
  * Công thức Safety Stock: $SS = Z \times \sqrt{L \times \sigma_D^2}$ (với $L$ là Lead time giao hàng).
  * Công thức Điểm đặt hàng lại: $ROP = (\mu_D \times L) + SS$.
* **Phạm vi:** chỉ dùng trong phần phân tích. App đặt hàng theo lịch giao cố định và giữ dự trữ cho than, cồn thạch (100% nhu cầu ngày đông nhất trong kỳ, giả định vận hành), nhập thêm 20% cho bia Tiger Bạc và Soju; xem Thuật toán 9.

---

### Thuật toán 5: Mô Hình Lượng Đặt Hàng Kinh Tế EOQ (Wilson Formula)
* **Vị trí code:** [generate_kbbq_analytics.py](../analytics_engine/generate_kbbq_analytics.py).
* **Cơ sở kiến thức:**
  * Cân bằng tối ưu giữa Chi phí đặt hàng mỗi lần ($S$) và Chi phí lưu kho bảo quản ($H$):
    $$EOQ = \sqrt{\frac{2 \times D_{\text{năm}} \times S}{H}}$$
    *(Trong đó $H = \text{Đơn giá} \times 15\%/\text{năm}$)*.
* **Phạm vi:** chỉ dùng trong phần phân tích, app không đặt hàng theo EOQ.

---

### Thuật toán 6: Ma Trận Kỹ Thuật Thực Đơn (Menu Engineering - Kasavana & Smith)
* **Vị trí code:** [generate_kbbq_analytics.py](../analytics_engine/generate_kbbq_analytics.py).
* **Cơ sở kiến thức:**
  * Đánh giá danh mục món ăn dựa trên 2 trục: Lợi nhuận đóng góp ($CM = \text{Giá bán} - \text{Giá vốn}$) và Độ được ưa chuộng (Số lượng đĩa bán).
  * Trong app: món phổ biến khi tỷ trọng số đĩa từ $70\% \times 1/N$ trở lên; lãi cao khi $CM$ từ mức bình quân gia quyền theo số đĩa trở lên. Món ăn và đồ uống xếp hạng riêng. Khách buffet trả tiền vé (299.000đ, 399.000đ) nên lãi tính theo vé, không theo đĩa. Script phân tích tháng 9 vẫn dùng ngưỡng cũ.
  * Phân loại 4 nhóm:
    1. **⭐ STAR (Ngôi sao):** Lãi cao, Bán chạy $\rightarrow$ Giữ nguyên chất lượng, tuyệt đối không đứt hàng.
    2. **🐎 PLOWHORSE (Ngựa thồ):** Lãi mỏng, Bán chạy $\rightarrow$ Đàm phán giảm giá nhập thịt hoặc điều chỉnh định lượng sốt.
    3. **🧩 PUZZLE (Câu đố):** Lãi cao, Bán ế $\rightarrow$ Đổi vị trí trên Menu, đào tạo nhân viên Upsell.
    4. **🐕 DOG (Kẻ thù của kho):** Lãi thấp, Bán ế $\rightarrow$ Đào thải khỏi menu để giải phóng không gian tủ đông.
* **Vì sao áp dụng:** Cung cấp cơ sở định lượng để Ban giám đốc và Bếp trưởng tối ưu hóa cơ cấu menu nhằm tối đa hóa lợi nhuận.

---

### Thuật toán 7: Mô Phỏng Ngẫu Nhiên Monte Carlo (Monte Carlo Simulation)
* **Vị trí code:** [generate_kbbq_analytics.py](../analytics_engine/generate_kbbq_analytics.py).
* **Cơ sở kiến thức:**
  * Giả lập 30 ngày hoạt động với hơn 1.500 lượt bàn bằng phân phối xác suất ngẫu nhiên: số khách/bàn ($2-6$ người), lựa chọn gói buffet ($45\%$ Standard, $30\%$ VIP, $25\%$ Gọi món), xu hướng uống bia rượu buổi tối so với buổi trưa.
* **Giới hạn:** dữ liệu do script sinh ra. Nó giúp kiểm tra phần mềm và so sánh các cách làm, không chứng minh hiệu quả ở nhà hàng thật.

---

### Thuật toán 8: Cân Đối Kho & Phân Tích Sai Lệch (EOD Variance Analysis)
* **Vị trí code:** [multi_branch_kbbq_system.py](../analytics_engine/multi_branch_kbbq_system.py), [ui.js](../frontend/ui.js).
* **Cơ sở kiến thức:**
  * Phương trình cân bằng vật chất:
    $$\text{Tồn Lý Thuyết} = \text{Tồn Đầu} + \text{Nhập Bếp TT} + \text{Mượn Vào} - \text{Cho Mượn} - \text{Bán POS} - \text{Hủy Món}$$
  * Độ lệch kiểm kê: $\Delta = \text{Tồn Thực Tế Đếm Kho} - \text{Tồn Lý Thuyết}$.
  * Chưa nhập lượng bán hoặc chưa đếm thì để trống, không suy ra chênh lệch.
* **Vì sao áp dụng:** Giúp phát hiện gian lận và sai lệch định lượng ngay tại ca làm việc lúc 22h30 mỗi ngày.

---

### Thuật toán 9: Tự Động Đặt Hàng Bếp TT & Làm Tròn Quy Cách (Packaging Rounding)
* **Vị trí code:** [inventory.js](../frontend/inventory.js) (`orderRow`, `sellStatus`), [service.py](../server/service.py) (`must_stock`). Script [multi_branch_kbbq_system.py](../analytics_engine/multi_branch_kbbq_system.py) là bản phân tích cũ, vẫn dùng Min SS riêng.
* **Cơ sở kiến thức:**
  * Tính nhu cầu đặt hàng tịnh: Ca trưa 11h–14h, ca tối 18h–22h; hàng về trong khoảng nghỉ 14h–18h. Rau, thịt về hàng ngày; hàng khô (than, cồn, đồ uống lon chai, gia vị, bao bì, dụng cụ, hóa chất) về một lần mỗi tuần.
  * $\text{Cần Bổ Sung} = \max(0,\; \text{Nhu Cầu Tới Lần Giao Sau} + \text{Dự Trữ} - \text{Tồn Đầu Ngày})$, trong đó tồn đầu ngày cộng phần đã mượn và trừ phần đã cho mượn. Nhu cầu tới lần giao sau gồm cả ngày hôm nay, các ngày ở giữa và ca trưa của ngày giao kế tiếp (ca trưa chiếm 32% khách, tính từ dữ liệu mô phỏng). Với ngày chưa tới, dự báo không thấp hơn trung bình cùng loại ngày, vì số đặt mới có một phần. Chỉ gửi được đơn khi ngày trước đã khóa sổ.
  * Giữa kỳ, hàng khô không được đề xuất đặt; riêng than và cồn thạch được đề xuất đặt khẩn nếu không đủ tới lần giao sau.
  * Dự trữ bằng 100% nhu cầu ngày đông nhất trong kỳ với than và cồn thạch, vì thiếu một trong hai là phải ngừng bán; với bia Tiger Bạc và Soju là 20% nhu cầu cả kỳ, cộng vào đơn Thứ Hai; bằng 0 với hàng còn lại, nên hàng đó có thể hết khi khách đông hơn dự báo. Cả giao diện và máy chủ đều chặn đơn có than hoặc cồn thạch dưới mức cần bổ sung. Sửa giảm than hoặc cồn ở Tab 1 không làm giảm mức này. Máy chủ cũng không cho chi nhánh cho mượn phần than, cồn mà mình cần giữ tới lần giao sau; vào ngày giao mà chưa gửi đơn thì chỉ cần giữ đủ ca trưa, vì đơn gửi sau phải bù phần đã cho mượn.
  * Tab 2 báo *thiếu ca trưa* khi tồn đầu ngày không đủ bán trưa, vì hàng trong ngày chưa về. Sau đó so lượng có để bán với nhu cầu tới lần giao sau: dưới 1 lần là *dễ hết*, từ 2 lần trở lên là *cần upsale* (chỉ với món bán cho khách). Ngày nghỉ Tết không giao; ngày giao hàng khô trúng ngày nghỉ thì dời sang ngày mở cửa đầu tiên sau đó. Lịch giao và các ngưỡng là giả định, nằm ở `schedule` và `stockPolicy` trong `config/params.json`.
  * Làm tròn theo hàm trần kiện hàng xuất kho của Bếp Trung Tâm:
    $$Q_{\text{đặt}} = \left\lceil \frac{\text{Cần Bổ Sung}}{\text{Quy Cách Đóng Gói}} \right\rceil \times \text{Quy Cách Đóng Gói}$$
    *(Than: Thùng 10kg; Bia: Thùng 24 lon; Soju: Thùng 20 chai; Thịt: Túi hút chân không 5kg; Sốt: Can 5L)*.
* **Vì sao áp dụng:** Bếp Trung Tâm xuất kho chuỗi lạnh theo nguyên kiện, không thể xé lẻ bao bì để đảm bảo an toàn thực phẩm và quản lý tồn kho đồng nhất.

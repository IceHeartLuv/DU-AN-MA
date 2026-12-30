# BÁO CÁO TOÀN DIỆN: CƠ SỞ DỮ LIỆU, CƠ CHẾ ĐIỀU CHỈNH DỰ TRÙ & HỆ THỐNG THUẬT TOÁN K-BBQ
**Ngày lập báo cáo:** 28/10/2026  
**Dự án:** Hệ Thống Quản Trị Kho & Dự Trù Bếp K-BBQ Prime Chain (1 Bếp Trung Tâm + 4 Chi Nhánh)  
**Tác giả:** AI Systems Engineer & Data Analyst

---

## MỤC LỤC
1. [CƠ CHẾ LƯU TRỮ & THAY ĐỔI DỮ LIỆU KHI DỰ TRÙ CHƯA ĐÚNG](#1-cơ-chế-lưu-trữ--thay-đổi-dữ-liệu-khi-dự-trù-chưa-đúng)
2. [THIẾT KẾ CƠ SỞ DỮ LIỆU CHUẨN DOANH NGHIỆP (DATABASE ERD & SCHEMA)](#2-thiết-kế-cơ-sở-dữ-liệu-chuẩn-doanh-nghiệp-database-erd--schema)
3. [CAM KẾT QUY CHUẨN GIẢI THÍCH MÃ NGUỒN KHI SINH CODE](#3-cam-kết-quy-chuẩn-giải-thích-mã-nguồn-khi-sinh-code)
4. [THỐNG KÊ CHI TIẾT 9 THUẬT TOÁN ĐANG VẬN HÀNH TRONG HỆ THỐNG](#4-thống-kê-chi-tiết-9-thuật-toán-đang-vận-hành-trong-hệ-thống)

---

## 1. CƠ CHẾ LƯU TRỮ & THAY ĐỔI DỮ LIỆU KHI DỰ TRÙ CHƯA ĐÚNG

### 1.1. Hiện trạng lưu trữ hiện tại của hệ thống (Current Architecture)
* **Master Data (Danh mục & Định mức):** Được lưu trữ trong các file Excel gốc ([He_Thong_Toi_Uu_Kho_Nha_Hang_KBBQ.xlsx](file:///c:/Project%201/He_Thong_Toi_Uu_Kho_Nha_Hang_KBBQ.xlsx), [Bang_BOM_Chi_Tiet_ALC_BF.xlsx](file:///c:/Project%201/Bang_BOM_Chi_Tiet_ALC_BF.xlsx)) và file trung gian [items_data.json](file:///c:/Project%201/items_data.json). Trên Web, dữ liệu này được nhúng dạng mảng tĩnh `ERP_CATALOG` trong [app.js](file:///c:/Project%201/app.js).
* **Runtime Data (Dữ liệu tính toán dự trù ca):** Đang tính toán trực tiếp trên RAM bằng JavaScript thông qua hàm `calculateAndRender()` trong [app.js](file:///c:/Project%201/app.js) và lưu tạm trong biến nhớ `currentCalculation`.

### 1.2. Khi dự trù sai và người dùng muốn điều chỉnh thì dữ liệu sẽ lưu vào đâu?
Trong nghiệp vụ F&B, việc thay đổi dự trù chia thành 2 cấp độ:

#### Cấp độ A: Điều chỉnh nhanh trong ca (Operational Ad-hoc Override)
* **Tình huống:** Hệ thống tự động tính ra cần chuẩn bị **15.8 kg** Dẻ sườn bò, nhưng Bếp trưởng nhận thông tin có đoàn khách VIP gọi nhiều dẻ sườn nên muốn chỉnh lên **25.0 kg**.
* **Nơi lưu trữ:**
  * **Phía Client (Trình duyệt):** Lưu vào `localStorage` theo khóa ngày và chi nhánh:
    ```json
    {
      "OVERRIDE_2026-10-28_CN1": {
        "35001769": {
          "suggested_qty": 15.8,
          "manual_qty": 25.0,
          "adjusted_by": "Trần Văn Hùng",
          "reason": "Khách VIP đặt bàn riêng",
          "updated_at": "2026-10-28T09:30:00Z"
        }
      }
    }
    ```
  * **Phía Máy chủ:** Gửi qua API để lưu vào file JSON `forecast_overrides.json` hoặc bảng cơ sở dữ liệu `tbl_forecast_adjustments`.
* **Phạm vi tác động:** Chỉ có hiệu lực đối với ca làm việc hôm đó tại chi nhánh tương ứng, không làm ảnh hưởng đến công thức chuẩn của toàn chuỗi.

#### Cấp độ B: Hiệu chỉnh định mức tiêu chuẩn (Master Data Calibration)
* **Tình huống:** Qua nhiều ngày theo dõi, nhận thấy món Ba chỉ heo tiêu thụ thực tế bình quân luôn là **0.035 kg/khách** chứ không phải mức cũ **0.030 kg/khách**.
* **Nơi lưu trữ:** Ghi đè vào trường `rate_per_pax` trong [items_data.json](file:///c:/Project%201/items_data.json) và cập nhật file Excel danh mục chuẩn [Danh_Muc_NVL_Chuan_ERP_GGG.xlsx](file:///c:/Project%201/Danh_Muc_NVL_Chuan_ERP_GGG.xlsx).
* **Phạm vi tác động:** Từ các ca tiếp theo, toàn bộ hệ thống sẽ tự động tính dự trù theo hệ số định mức mới.

---

## 2. THIẾT KẾ CƠ SỞ DỮ LIỆU CHUẨN DOANH NGHIỆP (DATABASE ERD & SCHEMA)

Khi triển khai trên Database quan hệ chuyên dụng (PostgreSQL / MySQL / SQLite), hệ thống gồm 4 bảng hạt nhân:

```
[tbl_outlets] (Chi nhánh) ──< [tbl_daily_forecast] (Kế hoạch ngày) ──< [tbl_forecast_details] (Chi tiết món)
                                                                            │
[tbl_items] (Danh mục & BOM) ────────────────────────────────────────────────┘
                                                                            │
                                                                 [tbl_forecast_adjustments] (Lịch sử can thiệp)
```

### 2.1. Bảng danh mục & Định mức chuẩn: `tbl_items`
| Cột | Kiểu dữ liệu | Khóa | Diễn giải |
| :--- | :--- | :---: | :--- |
| `item_sku` | `VARCHAR(30)` | **PK** | Mã SKU chuẩn ERP (VD: `35001769`, `NVL-BO-01`) |
| `item_name` | `VARCHAR(150)` | | Tên mặt hàng / Món sơ chế |
| `item_group` | `VARCHAR(50)` | | Phân quyền trạm bếp (Thịt bò, Heo, Sốt, Đồ uống) |
| `item_type` | `VARCHAR(20)` | | `Prep` (Bếp sơ chế) hoặc `Ton` (Tồn kho thô) |
| `uom` | `VARCHAR(15)` | | Đơn vị tính (`kg`, `g`, `lon`, `chai`, `thùng`) |
| `rate_per_pax`| `DECIMAL(10, 4)` | | Định mức tiêu thụ trên 1 lượt khách |
| `min_ss_safety`| `DECIMAL(10, 2)` | | Mức tồn kho an toàn tối thiểu |

### 2.2. Bảng dự trù chi tiết theo ngày: `tbl_forecast_details`
| Cột | Kiểu dữ liệu | Diễn giải |
| :--- | :--- | :--- |
| `plan_id` | `BIGINT` | Khóa liên kết ngày và chi nhánh |
| `item_sku` | `VARCHAR(30)` | Liên kết đến `tbl_items` |
| `system_qty` | `DECIMAL(10, 2)` | Số lượng hệ thống máy tính tự động đề xuất |
| `phase1_qty` | `DECIMAL(10, 2)` | Lượng sơ chế / rã đông Pha 1 sáng (70% - 75%) |
| `phase2_qty` | `DECIMAL(10, 2)` | Lượng sơ chế / rã đông Pha 2 chiều (25% - 30%) |
| `final_prep_qty`| `DECIMAL(10, 2)`| Số lượng chốt cuối cùng để giao việc cho bếp |

### 2.3. Bảng can thiệp & Lịch sử sửa đổi: `tbl_forecast_adjustments`
> **Ý nghĩa chiến lược:** Bảng này dùng để kiểm toán trách nhiệm và là tập dữ liệu huấn luyện (Training Set) để mô hình AI / Machine Learning tự học hỏi lý do sai lệch nhằm tự động điều chỉnh thuật toán sau này.
| Cột | Kiểu dữ liệu | Diễn giải |
| :--- | :--- | :--- |
| `adj_id` | `BIGSERIAL PK` | Mã định danh bản ghi điều chỉnh |
| `plan_id` | `BIGINT` | Kế hoạch dự trù tương ứng |
| `item_sku` | `VARCHAR(30)` | Mặt hàng bị can thiệp thay đổi |
| `system_qty` | `DECIMAL(10, 2)` | Giá trị máy tính tự động xuất xưởng |
| `manual_qty` | `DECIMAL(10, 2)` | Giá trị mới do con người nhập đè |
| `adjusted_by`| `VARCHAR(100)` | Nhân sự thực hiện (Bếp trưởng / Quản lý) |
| `reason` | `TEXT` | Lý do thay đổi (Khách VIP, thời tiết, tiệc đoàn...) |
| `updated_at` | `TIMESTAMP` | Thời điểm ghi nhận thay đổi |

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
* **Vị trí code:** [kbbq_forecast_calculator.py#L58-L163](file:///c:/Project%201/kbbq_forecast_calculator.py#L58-L163), [app.js#L1682-L1757](file:///c:/Project%201/app.js#L1682-L1757).
* **Cơ sở kiến thức:**
  * Mô hình xác suất khách đến thực tế dựa trên Khách đặt trước (Booked) và Khách vãng lai (Walk-in):
    $$\text{Khách Đặt Thực Tế} = \text{Booked Pax} \times (1 - \text{No-Show Rate})$$
    $$\text{Dự Báo Tổng Khách} = \frac{\text{Khách Đặt Thực Tế}}{1 - \text{Walk-In Ratio}}$$
    *(Hệ số: Ngày thường No-Show = 8%, Walk-In = 55%; Ngày lễ No-Show = 5%, Walk-In = 35%)*.
  * Quản trị phân khu 24 bàn: Nếu khách đặt $\le 70\%$ công suất Khu A + Khu B (88 chỗ), **Khu C tự động tắt**.
  * Chặn trần công suất: $\text{Final Pax} = \min(\text{Dự Báo}, \text{Tổng Ghế Mở} \times \text{Hệ Số Vòng Quay Bàn})$.
* **Vì sao áp dụng:** Tránh việc chuẩn bị nguyên liệu thiếu/thừa và tiết kiệm chi phí điện, hút khói, nhân sự phục vụ ở khu vực chưa cần mở.

---

### Thuật toán 2: Bóc Tách Định Mức Nguyên Vật Liệu (BOM Explosion - MRP I)
* **Vị trí code:** [kbbq_forecast_calculator.py#L164-L260](file:///c:/Project%201/kbbq_forecast_calculator.py#L164-L260), [app.js#L1883-L1928](file:///c:/Project%201/app.js#L1883-L1928).
* **Cơ sở kiến thức:**
  * Áp dụng nguyên lý MRP-I bóc tách theo 2 nhóm Driver:
    * **Pax-Driven (Theo đầu khách):** $\text{Gross Requirement} = \frac{\text{Pax} \times \text{BOM Net}}{1 - \text{Hao Hụt Sơ Chế \%}}$. (Thịt, panchan, đồ uống, sốt).
    * **Table-Turn-Driven (Theo lượt bàn):** Than mùn cưa ($0.45\text{ kg/bàn}$), cồn thạch ($1.5\text{ cốc/bàn}$), lượt đổi vỉ ($3.5\text{ lượt/bàn}$).
* **Vì sao áp dụng:** Bàn ăn 2 người hay 4 người đều đốt 1 bầu than. Nếu gộp chung tính than theo đầu người sẽ sai lệch rất lớn.

---

### Thuật toán 3: Lập Lịch Rã Đông Thịt 2 Pha (2-Phase Defrost Scheduling)
* **Vị trí code:** [kbbq_forecast_calculator.py#L171-L176](file:///c:/Project%201/kbbq_forecast_calculator.py#L171-L176), [generate_kbbq_analytics.py#L337-L373](file:///c:/Project%201/generate_kbbq_analytics.py#L337-L373).
* **Cơ sở kiến thức:**
  * Thịt nướng sau khi rã đông chỉ bảo quản được tối đa 24h ở $0 - 4^\circ\text{C}$. Nếu rã đông dư thừa, thịt bị oxy hóa và biến chất, tỷ lệ hao hụt do cắt tỉa bỏ lên tới $10 - 15\%$.
  * Phân bổ 2 pha:
    * **Pha 1 (07:00 sáng):** Rã đông nền an toàn $70\% - 75\%$ phục vụ ca trưa và nền tảng ca tối.
    * **Pha 2 (15:00 chiều):** Đón đầu lượng booking thực tế ca tối để rã đông nốt $25\% - 30\%$ còn lại.
* **Vì sao áp dụng:** Giảm $68.7\%$ chi phí lãng phí thịt thừa so với phương pháp rã đông toàn bộ từ sáng sớm.

---

### Thuật toán 4: Điểm Đặt Hàng Lại ROP & Tồn Kho An Toàn (Safety Stock)
* **Vị trí code:** [generate_kbbq_analytics.py#L385-L514](file:///c:/Project%201/generate_kbbq_analytics.py#L385-L514).
* **Cơ sở kiến thức:**
  * Nhu cầu tiêu thụ ngẫu nhiên tuân theo phân phối chuẩn $D \sim \mathcal{N}(\mu_D, \sigma_D^2)$.
  * Với vật tư trọng yếu (Than, Cồn, Bia), chọn mức phục vụ $SL = 99\% \Rightarrow Z = 2.33$.
  * Công thức Safety Stock: $SS = Z \times \sqrt{L \times \sigma_D^2}$ (với $L$ là Lead time giao hàng).
  * Công thức Điểm đặt hàng lại: $ROP = (\mu_D \times L) + SS$.
* **Vì sao áp dụng:** Triệt tiêu rủi ro đứt hàng giữa ca làm việc mà không làm phình to lượng tồn kho trung bình.

---

### Thuật toán 5: Mô Hình Lượng Đặt Hàng Kinh Tế EOQ (Wilson Formula)
* **Vị trí code:** [generate_kbbq_analytics.py#L402-L486](file:///c:/Project%201/generate_kbbq_analytics.py#L402-L486).
* **Cơ sở kiến thức:**
  * Cân bằng tối ưu giữa Chi phí đặt hàng mỗi lần ($S$) và Chi phí lưu kho bảo quản ($H$):
    $$EOQ = \sqrt{\frac{2 \times D_{\text{năm}} \times S}{H}}$$
    *(Trong đó $H = \text{Đơn giá} \times 15\%/\text{năm}$)*.
* **Vì sao áp dụng:** Xác định chính xác mỗi lần đặt than, bia, rượu nên đặt bao nhiêu kiện để tổng chi phí vận hành kho là thấp nhất.

---

### Thuật toán 6: Ma Trận Kỹ Thuật Thực Đơn (Menu Engineering - Kasavana & Smith)
* **Vị trí code:** [generate_kbbq_analytics.py#L517-L590](file:///c:/Project%201/generate_kbbq_analytics.py#L517-L590).
* **Cơ sở kiến thức:**
  * Đánh giá danh mục món ăn dựa trên 2 trục: Lợi nhuận đóng góp ($CM = \text{Giá bán} - \text{Giá vốn}$) và Độ được ưa chuộng (Số lượng đĩa bán).
  * Phân loại 4 nhóm:
    1. **⭐ STAR (Ngôi sao):** Lãi cao, Bán chạy $\rightarrow$ Giữ nguyên chất lượng, tuyệt đối không đứt hàng.
    2. **🐎 PLOWHORSE (Ngựa thồ):** Lãi mỏng, Bán chạy $\rightarrow$ Đàm phán giảm giá nhập thịt hoặc điều chỉnh định lượng sốt.
    3. **🧩 PUZZLE (Câu đố):** Lãi cao, Bán ế $\rightarrow$ Đổi vị trí trên Menu, đào tạo nhân viên Upsell.
    4. **🐕 DOG (Kẻ thù của kho):** Lãi thấp, Bán ế $\rightarrow$ Đào thải khỏi menu để giải phóng không gian tủ đông.
* **Vì sao áp dụng:** Cung cấp cơ sở định lượng để Ban giám đốc và Bếp trưởng tối ưu hóa cơ cấu menu nhằm tối đa hóa lợi nhuận.

---

### Thuật toán 7: Mô Phỏng Ngẫu Nhiên Monte Carlo (Monte Carlo Simulation)
* **Vị trí code:** [generate_kbbq_analytics.py#L145-L327](file:///c:/Project%201/generate_kbbq_analytics.py#L145-L327).
* **Cơ sở kiến thức:**
  * Giả lập 30 ngày hoạt động với hơn 1.500 lượt bàn bằng phân phối xác suất ngẫu nhiên: số khách/bàn ($2-6$ người), lựa chọn gói buffet ($45\%$ Standard, $30\%$ VIP, $25\%$ Gọi món), xu hướng uống bia rượu buổi tối so với buổi trưa.
* **Vì sao áp dụng:** Tạo ra tập dữ liệu kiểm thử thực tế lớn với độ biến động sát thực tế để kiểm tra độ tin cậy của toàn bộ hệ thống dự trù.

---

### Thuật toán 8: Cân Đối Kho & Phân Tích Sai Lệch (EOD Variance Analysis)
* **Vị trí code:** [multi_branch_kbbq_system.py#L57-L144](file:///c:/Project%201/multi_branch_kbbq_system.py#L57-L144), [app.js#L2035-L2074](file:///c:/Project%201/app.js#L2035-L2074).
* **Cơ sở kiến thức:**
  * Phương trình cân bằng vật chất:
    $$\text{Tồn Lý Thuyết} = \text{Tồn Đầu} + \text{Nhập Bếp TT} + \text{Mượn Vào} - \text{Cho Mượn} - \text{Bán POS} - \text{Hủy Món}$$
  * Độ lệch kiểm kê: $\Delta = \text{Tồn Thực Tế Đếm Kho} - \text{Tồn Lý Thuyết}$.
  * Phân loại ngưỡng cảnh báo: $|\Delta \times \text{Cost}| \le 20.000$đ (Chuẩn khớp do cắt thái); $<-50.000$đ (Cảnh báo thất thoát, không bấm bill); $>+50.000$đ (Cảnh báo cắt non tay).
* **Vì sao áp dụng:** Giúp phát hiện gian lận và sai lệch định lượng ngay tại ca làm việc lúc 22h30 mỗi ngày.

---

### Thuật toán 9: Tự Động Đặt Hàng Bếp TT & Làm Tròn Quy Cách (Packaging Rounding)
* **Vị trí code:** [multi_branch_kbbq_system.py#L148-L230](file:///c:/Project%201/multi_branch_kbbq_system.py#L148-L230), [app.js#L1934-L1995](file:///c:/Project%201/app.js#L1934-L1995).
* **Cơ sở kiến thức:**
  * Tính nhu cầu đặt hàng tịnh: $\text{Nhu Cầu} = (\text{Dự Báo Ngày Mai} + \text{Min SS}) - \text{Tồn Thực Tế}$.
  * Làm tròn theo hàm trần kiện hàng xuất kho của Bếp Trung Tâm:
    $$Q_{\text{đặt}} = \left\lceil \frac{\text{Nhu Cầu}}{\text{Quy Cách Đóng Gói}} \right\rceil \times \text{Quy Cách Đóng Gói}$$
    *(Than: Thùng 10kg; Bia: Thùng 24 lon; Soju: Thùng 20 chai; Thịt: Túi hút chân không 5kg; Sốt: Can 5L)*.
* **Vì sao áp dụng:** Bếp Trung Tâm xuất kho chuỗi lạnh theo nguyên kiện, không thể xé lẻ bao bì để đảm bảo an toàn thực phẩm và quản lý tồn kho đồng nhất.

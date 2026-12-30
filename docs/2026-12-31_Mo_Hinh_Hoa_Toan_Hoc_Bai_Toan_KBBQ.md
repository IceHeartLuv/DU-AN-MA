# MÔ HÌNH HÓA TOÁN HỌC BÀI TOÁN QUẢN TRỊ KHO BẾP & CHUỖI CUNG ỨNG NHÀ HÀNG K-BBQ

**Đề tài:** Hệ Thống Hoạch Định Nguồn Lực, Dự Trù Nguyên Vật Liệu Thông Minh & Quản Trị Kho Bếp Chuỗi Nhà Hàng K-BBQ (`PRJ1 RESTAURANT™`)  
**Mô hình mạng lưới:** Chuỗi 2 cấp (Two-Echelon Supply Chain) gồm **1 Bếp Trung Tâm (`CK`)** và **4 Chi Nhánh Nhà Hàng (`CN1..CN4`)**, mỗi chi nhánh 24 bàn / 118 ghế.

---

## 1. TẬP CHỈ SỐ & PHÂN HOẠCH KHÔNG GIAN BÀI TOÁN (SETS & INDICES)

| Ký hiệu | Miền giá trị | Ý nghĩa nghiệp vụ |
| :---: | :--- | :--- |
| $k, j \in \mathcal{K}$ | $\{\text{CN1}, \text{CN2}, \text{CN3}, \text{CN4}\}$ | Tập 4 chi nhánh nhà hàng (cùng kho trung tâm $0 = \text{CK}$). |
| $t \in \mathcal{T}$ | $\{1, 2, \dots, T\}$ | Tập các ngày vận hành (mỗi ngày gồm 2 pha: Ca 1 Sáng $p=1$, Ca 2 Tối $p=2$). |
| $i \in \mathcal{I}$ | $|\mathcal{I}| = 166$ | Tập toàn bộ 166 mã nguyên vật liệu & vật tư phi thực phẩm chuẩn ERP. |
| $\mathcal{I}_a$ | $a \in \{1,\dots,6\}$ | Phân hoạch không giao nhau theo **6 khu vực nhà hàng**: Bếp Thịt ($\mathcal{I}_1$, 39 mã), Bếp Nóng ($\mathcal{I}_2$, 33 mã), Bếp Lạnh ($\mathcal{I}_3$, 36 mã), Quầy Bar ($\mathcal{I}_4$, 32 mã), Khu Than & Sảnh ($\mathcal{I}_5$, 20 mã), Khu Rửa Bát & Vệ Sinh ($\mathcal{I}_6$, 6 mã). |
| $\mathcal{I}_{\text{pax}}, \mathcal{I}_{\text{table}}$ | $\mathcal{I}_{\text{pax}} \sqcup \mathcal{I}_{\text{table}} = \mathcal{I}$ | Phân nhóm theo biến dẫn nhu cầu (Driver): nhóm tiêu hao theo **đầu khách** và nhóm tiêu hao theo **lượt bàn** (than, cồn, thay vỉ). |
| $\mathcal{I}_{\text{int}}$ | $\mathcal{I}_{\text{int}} \subset \mathcal{I}$ | Tập các mặt hàng đơn vị tính rời rạc nguyên chiếc (`QUẢ`, `LON`, `CHAI`, `CỐC`, `BÌNH`, `CHIẾC`, `BỘ`, `GÓI`, `TỜ`...). |
| $m \in \mathcal{M}$ | $|\mathcal{M}| = 12$ | Tập các món ăn/đồ uống chủ lực đánh giá trong Ma trận Thực đơn. |

---

## 2. THAM SỐ ĐẦU VÀO (INPUT PARAMETERS)

* **Tham số công suất mặt bằng 24 bàn:**
  * Khu A (thường trực): $10 \text{ bàn } 4 = 40 \text{ ghế}$; Khu B (thường trực): $8 \text{ bàn } 6 = 48 \text{ ghế}$ $\Rightarrow S_{\text{base}} = 88 \text{ ghế}$ ($18$ bàn).
  * Khu C (đóng/mở động): $3 \text{ bàn } 4 + 3 \text{ bàn } 6 = 30 \text{ ghế}$ ($6$ bàn) $\Rightarrow S_{\text{full}} = 118 \text{ ghế}$ ($24$ bàn).
* **Tham số nhu cầu & lịch vận hành ngày $t$ tại chi nhánh $k$:**
  * $B_{k,t} \in \mathbb{Z}_{\ge 0}$: Số khách đặt bàn lẻ trước 16h (thực tế $40 - 50$ khách).
  * $G_{k,t} \in \mathbb{Z}_{\ge 0}$: Số khách bàn đoàn tập thể (công ty, doanh nghiệp, trường học — có đặt cọc trước).
  * $W_t \in \{0,1\}$: Cờ **2 ngày cuối tuần** ($W_t = 1$ nếu Thứ 7 hoặc Chủ Nhật; $0$ nếu Thứ 2–Thứ 6).
  * $H_t \in \{0,1\}$: Cờ **Ngày Lễ Tết** (10 ngày lễ lớn trong năm tại Việt Nam).
  * $\alpha_t$: Tỷ lệ khách lẻ hủy đặt bàn (`No-Show`: $8\%$ ngày thường, $6\%$ T7/CN, $5\%$ Lễ Tết; khách đoàn chỉ $2\%$).
  * $\beta_t$: Tỷ lệ khách vãng lai (`Walk-in`: $50\%$ ngày thường, $66\%$ T7/CN, $72\%$ Lễ Tết).
  * $R_t$: Hệ số xoay vòng bàn ($1.7$ ngày thường, $2.2$ khi có đoàn $\ge 30$ khách, $2.5$ T7/CN, $2.8$ Lễ Tết).
* **Tham số kho, BOM & tài chính của mặt hàng $i$:**
  * $r_{i,t} \ge 0$: Định mức tiêu hao trên 1 khách (`rate_per_pax`), tính đã bao gồm tỷ lệ hao hụt sơ chế $w_i$: $r_i = \frac{\text{NetPortion}_i}{1 - w_i}$.
  * $c_i$: Đơn giá vốn (VNĐ/ĐVT); $u_i$: Quy cách đóng gói nguyên kiện của Bếp Trung Tâm (`PkgSize`); $L_i$: Thời gian giao hàng (Lead time, ngày); $S_i$: Chi phí cố định mỗi lần đặt hàng; $h_i = 0.15 \cdot c_i$: Chi phí lưu kho/năm.

---

## 3. BIẾN QUYẾT ĐỊNH (DECISION VARIABLES)

| Biến quyết định | Miền xác định | Diễn giải |
| :---: | :---: | :--- |
| $z_{k,t}$ | $\{0, 1\}$ | Biến nhị phân: $1$ nếu mở Khu C (24 bàn / 118 ghế), $0$ nếu tắt Khu C (18 bàn / 88 ghế). |
| $x_{k,i,t}^{(1)},\; x_{k,i,t}^{(2)}$ | $\mathbb{R}_{\ge 0}$ (hoặc $\mathbb{Z}_{\ge 0}$ nếu $i \in \mathcal{I}_{\text{int}}$) | Lượng nguyên vật liệu sơ chế / rã đông **Pha 1 (07:00 Sáng)** và **Pha 2 (15:00 Chiều)**. |
| $n_{k,i,t}$ | $\mathbb{Z}_{\ge 0}$ | Số kiện/túi/thùng đặt hàng từ Bếp Trung Tâm (`CK`) cho ngày $t+1$. |
| $y_{j \to k, i, t}$ | $\mathbb{R}_{\ge 0}$ | Lượng hàng vay mượn nội bộ (`IST`) điều chuyển từ chi nhánh $j$ sang chi nhánh $k$. |
| $r_{i, t+1}$ | $\mathbb{R}_{\ge 0}$ | Định mức tiêu hao BOM cập nhật cho chu kỳ kế tiếp bởi thuật toán AI. |

---

## 4. HÀM MỤC TIÊU TỔNG THỂ (OBJECTIVE FUNCTIONS)

Bài toán là bài toán **Tối ưu đa mục tiêu (Bi-Objective Optimization)** kết hợp giữa **Tối thiểu hóa tổng chi phí vận hành chuỗi cung ứng ($Z$)** và **Tối đa hóa tổng lợi nhuận đóng góp thực đơn ($\Pi$)**:

### 4.1. Hàm Mục Tiêu 1 — Tối Thiểu Hóa Tổng Chi Phí Vận Hành & Hao Hụt ($Z$)
$$\min Z = \sum_{t \in \mathcal{T}} \sum_{k \in \mathcal{K}} \Bigg[ \underbrace{\sum_{i \in \mathcal{I}_{\text{meat}}} c_i \cdot \gamma_{\text{spoil}} \cdot \Big(x_{k,i,t}^{(1)} + x_{k,i,t}^{(2)} - D_{k,i,t}\Big)^+}_{\text{(1) Chi phí hủy thịt rã đông thừa qua 24h}} + \underbrace{\sum_{i \in \mathcal{I}} c_i^{\text{short}} \cdot \Big(D_{k,i,t} - I_{k,i,t}^{\text{avail}}\Big)^+}_{\text{(2) Chi phí đứt hàng (Stockout)}} + \underbrace{C_{\text{ZoneC}} \cdot z_{k,t}}_{\text{(3) Chi phí mở Khu C}} + \underbrace{\sum_{j \neq k} \sum_{i \in \mathcal{I}} c_{j \to k}^{\text{IST}} \cdot y_{j \to k, i, t}}_{\text{(4) Chi phí điều chuyển IST}} \Bigg] + \underbrace{\sum_{i \in \mathcal{I}} \left(\frac{D_{i,\text{năm}}}{Q_i} S_i + \frac{Q_i}{2} h_i\right)}_{\text{(5) Tổng chi phí đặt hàng \& lưu kho EOQ}}$$

*(Trong đó $(a)^+ = \max(0, a)$, $\gamma_{\text{spoil}}$ là tỷ lệ hao hụt cắt tỉa thịt thừa qua đêm — giảm từ $70\%$ ở cách rã đông 1 pha xuống $20\%$ nhờ rã đông 2 pha).*

### 4.2. Hàm Mục Tiêu 2 — Tối Đa Hóa Lợi Nhuận Đóng Góp Thực Đơn ($\Pi$)
$$\max \Pi = \sum_{m \in \mathcal{M}} CM_m \cdot Q_m = \sum_{m \in \mathcal{M}} \big(p_m - c_m^{\text{dish}}\big) \cdot Q_m$$

---

## 5. HỆ THỐNG 6 MÔ HÌNH CON & CÁC RÀNG BUỘC TOÁN HỌC (SUB-MODELS & CONSTRAINTS)

### Mô hình con 1: Dự Báo Khách & Ràng Buộc Công Suất Phân Khu 24 Bàn
1. **Quy tắc kích hoạt Khu C (Dynamic Zoning):**
   $$z_{k,t} = \mathbb{I}\Big(W_t = 1 \;\lor\; H_t = 1 \;\lor\; G_{k,t} \ge 20 \;\lor\; B_{k,t} \ge 50\Big)$$
   $$S_{k,t}^{\text{active}} = 88 + 30 \cdot z_{k,t}, \qquad N_{k,t}^{\text{tables}} = 18 + 6 \cdot z_{k,t}$$
2. **Dự báo tổng khách thực tế đón & Chặn trần công suất vật lý:**
   $$P_{k,t}^{\text{retail}} = \frac{B_{k,t} \cdot (1 - \alpha_t)}{1 - \beta_t}, \qquad P_{k,t}^{\text{group}} = \text{round}(0.98 \cdot G_{k,t})$$
   $$P_{k,t}^{\text{final}} = \min\!\Big(\text{round}\big(P_{k,t}^{\text{retail}} + P_{k,t}^{\text{group}}\big),\;\; \text{round}\big(S_{k,t}^{\text{active}} \cdot R_t\big)\Big)$$
   $$T_{k,t}^{\text{served}} = \min\!\Big(\text{round}\big(P_{k,t}^{\text{final}} / 4.2\big),\;\; \text{round}\big(N_{k,t}^{\text{tables}} \cdot R_t\big)\Big)$$

### Mô hình con 2: Bóc Tách Nhu Cầu MRP-I, Rã Đông 2 Pha & Ràng Buộc Số Nguyên
1. **Tính nhu cầu thô theo 2 nhóm Driver:**
   $$D_{k,i,t} = \begin{cases} P_{k,t}^{\text{final}} \cdot r_{i,t}, & i \in \mathcal{I}_{\text{pax}} \\ T_{k,t}^{\text{served}} \cdot d_i^{\text{table}}, & i \in \mathcal{I}_{\text{table}} \;\; (\text{Than } 0.45\text{ kg/bàn, Cồn } 1.5\text{ cốc/bàn, Vỉ } 3.5\text{ lượt/bàn}) \end{cases}$$
2. **Ràng buộc phân bổ 2 pha & tính rời rạc nguyên chiếc:**
   $$x_{k,i,t}^{(1)} + x_{k,i,t}^{(2)} = \widehat{D}_{k,i,t}, \qquad x_{k,i,t}^{(1)} \approx 0.70 \cdot \widehat{D}_{k,i,t}\;\; (\text{Thịt rã đông: } 75\% / 25\%)$$
   $$x_{k,i,t}^{(1)},\; x_{k,i,t}^{(2)} \in \mathbb{Z}_{\ge 0} \quad \forall\, i \in \mathcal{I}_{\text{int}}$$

### Mô hình con 3: Kiểm Soát Tồn Kho Ngẫu Nhiên ($SS, ROP, EOQ$) & Làm Tròn Kiện CK
Với nhu cầu ngẫu nhiên $D_i \sim \mathcal{N}(\mu_i, \sigma_i^2)$ và xác suất không đứt hàng $SL = 99\% \Rightarrow Z_{0.99} = 2.33$:
$$SS_i = Z_{0.99} \cdot \sqrt{L_i \cdot \sigma_i^2}, \qquad ROP_i = \mu_i \cdot L_i + SS_i, \qquad EOQ_i = \sqrt{\frac{2 \cdot (365\,\mu_i) \cdot S_i}{h_i}}$$
**Ràng buộc đặt hàng nguyên kiện từ Bếp Trung Tâm (Tab 2):**
$$n_{k,i,t} = \left\lceil \frac{\max\big(0,\; \widehat{D}_{k,i,t+1} + SS_{k,i} - I_{k,i,t}^{\text{cur}}\big)}{u_i} \right\rceil \in \mathbb{Z}_{\ge 0}, \qquad Q_{k,i,t}^{\text{CK}} = n_{k,i,t} \cdot u_i$$

### Mô hình con 4: Phương Trình Cân Bằng Vật Chất Đa Chi Nhánh & Kiểm Toán EOD 22h30
Tại thời điểm chốt sổ 22h30 mỗi ngày (Tab 4), với điều kiện không tự vay mượn chính mình ($y_{k \to k, i, t} = 0$):
$$I_{k,i,t}^{\text{theo}} = I_{k,i,t}^{\text{beg}} + Q_{k,i,t}^{\text{CK}} + \sum_{j \neq k} y_{j \to k, i, t} - \sum_{j \neq k} y_{k \to j, i, t} - Q_{k,i,t}^{\text{POS}}$$
**Độ lệch kiểm toán & Giá trị thất thoát (VNĐ):**
$$\Delta_{k,i,t} = I_{k,i,t}^{\text{actual}} - I_{k,i,t}^{\text{theo}}, \qquad V_{k,i,t}^{\text{var}} = \Delta_{k,i,t} \cdot c_i$$
**Ràng buộc khép kín vòng lặp tồn kho 24h (Nút `Áp Tồn Sang Tab 2`):**
$$I_{k,i,t+1}^{\text{cur}} = I_{k,i,t}^{\text{actual}}$$

### Mô hình con 5: Học Máy Thích Nghi Hiệu Chỉnh Định Mức BOM (Tab 5A)
Khi Bếp trưởng can thiệp nhập lượng thực tế $Q_{k,i,t}^{\text{manual}}$ cho $P_{k,t}^{\text{final}}$ khách, định mức quan sát được là $r_{i,t}^{\text{obs}} = \frac{Q_{k,i,t}^{\text{manual}}}{P_{k,t}^{\text{final}}}$. Định mức BOM mới được cập nhật theo bộ lọc **San bằng mũ bậc 1 (Exponential Smoothing)** với hệ số học $\alpha_{\text{learn}} = 0.30$:
$$r_{i,t+1} = (1 - \alpha_{\text{learn}}) \cdot r_{i,t} + \alpha_{\text{learn}} \cdot r_{i,t}^{\text{obs}} = 0.70 \cdot r_{i,t} + 0.30 \cdot \frac{Q_{k,i,t}^{\text{manual}}}{P_{k,t}^{\text{final}}}$$

### Mô hình con 6: Phân Loại Ma Trận Thực Đơn Kasavana & Smith (Tab 5B)
Gọi $\overline{Q} = \frac{1}{|\mathcal{M}|}\sum_{m} Q_m$ và $\overline{CM} = \frac{1}{|\mathcal{M}|}\sum_{m} CM_m$. Hàm phân hạng $f(m)$ ánh xạ từng món vào 4 góc phần tư:
$$f(m) = \begin{cases} \text{STAR (Ngôi sao)}, & Q_m \ge \overline{Q} \;\land\; CM_m \ge \overline{CM} \\ \text{PLOWHORSE (Ngựa thồ)}, & Q_m \ge \overline{Q} \;\land\; CM_m < \overline{CM} \\ \text{PUZZLE (Câu đố)}, & Q_m < \overline{Q} \;\land\; CM_m \ge \overline{CM} \\ \text{DOG (Kẻ thù kho)}, & Q_m < \overline{Q} \;\land\; CM_m < \overline{CM} \end{cases}$$

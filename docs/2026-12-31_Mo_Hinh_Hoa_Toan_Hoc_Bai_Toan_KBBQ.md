# MÔ HÌNH HÓA TOÁN HỌC BÀI TOÁN QUẢN TRỊ KHO BẾP & CHUỖI CUNG ỨNG NHÀ HÀNG K-BBQ

**Đề tài:** Hệ Thống Hoạch Định Nguồn Lực, Dự Trù Nguyên Vật Liệu Thông Minh & Quản Trị Kho Bếp Chuỗi Nhà Hàng K-BBQ (`PRJ1 RESTAURANT™`)  
**Mô hình mạng lưới:** Chuỗi 2 cấp (Two-Echelon Supply Chain) gồm **1 Bếp Trung Tâm (`CK`)** và **4 Chi Nhánh Nhà Hàng (`CN1..CN4`)**, mỗi chi nhánh 24 bàn / 118 ghế.  
**Phạm vi:** mục 4 là phát biểu bài toán về mặt lý thuyết; app không giải bài toán tối ưu này mà dùng các quy tắc ở mục 5. Mọi hệ số học từ dữ liệu đều lấy từ **bộ mô phỏng tháng 12/2026**.

---

## 1. TẬP CHỈ SỐ & PHÂN HOẠCH KHÔNG GIAN BÀI TOÁN (SETS & INDICES)

| Ký hiệu | Miền giá trị | Ý nghĩa nghiệp vụ |
| :---: | :--- | :--- |
| $k, j \in \mathcal{K}$ | $\{\text{CN1}, \text{CN2}, \text{CN3}, \text{CN4}\}$ | Tập 4 chi nhánh nhà hàng (cùng kho trung tâm $0 = \text{CK}$). |
| $t \in \mathcal{T}$ | $\{1, 2, \dots, T\}$ | Tập các ngày vận hành (mỗi ngày gồm 2 pha: Ca 1 Sáng $p=1$, Ca 2 Tối $p=2$). |
| $i \in \mathcal{I}$ | $|\mathcal{I}| = 167$ | Tập toàn bộ 167 mã nguyên vật liệu & vật tư phi thực phẩm chuẩn ERP. |
| $\mathcal{I}_a$ | $a \in \{1,\dots,6\}$ | Phân hoạch không giao nhau theo **6 khu vực nhà hàng**: Bếp Thịt ($\mathcal{I}_1$, 40 mã), Bếp Nóng ($\mathcal{I}_2$, 33 mã), Bếp Lạnh ($\mathcal{I}_3$, 36 mã), Quầy Bar ($\mathcal{I}_4$, 32 mã), Khu Than & Sảnh ($\mathcal{I}_5$, 20 mã), Khu Rửa Bát & Vệ Sinh ($\mathcal{I}_6$, 6 mã). |
| $\mathcal{I}_{\text{pax}}, \mathcal{I}_{\text{table}}$ | $\mathcal{I}_{\text{pax}} \sqcup \mathcal{I}_{\text{table}} = \mathcal{I}$ | Phân nhóm theo biến dẫn nhu cầu (Driver): nhóm tiêu hao theo **đầu khách** và nhóm gắn với **lượt bàn** (than, cồn). App quy đổi nhóm thứ hai về đầu khách. |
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
  * $\alpha_t$: Tỷ lệ khách đặt không đến: $7{,}0\%$ ngày thường, $5{,}7\%$ T7/CN, $5{,}0\%$ lễ; khách đoàn $2\%$.
  * $a_t, b_t$: Hệ số khách vãng lai theo số khách đặt lẻ: $(10{,}03;\ 0{,}693)$ ngày thường, $(3{,}22;\ 1{,}407)$ T7/CN, $(21{,}29;\ 1{,}288)$ lễ. Lễ chỉ có 3 ngày dữ liệu nên độ tin cậy thấp.
  * $R_t$: Hệ số xoay vòng bàn mỗi ngày ($1{,}7$ ngày thường, $2{,}2$ khi có đoàn $\ge 30$ khách, $2{,}5$ T7/CN, $2{,}8$ lễ).
* **Tham số kho, BOM & tài chính của mặt hàng $i$:**
  * $r_{i,t} \ge 0$: Định mức tiêu hao trên 1 khách (`rate_per_pax`), tính đã bao gồm tỷ lệ hao hụt sơ chế $w_i$: $r_i = \frac{\text{NetPortion}_i}{1 - w_i}$.
  * $c_i$: Đơn giá vốn (VNĐ/ĐVT); $u_i$: Quy cách đóng gói nguyên kiện của Bếp Trung Tâm (`PkgSize`); $L_i$: Thời gian giao hàng (Lead time, ngày); $S_i$: Chi phí cố định mỗi lần đặt hàng; $h_i = 0.15 \cdot c_i$: Chi phí lưu kho/năm.

---

## 3. BIẾN QUYẾT ĐỊNH (DECISION VARIABLES)

| Biến quyết định | Miền xác định | Diễn giải |
| :---: | :---: | :--- |
| $z_{k,t}$ | $\{0, 1\}$ | Biến nhị phân: $1$ nếu mở Khu C (24 bàn / 118 ghế), $0$ nếu tắt Khu C (18 bàn / 88 ghế). |
| $x_{k,i,t}^{(1)},\; x_{k,i,t}^{(2)}$ | $\mathbb{R}_{\ge 0}$ (hoặc $\mathbb{Z}_{\ge 0}$ nếu $i \in \mathcal{I}_{\text{int}}$) | Lượng nguyên vật liệu sơ chế / rã đông **Pha 1 (09:00 Sáng)** và **Pha 2 (15:00 Chiều)**. Chỉ áp dụng cho thịt buffet; thịt gọi món giữ ở −2 đến 2°C, lấy ra khi khách gọi nên không rã và không cộng đệm. |
| $n_{k,i,t}$ | $\mathbb{Z}_{\ge 0}$ | Số kiện/túi/thùng đặt hàng từ Bếp Trung Tâm (`CK`), giao chiều ngày $t$. |
| $y_{j \to k, i, t}$ | $\mathbb{R}_{\ge 0}$ | Lượng hàng vay mượn nội bộ (`IST`) điều chuyển từ chi nhánh $j$ sang chi nhánh $k$. |
| $r_{i, t+1}$ | $\mathbb{R}_{\ge 0}$ | Định mức tiêu hao BOM cập nhật cho chu kỳ kế tiếp bằng san bằng mũ. |

---

## 4. HÀM MỤC TIÊU TỔNG THỂ (OBJECTIVE FUNCTIONS)

Bài toán là bài toán **Tối ưu đa mục tiêu (Bi-Objective Optimization)** kết hợp giữa **Tối thiểu hóa tổng chi phí vận hành chuỗi cung ứng ($Z$)** và **Tối đa hóa tổng lợi nhuận đóng góp thực đơn ($\Pi$)**:

### 4.1. Hàm Mục Tiêu 1 — Tối Thiểu Hóa Tổng Chi Phí Vận Hành & Hao Hụt ($Z$)
$$\min Z = \sum_{t \in \mathcal{T}} \sum_{k \in \mathcal{K}} \Bigg[ \underbrace{\sum_{i \in \mathcal{I}_{\text{meat}}} c_i \cdot \gamma_{\text{spoil}} \cdot \Big(x_{k,i,t}^{(1)} + x_{k,i,t}^{(2)} - D_{k,i,t}\Big)^+}_{\text{(1) Chi phí hủy thịt rã đông thừa qua 24h}} + \underbrace{\sum_{i \in \mathcal{I}} c_i^{\text{short}} \cdot \Big(D_{k,i,t} - I_{k,i,t}^{\text{avail}}\Big)^+}_{\text{(2) Chi phí đứt hàng (Stockout)}} + \underbrace{C_{\text{ZoneC}} \cdot z_{k,t}}_{\text{(3) Chi phí mở Khu C}} + \underbrace{\sum_{j \neq k} \sum_{i \in \mathcal{I}} c_{j \to k}^{\text{IST}} \cdot y_{j \to k, i, t}}_{\text{(4) Chi phí điều chuyển IST}} \Bigg] + \underbrace{\sum_{i \in \mathcal{I}} \left(\frac{D_{i,\text{năm}}}{Q_i} S_i + \frac{Q_i}{2} h_i\right)}_{\text{(5) Tổng chi phí đặt hàng \& lưu kho EOQ}}$$

*(Trong đó $(a)^+ = \max(0, a)$, $\gamma_{\text{spoil}}$ là tỷ lệ hỏng của phần thịt dư, giả định $70\%$ và như nhau cho mọi cách rã đông.)*

### 4.2. Hàm Mục Tiêu 2 — Tối Đa Hóa Lợi Nhuận Đóng Góp Thực Đơn ($\Pi$)
$$\max \Pi = \sum_{m \in \mathcal{M}} CM_m \cdot Q_m = \sum_{m \in \mathcal{M}} \big(p_m - c_m^{\text{dish}}\big) \cdot Q_m$$

---

## 5. HỆ THỐNG 6 MÔ HÌNH CON & CÁC RÀNG BUỘC TOÁN HỌC (SUB-MODELS & CONSTRAINTS)

### Mô hình con 1: Dự Báo Khách & Ràng Buộc Công Suất Phân Khu 24 Bàn
1. **Quy tắc kích hoạt Khu C (Dynamic Zoning):**
   $$z_{k,t} = \mathbb{I}\Big(W_t = 1 \;\lor\; H_t = 1 \;\lor\; G_{k,t} \ge 20 \;\lor\; B_{k,t} \ge 50\Big)$$
   $$S_{k,t}^{\text{active}} = 88 + 30 \cdot z_{k,t}, \qquad N_{k,t}^{\text{tables}} = 18 + 6 \cdot z_{k,t}$$
2. **Dự báo tổng khách thực tế đón & Chặn trần công suất vật lý:**
   $$P_{k,t}^{\text{retail}} = B_{k,t}(1 - \alpha_t) + a_t + b_t B_{k,t}, \qquad P_{k,t}^{\text{group}} = 0{,}98 \cdot G_{k,t}$$
   $$P_{k,t}^{\text{final}} = \min\!\Big(\text{round}\big(P_{k,t}^{\text{retail}} + P_{k,t}^{\text{group}}\big),\; \text{round}(S_{k,t}^{\text{active}} R_t),\; \lfloor 3{,}6 \cdot \text{round}(N_{k,t}^{\text{tables}} R_t) \rfloor\Big)$$
   $$T_{k,t}^{\text{served}} = \min\!\Big(\big\lceil P_{k,t}^{\text{final}} / 3{,}6 \big\rceil,\; \text{round}(N_{k,t}^{\text{tables}} R_t)\Big)$$
   Khi $B$ nhỏ hơn vùng đã học, phần vãng lai chuyển dần về mức trung bình của loại ngày. Khi chưa có số đặt, dùng trung bình khách lẻ: $81{,}2$ (ngày thường), $152{,}9$ (T7/CN), $210{,}3$ (lễ). Ngày 01/01 dùng hệ số ngày thường nhân 2; ngày nghỉ Tết Nguyên Đán có $P = 0$. Số đặt ghi lúc sáng và 15h được chia cho tiến độ đặt bàn đã học ($0{,}35$ và $0{,}952$).

### Mô hình con 2: Bóc Tách Nhu Cầu MRP-I, Rã Đông 2 Pha & Ràng Buộc Số Nguyên
1. **Tính nhu cầu thô:**
   $$D_{k,i,t} = \begin{cases} P_{k,t}^{\text{final}} \cdot r_{i,t}, & i \in \mathcal{I}_{\text{pax}} \\ P_{k,t}^{\text{final}} \cdot d_i^{\text{table}} / 3{,}6, & i \in \mathcal{I}_{\text{table}} \;\; (\text{Than } 0.45/3{,}6 = 0.125\text{ kg, Cồn } 1.5/3{,}6 \approx 0.42\text{ cốc mỗi khách}) \end{cases}$$
   Số lượt bàn $T_{k,t}^{\text{served}}$ chỉ dùng để tính lượt thay vỉ ($3.5\text{ lượt/bàn}$).
2. **Ràng buộc phân bổ 2 pha & tính rời rạc nguyên chiếc:**
   $$x_{k,i,t}^{(1)} = 0{,}75\,(1+\delta_i)\,D_{k,i,t}^{\text{sáng}}, \qquad x_{k,i,t}^{(2)} = \max\big(0,\; (1+\delta_i)\,D_{k,i,t}^{15h} - x_{k,i,t}^{(1)}\big)$$
   với mức đệm $\delta_i = 10\%$ cho thịt và hải sản tính theo kg, $0$ cho hàng khác.
   $$x_{k,i,t}^{(1)},\; x_{k,i,t}^{(2)} \in \mathbb{Z}_{\ge 0} \quad \forall\, i \in \mathcal{I}_{\text{int}}$$

### Mô hình con 3: Dự Trữ Hàng Bắt Buộc & Làm Tròn Kiện CK
Ca trưa 11h–14h, ca tối 18h–22h, hàng về trong khoảng nghỉ 14h–18h. Hàng giao ngày $t$ phải đủ tới hết ca trưa của ngày giao kế tiếp $\tau_i(t)$: với rau, thịt $\tau_i(t) = t+1$; với hàng khô là ngày giao của tuần sau. Với $\lambda = 0{,}32$ là phần khách ca trưa:
$$H_{k,i,t} = \sum_{d=t}^{\tau_i(t)-1} \widehat{D}_{k,i,d} + \lambda\,\widehat{D}_{k,i,\tau_i(t)}$$
App giữ dự trữ cho hàng mà thiếu là phải ngừng bán, $\mathcal{I}_{\text{must}} = \{\text{than}, \text{cồn thạch}\}$:
$$SS_{k,i,t} = s_i \cdot \max_{t \le d < \tau_i(t)} \widehat{D}_{k,i,d}, \qquad s_i = \begin{cases} 1 & i \in \mathcal{I}_{\text{must}} \\ 0 & i \notin \mathcal{I}_{\text{must}} \end{cases}$$
Riêng bia Tiger Bạc và Soju: $SS_{k,i,t} = 0{,}2\,H_{k,i,t}$ vào ngày giao hàng tuần. Hàng còn lại có thể hết khi nhu cầu thật vượt dự báo. Giữa kỳ giao, hàng khô không đặt; than và cồn thạch được đặt khẩn khi $I^{\text{beg}} < H$. App báo *thiếu ca trưa* khi tồn đầu ngày nhỏ hơn $\lambda\widehat{D}_{k,i,t}$. Với lượng có để bán $A_{k,i}$ (tồn đầu + hàng nhập + mượn − cho mượn), app xếp hàng ngoài $\mathcal{I}_{\text{must}}$ là *dễ hết* khi $A_{k,i} < H_{k,i,t}$ và món bán cho khách là *cần upsale* khi $A_{k,i} \ge 2\,H_{k,i,t}$. Lịch giao, mức dự trữ $s_i$ và hai ngưỡng $1$; $2$ là giả định vận hành; $\lambda$ tính từ dữ liệu mô phỏng.

*Tham khảo, không dùng trong app:* với nhu cầu $D_i \sim \mathcal{N}(\mu_i, \sigma_i^2)$, $SS_i = Z\sqrt{L_i}\,\sigma_i$, $ROP_i = \mu_i L_i + SS_i$, $EOQ_i = \sqrt{2 (365\mu_i) S_i / h_i}$. Mức phục vụ một phía: $Z = 1{,}65 \approx 95\%$; $1{,}96 \approx 97{,}5\%$; $2{,}33 \approx 99\%$.

**Ràng buộc đặt hàng nguyên kiện từ Bếp Trung Tâm (Tab 2):**
$$n_{k,i,t} = \left\lceil \frac{\max\big(0,\; H_{k,i,t} + SS_{k,i,t} - I_{k,i,t}^{\text{beg}}\big)}{u_i} \right\rceil \in \mathbb{Z}_{\ge 0}, \qquad Q_{k,i,t}^{\text{CK}} = n_{k,i,t} \cdot u_i$$

### Mô hình con 4: Phương Trình Cân Bằng Vật Chất Đa Chi Nhánh & Kiểm Toán EOD 22h30
Tại thời điểm chốt sổ 22h30 mỗi ngày (Tab 4), với điều kiện không tự vay mượn chính mình ($y_{k \to k, i, t} = 0$):
$$I_{k,i,t}^{\text{theo}} = I_{k,i,t}^{\text{beg}} + Q_{k,i,t}^{\text{CK}} + \sum_{j \neq k} y_{j \to k, i, t} - \sum_{j \neq k} y_{k \to j, i, t} - Q_{k,i,t}^{\text{POS}}$$
**Độ lệch kiểm toán & Giá trị thất thoát (VNĐ):**
$$\Delta_{k,i,t} = I_{k,i,t}^{\text{actual}} - I_{k,i,t}^{\text{theo}}, \qquad V_{k,i,t}^{\text{var}} = \Delta_{k,i,t} \cdot c_i$$
**Ràng buộc khép kín vòng lặp tồn kho 24h (khóa sổ 22h30, chuyển đúng một lần):**
$$I_{k,i,t+1}^{\text{beg}} = I_{k,i,t}^{\text{actual}}$$

### Mô hình con 5: Hiệu Chỉnh Định Mức Bằng San Bằng Mũ (Tab 5A)
$$r_i^{\text{obs}} = \frac{\sum_{(k,t)} Q_{k,i,t}^{\text{dùng}}}{\sum_{(k,t)} P_{k,t}^{\text{thực tế}}}, \qquad r_i^{\text{mới}} = r_i\Big(1 + \text{clip}\big(0{,}30 \cdot \tfrac{r_i^{\text{obs}} - r_i}{r_i},\; -0{,}1,\; 0{,}1\big)\Big)$$
Học từ lượng dùng thật, không học từ số bếp trưởng gõ. Mỗi cặp ngày-chi nhánh chỉ dùng một lần và cần tối thiểu 7 mẫu.

### Mô hình con 6: Phân Loại Ma Trận Thực Đơn Kasavana & Smith (Tab 5B)
Xét riêng nhóm món ăn và nhóm đồ uống. Gọi $\overline{Q} = 0{,}7 \cdot \frac{1}{|\mathcal{M}|}\sum_{m} Q_m$ và $\overline{CM} = \frac{\sum_{m} Q_m CM_m}{\sum_{m} Q_m}$ (bình quân gia quyền). $Q_m$ của món ăn chỉ tính khách gọi món; khách buffet tính lãi theo giá vé. Hàm phân hạng $f(m)$ ánh xạ từng món vào 4 góc phần tư:
$$f(m) = \begin{cases} \text{STAR (Ngôi sao)}, & Q_m \ge \overline{Q} \;\land\; CM_m \ge \overline{CM} \\ \text{PLOWHORSE (Ngựa thồ)}, & Q_m \ge \overline{Q} \;\land\; CM_m < \overline{CM} \\ \text{PUZZLE (Câu đố)}, & Q_m < \overline{Q} \;\land\; CM_m \ge \overline{CM} \\ \text{DOG (Kẻ thù kho)}, & Q_m < \overline{Q} \;\land\; CM_m < \overline{CM} \end{cases}$$

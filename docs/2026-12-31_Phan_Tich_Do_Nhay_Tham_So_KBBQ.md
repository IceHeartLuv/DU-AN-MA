# PHÂN TÍCH ĐỘ NHẠY CÁC THAM SỐ TRỌNG YẾU TRONG MÔ HÌNH TOÁN HỌC K-BBQ ERP

**Mục tiêu:** Xác định các tham số có độ nhạy cao nhất (Sensitive Parameters) trong mô hình toán học của hệ thống `PRJ1 RESTAURANT™`, định lượng mức độ biến thiên của kết quả đầu ra khi hiệu chỉnh từng tham số và rút ra hàm ý quản trị vận hành thực tế.

---

## 1. BIỂU ĐỒ TỔNG HỢP PHÂN TÍCH ĐỘ NHẠY 4 NHÓM THAM SỐ TRỌNG YẾU

![Biểu đồ phân tích độ nhạy 4 nhóm tham số trọng yếu](figures/fig5_sensitivity_analysis.png)

---

## 2. PHÂN TÍCH CHI TIẾT VÍ DỤ ĐIỂN HÌNH: TỶ LỆ KHÁCH VÃNG LAI ($\beta$) TĂNG TỪ `50%` LÊN `60%`

Xét kịch bản cơ sở vào **ngày thường** với lượng khách đặt lẻ cố định $B = 45$ khách, tỷ lệ hủy $\alpha = 8\%$, không có bàn đoàn ($G = 0$), Khu A + B mở 18 bàn / 88 ghế (trần công suất $C_{\max} = 88 \times 1.7 = 150$ khách):

$$P_{\text{est}} = \frac{B \cdot (1 - \alpha)}{1 - \beta} = \frac{45 \times (1 - 0.08)}{1 - \beta} = \frac{41.4}{1 - \beta}$$

### 2.1. Bảng So Sánh Kết Quả Đầu Ra Khi $\beta$ Thay Đổi Từ `50%` $\rightarrow$ `60%` (Và Các Mốc Khác)

| Chỉ Tiêu Đầu Ra Hệ Thống | $\beta = 40\%$ *(Vắng)* | **$\beta = 50\%$ *(Chuẩn ngày thường)*** | **$\beta = 60\%$ *(Tăng +10 điểm %)*** | Biến Thiên (`50%` $\rightarrow$ `60%`) | $\beta = 66\%$ *(T7/CN)* | $\beta = 72\%$ *(Lễ Tết)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tổng khách đón ($P_{\text{final}}$)** | `69` khách | **`83` khách** | **`104` khách** | **+21 khách (+25,3%)** | `122` khách | `148` khách |
| **Số lượt bàn phục vụ ($T_{\text{served}}$)** | `16` lượt | **`20` lượt** | **`25` lượt** | **+5 lượt (+25,0%)** | `29` lượt | `35` lượt |
| **Tổng thịt nướng rã đông (`kg`)** | `38.6 kg` | **`46.5 kg`** | **`58.2 kg`** | **+11.7 kg (+25,2%)** | `68.3 kg` | `82.9 kg` |
| — *Pha 1 Sáng 07:00 (75%)* | `29.0 kg` | `34.9 kg` | `43.7 kg` | **+8.8 kg** | `51.2 kg` | `62.2 kg` |
| — *Pha 2 Chiều 15:00 (25%)* | `9.6 kg` | `11.6 kg` | `14.5 kg` | **+2.9 kg** | `17.1 kg` | `20.7 kg` |
| **Than mùn cưa (`0.45 kg/bàn`)** | `7.2 kg` (`1` thùng) | **`9.0 kg` (`1` thùng)** | **`11.3 kg` (`2` thùng)** | **+2.3 kg (Nhảy +1 thùng 10kg!)** | `13.1 kg` (`2` thùng) | `15.8 kg` (`2` thùng) |
| **Bia Tiger Bạc (`0.65 lon/khách`)** | `45` lon (`2` thùng) | **`54` lon (`3` thùng)** | **`68` lon (`3` thùng)** | **+14 lon (+25,9%)** | `79` lon (`4` thùng) | `96` lon (`4` thùng) |
| **Kim Chi cải thảo (`0.122 kg/khách`)** | `8.4 kg` | **`10.1 kg`** | **`12.7 kg`** | **+2.6 kg (+25,7%)** | `14.9 kg` | `18.1 kg` |
| **Trứng gà tươi (`0.4634 quả/khách`)** | `32` quả | **`38` quả** | **`48` quả** | **+10 quả (+26,3%)** | `57` quả | `69` quả |

### 2.2. Ý Nghĩa Toán Học & Hàm Ý Quản Trị Từ Ví Dụ `50%` $\rightarrow$ `60%`
1. **Hiệu ứng khuếch đại phi tuyến Hyperbolic ($\frac{1}{1-\beta}$):**
   * Lấy đạo hàm riêng theo $\beta$:
     $$\frac{\partial P_{\text{est}}}{\partial \beta} = \frac{B(1-\alpha)}{(1-\beta)^2}$$
   * Khi $\beta$ tăng **+10 điểm phần trăm** (từ `50%` lên `60%`), mẫu số $(1-\beta)$ giảm từ `0.50` xuống `0.40`, làm tổng khách đón và toàn bộ lượng nguyên vật liệu **tăng vọt +25,3%** (từ `83` lên `104` khách, thịt tăng thêm **`+11.7 kg`**).
   * Nguy hiểm hơn, khi $\beta$ đang ở vùng cao (ví dụ cuối tuần `66%` tăng lên `72%`, chỉ chênh `+6%`), tổng khách nhảy vọt từ `122` lên `148` khách (**+21,3%**), tiến sát trần công suất Khu A+B (`150` khách).
2. **Hiệu ứng bước nhảy quy cách đóng gói (Ceiling Step-Jump):**
   * Lượng than cần dùng chỉ tăng `+2.3 kg` (từ `9.0 kg` lên `11.3 kg`), nhưng vì than xuất theo **thùng carton 10 kg**, đơn đặt hàng Bếp Trung Tâm lập tức **nhảy từ 1 thùng lên 2 thùng (+100% số thùng xuất kho)**.
3. **Khuyến nghị điều hành:**
   * $\beta_{\text{walk-in}}$ là **tham số nhạy cảm số 1** của mô hình. Nếu ước lượng sai $\beta$ vào cuối tuần/lễ tết, nhà hàng sẽ đối mặt ngay với rủi ro cháy thịt hoặc ứ tồn. Do đó, cơ chế **Rã đông 2 Pha (75% sáng / 25% chiều)** và **Phiếu vay mượn nội bộ IST (Tab 3)** đóng vai trò bộ giảm chấn bắt buộc để hấp thụ sai số của $\beta$.

---

## 3. PHÂN TÍCH 3 NHÓM THAM SỐ TRỌNG YẾU KHÁC TRONG BÀI TOÁN

### 3.1. Lượng Khách Đoàn Tập Thể ($G$) & Khách Đặt Lẻ ($B$) — Tham Số Ngưỡng Nhảy Bậc (`Panel 2`)
* **Cơ chế ảnh hưởng:** Khác với $\beta$ tác động liên tục trơn, $G$ và $B$ tạo ra **bước nhảy rời rạc (Step Function)** tại biến nhị phân $z_{k,t} \in \{0, 1\}$:
  * Khi $G$ tăng từ `15` lên `20` khách (hoặc $B$ từ `49` lên `50`): $z_{k,t}$ chuyển từ `0` $\rightarrow$ `1`, **mở Khu C (+30 ghế)**, nâng công suất trần ngày thường từ `150` lên `201` khách.
  * Khi $G$ đạt `30` khách: hệ số xoay bàn $R_t$ tăng từ `1.7` lên `2.2`, nâng trần phục vụ lên `260` khách.
* **Ý nghĩa:** Tránh tình trạng mở điều hòa/hút khói cả 3 khu khi chỉ có 40–45 khách lẻ, nhưng tự động mở khóa năng lực phục vụ ngay khi nhận tiệc công ty/trường học mà không để kẹt bàn.

### 3.2. Mức Độ Phục Vụ ($SL / Z$) & Thời Gian Giao Hàng ($L$) — Tham Số Tồn Kho An Toàn (`Panel 3`)
* **Công thức:** $ROP = \mu_d \cdot L + Z \cdot \sqrt{L} \cdot \sigma_d$.
* **Độ nhạy thực nghiệm (Than mùn cưa $\mu_d = 22\text{ kg/ngày}, \sigma_d = 6.5\text{ kg}$):**
  * Với $L = 2$ ngày, nếu nâng mức phục vụ $SL$ từ `90%` ($Z=1.28$) $\rightarrow$ `95%` ($Z=1.65$) $\rightarrow$ `99%` ($Z=2.33$), tồn kho an toàn $SS$ tăng từ `11.8 kg` $\rightarrow$ `15.1 kg` $\rightarrow$ **`21.4 kg`** (tăng $+41.7\%$ tồn an toàn chỉ để bảo vệ thêm `4%` rủi ro đứt hàng ở đuôi phân phối!).
  * Nếu nhà cung cấp giao trễ thêm **+1 ngày** ($L: 2 \rightarrow 3$ ngày), $ROP$ nhảy vọt từ `65.4 kg` lên **`92.2 kg` (+41%)**.
* **Ý nghĩa:** Phải chọn mức $SL = 99\%$ ($Z=2.33$) cho nhóm vật tư "hết là đóng cửa" (Than, Cồn, Thịt đinh `STAR`), nhưng chỉ nên giữ $SL = 90\% - 95\%$ cho nhóm `DOG` để tránh chôn vốn và đầy kho lạnh.

### 3.3. Hệ Số Học San Bằng Mũ ($\alpha_{\text{learn}}$) Của AI Tự Học BOM (`Panel 4`)
* **Công thức:** $r_{t+1} = (1 - \alpha_{\text{learn}}) r_t + \alpha_{\text{learn}} r_t^{\text{obs}}$.
* **So sánh 3 kịch bản khi nhu cầu thực tế Dẻ sườn bò dịch chuyển từ `63.2 g` lên `78.0 g/khách`:**
  * $\alpha_{\text{learn}} = 0.10$ (**Quá chậm**): Sau 10 ca vẫn chỉ đạt `73.0 g/khách`, phản ứng chậm với xu hướng mới.
  * $\alpha_{\text{learn}} = 0.70$ (**Quá nhạy / Overfitting**): Bám sát ngay ca 1–2 nhưng dao động giật cục (`80.8 g` rồi tụt `77.1 g`) theo nhiễu ngẫu nhiên của từng ca đơn lẻ.
  * $\alpha_{\text{learn}} = 0.30$ (**Điểm cân bằng tối ưu được chọn trong hệ thống**): Vừa loại bỏ nhiễu đột biến, vừa hội tụ mượt đạt $>90\%$ giá trị thực mới chỉ sau `6–7` ca vận hành.

---

## 4. BẢNG TỔNG HỢP XẾP HẠNG ĐỘ NHẠY CÁC THAM SỐ (SENSITIVITY RANKING)

| Hạng | Tham Số | Ký Hiệu | Mức Độ Nhạy | Ảnh Hưởng Trực Tiếp Đến |
| :-: | :--- | :---: | :---: | :--- |
| **1** | **Tỷ lệ khách vãng lai** | $\beta_{\text{walk-in}}$ | 🔴 **Rất cao (Phi tuyến $\frac{1}{1-\beta}$)** | Tổng khách đón, toàn bộ 166 mã dự trù, số kiện đặt CK |
| **2** | **Thời gian giao hàng & Mức phục vụ** | $L_i,\; Z_{SL}$ | 🔴 **Rất cao** | Tồn kho an toàn ($SS$), Điểm đặt hàng lại ($ROP$), vốn lưu động |
| **3** | **Khách đoàn tập thể & Đặt lẻ** | $G_{k,t},\; B_{k,t}$ | 🟠 **Cao (Nhảy bậc)** | Trạng thái Mở/Tắt Khu C ($z_{k,t}$), công suất trần & nhân sự ca |
| **4** | **Tỷ lệ rã đông Pha 1** | $\rho_1$ (`75%`) | 🟠 **Cao (Đánh đổi 2 chiều)** | Chi phí hủy thịt thừa qua 24h vs. Rủi ro đứt hàng ca trưa |
| **5** | **Hệ số học AI BOM** | $\alpha_{\text{learn}}$ (`0.30`) | 🟡 **Trung bình** | Tốc độ hội tụ & độ ổn định của `rate_per_pax` trên Tab 5 |
| **6** | **Tỷ lệ hủy đặt bàn lẻ** | $\alpha_{\text{no-show}}$ (`5–8%`) | 🟢 **Thấp (Tuyến tính)** | Giảm tuyến tính nhẹ lên khách đặt lẻ ($1 - \alpha$) |

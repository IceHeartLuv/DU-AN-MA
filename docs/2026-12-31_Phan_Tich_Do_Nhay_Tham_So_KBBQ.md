# PHÂN TÍCH ĐỘ NHẠY CÁC THAM SỐ TRONG MÔ HÌNH K-BBQ

Tài liệu cho biết kết quả đổi bao nhiêu khi từng tham số thay đổi. Tham số lấy từ [params.json](../config/params.json), học từ **dữ liệu mô phỏng** tháng 12/2026. Hình được vẽ bằng [make_figures.py](../analytics_engine/make_figures.py).

![Độ nhạy của bốn nhóm tham số](figures/fig5_sensitivity_analysis.png)

## 1. Số khách đặt lẻ

Khách dự báo là $B(1-\alpha) + a + bB$. Thêm một khách đặt lẻ làm tăng số khách cả ngày thêm $(1-\alpha) + b$:

| Loại ngày | Khách tăng thêm cho mỗi khách đặt lẻ | Thịt tương ứng (0,48 kg/khách) |
| :--- | :-: | :-: |
| Ngày thường | 1,62 | 0,78 kg |
| Cuối tuần | 2,35 | 1,13 kg |
| Ngày lễ | 2,24 | 1,07 kg |

Ví dụ ngày thường, không có khách đoàn:

| Khách đặt lẻ | 45 | 50 | 55 | 60 | 80 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Khách dự báo | 83 | 91 | 99 | 107 | 140 |
| Khu C | đóng | mở | mở | mở | mở |

Quan hệ là tuyến tính. Công thức cũ $B(1-\alpha)/(1-\beta)$ khuếch đại phi tuyến: chỉ cần ước $\beta$ từ 50% lên 60% là khách tăng 25%. Đó cũng là lý do nó lệch +15,1% vào cuối tuần và +35,7% vào ngày lễ.

**Hệ số vãng lai $b$:** với 45 khách đặt ngày thường, phần vãng lai là 41 khách. Ước sai 10% phần này làm tổng lệch khoảng 4 khách (5%).

## 2. Khách đoàn

Mỗi khách đoàn thêm 0,98 khách. Ngoài ra, số khách đoàn làm trần phục vụ nhảy bậc vào ngày thường:

| Khách đoàn (đặt lẻ 45) | 0 | 15 | 20 | 30 | 60 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Khách dự báo | 83 | 98 | 103 | 112 | 142 |
| Trần khách | 111 | 111 | 147 | 190 | 190 |

## 3. Mức đệm rã đông

Kết quả backtest 17–31/12, 48 ngày-chi nhánh, không tính lễ:

| Mức đệm | Dư (kg) | Thiếu (kg) | Số lượt thiếu |
| :-: | :-: | :-: | :-: |
| 0% | 59,6 | 62,9 | 21 |
| 2,5% | 94,2 | 34,0 | 15 |
| 5% | 137,1 | 13,5 | 7 |
| 7,5% | 190,1 | 3,0 | 3 |
| **10%** | **250,5** | **0,0** | **0** |
| 15% | 377,4 | 0,0 | 0 |

Đây là tham số cần cân nhắc nhiều nhất: mỗi 2,5 điểm phần trăm thêm khoảng 35–60 kg thịt dư. App chọn 10% vì ưu tiên không thiếu hàng. Nếu chỉ xét chi phí với giả định 220.000đ/kg thịt, 70% phần dư bị hỏng và 380.000đ/kg thiếu, mức 5% rẻ hơn (26,2 so với 38,6 triệu đồng) nhưng thiếu 7 trên 48 lượt.

**Tỷ lệ pha 1:** từ 50% đến 95% cho kết quả như nhau, vì dự báo buổi sáng đã gần bằng dự báo 15h. Bộ dữ liệu này không cho biết tỷ lệ nào tốt nhất; 75% được giữ theo `data/`.

## 4. Mức phục vụ và thời gian giao hàng (tham khảo)

App không dùng ROP để đặt hàng. Phần này chỉ minh họa lý thuyết $ROP = \mu L + Z\sqrt{L}\,\sigma$ cho than, bộ mô phỏng tháng 9 ($\mu = 36{,}8$; $\sigma = 9{,}9$ kg/ngày):

* Giao trong 2 ngày, mức phục vụ 99% ($Z = 2{,}33$): đặt lại khi còn 106 kg. Giao trong 3 ngày: 150 kg.
* Bảng tra một phía: $Z = 1{,}28 \approx 90\%$; $1{,}65 \approx 95\%$; $1{,}96 \approx 97{,}5\%$; $2{,}33 \approx 99\%$.

## 5. Hệ số san bằng α

![Tham số cũ và mới; sai số theo α](figures/fig6_parameter_benchmark.png)

Khi giả lập mức tiêu hao nhảy từ 63,2 lên 75 g/khách với nhiễu 4 g (2.000 lần), RMSE là 4,99 g ở α = 0,10; 3,42 g ở 0,30; 3,31 g ở 0,40; 3,87 g ở 0,80. Khoảng 0,25–0,60 gần như nhau, nên α = 0,30 là lựa chọn hợp lý chứ không phải điểm tối ưu. App còn giới hạn mỗi lần đổi tối đa ±10%.

## 6. Xếp hạng

| Hạng | Tham số | Ảnh hưởng |
| :-: | :--- | :--- |
| 1 | Loại ngày và số khách đặt lẻ | Toàn bộ dự trù và đơn hàng |
| 2 | Mức đệm rã đông | Đánh đổi trực tiếp giữa dư và thiếu |
| 3 | Khách đoàn | Mở Khu C, nâng trần |
| 4 | Mức dự trữ than, cồn thạch (100% nhu cầu ngày đông nhất trong kỳ) và lịch giao | Số kiện đặt; hàng khác không có dự trữ. Hiện là giả định |
| 5 | Hệ số α | Tốc độ cập nhật định mức |
| 6 | Tỷ lệ pha 1 | Chưa thấy ảnh hưởng trong khoảng 50–95% |

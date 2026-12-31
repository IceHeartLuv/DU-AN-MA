# 📁 THƯ MỤC LƯU TRỮ TÀI LIỆU & BÁO CÁO DỰ ÁN (PROJECT DOCS)

Thư mục này được sử dụng để lưu trữ tập trung tất cả các tài liệu kỹ thuật, báo cáo phân tích và giải trình mã nguồn dưới dạng `.md`, được đánh số ngày tháng theo thứ tự thời gian để người dùng và nhóm phát triển dễ dàng theo dõi, nghiệm thu và để lại nhận xét.

---

## 📑 DANH SÁCH BÁO CÁO THEO NGÀY

| Ngày lập | Tên tài liệu / Báo cáo | Mô tả tóm tắt | Liên kết mở file |
| :---: | :--- | :--- | :--- |
| **2026-10-28** | **Báo Cáo Thuật Toán & Cơ Sở Dữ Liệu K-BBQ** | Nơi lưu dữ liệu, cơ sở dữ liệu 19 bảng và 9 thuật toán. | [Xem chi tiết](./2026-10-28_Bao_Cao_Thuat_Toan_Va_CSDL_KBBQ.md) |
| **2026-10-28** | **Bộ Câu Hỏi & Hướng Dẫn Trả Lời Bảo Vệ Đồ Án** | Bản rút gọn 9 câu. Bản đầy đủ 14 câu và kịch bản demo: `Bo_Cau_Hoi_Va_Tra_Loi_Bao_Ve_Do_An_KBBQ.html` (có PDF). | [Xem chi tiết](./2026-10-28_Bo_Cau_Hoi_Va_Tra_Loi_Bao_Cao_Do_An.md) |
| **2026-10-28** | **Cấu Trúc Thư Mục Dự Án Chuẩn Hóa** | Vai trò của từng thư mục và file. | [Xem chi tiết](./2026-10-28_Cau_Truc_Thu_Muc_Project_Chuan_Hoa.md) |
| **2026-10-28** | **Hướng Dẫn Chạy Host & Web Server** | Chạy máy chủ, vào từ máy khác cùng mạng, lỗi thường gặp. | [Xem chi tiết](./2026-10-28_Huong_Dan_Chay_Host_Va_Web_Server.md) |
| **2026-10-28** | **Tính Năng Chỉnh Sửa Dự Trù Trực Tiếp** | Hướng dẫn và giải thích kỹ thuật 4 bước: cho phép nhân viên nhấp trực tiếp vào ô số lượng để sửa theo thực tế chuẩn bị của bếp. | [Xem chi tiết](./2026-10-28_Tinh_Nang_Sua_Du_Tru_Truc_Tiep.md) |
| **2026-10-28** | **Định Dạng Số Nguyên Cho Trứng Gà (ĐVT: Quả)** | Chuẩn hóa định dạng số nguyên cho mặt hàng đếm rời (Trứng gà SKU 10001236, ĐVT: QUA), tự động làm tròn, đảm bảo Ca 1 + Ca 2 khớp 100% tổng và bước nhảy input step=1. | [Xem chi tiết](./2026-10-28_Dinh_Dang_So_Nguyen_Trung_Ga.md) |
| **2026-11-25** | **Báo Cáo Tiến Độ (Điểm Quá Trình)** | Báo cáo 4 trang. Bản in: `Bao_Cao_Diem_QT_Project1_In_A4.html`. | [Xem chi tiết](./2026-11-25_Bao_Cao_Tong_Hop_Diem_QT_Project1.md) |
| **2026-12-31** | **Mô Hình Hóa Toán Học** | Tập chỉ số, tham số, 6 mô hình con. | [Xem chi tiết](./2026-12-31_Mo_Hinh_Hoa_Toan_Hoc_Bai_Toan_KBBQ.md) |
| **2026-12-31** | **Phân Tích Độ Nhạy** | Kết quả đổi bao nhiêu khi đổi từng tham số. | [Xem chi tiết](./2026-12-31_Phan_Tich_Do_Nhay_Tham_So_KBBQ.md) |

## 📊 Số liệu

* Số khách, số bán, tồn kho là **dữ liệu mô phỏng**; danh mục, giá đồ uống và công thức món lấy từ file Excel nhóm cung cấp trong `data/`. Giá vốn: 69 mã theo file Excel, 98 mã là **giả định** (ghi rõ từng mã trong `config/key_items.json` và `config/item_costs.json`). Kết quả rã đông nằm ở [results/backtest_defrost.json](results/backtest_defrost.json); hình vẽ lại bằng `python analytics_engine/make_figures.py`.
* Đã bỏ các con số không tính lại được: giảm 90,9% / 68,7% / 99,1% thịt hủy, đứt hàng 4,8% → 0, vốn tồn kho 185 → 118 triệu, lãi gộp 64,2% → 68,7%, hao hụt 8,5% → 2,1%. Trang `Executive_Summary` trong `data/He_Thong_Toi_Uu_Kho_Nha_Hang_KBBQ.xlsx` vẫn còn các số này vì dữ liệu gốc được giữ nguyên; không trích dẫn trang đó.

## ⚠️ File Word cần làm lại

| File | Cách làm |
| :--- | :--- |
| `Bao_Cao_Diem_QT_Project1.docx` | Bản nộp cũ, giữ nguyên. Còn ghi 124 mã, 9 bảng, 5 tab và con số giảm 90,9% đã bỏ. Sửa theo bản `.md` hoặc `.html` cùng tên, thay 4 hình |

Hai file PDF được in từ file `.html` cùng tên. Sửa `.html` xong thì in lại PDF.

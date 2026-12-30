# 📁 KẾ HOẠCH & BẢN ĐỒ QUY HOẠCH CẤU TRÚC THƯ MỤC CHUẨN HÓA DỰ ÁN
**Đề tài:** Hệ Thống Quản Trị Kho & Dự Trù Bếp K-BBQ Prime Chain  
**Ngày lập tài liệu:** 28/10/2026  
**Lưu trữ tại:** `c:\Project 1\docs\2026-10-28_Cau_Truc_Thu_Muc_Project_Chuan_Hoa.md`

---

## 1. TỔNG QUAN VỀ VIỆC TÁCH PHÂN HỆ THƯ MỤC
Trước đây, toàn bộ 21 file (giao diện HTML/CSS/JS, máy chủ Python, thuật toán phân tích, bảng tính Excel Master Data và công cụ ETL) đều nằm chung tại thư mục gốc `c:\Project 1`. Điều này gây khó khăn cho việc quản lý mã nguồn, phân quyền và triển khai CI/CD.

Dự án được chuẩn hóa thành **6 phân hệ thư mục con chức năng**, tuân thủ mô hình kiến trúc phần mềm tiêu chuẩn (**Separation of Concerns - SoC**):

```text
c:\Project 1\
│
├── 📂 frontend/               # Giao diện Web App điều hành chuỗi (UI/UX)
│   ├── index.html            # Giao diện chính 4 Tab & Mặt bằng 24 bàn
│   ├── styles.css            # Toàn bộ CSS giao diện Dark/Light Premium
│   └── app.js                # Logic tương tác DOM, phân quyền trạm bếp
│
├── 📂 server/                 # Máy chủ HTTP mô phỏng đa cổng & mạng nội bộ
│   ├── chain_server.py       # Multi-port server (Port 80, 8080, 8000-8004)
│   └── setup_domain_hosts.bat# Script cài đặt tên miền nội bộ PRJ1restaurant
│
├── 📂 analytics_engine/       # Cốt lõi các thuật toán dự báo & mô hình toán học
│   ├── kbbq_forecast_calculator.py  # Thuật toán dự báo công suất 24 bàn & BOM
│   ├── generate_kbbq_analytics.py   # Mô phỏng Monte Carlo, rã đông 2 pha, EOQ, Menu Eng
│   └── multi_branch_kbbq_system.py  # Kiểm kê chốt ca EOD, đặt hàng CK, mượn hàng IST
│
├── 📂 data/                   # Master Data Excel & Tệp trung gian JSON
│   ├── items_data.json                       # Danh mục NVL chuẩn JSON
│   ├── He_Thong_Toi_Uu_Kho_Nha_Hang_KBBQ.xlsx# File dữ liệu tổng hợp
│   ├── Bang_BOM_Chi_Tiet_ALC_BF.xlsx         # Bảng BOM định lượng thực phẩm
│   ├── BOM_Do_Uong_Pha_Che_Chuan.xlsx        # BOM đồ uống pha chế
│   ├── Danh_Muc_Do_Uong_Lon_Chai_Tuoi.xlsx   # Danh mục lon chai & giá vốn/bán
│   ├── Danh_Muc_NVL_Chuan_ERP.xlsx           # Danh mục ERP đã làm sạch
│   ├── Danh_Muc_NVL_Chuan_ERP_GGG.xlsx       # Danh mục gốc Golden Gate
│   ├── Danh_Muc_Vat_Tu_Phi_Thuc_Pham.xlsx    # Danh mục Than, Cồn, Vỉ, Bao bì
│   └── Beverages.xlsx                        # Danh mục đồ uống phụ trợ
│
├── 📂 etl_scripts/            # Công cụ trích xuất, làm sạch và bundle dữ liệu
│   ├── build_app_js.py       # Script bundle dữ liệu Excel vào app.js
│   ├── update_erp_catalog.py # Script đồng bộ danh mục ERP
│   ├── append_meat_erp_items.py # Script bổ sung món thịt nướng
│   └── clean_branding.py     # Script làm sạch nhận diện thương hiệu cũ
│
└── 📂 docs/                   # Báo cáo kỹ thuật, giải trình đồ án theo ngày
    ├── README.md                                      # Mục lục quản lý tài liệu
    ├── 2026-10-28_Bao_Cao_Thuat_Toan_Va_CSDL_KBBQ.md  # Báo cáo CSDL & 9 thuật toán
    ├── 2026-10-28_Bo_Cau_Hoi_Va_Tra_Loi_Bao_Cao_Do_An.md # Bộ câu hỏi vấn đáp bảo vệ
    └── 2026-10-28_Cau_Truc_Thu_Muc_Project_Chuan_Hoa.md # Tài liệu cấu trúc thư mục này
```

---

## 2. BẢNG PHÂN LOẠI & ĐƯỜNG DẪN MỚI CỦA TỪNG FILE

| Tên File Gốc | Thư Mục Đích | Chức Năng Cụ Thể Trong Hệ Thống |
| :--- | :--- | :--- |
| `index.html` | `frontend/` | Giao diện Single Page Application (SPA), mặt bằng 24 bàn và 4 tab vận hành |
| `styles.css` | `frontend/` | Bộ stylesheet giao diện, biến màu sắc, flexbox & grid responsive |
| `app.js` | `frontend/` | Logic xử lý nghiệp vụ ca, đăng nhập trạm bếp, tính toán dự trù |
| `chain_server.py` | `server/` | Web server mô phỏng định tuyến cho Bếp trung tâm và 4 chi nhánh |
| `setup_domain_hosts.bat` | `server/` | File batch gán IP localhost cho domain `http://PRJ1restaurant` |
| `kbbq_forecast_calculator.py` | `analytics_engine/` | Module dự báo lượng khách, quy hoạch khu A/B/C và bóc tách BOM |
| `generate_kbbq_analytics.py` | `analytics_engine/` | Engine mô phỏng 30 ngày Monte Carlo, tối ưu rã đông, ROP, EOQ |
| `multi_branch_kbbq_system.py` | `analytics_engine/` | Engine đối soát tồn kho EOD, tự động tạo đơn CK, phiếu mượn IST |
| `items_data.json` | `data/` | Dữ liệu danh mục nguyên vật liệu JSON chuẩn |
| `*.xlsx` (8 file Excel) | `data/` | Hệ thống bảng tính Master Data và kết quả phân tích |
| `build_app_js.py` | `etl_scripts/` | Tool tự động đọc Excel và tái tạo `frontend/app.js` |
| `update_erp_catalog.py` | `etl_scripts/` | Tool cập nhật danh mục ERP |
| `append_meat_erp_items.py` | `etl_scripts/` | Tool bổ sung dữ liệu thịt nướng |
| `clean_branding.py` | `etl_scripts/` | Tool khử thương hiệu cũ, chuẩn hóa tên nhà hàng |

---

## 3. CÁC HIỆU CHỈNH ĐƯỜNG DẪN KỸ THUẬT (PATH RESOLUTION)
Để toàn bộ hệ thống sau khi chia thư mục con vẫn hoạt động độc lập và không bị lỗi `FileNotFoundError`:
1. **`server/chain_server.py`:** `DOC_ROOT` được cấu hình trỏ sang thư mục `../frontend` để người dùng truy cập `http://localhost/` hoặc các cổng `8000-8004` vẫn tải đúng trang `index.html`.
2. **`analytics_engine/*.py`:** Đường dẫn `WORKSPACE` hoặc `DATA_DIR` được cấu hình tự động nhận diện thư mục `../data` bất kể chạy từ thư mục nào.
3. **`etl_scripts/*.py`:** Đọc dữ liệu từ `../data` và ghi đầu ra sang `../frontend/app.js`.

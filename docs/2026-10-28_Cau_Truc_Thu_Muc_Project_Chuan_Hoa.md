# CẤU TRÚC THƯ MỤC DỰ ÁN
**Ngày lập:** 28/10/2026 | **Cập nhật:** 31/12/2026

```text
├── CHAY_HE_THONG_WEB.bat        Chạy máy chủ và mở trình duyệt
├── CHAY_BAN_DEMO.bat            Chạy bản demo có sẵn số liệu mô phỏng (cổng 8090)
├── config/
│   ├── params.json              Nguồn tham số duy nhất: app, máy chủ, phân tích cùng đọc
│   ├── key_items.json           15 mã trọng yếu: giá vốn, quy cách, nguồn giá
│   └── item_costs.json          152 mã còn lại: giá vốn, quy cách, nguồn giá
├── frontend/                    Giao diện web
│   ├── index.html, styles.css
│   ├── format.js                Định dạng số, chống chèn mã HTML
│   ├── forecast.js              Dự báo khách, chia hai pha
│   ├── inventory.js             Đơn hàng, kiểm kê, ma trận thực đơn
│   ├── sync.js                  Hàng đợi khi mất mạng
│   └── ui.js                    Màn hình và thao tác
├── server/
│   ├── chain_server.py          Máy chủ HTTP, cổng 8080 và 8000–8004
│   ├── service.py               Các thao tác nghiệp vụ và kiểm tra dữ liệu
│   ├── database.py              19 bảng SQLite, chuyển đổi từ bản cũ
│   ├── lots.py                  Lô hàng và hạn dùng, nhập trước dùng trước
│   ├── auth.py, manage_users.py Đăng nhập, quản lý tài khoản
│   ├── forecast_core.py         Công thức dự báo (bản Python, khớp forecast.js)
│   ├── import_december.py       Nhập dữ liệu mô phỏng tháng 12 vào CSDL
│   └── make_demo_db.py          Tạo data/kbbq_demo.db từ dữ liệu mô phỏng
├── analytics_engine/
│   ├── fit_parameters.py        Học hệ số dự báo từ data/december_2026
│   ├── generate_supplement_data.py  Sinh data/bo_sung (phần mô phỏng còn thiếu)
│   ├── backtest_defrost.py      Thử nghiệm rã đông, ghi docs/results/
│   ├── make_figures.py, benchmark_parameters.py   Vẽ hình trong docs/figures/
│   ├── kbbq_forecast_calculator.py                Dự báo từ dòng lệnh
│   └── generate_*.py, multi_branch_kbbq_system.py Script sinh dữ liệu mô phỏng
├── etl_scripts/                 Công cụ làm danh mục từ Excel
├── data/                        Dữ liệu gốc (không sửa) và kbbq_erp.db
├── tests/                       pytest và node --test
└── docs/                        Báo cáo, hình, kết quả thử nghiệm
```

`etl_scripts/build_app_js.py` và `frontend/app.js` của bản cũ đã được thay bằng các file ở trên. Danh mục hàng giờ nằm trong CSDL, không nhúng vào mã JavaScript.

# K-BBQ Kitchen ERP

Ứng dụng web cho chuỗi buffet nướng gồm 1 Bếp Trung Tâm và 4 chi nhánh: dự báo khách, lịch rã đông hai pha, đặt và nhận hàng, vay mượn giữa chi nhánh, kiểm kê cuối ngày.

> Mọi số vận hành trong `data/` là **dữ liệu mô phỏng**. Kết quả phân tích dùng để so sánh các cách làm, không chứng minh hiệu quả ở nhà hàng thật.

## Cài đặt

Cần Python 3 (đã thử trên 3.14). Mở PowerShell tại thư mục này:

```powershell
python -m pip install -r requirements.txt
```

CSDL đi kèm (`data/kbbq_erp.db`) có sẵn các tài khoản để thử:

| Tài khoản | Quyền |
| :--- | :--- |
| `admin` | Quản lý toàn chuỗi |
| `cn1_quanly` … `cn4_quanly` | Quản lý một chi nhánh |
| `cn1_thit`, `cn1_nong`, `cn1_lanh`, `cn1_bar`, `cn1_sanh`, `cn1_ruabat` (tương tự `cn2`–`cn4`) | Nhân viên một quầy của một chi nhánh |

Trước khi dùng thật, đặt lại mật khẩu từng tài khoản; chương trình sẽ hỏi mật khẩu mới:

```powershell
python server/manage_users.py add admin --name "Admin" --station STATION_CHEF --outlet ALL
```

Tạo tài khoản khác:

```powershell
python server/manage_users.py add beptruong --name "Bep truong" --station STATION_CHEF --outlet ALL
```

Tài khoản cho nhân viên thì đổi `--station` (`STATION_MEAT`, `STATION_HOT`, `STATION_COLD`, `STATION_BAR`, `STATION_FLOOR`, `STATION_STEWARD`) và `--outlet` (`CN1`–`CN4`, `CK`).

## Chạy

Nhấp đúp `CHAY_HE_THONG_WEB.bat`, hoặc:

```powershell
python server/chain_server.py
```

Mở `http://localhost:8080/`. Máy khác cùng mạng dùng địa chỉ IP của máy chủ. Xem [hướng dẫn chạy máy chủ](docs/2026-10-28_Huong_Dan_Chay_Host_Va_Web_Server.md).

Lần chạy đầu với CSDL bản cũ, máy chủ tự sao lưu vào `data/backups/` rồi mới chuyển đổi.

## Một ngày làm việc

1. **Sáng, Tab 1:** nhập khách đặt, xem lượng rã pha 1.
2. **15h, Tab 1:** cập nhật khách đặt, pha 2 được tính lại.
3. **Tab 2:** gửi đơn cho Bếp Trung Tâm, nhập lượng nhận thực tế.
4. **Tab 3:** lập và nhận phiếu vay mượn, nếu có.
5. **22h30, Tab 4:** nhập lượng dùng và số đếm, rồi khóa sổ. Số đếm trở thành tồn đầu ngày mai.

## Kiểm tra

```powershell
python -m pytest -q
```

```powershell
node --test tests/frontend.test.js
```

Test chạy trên CSDL tạm, không đụng tới `data/kbbq_erp.db`.

## Phân tích

| Lệnh | Kết quả |
| :--- | :--- |
| `python analytics_engine/fit_parameters.py` | Học lại hệ số dự báo, ghi `config/params.json` |
| `python analytics_engine/backtest_defrost.py` | Thử nghiệm rã đông, ghi `docs/results/` |
| `python analytics_engine/make_figures.py` | Vẽ hình 1–5 |
| `python analytics_engine/benchmark_parameters.py` | Vẽ hình 6 |
| `python server/import_december.py --db thu.db` | Nhập tháng 12 mô phỏng vào một CSDL chưa có giao dịch |

Không chạy `generate_december_2026_dataset.py --ghi-de`: lệnh này ghi đè dữ liệu gốc.

## Giới hạn

- Kết nối là HTTP, không mã hóa. Chỉ dùng trong mạng nội bộ tin cậy.
- Lượng bán nhập tay hoặc bằng CSV; chưa nối máy POS.
- Phiếu vay mượn chưa có bước bên cho mượn duyệt.
- Tỷ lệ tồn an toàn, giá thịt, chi phí thiếu hàng là giả định.
- Hệ số ngày lễ chỉ học từ 3 ngày.

Tài liệu khác: [docs/README.md](docs/README.md).

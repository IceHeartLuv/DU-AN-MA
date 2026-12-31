# K-BBQ Kitchen ERP

Ứng dụng web cho chuỗi buffet nướng gồm 1 Bếp Trung Tâm và 4 chi nhánh: dự báo khách, lịch rã đông hai pha, đặt và nhận hàng, vay mượn giữa chi nhánh, kiểm kê cuối ngày.

> Danh mục, giá bán đồ uống và công thức món (các file Excel `Danh_Muc_*`, `BOM_*`, `Bang_BOM_*` trong `data/`) là dữ liệu nhóm cung cấp. Giá vốn của 69 mã lấy từ các file đó, 98 mã còn lại là giá giả định. Số khách, số bán, tồn kho, kiểm kê tháng 9 và tháng 12/2026 là **dữ liệu mô phỏng**. Kết quả phân tích dùng để so sánh các cách làm, không chứng minh hiệu quả ở nhà hàng thật.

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

Sau khi cập nhật code hoặc sửa `config/`, phải tắt máy chủ (Ctrl+C) rồi chạy lại. Nếu quên, trang web sẽ báo "Máy chủ đang chạy bản cũ".

## Chạy thử với dữ liệu mẫu

CSDL đi kèm chưa có tồn kho hay số bán. Để xem app khi đã có số liệu, nhấp đúp `CHAY_BAN_DEMO.bat` (cổng 8090) và chọn ngày 31/12/2026. Bản demo nằm ở `data/kbbq_demo.db`, dùng cùng tài khoản và mật khẩu, không đụng tới CSDL thật:

- 01–30/12 đã khóa sổ, đếm đủ 167 mã. Tồn, nhận và đếm của 152 mã ngoài 15 mã trọng yếu là số mô phỏng.
- 31/12 mới có số khách lúc 9h, để làm thử trọn một ngày. Số bán để nhập ở Tab 4 nằm trong `data/bo_sung/so_ban_mau/`.
- 01–07/01/2027 có sẵn khách đặt trước.

Tạo lại bản demo từ đầu (tắt máy chủ demo trước):

```powershell
python server/make_demo_db.py
```

## Một ngày làm việc

Ca trưa 11h–14h, ca tối 18h–22h. Khoảng nghỉ 14h–18h dùng để nhập hàng và chuẩn bị ca tối. Rau, thịt về hàng ngày; hàng khô (than, cồn, đồ uống lon chai, gia vị, bao bì, hóa chất) về Thứ Hai hàng tuần.

1. **9h, Tab 1:** nhập khách đặt lẻ và khách đoàn lúc 9h, rã đợt 1 cho thịt buffet. Đợt 1 không vượt tồn đầu ngày, phần thiếu chuyển sang đợt 2. Thịt gọi món giữ lạnh −2 đến 2°C, chỉ lấy ra khi khách gọi.
2. **Trước giờ nhập hàng, Tab 2:** gửi đơn cho Bếp Trung Tâm. Phải khóa sổ hôm trước rồi mới gửi được, vì tồn đầu lấy từ số đếm. Đơn tính đủ tới hết ca trưa của ngày giao kế tiếp.
3. **14h–18h:** nhập lượng nhận thực tế ở Tab 4 (không giao thì nhập 0); 15h nhập khách đặt lẻ và khách đoàn lúc 15h, chỉ lượng rã đợt 2 được tính lại.
4. **Tab 3:** lập phiếu vay mượn, nếu có. Quản lý hai bên cùng duyệt thì hai kho đổi cùng lúc.
5. **22h30, Tab 4:** nhập lượng dùng và số đếm, rồi khóa sổ. Số đếm trở thành tồn đầu ngày mai. Sau khi khóa vẫn nhập được khách thực tế. Chi nhánh chỉ khóa được hôm nay; ngày cũ thì quản lý toàn chuỗi nhập bù và khóa bù, có ghi lý do.

Quản lý xem mọi thao tác ghi ở **Tab 6, Nhật Ký** (giờ Việt Nam). Quản lý chi nhánh chỉ thấy chi nhánh mình.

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
| `python analytics_engine/generate_supplement_data.py` | Sinh lại dữ liệu mô phỏng bổ sung trong `data/bo_sung/` |
| `python server/import_december.py --db thu.db` | Nhập tháng 12 mô phỏng vào một CSDL chưa có giao dịch |

Không chạy `generate_december_2026_dataset.py --ghi-de`: lệnh này ghi đè dữ liệu gốc.

## Giới hạn

- Kết nối là HTTP, không mã hóa. Chỉ dùng trong mạng nội bộ tin cậy.
- Số viết theo quy ước quốc tế: `1.5` là một rưỡi, `2,000` là hai nghìn. Gõ `1,5` hoặc `2.000` lon thì bị từ chối, không tự đoán.
- Lượng bán nhập tay hoặc bằng CSV; chưa nối máy POS.
- Phiếu vay mượn phải được quản lý cả hai chi nhánh duyệt (tổng bếp trưởng duyệt thay được từng bên). Quản lý chi nhánh tự lập phiếu thì bên mình coi như đã duyệt. Duyệt đủ thì không hủy được, muốn trả hàng thì lập phiếu ngược lại. Còn phiếu chờ duyệt thì hai chi nhánh chưa khóa sổ được. Phiếu chưa đủ hai bên duyệt trong ngày thì hết hiệu lực.
- Số nhận, số bán, số đếm, khách thực tế, phiếu mượn và kho Bếp Trung Tâm chỉ nhập cho hôm nay. Ngày làm việc kéo tới 4h sáng. Khách đặt, dự trù và đơn hàng nhập trước cho ngày sau được.
- Ngày trước chưa khóa sổ thì hôm nay chưa nhập số bán, chưa cho mượn và chưa gửi đơn được. Số nhận nhập nhầm thì xóa trống ô đó, khi ngày chưa khóa sổ.
- Thao tác lúc mất mạng mà sang ngày mới gửi được thì máy chủ từ chối và báo từng dòng; quản lý toàn chuỗi nhập bù.
- Kiểm kê cuối ngày phải đếm đủ 167 mã mới khóa sổ được. 15 mã trọng yếu so số đếm với số bán nên ra được thất thoát. 152 mã còn lại chưa có số bán: máy lấy tồn đầu + nhận − số đếm làm lượng đã dùng, nên hàng hỏng của các mã này nằm lẫn trong lượng dùng.
- Tab 5 trừ thất thoát (phần đếm thiếu × giá vốn, chỉ 15 mã trọng yếu) vào lãi gộp ước tính. Phần đếm dư không bù trừ.
- Mỗi lần khóa sổ, máy chủ sao lưu cả CSDL vào thư mục `backups` cạnh file CSDL, tên có `_kiem_ke_`. Bản quá 24 giờ bị xóa, bản mới nhất luôn được giữ. Khôi phục: tắt máy chủ, chép bản sao lưu đè lên `data/kbbq_erp.db`, chạy lại. Bản sao lưu nằm cùng ổ đĩa nên không cứu được khi hỏng ổ.
- Hạn dùng theo lô nhập, xuất lô cũ trước. Số ngày dùng được ở `shelfLife` trong `config/params.json` đã duyệt ngày 31/12/2026: cốt lẩu kim chi 14 ngày, xốt Bulgogi 21 ngày, xốt Gochujang 30 ngày lấy từ file BOM gốc, còn lại là số tự đặt. Hạn tính cho hàng còn nguyên túi; app chưa theo dõi hạn ngắn hơn của thịt đã rã đông. App giả định bếp luôn lấy lô cũ trước, không quét mã từng túi.
- Hàng quá hạn không tính vào lượng rã đông, đặt hàng và cho mượn. Bỏ ra và không đếm vào cuối ca thì ở 15 mã trọng yếu phần đó thành thất thoát, ở 152 mã chỉ đếm thì nằm trong lượng đã dùng.
- Kho Bếp Trung Tâm (Tab 2, chọn Bếp Trung Tâm) theo dõi 38 mã thịt và hải sản. Mức chuẩn: thịt mát 120% nhu cầu 3 ngày, thịt đông 150% nhu cầu 7 ngày (`centralKitchen`). Nút "Nhập bù về mức chuẩn" tạo số mô phỏng, bấm mỗi ngày một lần. Chưa nhập tồn thì đơn của chi nhánh không bị giới hạn. Rau, kim chi, trứng, bia, than chưa theo dõi ở kho này.
- Nhân viên quầy không thấy giá vốn, giá trị đơn, giá trị lệch và lãi; máy chủ không gửi các số này cho họ.
- Danh sách thịt gọi món (7 mã) lấy theo tên trong danh mục ("thịt lạnh", "ALC"), chỉnh ở `defrost.chilledSkus` trong `config/params.json`.
- Tỷ lệ khách đã đặt vào buổi sáng (35%) học từ số liệu lúc 10h của dữ liệu mô phỏng; chưa có số liệu lúc 9h.
- Danh sách nhóm hàng khô là giả định; danh sách này và ngày giao chỉnh ở `schedule` trong `config/params.json`.
- Chỉ than và cồn thạch có dự trữ (thêm 100% nhu cầu ngày đông nhất trong kỳ). Máy chủ chặn đơn đặt thiếu và phiếu cho mượn làm thiếu hai mặt hàng này. Bia Tiger Bạc và Soju được nhập thêm 20% nhu cầu cả kỳ vào Thứ Hai (`weeklyExtra`), mức nhỏ nhất không hết hàng khi thử trên tháng 12 mô phỏng. Hàng khác có thể hết khi khách đông hơn dự báo; Tab 2 báo món dễ hết và món cần upsale. Các ngưỡng nằm ở `stockPolicy` trong `config/params.json` và là giả định.
- Giá lõi vai, ba chỉ heo, ba chỉ bò, dẻ sườn, gù, má heo lấy theo `Bang_BOM_Chi_Tiet_ALC_BF.xlsx`. Giá bạch tuộc (195,000 đ/kg, file ghi 160,000 cho bạch tuộc mini), kim chi, canh kim chi, trứng, phô mai không có trong file gốc nên vẫn là giả định; chi phí thiếu hàng cũng vậy.
- Lãi buffet ở Tab 5 tính theo giá vé 299,000 đ và 399,000 đ, tỷ lệ chọn gói 45% / 30% / 25% gọi món lấy từ bộ mô phỏng tháng 9. Giá vốn vé gồm thịt, xốt và mọi món kèm theo định mức; đồ uống lon chai bán riêng. Món gọi lẻ chưa trừ phần panchan đi kèm.
- Giá vốn: 15 mã trọng yếu ở `config/key_items.json`, 152 mã còn lại ở `config/item_costs.json`, mỗi mã ghi rõ nguồn. 69 mã lấy từ file Excel trong `data/`, 98 mã là giả định, cần thay bằng báo giá thật. Sửa file rồi khởi động lại máy chủ.
- Hệ số ngày lễ chỉ học từ 3 ngày. Riêng Tết Dương lịch (01/01) tính bằng 2 lần ngày thường (`holidayMultiple`). Tết Nguyên Đán đóng cửa theo `closures`: 05–09/02/2027 và 25–29/01/2028; số ngày nghỉ là giả định, sửa trong `config/params.json`. Năm 2029 trở đi phải thêm tay.

Tài liệu khác: [docs/README.md](docs/README.md).

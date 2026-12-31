# HƯỚNG DẪN CHẠY MÁY CHỦ
**Ngày lập:** 28/10/2026 | **Cập nhật:** 31/12/2026

Cài đặt và tạo tài khoản lần đầu: xem [README ở thư mục gốc](../README.md).

## 1. Chạy

Nhấp đúp `CHAY_HE_THONG_WEB.bat` và giữ cửa sổ đó mở. Trang web mở ở `http://localhost:8080/`.

| Cổng | Màn hình |
| :-: | :--- |
| 8080 | Toàn chuỗi |
| 8000 | Bếp Trung Tâm |
| 8001 | CN1 (Hoàn Kiếm) |
| 8002 | CN2 (Cầu Giấy) |
| 8003 | CN3 (Đống Đa) |
| 8004 | CN4 (Hà Đông) |

Cổng chỉ quyết định chi nhánh mở sẵn. Quyền xem và sửa phụ thuộc tài khoản đăng nhập.

## 2. Máy khác trong cùng mạng

1. Trên máy chủ, chạy `ipconfig` để xem địa chỉ IPv4, ví dụ `192.168.1.10`.
2. Trên máy khác, mở `http://192.168.1.10:8080/`.
3. Nếu không vào được, cho phép Python qua Windows Firewall trên **mạng riêng (Private)**.

Kết nối là HTTP, không mã hóa. Chỉ dùng trong mạng nội bộ tin cậy, không mở ra Internet.

## 3. Lỗi thường gặp

| Hiện tượng | Cách xử lý |
| :--- | :--- |
| `ERR_CONNECTION_REFUSED` | Máy chủ chưa chạy. Mở lại file `.bat`. |
| `[CỔNG BẬN]` | Chương trình khác đang dùng cổng. Tự đóng chương trình đó rồi chạy lại. |
| Không đăng nhập được | Kiểm tra bằng `python server/manage_users.py list`. Sai nhiều lần thì phải chờ. |
| Trang vẫn là bản cũ | Nhấn `Ctrl+F5`. |

`server/setup_domain_hosts.bat` là tùy chọn: chỉ thêm tên `PRJ1restaurant` vào file hosts của máy đó, không chạy máy chủ.

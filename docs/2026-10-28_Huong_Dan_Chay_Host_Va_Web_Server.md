# 🌐 HƯỚNG DẪN XỬ LÝ LỖI KHÔNG CHẠY ĐƯỢC LINK HOST
**Ngày lập tài liệu:** 28/10/2026  
**Lưu trữ tại:** `c:\Project 1\docs\2026-10-28_Huong_Dan_Chay_Host_Va_Web_Server.md`

---

## 1. NGUYÊN NHÂN VÌ SAO BẠN KHÔNG MỞ ĐƯỢC LINK HOST?
Qua kiểm tra hệ thống vừa rồi, có 2 điểm then chốt:

1. **File `server/setup_domain_hosts.bat` KHÔNG PHẢI là file chạy web server:**
   * File này chỉ có 1 nhiệm vụ duy nhất là ghi dòng `127.0.0.1 PRJ1restaurant` vào file hệ thống Windows (`C:\Windows\System32\drivers\etc\hosts`) để máy tính hiểu tên miền `PRJ1restaurant` trỏ về máy của bạn.
   * Kết quả kiểm tra: **Tên miền `PRJ1restaurant` ĐÃ ĐƯỢC CẤU HÌNH THÀNH CÔNG trong máy bạn rồi!**
2. **Web Server Python (`chain_server.py`) chưa được bật:**
   * Link `http://PRJ1restaurant:8080/` chỉ mở được khi **tiến trình máy chủ `python server/chain_server.py` đang chạy**.
   * Trước đó, tiến trình máy chủ chưa được bật, dẫn đến việc trình duyệt báo lỗi *"Không thể kết nối / ERR_CONNECTION_REFUSED"*.

---

## 2. TRẠNG THÁI HIỆN TẠI (ĐÃ ĐƯỢC BẬT VÀ CHẠY THÀNH CÔNG)
Tôi đã khởi động máy chủ chạy nền liên tục. Hiện tại, các cổng đều đã phản hồi mã trạng thái **`200 OK`**.

Bạn có thể bấm trực tiếp vào các đường link dưới đây để mở ngay trên trình duyệt:

### 🔗 DANH SÁCH LINK TRUY CẬP ĐANG HOẠT ĐỘNG:
* **Giao diện Quản trị Toàn chuỗi (Khuyên dùng):**
  * 👉 **[http://PRJ1restaurant:8080/](http://PRJ1restaurant:8080/)** (hoặc [http://localhost:8080/](http://localhost:8080/))
* **Cổng 80 tiêu chuẩn (Không cần gõ số cổng):**
  * 👉 **[http://PRJ1restaurant/](http://PRJ1restaurant/)** (hoặc [http://localhost/](http://localhost/))
* **Mô phỏng truy cập riêng biệt từng Chi nhánh / Bếp:**
  * 🏭 **Bếp Trung Tâm (Kho tổng CK):** [http://PRJ1restaurant:8000/](http://PRJ1restaurant:8000/)
  * 🥩 **Nhà Hàng 1 (Quận 1):** [http://PRJ1restaurant:8001/](http://PRJ1restaurant:8001/)
  * 🥩 **Nhà Hàng 2 (Cầu Giấy):** [http://PRJ1restaurant:8002/](http://PRJ1restaurant:8002/)
  * 🥩 **Nhà Hàng 3 (Đống Đa):** [http://PRJ1restaurant:8003/](http://PRJ1restaurant:8003/)
  * 🥩 **Nhà Hàng 4 (Hà Đông):** [http://PRJ1restaurant:8004/](http://PRJ1restaurant:8004/)

---

## 3. CÁCH CHẠY HỆ THỐNG SAU NÀY (NẾU KHỞI ĐỘNG LẠI MÁY TÍNH)
Tôi đã tạo sẵn file kích hoạt nhanh 1-click ngay tại thư mục gốc:

### 👉 File: `c:\Project 1\CHAY_HE_THONG_WEB.bat`

Mỗi lần muốn sử dụng, bạn chỉ cần:
1. Nhấp đúp chuột (Double click) vào file **`CHAY_HE_THONG_WEB.bat`**.
2. Cửa sổ dòng lệnh màu đen sẽ tự động bật máy chủ Python lên và tự động mở sẵn trình duyệt web tới link `http://PRJ1restaurant:8080/` cho bạn.
3. Giữ cửa sổ dòng lệnh đó mở trong suốt quá trình bạn thao tác trên web.

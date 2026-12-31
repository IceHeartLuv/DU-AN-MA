# ✏️ TÀI LIỆU KỸ THUẬT: TÍNH NĂNG CHỈNH SỬA DỰ TRÙ BẾP TRỰC TIẾP TRÊN GIAO DIỆN

> **Cập nhật 31/12/2026.** Tài liệu này mô tả bản tháng 10 và được giữ để tham khảo. Hiện tại số sửa tay lưu ở máy chủ (`tbl_forecast_details`, kèm nhật ký `tbl_audit_log`), không lưu trong `localStorage`; mã nguồn nằm ở `frontend/ui.js` và `server/service.py`, không còn `app.js` hay `build_app_js.py`. Sửa pha 1 hoặc pha 2, tổng luôn bằng hai pha cộng lại.
**Ngày cập nhật:** 28/10/2026  
**Chức năng:** Cho phép nhân viên bếp / quản lý nhấp trực tiếp vào ô số lượng dự trù để sửa theo thực tế chuẩn bị của nhà hàng  
**Lưu trữ tại:** `c:\Project 1\docs\2026-10-28_Tinh_Nang_Sua_Du_Tru_Truc_Tiep.md`

---

## 1. MỤC ĐÍCH & PHẠM VI (SCOPE & PURPOSE)
* **Đối tượng sử dụng:** Bếp trưởng (Head Chef), Trưởng ca Bếp Thịt / Bếp Nóng / Bếp Lạnh, Quản lý nhà hàng.
* **Màn hình phục vụ:** **Tab 1: Bảng Lệnh Dự Trù Bếp (Chuẩn ERP)** trên giao diện web `http://PRJ1restaurant:8080/`.
* **Giải quyết bài toán thực tế:** 
  * Dự báo tự động của hệ thống dựa trên thuật toán (Pax $\times$ BOM) là con số đề xuất chuẩn lý thuyết.
  * Trong thực tế, nhà hàng có thể phát sinh các biến động cục bộ: đoàn khách VIP đặt trước thích ăn dẻ sườn bò, thời tiết mưa đột ngột, hoặc tồn kho thực phẩm tươi tại chỗ cần ưu tiên dùng trước.
  * Nhân viên cần có quyền **nhấp vào ô số lượng để điền con số thực tế chuẩn bị**, hệ thống sẽ ghi nhận và đánh dấu trực quan để phân biệt giữa *"Số máy tính đề xuất"* và *"Số nhân viên đã can thiệp"*.

---

## 2. VỊ TRÍ LƯU TRỮ TRONG MÃ NGUỒN (FILE PATH & LOCATION)

Các file mã nguồn đã được cập nhật triển khai tính năng:
1. **`frontend/index.html`:**
   * Dòng 237 - 242: Thêm thanh trạng thái can thiệp `#overrideToolbarStatus` hiển thị số lượng món đã chỉnh tay kèm nút `↺ Khôi phục gốc`.
   * Dòng 248 - 253: Cập nhật tiêu đề bảng với biểu tượng bút chì `✏️` cho 3 cột: **Sáng (Ca 1)**, **Tối (Ca 2)**, và **Tổng Cả Ngày**.
2. **`frontend/styles.css`:**
   * Định nghĩa style cho ô input chỉnh sửa `.erp-cell-input`, hiệu ứng hover, focus box-shadow màu hổ phách.
   * Định nghĩa class `.cell-edited` (nền vàng cam hổ phách `#fef3c7`, chữ đậm `#b45309`) để làm nổi bật ngay lập tức các dòng đã bị chỉnh sửa.
   * Nút hoàn tác tròn `.btn-revert-override` (`↺`) và nhãn người sửa `.override-tag`.
3. **`frontend/app.js`:**
   * Dòng 1812 - 1880: Module quản lý ghi đè `KBBQ_MANUAL_OVERRIDES` (hàm `loadOverrides()`, `saveOverride()`, `removeOverride()`, `resetAllOverrides()`).
   * Dòng 1881 - 1980: Render các ô `<input>` kiểu số vào 3 cột dự trù, gắn sự kiện `change` tự động lưu và tái tính toán.
4. **`etl_scripts/build_app_js.py`:**
   * Đồng bộ hóa toàn bộ logic trên vào template ETL script để không bị mất tính năng khi biên dịch lại dữ liệu danh mục.

---

## 3. CƠ CHẾ BIẾN ĐỔI DỮ LIỆU (DATA FLOW & STATE LIFECYCLE)

Luồng tương tác của nhân viên diễn ra theo quy trình thời gian thực:

```
[Nhân viên Click vào ô] 
       │
       ▼
[Nhập số mới (VD: 25.0 kg)] ──(Sự kiện change / Enter)──> [Hàm saveOverride(sku, field, value)]
                                                                    │
       ┌────────────────────────────────────────────────────────────┴──────────────────────┐
       ▼                                                                                   ▼
[Tự động tính toán lại 2 Ca]                                                       [Lưu trữ LocalStorage]
• Sửa 'Tổng Cả Ngày' = 25kg                                                        Khóa: KBBQ_MANUAL_OVERRIDES_
  ==> Ca 1 = 17.5kg (70%)                                                                2026-10-28_CN1
  ==> Ca 2 = 7.5kg (30%)                                                           Ghi nhận người sửa: Trần Văn Hùng
• Sửa 'Ca 1' hoặc 'Ca 2'                                                           Thời gian: 10:30
  ==> Tự động cộng dồn Tổng = Ca 1 + Ca 2                                                  │
       │                                                                                   │
       └────────────────────────────┬──────────────────────────────────────────────────────┘
                                    ▼
                         [Cập nhật giao diện DOM]
                         • Ô chuyển sang màu vàng cam hổ phách (.cell-edited)
                         • Hiện nút hoàn tác [↺] bên cạnh
                         • Hiện nhãn: "Đã sửa (Trần Văn Hùng)"
                         • Thanh công cụ hiện: "✏️ 1 món đã chỉnh tay"
```

### Cách thức hoàn tác (Revert):
* **Hoàn tác từng món:** Nhân viên nhấp vào nút `↺` màu đỏ ngay cạnh con số đã sửa $\rightarrow$ Hệ thống xóa bản ghi can thiệp của SKU đó và phục hồi ngay lập tức về số máy tính tự động đề xuất.
* **Hoàn tác toàn bộ ca:** Nhấp vào nút `↺ Khôi phục gốc` trên thanh công cụ $\rightarrow$ Xóa toàn bộ ghi đè của ngày và chi nhánh hiện tại.

---

## 4. KIỂU & ĐỊNH DẠNG DỮ LIỆU LƯU TRỮ (DATA TYPES & STORAGE FORMAT)

Dữ liệu can thiệp được lưu trữ bền vững trong `localStorage` của trình duyệt theo cấu trúc JSON:

* **Tên khóa (Storage Key):**  
  `KBBQ_MANUAL_OVERRIDES_{YYYY-MM-DD}_{OUTLET_ID}`  
  *(Ví dụ: `KBBQ_MANUAL_OVERRIDES_2026-10-28_CN1`)*
* **Cấu trúc JSON Object:**
  ```json
  {
    "35001769": {
      "sku": "35001769",
      "manualTotal": 25.0,
      "manualP1": 17.5,
      "manualP2": 7.5,
      "formulaTotal": 15.8,
      "staff": "Trần Văn Hùng (Trưởng ca Bếp Thịt)",
      "time": "10:35",
      "isOverridden": true
    },
    "NVL-BO-01": {
      "sku": "NVL-BO-01",
      "manualTotal": 30.0,
      "manualP1": 21.0,
      "manualP2": 9.0,
      "formulaTotal": 22.4,
      "staff": "Trần Văn Hùng (Trưởng ca Bếp Thịt)",
      "time": "10:38",
      "isOverridden": true
    }
  }
  ```

| Trường dữ liệu | Kiểu dữ liệu | Ý nghĩa |
| :--- | :--- | :--- |
| `sku` | `String` | Mã SKU nguyên vật liệu ERP |
| `manualTotal` | `Float (1 chữ số thập phân)` | Số lượng tổng cả ngày do nhân viên chốt |
| `manualP1` | `Float (1 chữ số thập phân)` | Lượng sơ chế rã đông Sáng (Ca 1) |
| `manualP2` | `Float (1 chữ số thập phân)` | Lượng sơ chế rã đông Tối (Ca 2) |
| `formulaTotal`| `Float (1 chữ số thập phân)` | Con số tính toán gốc ban đầu của máy tính |
| `staff` | `String` | Tên nhân sự đang đăng nhập trạm bếp |
| `time` | `String (HH:mm)` | Thời điểm thực hiện chỉnh sửa |
| `isOverridden`| `Boolean` | Cờ đánh dấu dòng này đã bị can thiệp |

> **Bảo toàn dữ liệu:** Dù người dùng chuyển đổi bộ lọc danh mục, tìm kiếm từ khóa, đổi trạm bếp, hay F5 tải lại trang web, các số lượng đã sửa vẫn được giữ nguyên vẹn 100%.

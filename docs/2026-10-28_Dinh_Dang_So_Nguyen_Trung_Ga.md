# TÀI LIỆU KỸ THUẬT: ĐỊNH DẠNG SỐ NGUYÊN CHO NGUYÊN VẬT LIỆU RỜI (TRỨNG GÀ - ĐƠN VỊ TỒN: QUẢ)

> **Dự án:** PRJ1 RESTAURANT™ | Hệ Thống Dự Trù Nguyên Vật Liệu & Quản Trị Kho Bếp Chuỗi KBBQ  
> **Ngày thực hiện:** 28/10/2026  
> **Nhiệm vụ:** Chuẩn hóa định dạng số nguyên cho nguyên vật liệu đếm rời (Trứng gà tươi SKU: `10001236`, ĐVT: `QUA` / quả).  
> **Trạng thái:** ✅ Đã hoàn thiện, kiểm thử tự động trên trình duyệt và đồng bộ hệ thống.

---

## 1. CODE NÀY PHỤC VỤ CHO PHẦN NÀO? (MỤC ĐÍCH & PHẠM VI ỨNG DỤNG)

### 1.1. Bối cảnh thực tế nghiệp vụ nhà hàng
Trong vận hành thực tế tại chuỗi nhà hàng nướng KBBQ:
- Các nguyên vật liệu định lượng theo thể tích/khối lượng như **Thịt bò (`KG`)**, **Sốt ướp (`L`)** có thể chia nhỏ thành số lẻ thập phân (ví dụ: `15.5 kg`, `3.2 lít`).
- Tuy nhiên, các nguyên vật liệu **đếm chiếc rời** như **Trứng gà tươi (`QUA`)**, **Bia lon (`LON`)**, **Rượu Soju (`CHAI`)**, **Mandu (`PAK`)** là những đơn vị không thể chia nhỏ trong khâu xuất kho sơ chế và kiểm kê thực tế.
- Trước đây, công thức nhân định mức `finalPax * rate_per_pax` (với Trứng gà là `0.4634 quả/khách`) cho ra kết quả số thập phân (ví dụ: `100 pax * 0.4634 = 46.3 quả`, Ca 1: `32.4 quả`, Ca 2: `13.9 quả`). Điều này gây phi lý trong thao tác thực tế: bếp không thể xuất `0.3 quả` trứng hay sơ chế `0.4 quả` trứng.

### 1.2. Mục tiêu kỹ thuật
1. **Làm tròn số nguyên (`Math.round`)**: Đảm bảo tất cả các mặt hàng có đơn vị đo lường đếm chiếc (`QUA`, `QUẢ`, `PCS`, `LON`, `CHAI`, `CHIẾC`, `HỘP`, `GÓI`, `CỐC`) luôn tính ra số nguyên nguyên vẹn.
2. **Khắc phục lỗi lệch tổng Ca 1 + Ca 2**:
   - Khi chia ca sáng (`70%`) và ca tối (`30%`), thuật toán mới tính:
     $$\text{Ca 1 (P1)} = \text{round}(\text{Total} \times 0.70)$$
     $$\text{Ca 2 (P2)} = \text{Total} - \text{Ca 1 (P1)}$$
   - Điều này đảm bảo $\text{Ca 1} + \text{Ca 2} \equiv \text{Tổng}$ chính xác tuyệt đối $100\%$, không bao giờ bị lệch 1 đơn vị do làm tròn độc lập hai phía.
3. **Trải nghiệm nhập liệu UI (`<input step="1">`)**:
   - Khi nhân viên click sửa số lượng trứng gà, nút tăng giảm stepper mũi tên nhảy từng bước `1 quả` (thay vì `0.1` như hàng kg), giá trị min là `0`.

---

## 2. CODE ĐƯỢC LƯU Ở ĐÂU? (ĐƯỜNG DẪN TỆP & CẤU TRÚC MÃ NGUỒN)

Các thay đổi được triển khai đồng bộ ở hai tầng mã nguồn:

### 2.1. Tầng Generator / Build Script
- **Đường dẫn tệp:** [`c:/Project 1/etl_scripts/build_app_js.py`](file:///c:/Project%201/etl_scripts/build_app_js.py)
- **Vị trí cụ thể:**
  - *Hàm nhận diện đơn vị nguyên & xử lý override:* Dòng 480 – 540.
  - *Hàm render bảng dự trù Bếp (`filterAndRenderKitchenTable`):* Dòng 650 – 750.
- **Ý nghĩa:** Đây là tệp nguồn Master sinh ra mã logic frontend từ tệp Excel chuẩn ERP. Việc cập nhật trực tiếp tại đây đảm bảo khi chạy lại build tự động (`python build_app_js.py`), định dạng số nguyên không bị mất.

### 2.2. Tầng Runtime Client-side
- **Đường dẫn tệp:** [`c:/Project 1/frontend/app.js`](file:///c:/Project%201/frontend/app.js)
- **Vị trí cụ thể:**
  - *Hàm `isIntegerUom(uom)`:* Dòng 1830.
  - *Hàm `saveOverride(sku, field, value, formulaTotal)`:* Dòng 1835 – 1885.
  - *Khối render thẻ `<input>` dự trù:* Dòng 2005 – 2100.
- **Ý nghĩa:** Đây là tệp Javascript chạy trực tiếp trên trình duyệt của người dùng tại các máy tính bảng / máy POS trạm bếp.

---

## 3. KHI DỮ LIỆU THAY ĐỔI THÌ SẼ THAY ĐỔI NHƯ THẾ NÀO? (VÒNG ĐỜI DỮ LIỆU & LUỒNG TÍNH TOÁN)

### 3.1. Sơ đồ luồng xử lý dữ liệu (Data Pipeline)

```mermaid
graph TD
    A["Số lượng khách (finalPax)<br/>Ví dụ: 200 khách"] --> B["Định mức nguyên vật liệu<br/>Trứng gà tươi = 0.4634"]
    B --> C["Tích số thô: 200 x 0.4634 = 92.68"]
    C --> D{"Kiểm tra isIntegerUom(item.uom)<br/>item.uom == 'QUA'?"}
    
    D -- "Đúng (Mặt hàng nguyên)" --> E["Làm tròn Tổng: Math.round(92.68) = 93 quả"]
    E --> F["Ca 1 (70%): Math.round(93 * 0.70) = 65 quả"]
    F --> G["Ca 2 (Phần dư): 93 - 65 = 28 quả"]
    G --> H["Kiểm tra khớp tổng: 65 + 28 = 93 quả (Khớp 100%)"]
    
    D -- "Sai (Hàng KG/Lít)" --> I["Giữ số thực: toFixed(1)<br/>Ví dụ: Thịt bò = 24.5 kg"]
    
    H --> J["Hiển thị trên Input Cell (step='1', value='93')"]
    I --> K["Hiển thị trên Input Cell (step='0.1', value='24.5')"]
    
    J --> L["Nhân viên sửa tay (VD: nhập 100 quả)"]
    L --> M["saveOverride() nhận giá trị '100'"]
    M --> N["intVal = Math.round(100) = 100"]
    N --> O["manualTotal = 100<br/>manualP1 = 70<br/>manualP2 = 30"]
    O --> P["Lưu vào localStorage: KBBQ_MANUAL_OVERRIDES_{date}_{branch}"]
    P --> Q["Tái render bảng bếp với badge 'Đã sửa'"]
```

### 3.2. Chi tiết các kịch bản tương tác người dùng

#### Kịch bản 1: Hệ thống tự động tính toán (Mặc định khi đổi ngày/chi nhánh)
1. Giả sử ngày tính toán dự báo cần phục vụ $200$ khách.
2. SKU `10001236` (Trứng gà tươi) có định mức: $0.4634$ quả/khách.
3. Phép tính:
   - Tổng nhu cầu: $\text{Math.round}(200 \times 0.4634) = \text{Math.round}(92.68) = \mathbf{93\text{ quả}}$.
   - Ca Sáng (Ca 1): $\text{Math.round}(93 \times 0.70) = \text{Math.round}(65.1) = \mathbf{65\text{ quả}}$.
   - Ca Tối (Ca 2): $93 - 65 = \mathbf{28\text{ quả}}$.
   - Tồn đầu ca an toàn ($25\%$): $\text{Math.round}(0.4634 \times 200 \times 0.25) = \mathbf{23\text{ quả}}$.
4. Cả $4$ số liệu hiển thị trên bảng đều là số nguyên chuẩn mực, sạch sẽ, không có bất kỳ số thập phân nào.

#### Kịch bản 2: Nhân viên bấm tăng/giảm hoặc nhập số mới
1. Nhân viên bếp nhấp vào ô "Tổng cả ngày" và gõ `100` (hoặc nhấn phím mũi tên lên, số nhảy từng $1$ đơn vị từ $93 \to 94 \to 95$).
2. Sự kiện `change` kích hoạt hàm `saveOverride(sku, 'total', 100, 93)`.
3. Hàm kiểm tra `isInteger === true`:
   - Ghi nhận `manualTotal = 100`.
   - Tự động phân bổ lại Ca 1: $\text{Math.round}(100 \times 0.7) = 70$ quả.
   - Phân bổ Ca 2: $100 - 70 = 30$ quả.
4. Giá trị lưu tức thì vào Storage, bảng hiển thị nhãn màu cam `Đã sửa (Trần Văn Hùng)` kèm nút khôi phục `↺`.

#### Kịch bản 3: Nhân viên sửa lẻ Ca 1 (Sáng)
1. Nhân viên chỉ muốn chuẩn bị sáng `50 quả`.
2. Hàm `saveOverride(sku, 'p1', 50, 93)` kích hoạt:
   - `manualP1 = 50`.
   - `manualP2 = 28` (giữ nguyên ca tối).
   - `manualTotal = manualP1 + manualP2 = 50 + 28 = 78 quả`.
3. Tổng cả ngày tự động cập nhật đồng bộ thành `78`, đảm bảo tính nhất quán tuyệt đối.

---

## 4. DATA ĐƯỢC LƯU TRỮ KIỂU GÌ? (KIỂU DỮ LIỆU & ĐỊNH DẠNG LƯU TRỮ)

### 4.1. Tầng In-Memory (JavaScript Runtime)
| Trường dữ liệu | Tên biến | Kiểu dữ liệu | Ví dụ thực tế |
| :--- | :--- | :--- | :--- |
| **Mã SKU** | `item.sku` | `String` | `"10001236"` |
| **Tên hàng hóa** | `item.name` | `String` | `"Trứng gà tươi"` |
| **Đơn vị tính** | `item.uom` | `String` | `"QUA"` |
| **Định mức/khách** | `item.rate_per_pax` | `Number (Float)` | `0.4634` |
| **Cờ kiểm tra số nguyên** | `isInteger` | `Boolean` | `true` |
| **Tổng dự trù** | `totalQty` | `Number (Integer)` | `93` |
| **Dự trù Ca 1** | `p1` | `Number (Integer)` | `65` |
| **Dự trù Ca 2** | `p2` | `Number (Integer)` | `28` |
| **Tồn đầu ca** | `begStock` | `String` | `"23"` |
| **Thuộc tính bước nhảy** | `stepAttr` | `String` | `"1"` (Số nguyên) thay vì `"0.1"` |

### 4.2. Tầng Persistence (LocalStorage)
Khi nhân viên chỉnh sửa số liệu trứng gà, đối tượng JSON được lưu trữ tại khóa:
`KBBQ_MANUAL_OVERRIDES_{YYYY-MM-DD}_{OUTLET_ID}`:

```json
{
  "10001236": {
    "sku": "10001236",
    "manualTotal": 100,
    "manualP1": 70,
    "manualP2": 30,
    "formulaTotal": 93,
    "staff": "Chef Park Jin-woo (Tổng Bếp Trưởng)",
    "time": "10:48",
    "isOverridden": true
  }
}
```

- Kiểu dữ liệu lưu trong JSON: Các thuộc tính `manualTotal`, `manualP1`, `manualP2`, `formulaTotal` là kiểu **`Integer` (Số nguyên thuần túy)**, không chứa phần thập phân.

---

## 5. BẰNG CHỨNG KIỂM THỬ TRỰC TIẾP (VERIFICATION RESULTS)

Đã kiểm thử tự động trên trình duyệt Chrome điều khiển qua DevTools:

1. **Giao diện bảng dự trù (Tab 1):**
   - **SKU:** `10001236`
   - **Tên:** `Trứng gà tươi` [Prep - Cơm trộn, bánh xèo, panchan]
   - **ĐVT:** `QUA`
   - **Tồn đầu:** `23` quả *(Đã làm tròn số nguyên)*
   - **Sáng (Ca 1):** `65` quả *(Đã làm tròn số nguyên)*
   - **Tối (Ca 2):** `28` quả *(Đã làm tròn số nguyên)*
   - **Tổng cả ngày:** `93` quả *(Khớp $65 + 28 = 93$)*
   - **Thuộc tính input HTML:** `<input type="number" step="1" min="0" value="93">`
2. **Ảnh chụp màn hình thực tế:** Lưu tại artifact hệ thống: [`trung_ga_row_1793159310227.png`](file:///C:/Users/ADMIN/.gemini/antigravity-ide/brain/4a1e0c43-f400-45a7-a123-34ed5a04906b/trung_ga_row_1793159310227.png).
3. **Video ghi hình phiên kiểm thử:** [`trung_ga_integer_test_1793159251200.webp`](file:///C:/Users/ADMIN/.gemini/antigravity-ide/brain/4a1e0c43-f400-45a7-a123-34ed5a04906b/trung_ga_integer_test_1793159251200.webp).

---
*Tài liệu được lưu trữ tự động trong hệ thống quản trị dự án [Project 1/docs/](file:///c:/Project%201/docs/).*

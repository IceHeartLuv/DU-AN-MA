// ==========================================================================
// PRJ1 RESTAURANT™ - CLIENT APP ENGINE (STATION AUTHENTICATION & MULTI-BRANCH ERP)
// ==========================================================================

const ERP_CATALOG = [
  {
    "stt": 1,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35000148",
    "name": "Ba chỉ bò bào K-BBQ",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0266,
    "substitute": "35000156 (Ba chỉ bò cắt dọc)",
    "note": "Món bò bán chạy nhất (Có mã thay thế)"
  },
  {
    "stt": 2,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35000156",
    "name": "Ba chỉ bò cắt dọc",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0162,
    "substitute": "",
    "note": "Thay thế cho Ba chỉ bò bào"
  },
  {
    "stt": 3,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35002845",
    "name": "Bẹ gầu bò ướp Gabil K-BBQ",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0148,
    "substitute": "",
    "note": "Ướp xốt Galbi"
  },
  {
    "stt": 4,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35001574",
    "name": "Diềm cơ bụng bò lọc gân sơ - thịt lạnh",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0044,
    "substitute": "",
    "note": "Thịt diềm bụng cao cấp"
  },
  {
    "stt": 5,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35001575",
    "name": "Dẻ sườn bò ND lọc gân sơ - thịt lạnh",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0171,
    "substitute": "",
    "note": "Dẻ sườn cắt mộc/lạnh"
  },
  {
    "stt": 6,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35002946",
    "name": "Dẻ sườn bò ND ướp xốt Galbi (ALC)",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0034,
    "substitute": "",
    "note": "Gọi món cao cấp"
  },
  {
    "stt": 7,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35001852",
    "name": "Dẻ sườn vụn ướp Gabil",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0154,
    "substitute": "35002946 (Dẻ sườn bò ND ướp Galbi ALC)",
    "note": "Ướp sốt nướng"
  },
  {
    "stt": 8,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35002978",
    "name": "Gù bò bào 1.6-1.8 mm",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0302,
    "substitute": "35002966 (Gù bò sơ chế cắt 2cm)",
    "note": "Món gù bò nướng (Có mã thay thế)"
  },
  {
    "stt": 9,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35002966",
    "name": "Gù bò sơ chế cắt 2cm thịt lạnh",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0222,
    "substitute": "",
    "note": "Thay thế cho Gù bò bào"
  },
  {
    "stt": 10,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35000256",
    "name": "Lõi vai bò ngũ cốc ướp Gabil",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0143,
    "substitute": "",
    "note": "Thay thế cho Lõi vai sơ chế"
  },
  {
    "stt": 11,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35001491",
    "name": "Lõi vai bò sơ chế - thịt lạnh",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0179,
    "substitute": "35000256 (Lõi vai ngũ cốc) / 10007758 (Thăn cổ bò Úc)",
    "note": "Món bò chủ lực (Có 2 mã thay thế)"
  },
  {
    "stt": 12,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35001769",
    "name": "Rẻ sườn bò ngắn lọc gân sơ",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0632,
    "substitute": "",
    "note": "Tỷ lệ tiêu thụ rất cao (63.2g/khách)"
  },
  {
    "stt": 13,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35001573",
    "name": "Sườn bò có xương 1.5cm - thịt lạnh",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0063,
    "substitute": "",
    "note": "Sườn bò nướng mộc"
  },
  {
    "stt": 14,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35001227",
    "name": "Sườn bò có xương ướp sốt K-BBQ",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0033,
    "substitute": "",
    "note": "Sườn bò LA nướng xốt"
  },
  {
    "stt": 15,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35000134",
    "name": "Sườn bò cắt thanh 1.5cm",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0017,
    "substitute": "35000196 (Sườn non rút xương 1.2cm) / 35000126 (Sườn non cắt 14cm)",
    "note": "Có 2 mã thay thế"
  },
  {
    "stt": 16,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35000196",
    "name": "Sườn non bò Mỹ rút xương 1.2cm",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0005,
    "substitute": "",
    "note": "Thay thế sườn bò thanh"
  },
  {
    "stt": 17,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "10007758",
    "name": "Thăn cổ bò Úc - chuck tender",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0067,
    "substitute": "",
    "note": "Thay thế cho Lõi vai sơ chế"
  },
  {
    "stt": 18,
    "group": "THỊT BÒ SƠ CHẾ",
    "sku": "35000157",
    "name": "Thịt bò úc đông lạnh cắt",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0015,
    "substitute": "",
    "note": "Món xào & canh súp"
  },
  {
    "stt": 19,
    "group": "THỊT HEO & GÀ",
    "sku": "35002972",
    "name": "Ba chỉ heo cắt Chuẩn",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0095,
    "substitute": "",
    "note": "Thay thế ba chỉ lát 3.5cm"
  },
  {
    "stt": 20,
    "group": "THỊT HEO & GÀ",
    "sku": "35001994",
    "name": "Ba chỉ heo cắt lát 3.5cm - thịt lạnh",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0215,
    "substitute": "35002972 (Ba chỉ heo cắt Chuẩn) / 10005670 (Ba chỉ tươi ko da) / 10005856 (Nạc đầu giòn)",
    "note": "Samgyeopsal dày bản (Có 3 mã thay thế)"
  },
  {
    "stt": 21,
    "group": "THỊT HEO & GÀ",
    "sku": "10005670",
    "name": "Ba chỉ heo tươi không da Chuẩn",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0061,
    "substitute": "",
    "note": "Thay thế ba chỉ lát 3.5cm"
  },
  {
    "stt": 22,
    "group": "THỊT HEO & GÀ",
    "sku": "35002184",
    "name": "Cuộn đùi heo Hàn Quốc SBU",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0051,
    "substitute": "",
    "note": "Sơ chế cuộn thái mỏng"
  },
  {
    "stt": 23,
    "group": "THỊT HEO & GÀ",
    "sku": "10001139",
    "name": "Má heo đông lạnh",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.03,
    "substitute": "",
    "note": "Má heo nướng giòn sần sật (30g/khách)"
  },
  {
    "stt": 24,
    "group": "THỊT HEO & GÀ",
    "sku": "35002967",
    "name": "Nạc vai heo ướp xốt Galbi",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.008,
    "substitute": "",
    "note": "Ướp sốt nướng"
  },
  {
    "stt": 25,
    "group": "THỊT HEO & GÀ",
    "sku": "10005856",
    "name": "Nạc đầu giòn heo tươi - Chuẩn",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0035,
    "substitute": "",
    "note": "Nạc giòn heo nướng"
  },
  {
    "stt": 26,
    "group": "THỊT HEO & GÀ",
    "sku": "35000209-H",
    "name": "Sườn heo cắt dọc SBU",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0016,
    "substitute": "",
    "note": "Sườn nướng tảng"
  },
  {
    "stt": 27,
    "group": "THỊT HEO & GÀ",
    "sku": "35000127",
    "name": "Sườn heo ướp sốt Gabil",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0071,
    "substitute": "",
    "note": "Sườn heo nướng Galbi"
  },
  {
    "stt": 28,
    "group": "THỊT HEO & GÀ",
    "sku": "35002614",
    "name": "Thịt gà ướp xốt Chuẩn",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0055,
    "substitute": "",
    "note": "Gà nướng sốt"
  },
  {
    "stt": 29,
    "group": "THỊT HEO & GÀ",
    "sku": "35002413",
    "name": "Thịt heo ướp xốt xào cay",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0006,
    "substitute": "",
    "note": "Món xào cay kiểu Hàn"
  },
  {
    "stt": 30,
    "group": "THỊT HEO & GÀ",
    "sku": "10001197",
    "name": "Thịt nạc dăm (cổ heo) đông lạnh Brasil",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0085,
    "substitute": "",
    "note": "Nạc dăm nướng"
  },
  {
    "stt": 31,
    "group": "THỊT HEO & GÀ",
    "sku": "10001245",
    "name": "Xúc xích tiêu 500gr/gói",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0029,
    "substitute": "10001241 (Xúc xích nấm xông khói)",
    "note": "Có mã thay thế"
  },
  {
    "stt": 32,
    "group": "HẢI SẢN",
    "sku": "10007108",
    "name": "Bạch tuộc ĐL 3 con/kg",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0101,
    "substitute": "",
    "note": "Bạch tuộc nướng sốt cay (10.1g/khách)"
  },
  {
    "stt": 33,
    "group": "HẢI SẢN",
    "sku": "10005717",
    "name": "Mực Ống ĐL Làm Sạch 6-10 Con/Kg (FGC)",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0042,
    "substitute": "",
    "note": "Dùng đổ bánh xèo & nấu tok"
  },
  {
    "stt": 34,
    "group": "HẢI SẢN",
    "sku": "10001114",
    "name": "Rảo cá ngừ",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.002,
    "substitute": "",
    "note": "Làm salad cá ngừ"
  },
  {
    "stt": 35,
    "group": "HẢI SẢN",
    "sku": "10001242",
    "name": "Thanh cua ĐL 500gr/gói",
    "type": "Prep",
    "uom": "PAK",
    "rate_per_pax": 0.0026,
    "substitute": "",
    "note": "Khai vị & salad"
  },
  {
    "stt": 36,
    "group": "HẢI SẢN",
    "sku": "10005620",
    "name": "Tôm Sú ĐL 26-30 Con/Kg",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.004,
    "substitute": "",
    "note": "Tôm nướng buffet/ALC"
  },
  {
    "stt": 37,
    "group": "HẢI SẢN",
    "sku": "10000322",
    "name": "Tôm nõn hấp size 30-40",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0024,
    "substitute": "",
    "note": "Dùng đổ bánh xèo & nấu tok"
  },
  {
    "stt": 38,
    "group": "SỐT TẨM ƯỚP THỊT",
    "sku": "35000093",
    "name": "Sốt ướp tỏi Sumo",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.003,
    "substitute": "",
    "note": "Sốt ướp tỏi"
  },
  {
    "stt": 39,
    "group": "SỐT TẨM ƯỚP THỊT",
    "sku": "35002968",
    "name": "Xốt Bulgogi",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0126,
    "substitute": "",
    "note": "Sốt ướp Bulgogi"
  },
  {
    "stt": 40,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10000656",
    "name": "Bánh tok nấu (thái lát) 500g/gói",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0005,
    "substitute": "",
    "note": "Canh bánh tok"
  },
  {
    "stt": 41,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10000020",
    "name": "Bánh tok xào",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0079,
    "substitute": "",
    "note": "Tokbokki phô mai cay"
  },
  {
    "stt": 42,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10000099",
    "name": "Bột bánh xèo Ottogi 500gr/gói",
    "type": "Prep",
    "uom": "PAK",
    "rate_per_pax": 0.008,
    "substitute": "",
    "note": "Bánh xèo hải sản Hàn Quốc"
  },
  {
    "stt": 43,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10003296",
    "name": "Chả cá Sajo Daerim 1kg/gói",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0017,
    "substitute": "",
    "note": "Nấu tokbokki & lẩu"
  },
  {
    "stt": 44,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10000124",
    "name": "Gạo nhật (kome)",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0338,
    "substitute": "",
    "note": "Nấu cơm trắng & cơm trộn (33.8g/khách)"
  },
  {
    "stt": 45,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "35002873",
    "name": "Lòng bò xào kim chi",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0007,
    "substitute": "",
    "note": "Món nhắm đặc biệt"
  },
  {
    "stt": 46,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10004285",
    "name": "Mandu nhân thịt 1.5kg/pak",
    "type": "Prep",
    "uom": "PAK",
    "rate_per_pax": 0.008,
    "substitute": "",
    "note": "Món khai vị buffet"
  },
  {
    "stt": 47,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10005030",
    "name": "Miến DANGMMYEON 13 kgs/thùng",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0007,
    "substitute": "",
    "note": "Miến trộn Japchae"
  },
  {
    "stt": 48,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "35000101",
    "name": "Mỳ Udon",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.002,
    "substitute": "",
    "note": "Lẩu & mỳ xào"
  },
  {
    "stt": 49,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10000670",
    "name": "Mỳ lẩu Jumbo Konero 100g/Gói",
    "type": "Tồn NVL",
    "uom": "PAK",
    "rate_per_pax": 0.061,
    "substitute": "",
    "note": "Mỳ ăn kèm lẩu buffet"
  },
  {
    "stt": 50,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10003344",
    "name": "Mỳ đen tươi hàn quốc (ko gia vị) 2kg",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0024,
    "substitute": "",
    "note": "Mỳ tương đen Jajangmyeon"
  },
  {
    "stt": 51,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "35000091",
    "name": "Nước mỳ lạnh 350g/pak",
    "type": "Tồn NVL",
    "uom": "PAK",
    "rate_per_pax": 0.005,
    "substitute": "",
    "note": "Mỳ lạnh Naengmyeon"
  },
  {
    "stt": 52,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10011828",
    "name": "Phô mai bào mozzarella 1kg dairy delight",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0132,
    "substitute": "",
    "note": "Bắp nướng phô mai & tokbokki kéo sợi (13.2g/khách)"
  },
  {
    "stt": 53,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "35002777",
    "name": "Sườn bò ninh 0.75kg/pak",
    "type": "Tồn NVL",
    "uom": "PAK",
    "rate_per_pax": 0.0057,
    "substitute": "",
    "note": "Canh sườn bò hoàng gia"
  },
  {
    "stt": 54,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10001236",
    "name": "Trứng gà tươi",
    "type": "Prep",
    "uom": "QUA",
    "rate_per_pax": 0.4634,
    "substitute": "",
    "note": "Cơm trộn, bánh xèo, panchan"
  },
  {
    "stt": 55,
    "group": "TINH BỘT & MÓN NÓNG",
    "sku": "10001246",
    "name": "Đậu hũ lụa (vị nguyên)",
    "type": "Tồn NVL",
    "uom": "BOX",
    "rate_per_pax": 0.0122,
    "substitute": "",
    "note": "Canh kim chi & lẩu"
  },
  {
    "stt": 56,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "10005213",
    "name": "Bột hạt cây tía tô Hàn Quốc 1kg/ gói",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "Gia vị truyền thống Hàn"
  },
  {
    "stt": 57,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "35002372",
    "name": "Cốt lẩu kim chi",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0244,
    "substitute": "",
    "note": "Nước lẩu kim chi buffet"
  },
  {
    "stt": 58,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "10003870",
    "name": "Dầu mè Meizan 250ml/Chai",
    "type": "Tồn NVL",
    "uom": "BOT",
    "rate_per_pax": 0.0122,
    "substitute": "",
    "note": "Tẩm ướp thịt nướng"
  },
  {
    "stt": 59,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "16000031",
    "name": "Dầu ăn Cái Lân/ FREDA 18kg",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0086,
    "substitute": "",
    "note": "Chiên xào & làm bánh"
  },
  {
    "stt": 60,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "10008056",
    "name": "Giấm táo Daesang 900ml/Chai",
    "type": "Prep",
    "uom": "BOT",
    "rate_per_pax": 0.005,
    "substitute": "",
    "note": "Pha nước sốt"
  },
  {
    "stt": 61,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "16000242",
    "name": "Hạt tiêu đen 200g/ Gói",
    "type": "Tồn NVL",
    "uom": "PAK",
    "rate_per_pax": 0.0009,
    "substitute": "",
    "note": "Ướp thịt & nấu sốt"
  },
  {
    "stt": 62,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "16000159",
    "name": "Muối tinh nhỏ",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0016,
    "substitute": "",
    "note": "Gia vị mộc & sơ chế"
  },
  {
    "stt": 63,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "35000023",
    "name": "Nước cốt lẩu Bulgogi",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0122,
    "substitute": "",
    "note": "Nước lẩu ngọt Hàn Quốc"
  },
  {
    "stt": 64,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "35001727",
    "name": "Nước dùng hoa quả",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0122,
    "substitute": "",
    "note": "Cốt nước dùng ngọt tự nhiên"
  },
  {
    "stt": 65,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "35001719",
    "name": "Nước lẩu Kabithang 2kg",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.061,
    "substitute": "",
    "note": "Nước lẩu sườn bò"
  },
  {
    "stt": 66,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "16000402",
    "name": "Nước sốt Mirin 18L/thùng",
    "type": "Prep",
    "uom": "L",
    "rate_per_pax": 0.0012,
    "substitute": "",
    "note": "Rượu gia vị Mirin khử tanh & tạo bóng"
  },
  {
    "stt": 67,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "35000042",
    "name": "Sốt cơm trộn",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0022,
    "substitute": "",
    "note": "Sốt tương ớt trộn Bibimbap"
  },
  {
    "stt": 68,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "35000051",
    "name": "Sốt xào Tokbokki K-BBQ",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0041,
    "substitute": "",
    "note": "Nước sốt bánh gạo cay"
  },
  {
    "stt": 69,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "10003975",
    "name": "Tương cà Ottogi 500g",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0016,
    "substitute": "",
    "note": "Nấu sốt & chấm"
  },
  {
    "stt": 70,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "16000040",
    "name": "Tương đậu vàng (Hàn Quốc) 14kg/thùng",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0016,
    "substitute": "",
    "note": "Nấu canh súp tương Doenjang"
  },
  {
    "stt": 71,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "16000152",
    "name": "Xì dầu Mongo HQ 13L/ Thùng",
    "type": "Prep",
    "uom": "L",
    "rate_per_pax": 0.0004,
    "substitute": "",
    "note": "Nước tương nguyên bản Hàn Quốc"
  },
  {
    "stt": 72,
    "group": "GIA VỊ & CỐT LẨU",
    "sku": "16000090",
    "name": "Đường trắng",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0122,
    "substitute": "",
    "note": "Nấu sốt & nước đường"
  },
  {
    "stt": 73,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000737",
    "name": "Bắp cải >= 400gram/cây",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0109,
    "substitute": "",
    "note": "Salad & rau xào"
  },
  {
    "stt": 74,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000739",
    "name": "Bắp cải tím",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0044,
    "substitute": "",
    "note": "Salad bắp cải tím"
  },
  {
    "stt": 75,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000726",
    "name": "Cà rốt 200 - 400gr/củ",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0173,
    "substitute": "",
    "note": "Salad & panchan"
  },
  {
    "stt": 76,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000807",
    "name": "Cải ngọt, làm sạch, cắt gốc",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0048,
    "substitute": "",
    "note": "Rau ăn lẩu"
  },
  {
    "stt": 77,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000717",
    "name": "Cải thảo >= 800gram/cây",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0126,
    "substitute": "",
    "note": "Rau lẩu & xào"
  },
  {
    "stt": 78,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000824",
    "name": "Dưa chuột bao tử Đà Lạt",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0394,
    "substitute": "",
    "note": "Panchan & ăn kèm thịt"
  },
  {
    "stt": 79,
    "group": "RAU-CỦ-NẤM",
    "sku": "16000310",
    "name": "Hành lá nguyên cây cắt gốc",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0051,
    "substitute": "",
    "note": "Salad hành & gia vị"
  },
  {
    "stt": 80,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000757",
    "name": "Hành paro dài <= 40cm",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0135,
    "substitute": "",
    "note": "Nấu nước dùng & ướp"
  },
  {
    "stt": 81,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000732",
    "name": "Hành tây 150gr up",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0096,
    "substitute": "",
    "note": "Nướng kèm & nấu sốt"
  },
  {
    "stt": 82,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000845",
    "name": "Lá nhíp (Lá mè Hàn Quốc)",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0143,
    "substitute": "",
    "note": "Rau cuốn thịt nướng (Cảnh báo đỏ 1.1kg)"
  },
  {
    "stt": 83,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000438",
    "name": "Ngô ngọt nguyên hạt Thái Lan 425g",
    "type": "Prep",
    "uom": "BOX",
    "rate_per_pax": 0.0061,
    "substitute": "",
    "note": "Salad ngô & phô mai nướng"
  },
  {
    "stt": 84,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000687",
    "name": "Nấm Tràm trắng (kim châm)",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0043,
    "substitute": "",
    "note": "Bò cuộn nấm & nướng"
  },
  {
    "stt": 85,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000680",
    "name": "Nấm tiên (đùi gà)",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0215,
    "substitute": "",
    "note": "Nấm nướng kèm thịt"
  },
  {
    "stt": 86,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000686",
    "name": "Nấm vị cua nâu (linh chi nâu)",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.002,
    "substitute": "",
    "note": "Nấm nướng & lẩu"
  },
  {
    "stt": 87,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000249",
    "name": "Quả Lê >= 200g/quả",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.005,
    "substitute": "",
    "note": "Nấu sốt Galbi & salad"
  },
  {
    "stt": 88,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000232",
    "name": "Táo đường >= 200gram/quả",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.008,
    "substitute": "",
    "note": "Nấu sốt & salad"
  },
  {
    "stt": 89,
    "group": "RAU-CỦ-NẤM",
    "sku": "16000094",
    "name": "Tỏi bóc vỏ - garlic",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0052,
    "substitute": "",
    "note": "Tỏi nướng & xay sốt"
  },
  {
    "stt": 90,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000764",
    "name": "Xà lách trắng cuộn",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0079,
    "substitute": "",
    "note": "Cuốn thịt nướng"
  },
  {
    "stt": 91,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000730",
    "name": "Xà lách xoăn (Lola xanh)",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0043,
    "substitute": "",
    "note": "Cuốn thịt nướng"
  },
  {
    "stt": 92,
    "group": "RAU-CỦ-NẤM",
    "sku": "16000312",
    "name": "Ớt kim đỏ cay",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0002,
    "substitute": "",
    "note": "Gia vị chấm cay"
  },
  {
    "stt": 93,
    "group": "RAU-CỦ-NẤM",
    "sku": "10000798",
    "name": "Ớt sừng xanh dài 10-12cm",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0026,
    "substitute": "10000733 (Ớt chuông xanh) / 10000728 (Ớt đỏ Nhật)",
    "note": "Ăn kèm thịt nướng (Có 2 mã thay thế)"
  },
  {
    "stt": 94,
    "group": "PANCHAN & SALAD",
    "sku": "35003031",
    "name": "Củ đậu cắt sẵn salad",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0141,
    "substitute": "",
    "note": "Salad hoa quả"
  },
  {
    "stt": 95,
    "group": "PANCHAN & SALAD",
    "sku": "10009804",
    "name": "Kim Chi Cải Thảo Nhập Khẩu",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.122,
    "substitute": "",
    "note": "Panchan chủ lực (122g/khách)"
  },
  {
    "stt": 96,
    "group": "PANCHAN & SALAD",
    "sku": "10007262",
    "name": "Lá kim vụn ăn liền Garimi 400g",
    "type": "Prep",
    "uom": "PAK",
    "rate_per_pax": 0.0007,
    "substitute": "",
    "note": "Cơm trộn & cơm nắm"
  },
  {
    "stt": 97,
    "group": "PANCHAN & SALAD",
    "sku": "35003030",
    "name": "Lê cắt sẵn salad",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0144,
    "substitute": "",
    "note": "Salad hoa quả"
  },
  {
    "stt": 98,
    "group": "PANCHAN & SALAD",
    "sku": "10011470",
    "name": "Panchan ớt ngâm tương",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0122,
    "substitute": "",
    "note": "Panchan kèm thịt"
  },
  {
    "stt": 99,
    "group": "PANCHAN & SALAD",
    "sku": "35003032",
    "name": "Táo cắt sẵn salad",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0155,
    "substitute": "",
    "note": "Salad hoa quả"
  },
  {
    "stt": 100,
    "group": "PANCHAN & SALAD",
    "sku": "10003847",
    "name": "Vừng vàng rang chín 1kg/gói",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0015,
    "substitute": "",
    "note": "Rắc sốt & cơm trộn"
  },
  {
    "stt": 101,
    "group": "SỐT CHẤM & SALAD",
    "sku": "10000197",
    "name": "Sốt Coleslaw 1kg/gói",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0122,
    "substitute": "",
    "note": "Trộn salad bắp cải"
  },
  {
    "stt": 102,
    "group": "SỐT CHẤM & SALAD",
    "sku": "35000209",
    "name": "Sốt Salad H1",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0014,
    "substitute": "",
    "note": "Sốt salad hoa quả"
  },
  {
    "stt": 103,
    "group": "SỐT CHẤM & SALAD",
    "sku": "35000062",
    "name": "Sốt Salad cá ngừ K-BBQ",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0024,
    "substitute": "",
    "note": "Sốt trộn salad"
  },
  {
    "stt": 104,
    "group": "SỐT CHẤM & SALAD",
    "sku": "35000240",
    "name": "Sốt Salad mè đen",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0041,
    "substitute": "",
    "note": "Sốt mè đen"
  },
  {
    "stt": 105,
    "group": "SỐT CHẤM & SALAD",
    "sku": "35002970",
    "name": "Sốt chấm Jeju",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0122,
    "substitute": "",
    "note": "Sốt chấm hải sản & thịt"
  },
  {
    "stt": 106,
    "group": "SỐT CHẤM & SALAD",
    "sku": "35000076",
    "name": "Sốt chấm thịt K-BBQ 2kg/gói",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.015,
    "substitute": "",
    "note": "Sốt đóng túi từ Bếp TT"
  },
  {
    "stt": 107,
    "group": "SỐT CHẤM & SALAD",
    "sku": "35002048",
    "name": "Sốt chấm thịt đặc biệt",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0488,
    "substitute": "",
    "note": "Nước chấm thịt nướng chính (48.8g/khách)"
  },
  {
    "stt": 108,
    "group": "SỐT CHẤM & SALAD",
    "sku": "35001984",
    "name": "Sốt ngâm ke nhíp DL",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.0122,
    "substitute": "",
    "note": "Ngâm lá mè"
  },
  {
    "stt": 109,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-14",
    "name": "Bia Heineken Original (Ken xanh 330ml)",
    "type": "Prep",
    "uom": "LON",
    "rate_per_pax": 0.16,
    "substitute": "Bia Heineken Silver",
    "note": "Thùng 24 lon • Min SS: 15 thùng • Ướp lạnh 2-4°C"
  },
  {
    "stt": 110,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-15",
    "name": "Bia Heineken Silver (Ken bạc 330ml)",
    "type": "Prep",
    "uom": "LON",
    "rate_per_pax": 0.2,
    "substitute": "Bia Heineken Original",
    "note": "Thùng 24 lon • Min SS: 20 thùng • Ướp lạnh 2-4°C"
  },
  {
    "stt": 111,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-13",
    "name": "Bia Tiger Bạc (Crystal Cold 330ml)",
    "type": "Prep",
    "uom": "LON",
    "rate_per_pax": 0.65,
    "substitute": "Bia Tiger Xanh / Heineken",
    "note": "Ướp lạnh tủ mát Quầy Bar từ ca sáng"
  },
  {
    "stt": 112,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-12",
    "name": "Bia Tiger Xanh (Tiger Nâu 330ml)",
    "type": "Prep",
    "uom": "LON",
    "rate_per_pax": 0.18,
    "substitute": "Bia Tiger Bạc",
    "note": "Thùng 24 lon • Min SS: 15 thùng • Ướp lạnh 2-4°C"
  },
  {
    "stt": 113,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-01",
    "name": "Coca-Cola Original (Đỏ 320ml)",
    "type": "Prep",
    "uom": "LON",
    "rate_per_pax": 0.24,
    "substitute": "Coca-Cola Zero Sugar",
    "note": "Thùng 24 lon • Min SS: 10 thùng • Ướp lạnh tủ mát Bar"
  },
  {
    "stt": 114,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-02",
    "name": "Coca-Cola Zero Sugar (Đen 320ml)",
    "type": "Prep",
    "uom": "LON",
    "rate_per_pax": 0.1,
    "substitute": "Coca-Cola Original",
    "note": "Thùng 24 lon • Min SS: 5 thùng • Ướp lạnh tủ mát Bar"
  },
  {
    "stt": 115,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-04",
    "name": "Fanta vị cam (320ml)",
    "type": "Prep",
    "uom": "LON",
    "rate_per_pax": 0.08,
    "substitute": "",
    "note": "Thùng 24 lon • Min SS: 5 thùng • Ướp lạnh tủ mát Bar"
  },
  {
    "stt": 116,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-09",
    "name": "Nước gạo rang Hàn Quốc (500ml)",
    "type": "Prep",
    "uom": "CHAI",
    "rate_per_pax": 0.09,
    "substitute": "",
    "note": "Thùng 20 chai • Min SS: 5 thùng • Đặc trưng K-BBQ"
  },
  {
    "stt": 117,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-11",
    "name": "Nước suối Dasani (500ml)",
    "type": "Prep",
    "uom": "CHAI",
    "rate_per_pax": 0.18,
    "substitute": "",
    "note": "Thùng 24 chai • Min SS: 10 thùng • Quầy Bar"
  },
  {
    "stt": 118,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-18",
    "name": "Rượu Soju HIM truyền thống (360ml)",
    "type": "Prep",
    "uom": "CHAI",
    "rate_per_pax": 0.09,
    "substitute": "Rượu Soju HIM trái cây",
    "note": "Thùng 20 chai • Min SS: 10 thùng • Ướp lạnh 4°C"
  },
  {
    "stt": 119,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-17",
    "name": "Rượu Soju HIM trái cây (360ml)",
    "type": "Prep",
    "uom": "CHAI",
    "rate_per_pax": 0.14,
    "substitute": "Rượu Soju truyền thống",
    "note": "Ướp lạnh 4°C tại Quầy Bar"
  },
  {
    "stt": 120,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-16",
    "name": "Rượu gạo Kook Soon Dang Makkoli (750ml)",
    "type": "Prep",
    "uom": "CHAI",
    "rate_per_pax": 0.04,
    "substitute": "Rượu Soju HIM",
    "note": "Thùng 12 chai • Min SS: 6 thùng • Lắc nhẹ trước khi rót"
  },
  {
    "stt": 121,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-03",
    "name": "Sprite chanh (320ml)",
    "type": "Prep",
    "uom": "LON",
    "rate_per_pax": 0.12,
    "substitute": "Sprite tươi rót máy",
    "note": "Thùng 24 lon • Min SS: 8 thùng • Ướp lạnh tủ mát Bar"
  },
  {
    "stt": 122,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-10",
    "name": "Trà Kombucha Azzana các vị (300ml)",
    "type": "Prep",
    "uom": "CHAI",
    "rate_per_pax": 0.05,
    "substitute": "",
    "note": "Thùng 24 chai • Min SS: 4 thùng • Lên men tốt tiêu hóa"
  },
  {
    "stt": 123,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-08",
    "name": "Trà bí đao la hán quả (320ml)",
    "type": "Prep",
    "uom": "LON",
    "rate_per_pax": 0.08,
    "substitute": "Trà chanh Fuze Tea",
    "note": "Thùng 24 lon • Min SS: 5 thùng • Quầy Bar"
  },
  {
    "stt": 124,
    "group": "ĐỒ UỐNG LON & CHAI",
    "sku": "DU-07",
    "name": "Trà chanh với sả Fuze Tea (450ml)",
    "type": "Prep",
    "uom": "CHAI",
    "rate_per_pax": 0.08,
    "substitute": "Trà bí đao la hán quả",
    "note": "Thùng 24 chai • Min SS: 5 thùng • Quầy Bar"
  },
  {
    "stt": 125,
    "group": "ĐỒ UỐNG & PHA CHẾ",
    "sku": "10000707",
    "name": "Coke BiB 20L",
    "type": "Tồn NVL",
    "uom": "L",
    "rate_per_pax": 0.0062,
    "substitute": "",
    "note": "Siro máy rót tươi"
  },
  {
    "stt": 126,
    "group": "ĐỒ UỐNG & PHA CHẾ",
    "sku": "10000493",
    "name": "Monin Green Apple Syrup 700ml",
    "type": "Prep",
    "uom": "BOT",
    "rate_per_pax": 0.0007,
    "substitute": "",
    "note": "Pha chế soda & mocktail"
  },
  {
    "stt": 127,
    "group": "ĐỒ UỐNG & PHA CHẾ",
    "sku": "35000053",
    "name": "Nước cốt trà quế",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.015,
    "substitute": "",
    "note": "Trà quế tráng miệng truyền thống"
  },
  {
    "stt": 128,
    "group": "ĐỒ UỐNG & PHA CHẾ",
    "sku": "10006870",
    "name": "Puree chanh dây có hạt Wonderful 1.3kg",
    "type": "Prep",
    "uom": "BOT",
    "rate_per_pax": 0.0033,
    "substitute": "",
    "note": "Nước chanh leo tươi"
  },
  {
    "stt": 129,
    "group": "ĐỒ UỐNG & PHA CHẾ",
    "sku": "10006869",
    "name": "Puree dâu tây Wonderful 1.3kg/ Chai",
    "type": "Tồn NVL",
    "uom": "BOT",
    "rate_per_pax": 0.0017,
    "substitute": "",
    "note": "Nước gạo dâu"
  },
  {
    "stt": 130,
    "group": "ĐỒ UỐNG & PHA CHẾ",
    "sku": "10000708",
    "name": "Sprite BiB 10L",
    "type": "Tồn NVL",
    "uom": "L",
    "rate_per_pax": 0.0028,
    "substitute": "",
    "note": "Siro máy rót tươi"
  },
  {
    "stt": 131,
    "group": "ĐỒ UỐNG & PHA CHẾ",
    "sku": "10006744",
    "name": "Trà olong unitea 600g/ gói",
    "type": "Prep",
    "uom": "PAK",
    "rate_per_pax": 0.0007,
    "substitute": "",
    "note": "Ủ trà đầu ca"
  },
  {
    "stt": 132,
    "group": "TRÁI CÂY & TRÁNG MIỆNG",
    "sku": "10005926",
    "name": "Bánh sữa dừa 25g/cái",
    "type": "Prep",
    "uom": "PCS",
    "rate_per_pax": 0.0732,
    "substitute": "",
    "note": "Tráng miệng buffet"
  },
  {
    "stt": 133,
    "group": "TRÁI CÂY & TRÁNG MIỆNG",
    "sku": "10008923",
    "name": "Bột làm kem trà xanh cao cấp 1.4kg",
    "type": "Tồn NVL",
    "uom": "PAK",
    "rate_per_pax": 0.0066,
    "substitute": "",
    "note": "Máy làm kem tươi Matcha"
  },
  {
    "stt": 134,
    "group": "TRÁI CÂY & TRÁNG MIỆNG",
    "sku": "10006314",
    "name": "Bột làm kem vị sữa chua Cao Cấp- cao cấp 1.4kg",
    "type": "Tồn NVL",
    "uom": "PAK",
    "rate_per_pax": 0.0105,
    "substitute": "",
    "note": "Máy làm kem tươi sữa chua Cao Cấp"
  },
  {
    "stt": 135,
    "group": "TRÁI CÂY & TRÁNG MIỆNG",
    "sku": "10011842",
    "name": "Bột làm khúc bạch và Pannacotta vị sữa",
    "type": "Prep",
    "uom": "PAK",
    "rate_per_pax": 0.0034,
    "substitute": "",
    "note": "Chè tráng miệng"
  },
  {
    "stt": 136,
    "group": "TRÁI CÂY & TRÁNG MIỆNG",
    "sku": "10000237",
    "name": "Cam sành Sài Gòn 4-5 quả/kg",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0039,
    "substitute": "",
    "note": "Nước ép cam tươi"
  },
  {
    "stt": 137,
    "group": "TRÁI CÂY & TRÁNG MIỆNG",
    "sku": "10000239",
    "name": "Chanh xanh 15-25 quả/kg",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0055,
    "substitute": "",
    "note": "Pha nước sốt & nước chanh"
  },
  {
    "stt": 138,
    "group": "TRÁI CÂY & TRÁNG MIỆNG",
    "sku": "10000235",
    "name": "Dưa hấu ruột đỏ - Watermelon",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0312,
    "substitute": "",
    "note": "Tráng miệng & ép nước"
  },
  {
    "stt": 139,
    "group": "TRÁI CÂY & TRÁNG MIỆNG",
    "sku": "70000452",
    "name": "Kem Caramen Flan cake",
    "type": "Tồn NVL",
    "uom": "BOX",
    "rate_per_pax": 0.2561,
    "substitute": "",
    "note": "Tráng miệng buffet (25% khách dùng)"
  },
  {
    "stt": 140,
    "group": "TRÁI CÂY & TRÁNG MIỆNG",
    "sku": "10000426",
    "name": "Kem tươi",
    "type": "Tồn NVL",
    "uom": "L",
    "rate_per_pax": 0.0035,
    "substitute": "",
    "note": "Đồ uống béo & bánh"
  },
  {
    "stt": 141,
    "group": "NHIÊN LIỆU & CHẤT ĐỐT",
    "sku": "NL-03",
    "name": "Bình gas mini du lịch (Bếp lẩu)",
    "type": "Prep",
    "uom": "BÌNH",
    "rate_per_pax": 0.045,
    "substitute": "",
    "note": "0.2 bình/nồi lẩu • Thùng 28 bình"
  },
  {
    "stt": 142,
    "group": "NHIÊN LIỆU & CHẤT ĐỐT",
    "sku": "NL-02",
    "name": "Cồn thạch không khói (Mồi than)",
    "type": "Prep",
    "uom": "CỐC",
    "rate_per_pax": 0.42,
    "substitute": "",
    "note": "1.5 cốc/bàn • Thùng 60 cốc • Khu lò ủ than"
  },
  {
    "stt": 143,
    "group": "NHIÊN LIỆU & CHẤT ĐỐT",
    "sku": "NL-04",
    "name": "Súng khò gas công nghiệp",
    "type": "Tồn NVL",
    "uom": "CHIẾC",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "CCDC nhóm than tại khu lò ủ • Min SS: 2 chiếc"
  },
  {
    "stt": 144,
    "group": "NHIÊN LIỆU & CHẤT ĐỐT",
    "sku": "NL-01",
    "name": "Than mùn cưa ép không khói",
    "type": "Prep",
    "uom": "KG",
    "rate_per_pax": 0.125,
    "substitute": "",
    "note": "0.45 kg/bàn • Thùng carton 10kg • Khu lò ủ than"
  },
  {
    "stt": 145,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "DC-07",
    "name": "Bộ bát đĩa & Chén chấm Melamine",
    "type": "Tồn NVL",
    "uom": "BỘ",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "Bát, đĩa lót, chén chấm 3 ngăn • Min SS: 200 bộ"
  },
  {
    "stt": 146,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "BT-01",
    "name": "Dây cáp rút treo chụp hút khói bàn",
    "type": "Tồn NVL",
    "uom": "SỢI",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "Vật tư bảo trì chụp hút khói • Min SS: 10 sợi"
  },
  {
    "stt": 147,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "DC-03",
    "name": "Kéo cắt thịt nướng kiểu Hàn Quốc",
    "type": "Tồn NVL",
    "uom": "CHIẾC",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "1.5 chiếc/bàn • Trạm phục vụ sảnh"
  },
  {
    "stt": 148,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "DC-04",
    "name": "Kẹp gắp thịt nướng inox 24cm",
    "type": "Tồn NVL",
    "uom": "CHIẾC",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "2 chiếc/bàn (1 gắp sống, 1 gắp chín)"
  },
  {
    "stt": 149,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "DC-05",
    "name": "Kẹp nhấc vỉ nóng chuyên dụng",
    "type": "Tồn NVL",
    "uom": "CHIẾC",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "2 chiếc/nhân viên thay vỉ • Min SS: 15 chiếc"
  },
  {
    "stt": 150,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "DC-06",
    "name": "Thố đá giữ nhiệt Hàn Quốc (Dolsot)",
    "type": "Tồn NVL",
    "uom": "BỘ",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "Phục vụ Cơm trộn thố đá nóng • Min SS: 35 bộ"
  },
  {
    "stt": 151,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "BT-02",
    "name": "Tấm lưới nhôm lọc chắn mỡ chụp hút",
    "type": "Tồn NVL",
    "uom": "CHIẾC",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "Ngâm tẩy luân phiên • Min SS: 20 chiếc"
  },
  {
    "stt": 152,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "DC-02",
    "name": "Vỉ gang đúc có rãnh thoát mỡ",
    "type": "Tồn NVL",
    "uom": "CHIẾC",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "Chuyên nướng ba chỉ heo • Min SS: 30 chiếc"
  },
  {
    "stt": 153,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "DC-01",
    "name": "Vỉ nướng lưới inox đan 304 (29.5cm)",
    "type": "Tồn NVL",
    "uom": "CHIẾC",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "Xoay vòng 4 vỉ/bàn (120 vỉ/quán) • Khu ra vỉ"
  },
  {
    "stt": 154,
    "group": "CCDC BÀN NƯỚNG & SẢNH",
    "sku": "DC-08",
    "name": "Đũa dẹt kim loại & Thìa cán dài chuẩn Hàn",
    "type": "Tồn NVL",
    "uom": "BỘ",
    "rate_per_pax": 0.0,
    "substitute": "",
    "note": "Inox 304 • 2 bộ/chỗ ngồi • Min SS: 150 bộ"
  },
  {
    "stt": 155,
    "group": "BAO BÌ & TIÊU HAO",
    "sku": "BB-02",
    "name": "Cuộn tem nhãn in nhiệt mã vạch/FEFO",
    "type": "Tồn NVL",
    "uom": "CUỘN",
    "rate_per_pax": 0.002,
    "substitute": "",
    "note": "1000 tem/cuộn • Dán nhãn hạn dùng FEFO"
  },
  {
    "stt": 156,
    "group": "BAO BÌ & TIÊU HAO",
    "sku": "BB-06",
    "name": "Giấy lót bàn ăn K-BBQ (Placemat A3)",
    "type": "Prep",
    "uom": "TỜ",
    "rate_per_pax": 1.0,
    "substitute": "",
    "note": "1 tờ/khách • Giấy Kraft hướng dẫn nướng"
  },
  {
    "stt": 157,
    "group": "BAO BÌ & TIÊU HAO",
    "sku": "BB-04",
    "name": "Khăn giấy lụa rút để bàn (Gói)",
    "type": "Prep",
    "uom": "GÓI",
    "rate_per_pax": 0.25,
    "substitute": "",
    "note": "1 gói/bàn/lượt • Thùng 30 gói • Trạm sảnh"
  },
  {
    "stt": 158,
    "group": "BAO BÌ & TIÊU HAO",
    "sku": "BB-03",
    "name": "Màng bọc thực phẩm co giãn PE 45cm",
    "type": "Prep",
    "uom": "CUỘN",
    "rate_per_pax": 0.005,
    "substitute": "",
    "note": "Bọc khay trữ thịt & panchan trong ca"
  },
  {
    "stt": 159,
    "group": "BAO BÌ & TIÊU HAO",
    "sku": "BB-01",
    "name": "Túi hút chân không PA/PE cấp đông",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.004,
    "substitute": "",
    "note": "Chia phần bảo quản thịt sơ chế • Min SS: 50 kg"
  },
  {
    "stt": 160,
    "group": "BAO BÌ & TIÊU HAO",
    "sku": "BB-05",
    "name": "Tạp dề vải không dệt dùng 1 lần",
    "type": "Prep",
    "uom": "CHIẾC",
    "rate_per_pax": 0.5,
    "substitute": "",
    "note": "0.5 chiếc/khách ăn nướng • Trạm sảnh"
  },
  {
    "stt": 161,
    "group": "HÓA CHẤT & VỆ SINH",
    "sku": "HC-06",
    "name": "Cồn y tế sát khuẩn 70 độ",
    "type": "Prep",
    "uom": "L",
    "rate_per_pax": 0.003,
    "substitute": "",
    "note": "Can 5L / bình xịt 500ml • Vệ sinh bàn & bếp"
  },
  {
    "stt": 162,
    "group": "HÓA CHẤT & VỆ SINH",
    "sku": "HC-01",
    "name": "Dung dịch ngâm tẩy vỉ nướng mỡ cháy",
    "type": "Prep",
    "uom": "L",
    "rate_per_pax": 0.008,
    "substitute": "",
    "note": "0.5 Lít/100 vỉ ngâm tẩy • Can 20L • Khu rửa vỉ"
  },
  {
    "stt": 163,
    "group": "HÓA CHẤT & VỆ SINH",
    "sku": "HC-05",
    "name": "Men vi sinh bóc tách bẫy mỡ (Grease Trap)",
    "type": "Tồn NVL",
    "uom": "KG",
    "rate_per_pax": 0.0005,
    "substitute": "",
    "note": "100g/bể mỡ/tuần • Khu xử lý nước thải bếp"
  },
  {
    "stt": 164,
    "group": "HÓA CHẤT & VỆ SINH",
    "sku": "HC-02",
    "name": "Nước lau sàn sinh học bóc tách dầu mỡ",
    "type": "Prep",
    "uom": "L",
    "rate_per_pax": 0.006,
    "substitute": "",
    "note": "1 Lít/ngày/150m2 • Tỷ lệ pha 1:50 • Tạp vụ"
  },
  {
    "stt": 165,
    "group": "HÓA CHẤT & VỆ SINH",
    "sku": "HC-03",
    "name": "Nước rửa máy rửa bát tự động (Detergent)",
    "type": "Prep",
    "uom": "L",
    "rate_per_pax": 0.005,
    "substitute": "",
    "note": "Can 20L • Bơm tự động máy rửa bát"
  },
  {
    "stt": 166,
    "group": "HÓA CHẤT & VỆ SINH",
    "sku": "HC-04",
    "name": "Nước trợ xả làm khô bóng (Rinse Aid)",
    "type": "Prep",
    "uom": "L",
    "rate_per_pax": 0.0025,
    "substitute": "",
    "note": "Can 20L • Tráng sấy khô nhanh chén đĩa"
  }
];

// 1. CẤU HÌNH PHÂN QUYỀN VÀ TÀI KHOẢN 7 KHU VỰC NHÀ HÀNG (KHÔNG CHỒNG CHÉO)
const STATIONS_CONFIG = {
    'STATION_MEAT': {
        code: 'STATION_MEAT',
        title: '🥩 Bếp Thịt & Hải Sản',
        defaultStaff: 'Trần Văn Hùng (Trưởng ca Bếp Thịt)',
        user: 'bepthit',
        pass: '123456',
        allowedGroups: ['THỊT BÒ SƠ CHẾ', 'THỊT HEO & GÀ', 'HẢI SẢN', 'SỐT TẨM ƯỚP THỊT']
    },
    'STATION_HOT': {
        code: 'STATION_HOT',
        title: '🍲 Bếp Nóng & Lẩu',
        defaultStaff: 'Lê Thị Mai (Trưởng ca Bếp Nóng)',
        user: 'bepnong',
        pass: '123456',
        allowedGroups: ['TINH BỘT & MÓN NÓNG', 'GIA VỊ & CỐT LẨU']
    },
    'STATION_COLD': {
        code: 'STATION_COLD',
        title: '🥗 Bếp Lạnh & Panchan',
        defaultStaff: 'Phạm Quốc Anh (Trưởng ca Bếp Lạnh)',
        user: 'beplanh',
        pass: '123456',
        allowedGroups: ['RAU-CỦ-NẤM', 'PANCHAN & SALAD', 'SỐT CHẤM & SALAD']
    },
    'STATION_BAR': {
        code: 'STATION_BAR',
        title: '🍹 Quầy Bar & Tráng Miệng',
        defaultStaff: 'Vũ Hoàng Yến (Trưởng Bar)',
        user: 'quaybar',
        pass: '123456',
        allowedGroups: ['ĐỒ UỐNG LON & CHAI', 'ĐỒ UỐNG & PHA CHẾ', 'TRÁI CÂY & TRÁNG MIỆNG']
    },
    'STATION_FLOOR': {
        code: 'STATION_FLOOR',
        title: '🔥 Khu Than, Vỉ & Phục Vụ Sảnh',
        defaultStaff: 'Nguyễn Minh Đức (Giám sát Sảnh & Than)',
        user: 'khuthan',
        pass: '123456',
        allowedGroups: ['NHIÊN LIỆU & CHẤT ĐỐT', 'CCDC BÀN NƯỚNG & SẢNH', 'BAO BÌ & TIÊU HAO']
    },
    'STATION_STEWARD': {
        code: 'STATION_STEWARD',
        title: '🧼 Khu Rửa Bát & Vệ Sinh',
        defaultStaff: 'Đỗ Thị Lan (Tổ trưởng Tạp vụ & Rửa vỉ)',
        user: 'tapvu',
        pass: '123456',
        allowedGroups: ['HÓA CHẤT & VỆ SINH']
    },
    'STATION_CHEF': {
        code: 'STATION_CHEF',
        title: '👨‍🍳 Tổng Bếp Trưởng & Quản Lý',
        defaultStaff: 'Chef Park Jin-woo (Tổng Bếp Trưởng)',
        user: 'beptruong',
        pass: 'admin123',
        allowedGroups: 'ALL'
    }
};

// 2. LỊCH LỄ TẾT VIỆT NAM VÀ HỆ SỐ PHỤ TẢI
const HOLIDAYS = {
    '01-01': { name: 'Tết Dương Lịch', mult: 2.1, alcohol: 1.6 },
    '02-14': { name: 'Valentine (14/2)', mult: 1.8, alcohol: 1.4 },
    '03-08': { name: 'Quốc Tế Phụ Nữ (8/3)', mult: 1.9, alcohol: 1.3 },
    '04-30': { name: 'Giải Phóng Miền Nam (30/4)', mult: 2.2, alcohol: 1.7 },
    '05-01': { name: 'Quốc Tế Lao Động (1/5)', mult: 2.2, alcohol: 1.7 },
    '09-02': { name: 'Quốc Khánh (2/9)', mult: 2.2, alcohol: 1.7 },
    '10-20': { name: 'Phụ Nữ Việt Nam (20/10)', mult: 2.0, alcohol: 1.5 },
    '12-24': { name: 'Đêm Giáng Sinh (24/12)', mult: 2.1, alcohol: 1.6 },
    '12-25': { name: 'Ngày Giáng Sinh (25/12)', mult: 1.8, alcohol: 1.4 },
    '12-31': { name: 'Đêm Giao Thừa (31/12)', mult: 2.4, alcohol: 2.0 }
};

// 3. DANH MỤC CHI NHÁNH & PHIẾU VAY MƯỢN NỘI BỘ MẶC ĐỊNH (IST)
const OUTLETS_META = [
    { code: 'CN1', label: 'CN1 (Quận 1)', fullName: 'CN1 (Quận 1 / Trung tâm)' },
    { code: 'CN2', label: 'CN2 (Cầu Giấy)', fullName: 'CN2 (Cầu Giấy / Phố ẩm thực)' },
    { code: 'CN3', label: 'CN3 (Đống Đa)', fullName: 'CN3 (Đống Đa / Văn phòng)' },
    { code: 'CN4', label: 'CN4 (Hà Đông)', fullName: 'CN4 (Hà Đông / Dân cư)' }
];

const DEFAULT_IST_LIST = [
    {
        id: 'IST-20261028-001',
        time: '19:35',
        lenderCode: 'CN1',
        lender: 'CN1 (Quận 1 / Trung tâm)',
        borrowerCode: 'CN2',
        borrower: 'CN2 (Cầu Giấy / Phố ẩm thực)',
        sku: 'NVL-BO-01',
        item: 'Ba chỉ bò Mỹ cuộn nướng',
        qtyNum: 15,
        uom: 'kg',
        qty: '15 kg (3 túi)',
        urgency: 'red',
        urgencyText: '🔴 Khẩn Cấp',
        reason: 'Khách đoàn 60 người phát sinh ngoài dự kiến, Khu C full bàn',
        statusCode: 'COMPLETED',
        status: 'Đã nhận đủ hàng & Cấn trừ EOD',
        staff: 'Chef Park Jin-woo (Tổng Bếp Trưởng)'
    },
    {
        id: 'IST-20261028-002',
        time: '20:10',
        lenderCode: 'CN3',
        lender: 'CN3 (Đống Đa / Văn phòng)',
        borrowerCode: 'CN4',
        borrower: 'CN4 (Hà Đông / Dân cư)',
        sku: 'NL-01',
        item: 'Than mùn cưa ép không khói',
        qtyNum: 30,
        uom: 'kg',
        qty: '30 kg (3 thùng)',
        urgency: 'yellow',
        urgencyText: '🟡 Cảnh Báo',
        reason: 'Cháy than cục bộ do 1 lò ủ than bị hỏng',
        statusCode: 'COMPLETED',
        status: 'Đã nhận đủ hàng & Cấn trừ EOD',
        staff: 'Trần Văn Hùng (Trưởng ca Bếp Thịt)'
    }
];

// STATE CỦA HỆ THỐNG
let currentStationKey = 'STATION_CHEF'; // Mặc định Tổng Bếp Trưởng (Xem toàn bộ 6 khu vực nhà hàng)
let currentStaffName = 'Chef Park Jin-woo (Tổng Bếp Trưởng)';
let currentCalculation = null;

// KHỞI TẠO KHI TẢI TRANG
document.addEventListener('DOMContentLoaded', () => {
    initDateInput();
    setupEventListeners();
    updateStationUI();
    detectBranchFromUrl();
    calculateAndRender();
    pullStateFromBackend();
    // Tự động đồng bộ dữ liệu giữa các cổng (:8000, :8001..:8004) định kỳ 30 phút/lần (1.800.000 ms)
    const AUTO_SYNC_INTERVAL_MS = 30 * 60 * 1000;
    setInterval(() => {
        if (document.activeElement && document.activeElement.tagName === 'INPUT') return;
        pullStateFromBackend(true);
    }, AUTO_SYNC_INTERVAL_MS);
});

// ==========================================================================
// 3.5. MODULE ĐỒNG BỘ DỮ LIỆU THỜI GIAN THỰC VỚI SQLITE BACKEND (REST API)
// ==========================================================================
function setBackendBadgeStatus(isOnline, timeStr = '') {
    const badge = document.getElementById('backendSyncBadge');
    if (!badge) return;
    if (isOnline) {
        badge.style.background = 'rgba(16, 185, 129, 0.2)';
        badge.style.color = '#34d399';
        badge.style.borderColor = 'rgba(16, 185, 129, 0.4)';
        badge.textContent = `🟢 SQLite Đồng Bộ${timeStr ? ' (' + timeStr + ')' : ''}`;
    } else {
        badge.style.background = 'rgba(245, 158, 11, 0.2)';
        badge.style.color = '#fbbf24';
        badge.style.borderColor = 'rgba(245, 158, 11, 0.4)';
        badge.textContent = '🟡 Chế độ Local (Offline)';
    }
}

async function pushToBackend(endpoint, payload) {
    try {
        const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        if (res.ok) {
            const nowStr = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit', second: '2-digit' });
            setBackendBadgeStatus(true, nowStr);
        }
    } catch (e) {
        setBackendBadgeStatus(false);
    }
}

async function pullStateFromBackend(silent = false) {
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : '2026-10-29';
    try {
        const res = await fetch(`/api/state?date=${encodeURIComponent(targetDate)}`, { cache: 'no-store' });
        if (!res.ok) throw new Error('HTTP ' + res.status);
        const data = await res.json();
        if (!data || !data.ok) throw new Error('Invalid payload');

        // 1. Đồng bộ Overrides (Tab 1) của tất cả chi nhánh từ SQLite về localStorage
        const allOutlets = ['CN1', 'CN2', 'CN3', 'CN4', 'CK'];
        allOutlets.forEach(outId => {
            const key = `KBBQ_MANUAL_OVERRIDES_${targetDate}_${outId}`;
            const serverOvs = (data.overrides && data.overrides[outId]) ? data.overrides[outId] : null;
            if (serverOvs && Object.keys(serverOvs).length > 0) {
                localStorage.setItem(key, JSON.stringify(serverOvs));
            } else if (data.overrides && !(outId in data.overrides)) {
                localStorage.removeItem(key);
            }
        });

        // 2. Đồng bộ Đơn hàng Bếp Trung Tâm (Tab 2) của tất cả chi nhánh
        if (data.ckOrders) {
            allOutlets.forEach(outId => {
                const ckKey = `KBBQ_CK_ORDER_${targetDate}_${outId}`;
                if (data.ckOrders[outId]) {
                    localStorage.setItem(ckKey, JSON.stringify(data.ckOrders[outId]));
                }
            });
        }

        // 3. Đồng bộ Danh sách Phiếu Vay Mượn IST (Tab 3)
        if (Array.isArray(data.istList)) {
            localStorage.setItem(`KBBQ_IST_LIST_${targetDate}`, JSON.stringify(data.istList));
        }

        // 4. Đồng bộ Biên bản Kiểm kê Cuối ngày EOD (Tab 4)
        if (data.eodState) {
            localStorage.setItem(`KBBQ_EOD_AUDIT_${targetDate}`, JSON.stringify(data.eodState));
        }

        // 5. Đồng bộ Định mức BOM đã hiệu chỉnh bởi AI (Tab 5)
        if (data.bomCalibrations) {
            localStorage.setItem('KBBQ_BOM_CALIBRATIONS', JSON.stringify(data.bomCalibrations));
            syncBOMCalibrationsToMemory();
        }

        setBackendBadgeStatus(true, data.serverTime || '');
        syncKpiWithOverrides();
        filterAndRenderKitchenTable();
        renderCKOrderTable();
        renderISTCards();
        renderEODTable();
        renderAnalyticsTab();
    } catch (e) {
        setBackendBadgeStatus(false);
    }
}

function detectBranchFromUrl() {
    const url = new URL(window.location.href);
    const path = url.pathname;
    const port = url.port;
    const branchParam = url.searchParams.get('branch');

    let branchId = null;

    if (branchParam !== null) {
        branchId = branchParam.trim();
    } else {
        const match = path.match(/^\/([0-4])(?:\/|$)/);
        if (match) {
            branchId = match[1];
        }
    }

    if (branchId === null && port) {
        if (port === '8000') branchId = '0';
        else if (port === '8001') branchId = '1';
        else if (port === '8002' || port === '2') branchId = '2';
        else if (port === '8003' || port === '3') branchId = '3';
        else if (port === '8004' || port === '4') branchId = '4';
    }

    const outletSelect = document.getElementById('outletSelect');
    if (outletSelect && branchId !== null) {
        if (branchId === '0') {
            outletSelect.value = 'CK';
            setTimeout(() => {
                const tabCkBtn = document.querySelector('[data-tab="tab-ck-order"]');
                if (tabCkBtn) tabCkBtn.click();
            }, 100);
        } else if (branchId === '1') {
            outletSelect.value = 'CN1';
        } else if (branchId === '2') {
            outletSelect.value = 'CN2';
        } else if (branchId === '3') {
            outletSelect.value = 'CN3';
        } else if (branchId === '4') {
            outletSelect.value = 'CN4';
        }
    }
}

function initDateInput() {
    const dateInput = document.getElementById('targetDate');
    const today = new Date();
    const yyyy = today.getFullYear();
    const mm = String(today.getMonth() + 1).padStart(2, '0');
    const dd = String(today.getDate()).padStart(2, '0');
    dateInput.value = `${yyyy}-${mm}-${dd}`;
}

function updateStationUI() {
    const cfg = STATIONS_CONFIG[currentStationKey];
    if (!cfg) return;

    document.getElementById('stationPill').textContent = cfg.title;
    document.getElementById('staffName').textContent = currentStaffName;

    // Tô màu pill theo trạm
    const pill = document.getElementById('stationPill');
    if (currentStationKey === 'STATION_MEAT') pill.style.color = '#ff7875';
    else if (currentStationKey === 'STATION_HOT') pill.style.color = '#fa8c16';
    else if (currentStationKey === 'STATION_COLD') pill.style.color = '#52c41a';
    else if (currentStationKey === 'STATION_BAR') pill.style.color = '#13c2c2';
    else if (currentStationKey === 'STATION_FLOOR') pill.style.color = '#f97316';
    else if (currentStationKey === 'STATION_STEWARD') pill.style.color = '#38bdf8';
    else if (currentStationKey === 'STATION_CHEF') pill.style.color = '#faad14';

    // Tự động chỉ hiện các nút lọc nhóm hàng (filter-pill) thuộc khu vực đang đăng nhập
    document.querySelectorAll('#categoryFilters .filter-pill').forEach(btn => {
        const cat = btn.dataset.cat;
        if (cat === 'ALL' || cfg.allowedGroups === 'ALL' || cfg.allowedGroups.includes(cat)) {
            btn.style.display = '';
        } else {
            btn.style.display = 'none';
            btn.classList.remove('active');
        }
    });
    const activePill = document.querySelector('#categoryFilters .filter-pill.active');
    if (!activePill) {
        const allPill = document.querySelector('#categoryFilters .filter-pill[data-cat="ALL"]');
        if (allPill) allPill.classList.add('active');
    }
}

function setupEventListeners() {
    // Nút tính toán
    document.getElementById('btnRecalculate').addEventListener('click', calculateAndRender);
    document.getElementById('targetDate').addEventListener('change', () => {
        calculateAndRender();
        pullStateFromBackend();
    });
    document.getElementById('bookedPax').addEventListener('input', calculateAndRender);
    const groupPaxInput = document.getElementById('groupPax');
    if (groupPaxInput) {
        groupPaxInput.addEventListener('input', calculateAndRender);
    }
    document.getElementById('outletSelect').addEventListener('change', calculateAndRender);
    const syncBadge = document.getElementById('backendSyncBadge');
    if (syncBadge) {
        syncBadge.addEventListener('click', () => pullStateFromBackend(false));
    }

    // Tìm kiếm và lọc
    document.getElementById('searchInput').addEventListener('input', filterAndRenderKitchenTable);
    document.getElementById('chkOnlyPrep').addEventListener('change', filterAndRenderKitchenTable);
    
    // Nút khôi phục toàn bộ dự trù gốc trên thanh công cụ
    const btnResetAll = document.getElementById('btnResetAllOverrides');
    if (btnResetAll) {
        btnResetAll.addEventListener('click', resetAllOverrides);
    }
    
    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
            
            btn.classList.add('active');
            const targetPane = document.getElementById(btn.dataset.tab);
            if (targetPane) targetPane.classList.add('active');
        });
    });

    // Category filter pills
    document.querySelectorAll('.filter-pill').forEach(pill => {
        pill.addEventListener('click', () => {
            document.querySelectorAll('.filter-pill').forEach(p => p.classList.remove('active'));
            pill.classList.add('active');
            filterAndRenderKitchenTable();
        });
    });

    // In ấn
    document.getElementById('btnPrintSheet').addEventListener('click', () => {
        window.print();
    });

    // Xuất Excel thực tế (4 Sheets liên thông)
    document.getElementById('btnExportExcel').addEventListener('click', exportFullERPWorkbook);

    // Đổi trạm bếp / Mở Modal Login
    const loginModal = document.getElementById('stationLoginModal');
    document.getElementById('btnSwitchStation').addEventListener('click', () => {
        loginModal.classList.add('active');
    });
    document.getElementById('btnCloseLoginModal').addEventListener('click', () => {
        loginModal.classList.remove('active');
    });

    // Xử lý click chọn nhanh 5 thẻ trạm bếp
    document.querySelectorAll('.station-card').forEach(card => {
        card.addEventListener('click', () => {
            const stCode = card.dataset.station;
            const staff = card.dataset.name;
            switchStation(stCode, staff);
            loginModal.classList.remove('active');
        });
    });

    // Xử lý đăng nhập thủ công bằng username & password
    document.getElementById('manualLoginForm').addEventListener('submit', (e) => {
        e.preventDefault();
        const u = document.getElementById('loginUsername').value.trim().toLowerCase();
        const p = document.getElementById('loginPassword').value.trim();
        const errMsg = document.getElementById('loginErrorMessage');

        let foundStation = null;
        for (const key in STATIONS_CONFIG) {
            const s = STATIONS_CONFIG[key];
            if (s.user.toLowerCase() === u && s.pass === p) {
                foundStation = s;
                break;
            }
        }

        if (foundStation) {
            errMsg.style.display = 'none';
            switchStation(foundStation.code, foundStation.defaultStaff);
            loginModal.classList.remove('active');
            alert(`Đăng nhập thành công vào khu vực: ${foundStation.title}`);
        } else {
            errMsg.textContent = 'Sai tên tài khoản hoặc mật khẩu! Vui lòng thử lại (hoặc bấm chọn nhanh ở trên).';
            errMsg.style.display = 'block';
        }
    });

    // Modal IST & Tương tác Tab 3
    const modal = document.getElementById('istModal');
    const modalItemSelect = document.getElementById('modalItem');
    const modalQtyInput = document.getElementById('modalQty');
    const modalUomLabel = document.getElementById('modalItemUomLabel');

    function syncModalItemUom() {
        if (!modalItemSelect || !modalQtyInput) return;
        const sku = modalItemSelect.value;
        const found = KEY_CK_ITEMS.find(i => String(i.sku) === String(sku));
        if (found) {
            if (modalUomLabel) modalUomLabel.textContent = found.uom;
            modalQtyInput.step = found.isInt ? '1' : '0.5';
            if (found.isInt) modalQtyInput.value = Math.max(1, Math.round(parseFloat(modalQtyInput.value) || 10));
        }
    }

    if (modalItemSelect) {
        modalItemSelect.addEventListener('change', syncModalItemUom);
    }

    document.getElementById('btnCreateIST').addEventListener('click', () => {
        const currentOut = document.getElementById('outletSelect').value;
        const borrowerSel = document.getElementById('modalBorrower');
        const lenderSel = document.getElementById('modalLender');
        if (borrowerSel && ['CN1', 'CN2', 'CN3', 'CN4'].includes(currentOut)) {
            borrowerSel.value = currentOut;
            if (lenderSel && lenderSel.value === currentOut) {
                lenderSel.value = currentOut === 'CN1' ? 'CN2' : 'CN1';
            }
        }
        syncModalItemUom();
        modal.classList.add('active');
    });
    document.getElementById('btnCloseModal').addEventListener('click', () => {
        modal.classList.remove('active');
    });
    document.getElementById('btnCancelModal').addEventListener('click', () => {
        modal.classList.remove('active');
    });
    document.getElementById('istForm').addEventListener('submit', (e) => {
        e.preventDefault();
        const borrowerCode = document.getElementById('modalBorrower').value;
        const lenderCode = document.getElementById('modalLender').value;
        if (borrowerCode === lenderCode) {
            alert('⚠️ Chi nhánh cần mượn và Chi nhánh cho mượn không được trùng nhau! Vui lòng chọn 2 chi nhánh khác nhau.');
            return;
        }

        const borrowerMeta = OUTLETS_META.find(o => o.code === borrowerCode);
        const lenderMeta = OUTLETS_META.find(o => o.code === lenderCode);
        const sku = document.getElementById('modalItem').value;
        const itemObj = KEY_CK_ITEMS.find(i => String(i.sku) === String(sku));
        const rawQty = parseFloat(document.getElementById('modalQty').value) || 0;
        if (rawQty <= 0) {
            alert('Số lượng mượn phải lớn hơn 0!');
            return;
        }

        const qtyNum = (itemObj && itemObj.isInt) ? Math.round(rawQty) : Math.round(rawQty * 10) / 10;
        const uom = itemObj ? itemObj.uom : 'đơn vị';
        const pkgHint = (itemObj && itemObj.pkgSize > 1)
            ? ` (~${Math.ceil(qtyNum / itemObj.pkgSize)} ${itemObj.pkgUnit})`
            : '';

        const urgency = document.getElementById('modalUrgency').value;
        const reason = document.getElementById('modalReason').value.trim() || 'Điều chuyển ứng cứu nội bộ ca cao điểm';
        const dateStr = (document.getElementById('targetDate').value || '').replace(/-/g, '');

        const newIST = {
            id: `IST-${dateStr}-${new Date().getTime().toString().slice(-4)}`,
            time: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }),
            lenderCode: lenderCode,
            lender: lenderMeta ? lenderMeta.fullName : lenderCode,
            borrowerCode: borrowerCode,
            borrower: borrowerMeta ? borrowerMeta.fullName : borrowerCode,
            sku: sku,
            item: itemObj ? itemObj.name : sku,
            qtyNum: qtyNum,
            uom: uom,
            qty: `${qtyNum} ${uom}${pkgHint}`,
            urgency: urgency.toLowerCase(),
            urgencyText: urgency === 'RED' ? '🔴 Khẩn Cấp' : '🟡 Cảnh Báo',
            reason: reason,
            statusCode: 'IN_TRANSIT',
            status: '🚚 Đang vận chuyển ứng cứu (Đã trừ kho tạm)',
            staff: currentStaffName
        };

        const list = loadISTList();
        list.unshift(newIST);
        saveISTList(list);
        renderISTCards();
        renderEODTable();
        modal.classList.remove('active');
        alert(`✅ Đã ký duyệt Phiếu Vay Mượn [${newIST.id}]!\n• Điều chuyển: ${qtyNum} ${uom} ${newIST.item}\n• Từ: ${newIST.lender} ➔ ${newIST.borrower}\n• Đã tự động cập nhật vào cột Mượn (+) / Cho Mượn (-) bên Tab 4 (Kiểm kê EOD).`);
    });

    const chkFilterIST = document.getElementById('chkFilterISTByOutlet');
    if (chkFilterIST) {
        chkFilterIST.addEventListener('change', renderISTCards);
    }
    const btnResetIST = document.getElementById('btnResetIST');
    if (btnResetIST) {
        btnResetIST.addEventListener('click', resetISTToDefault);
    }

    // Gửi đơn Bếp Trung Tâm & Khôi phục mặc định Tab 2
    document.getElementById('btnSendOrderCK').addEventListener('click', handleSendOrderCK);
    const btnResetCK = document.getElementById('btnResetCKOverrides');
    if (btnResetCK) {
        btnResetCK.addEventListener('click', resetAllCKOverrides);
    }

    // Các nút điều khiển Tab 4 (Kiểm kê EOD)
    const eodOutletFilter = document.getElementById('eodOutletFilter');
    if (eodOutletFilter) {
        eodOutletFilter.addEventListener('change', renderEODTable);
    }
    const chkOnlyVarianceEOD = document.getElementById('chkOnlyVarianceEOD');
    if (chkOnlyVarianceEOD) {
        chkOnlyVarianceEOD.addEventListener('change', renderEODTable);
    }
    const btnResetEOD = document.getElementById('btnResetEOD');
    if (btnResetEOD) {
        btnResetEOD.addEventListener('click', resetAllEODOverrides);
    }
    const btnSyncEodToCK = document.getElementById('btnSyncEodToCK');
    if (btnSyncEodToCK) {
        btnSyncEodToCK.addEventListener('click', syncEodActualToCKStock);
    }
    const btnLockEOD = document.getElementById('btnLockEOD');
    if (btnLockEOD) {
        btnLockEOD.addEventListener('click', handleLockEOD);
    }

    // Các nút điều khiển Tab 5 (Phân Tích Menu Engineering & AI Tự Học BOM)
    const btnSeedAIDemo = document.getElementById('btnSeedAIDemo');
    if (btnSeedAIDemo) {
        btnSeedAIDemo.addEventListener('click', seedAIDemoOverrides);
    }
    const btnResetAICalibrations = document.getElementById('btnResetAICalibrations');
    if (btnResetAICalibrations) {
        btnResetAICalibrations.addEventListener('click', resetAllAICalibrations);
    }
    const btnApplyAllAICalibrations = document.getElementById('btnApplyAllAICalibrations');
    if (btnApplyAllAICalibrations) {
        btnApplyAllAICalibrations.addEventListener('click', applyAllAICalibrations);
    }
    document.querySelectorAll('.menu-q-pill').forEach(pill => {
        pill.addEventListener('click', () => {
            document.querySelectorAll('.menu-q-pill').forEach(p => p.classList.remove('active'));
            pill.classList.add('active');
            renderAnalyticsTab();
        });
    });
}

function switchStation(stationCode, staffName) {
    currentStationKey = stationCode;
    currentStaffName = staffName;
    document.querySelectorAll('#categoryFilters .filter-pill').forEach(p => {
        p.classList.toggle('active', p.dataset.cat === 'ALL');
    });
    updateStationUI();
    filterAndRenderKitchenTable();
}

// 4. THUẬT TOÁN DỰ BÁO CÔNG SUẤT VÀ LƯỢNG KHÁCH (2 NGÀY CUỐI TUẦN T7/CN, LỄ TẾT & BÀN ĐOÀN TẬP THỂ)
function calculateAndRender() {
    const dateStr = document.getElementById('targetDate').value;
    const bookedPax = parseInt(document.getElementById('bookedPax').value) || 0;
    const groupPaxEl = document.getElementById('groupPax');
    const groupPax = groupPaxEl ? (parseInt(groupPaxEl.value) || 0) : 0;
    
    const [yyyy, mm, dd] = dateStr.split('-');
    const mmdd = `${mm}-${dd}`;
    const dateObj = new Date(dateStr);
    const dayOfWeek = dateObj.getDay();
    // 2 ngày cuối tuần tập trung đông khách: Thứ 7 (6) & Chủ Nhật (0)
    const isWeekend = (dayOfWeek === 6 || dayOfWeek === 0);
    const hasGroupBooking = groupPax > 0;
    
    // Kiểm tra lễ tết, 2 ngày cuối tuần & bàn đoàn tập thể
    let holidayName = isWeekend ? '🔥 Cuối tuần (T7/CN - Cao điểm)' : 'Ngày thường (Khách lẻ)';
    let multiplier = isWeekend ? 1.55 : 1.0;
    let alcoholBoost = isWeekend ? 1.35 : 1.0;
    let isHoliday = false;

    if (HOLIDAYS[mmdd]) {
        holidayName = `🎉 ${HOLIDAYS[mmdd].name}`;
        multiplier = HOLIDAYS[mmdd].mult;
        alcoholBoost = HOLIDAYS[mmdd].alcohol;
        isHoliday = true;
    }

    if (hasGroupBooking) {
        holidayName += ` • 🏢 Đoàn +${groupPax}k`;
        alcoholBoost = Math.max(alcoholBoost, 1.25);
    }

    const holidayBadge = document.getElementById('holidayBadge');
    holidayBadge.textContent = holidayName;
    if (isHoliday) {
        holidayBadge.style.background = 'rgba(255, 77, 79, 0.25)';
        holidayBadge.style.color = '#ff7875';
        holidayBadge.style.borderColor = '#ff4d4f';
    } else if (isWeekend || groupPax >= 20) {
        holidayBadge.style.background = 'rgba(250, 173, 20, 0.25)';
        holidayBadge.style.color = '#faad14';
        holidayBadge.style.borderColor = '#faad14';
    } else {
        holidayBadge.style.background = 'rgba(255, 255, 255, 0.08)';
        holidayBadge.style.color = '#8c9ba5';
        holidayBadge.style.borderColor = 'rgba(255, 255, 255, 0.15)';
    }

    // Công suất 24 bàn (Khu A: 10 bàn 4, Khu B: 8 bàn 6, Khu C: 3 bàn 4 + 3 bàn 6)
    // Mở Khu C khi: 2 ngày cuối tuần (T7/CN), ngày Lễ Tết, có bàn đoàn tập thể (>= 20 khách) hoặc đặt lẻ >= 50 khách
    let triggerC = isWeekend || isHoliday || (groupPax >= 20) || (bookedPax >= 50);
    let activeTables = triggerC ? 24 : 18;
    let activeSeats = triggerC ? 118 : 88;
    let turnRate = isHoliday ? 2.8 : (isWeekend ? 2.5 : (groupPax >= 30 ? 2.2 : 1.7));
    let maxPaxCapacity = Math.round(activeSeats * turnRate);

    // Tính lượng khách thực tế đón = Khách lẻ (Đặt lẻ + Vãng lai) + Khách Đoàn Tập Thể (Đặt cọc -> No-show thấp 2%)
    const noShowRate = isHoliday ? 0.05 : (isWeekend ? 0.06 : 0.08);
    // Cuối tuần (T7/CN) & Lễ Tết lượng khách vãng lai tăng mạnh hơn ngày thường
    const walkInRatio = isHoliday ? 0.72 : (isWeekend ? 0.66 : 0.50);
    
    let retailEstimatedPax = bookedPax > 0 
        ? (bookedPax * (1 - noShowRate)) / (1 - walkInRatio)
        : (isWeekend ? 145 : 85) * (isHoliday ? multiplier : 1.0);
    let groupActualPax = Math.round(groupPax * 0.98);
    let estimatedPax = retailEstimatedPax + groupActualPax;
        
    let finalPax = Math.min(Math.round(estimatedPax), maxPaxCapacity);
    // Đã hiệu chỉnh theo Benchmark dữ liệu 30 ngày: trung bình 3.6 khách/bàn (thay cho 4.2 cũ)
    let tablesServed = Math.min(Math.round(finalPax / 3.6), Math.round(activeTables * turnRate));

    // Cập nhật DOM mặt bằng
    document.getElementById('activeSeats').textContent = activeSeats;
    document.getElementById('activeTables').textContent = activeTables;
    document.getElementById('turnRate').textContent = turnRate.toFixed(1);

    const zoneCDot = document.getElementById('zoneC_dot');
    const zoneCTag = document.getElementById('zoneC_tag');
    const zoneCItem = document.getElementById('zoneC_status');
    if (triggerC) {
        zoneCDot.className = 'status-dot green';
        if (groupPax >= 20) zoneCTag.textContent = `MỞ (Bàn đoàn ${groupPax} khách)`;
        else if (isHoliday) zoneCTag.textContent = 'MỞ (Lễ Tết cao điểm)';
        else if (isWeekend) zoneCTag.textContent = 'MỞ (Cuối tuần T7/CN)';
        else zoneCTag.textContent = 'MỞ (Khách đông)';
        zoneCItem.className = 'zone-item active';
    } else {
        zoneCDot.className = 'status-dot';
        zoneCTag.textContent = 'Tắt - Tiết kiệm điện';
        zoneCItem.className = 'zone-item disabled';
    }

    // Cập nhật thẻ KPI
    document.getElementById('kpiPax').textContent = finalPax;
    document.getElementById('kpiTables').textContent = tablesServed;
    const paxPct = Math.min(100, Math.round((finalPax / maxPaxCapacity) * 100));
    document.getElementById('paxProgress').style.width = `${paxPct}%`;
    document.getElementById('kpiPaxNote').textContent = `Tỷ lệ tải: ${paxPct}% (${triggerC ? 'Khu C đã mở' : 'Chỉ mở Khu A+B'})`;

    // Thịt nướng rã đông (Đã hiệu chỉnh theo Benchmark dữ liệu 30 ngày: 0.48 kg/khách thay cho 0.56 cũ)
    const totalMeat = Math.round(finalPax * 0.48 * 10) / 10;
    const p1Meat = Math.round(totalMeat * 0.75 * 10) / 10;
    const p2Meat = Math.round((totalMeat - p1Meat) * 10) / 10;
    document.getElementById('kpiMeatTotal').textContent = totalMeat.toFixed(1);
    document.getElementById('phase1Meat').textContent = `${p1Meat.toFixed(1)} kg`;
    document.getElementById('phase2Meat').textContent = `${p2Meat.toFixed(1)} kg`;

    // Than & Vỉ
    const charcoalKg = Math.round(tablesServed * 0.45 * 10) / 10;
    const boxes = Math.ceil(charcoalKg / 10);
    const alcoholCups = Math.round(tablesServed * 1.5);
    const grillChanges = Math.round(tablesServed * 3.5);
    document.getElementById('kpiCharcoal').textContent = charcoalKg.toFixed(1);
    document.getElementById('kpiBoxes').textContent = `${boxes} thùng 10kg`;
    document.getElementById('kpiAlcohol').textContent = `${alcoholCups} cốc cồn`;
    document.getElementById('kpiGrillChanges').textContent = `${grillChanges} lượt vỉ`;

    // Bia & Rau
    const beerCans = Math.round(finalPax * 0.65 * alcoholBoost);
    const beerCases = Math.ceil(beerCans / 24);
    const sojuBottles = Math.round(finalPax * 0.14 * alcoholBoost);
    const kimchiKg = (finalPax * 0.1220).toFixed(1);
    const eggs = Math.round(finalPax * 0.4634);
    document.getElementById('kpiBeer').textContent = beerCans;
    document.getElementById('kpiBeerCases').textContent = `${beerCases} thùng`;
    document.getElementById('kpiSoju').textContent = `${sojuBottles} chai Soju`;
    document.getElementById('kpiKimchi').textContent = `${kimchiKg} kg Kim chi`;
    document.getElementById('kpiEggs').textContent = `${eggs} quả trứng`;

    currentCalculation = {
        finalPax,
        tablesServed,
        charcoalKg,
        alcoholCups,
        grillChanges,
        beerCans,
        sojuBottles
    };

    // Đồng bộ định mức BOM đã hiệu chỉnh bởi AI (Tab 5) vào bộ nhớ trước khi tính
    syncBOMCalibrationsToMemory();

    // Đồng bộ thẻ KPI với dữ liệu chỉnh sửa tay (nếu có)
    syncKpiWithOverrides();

    // Render các Tab
    filterAndRenderKitchenTable();
    renderCKOrderTable();
    renderISTCards();
    renderEODTable();
    renderAnalyticsTab();
}

// ==========================================================================
// 4.5. QUẢN LÝ ĐIỀU CHỈNH DỰ TRÙ THỦ CÔNG (MANUAL FORECAST OVERRIDES & PERSISTENCE)
// ==========================================================================
function getOverrideStorageKey(customBranch) {
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
    const outletId = customBranch || (document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN1');
    return `KBBQ_MANUAL_OVERRIDES_${targetDate}_${outletId}`;
}

function loadOverrides(customBranch) {
    try {
        const raw = localStorage.getItem(getOverrideStorageKey(customBranch));
        return raw ? JSON.parse(raw) : {};
    } catch (e) {
        return {};
    }
}

function isIntegerUom(uom) {
    if (!uom) return false;
    const clean = String(uom).toUpperCase().trim();
    return ['QUA', 'QUẢ', 'PCS', 'LON', 'CHAI', 'CHIẾC', 'CHIEC', 'HỘP', 'HOP', 'GÓI', 'GOI', 'CỐC', 'COC', 'BÌNH', 'BINH', 'BỘ', 'BO', 'CUỘN', 'CUON', 'TỜ', 'TO', 'SỢI', 'SOI', 'THÙNG', 'THUNG', 'BOX', 'BOT'].includes(clean);
}

function saveOverride(sku, field, value, formulaTotal) {
    const overrides = loadOverrides();
    sku = String(sku);
    const item = ERP_CATALOG.find(i => String(i.sku) === sku);
    const isInteger = item && isIntegerUom(item.uom);

    const calcTotal = isInteger ? Math.round(formulaTotal) : Math.round(formulaTotal * 10) / 10;
    const calcP1 = isInteger ? Math.round(calcTotal * 0.70) : Math.round(calcTotal * 0.70 * 10) / 10;
    const calcP2 = isInteger ? (calcTotal - calcP1) : Math.round(calcTotal * 0.30 * 10) / 10;

    if (!overrides[sku]) {
        overrides[sku] = {
            sku: sku,
            manualTotal: calcTotal,
            manualP1: calcP1,
            manualP2: calcP2,
            formulaTotal: calcTotal,
            staff: currentStaffName,
            time: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }),
            isOverridden: true
        };
    }

    const numVal = parseFloat(value);
    if (isNaN(numVal) || numVal < 0) return;

    if (isInteger) {
        const intVal = Math.round(numVal);
        if (field === 'total') {
            overrides[sku].manualTotal = intVal;
            overrides[sku].manualP1 = Math.round(intVal * 0.70);
            overrides[sku].manualP2 = intVal - overrides[sku].manualP1;
        } else if (field === 'p1') {
            overrides[sku].manualP1 = intVal;
            const p2Val = overrides[sku].manualP2 !== undefined ? overrides[sku].manualP2 : Math.max(0, calcTotal - intVal);
            overrides[sku].manualTotal = overrides[sku].manualP1 + p2Val;
        } else if (field === 'p2') {
            overrides[sku].manualP2 = intVal;
            const p1Val = overrides[sku].manualP1 !== undefined ? overrides[sku].manualP1 : Math.max(0, calcTotal - intVal);
            overrides[sku].manualTotal = p1Val + overrides[sku].manualP2;
        }
    } else {
        if (field === 'total') {
            overrides[sku].manualTotal = Math.round(numVal * 10) / 10;
            overrides[sku].manualP1 = Math.round(numVal * 0.70 * 10) / 10;
            overrides[sku].manualP2 = Math.round(numVal * 0.30 * 10) / 10;
        } else if (field === 'p1') {
            overrides[sku].manualP1 = Math.round(numVal * 10) / 10;
            overrides[sku].manualTotal = Math.round((overrides[sku].manualP1 + (overrides[sku].manualP2 || 0)) * 10) / 10;
        } else if (field === 'p2') {
            overrides[sku].manualP2 = Math.round(numVal * 10) / 10;
            overrides[sku].manualTotal = Math.round(((overrides[sku].manualP1 || 0) + overrides[sku].manualP2) * 10) / 10;
        }
    }
    overrides[sku].staff = currentStaffName;
    overrides[sku].time = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
    overrides[sku].isOverridden = true;

    localStorage.setItem(getOverrideStorageKey(), JSON.stringify(overrides));
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
    const outletId = document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN1';
    pushToBackend('/api/override', {
        date: targetDate,
        outletId: outletId,
        action: 'UPSERT',
        override: overrides[sku]
    });
    updateOverrideStatusUI();
    syncKpiWithOverrides();
    renderCKOrderTable();
    renderEODTable();
    renderAnalyticsTab();
}

function removeOverride(sku) {
    const overrides = loadOverrides();
    sku = String(sku);
    if (overrides[sku]) {
        delete overrides[sku];
        localStorage.setItem(getOverrideStorageKey(), JSON.stringify(overrides));
    }
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
    const outletId = document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN1';
    pushToBackend('/api/override', {
        date: targetDate,
        outletId: outletId,
        action: 'DELETE_ONE',
        sku: sku
    });
    updateOverrideStatusUI();
    syncKpiWithOverrides();
    filterAndRenderKitchenTable();
    renderCKOrderTable();
    renderEODTable();
    renderAnalyticsTab();
}

function resetAllOverrides() {
    if (confirm('Bạn có chắc muốn khôi phục lại toàn bộ số dự trù tự động của máy tính cho ngày này?')) {
        localStorage.removeItem(getOverrideStorageKey());
        const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
        const outletId = document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN1';
        pushToBackend('/api/override', {
            date: targetDate,
            outletId: outletId,
            action: 'RESET_ALL'
        });
        updateOverrideStatusUI();
        syncKpiWithOverrides();
        filterAndRenderKitchenTable();
        renderCKOrderTable();
        renderEODTable();
        renderAnalyticsTab();
    }
}

function syncKpiWithOverrides() {
    if (!currentCalculation) return;
    const finalPax = currentCalculation.finalPax;
    const overrides = loadOverrides();

    // Tính nền tảng thịt rã đông theo công thức gốc đã hiệu chỉnh Benchmark (0.48 kg/khách)
    const baseMeatTotal = Math.round(finalPax * 0.48 * 10) / 10;
    const baseP1Meat = Math.round(baseMeatTotal * 0.75 * 10) / 10;
    const baseP2Meat = Math.round((baseMeatTotal - baseP1Meat) * 10) / 10;

    let deltaMeatTotal = 0;
    let deltaMeatP1 = 0;
    let deltaMeatP2 = 0;

    Object.keys(overrides).forEach(sku => {
        const ov = overrides[sku];
        if (!ov || !ov.isOverridden) return;
        const item = ERP_CATALOG.find(i => String(i.sku) === String(sku));
        if (!item) return;

        // Cộng dồn độ lệch cho các nhóm thịt (ĐVT: KG)
        const isMeatGroup = item.group.includes('THỊT BÒ') || item.group.includes('THỊT HEO');
        if (isMeatGroup && String(item.uom).toUpperCase() === 'KG') {
            const fTotal = ov.formulaTotal || 0;
            const fP1 = Math.round(fTotal * 0.70 * 10) / 10;
            const fP2 = Math.round((fTotal - fP1) * 10) / 10;
            deltaMeatTotal += (ov.manualTotal - fTotal);
            deltaMeatP1 += ((ov.manualP1 !== undefined ? ov.manualP1 : fP1) - fP1);
            deltaMeatP2 += ((ov.manualP2 !== undefined ? ov.manualP2 : fP2) - fP2);
        }
    });

    const adjMeatTotal = Math.max(0, Math.round((baseMeatTotal + deltaMeatTotal) * 10) / 10);
    const adjP1Meat = Math.max(0, Math.round((baseP1Meat + deltaMeatP1) * 10) / 10);
    const adjP2Meat = Math.max(0, Math.round((baseP2Meat + deltaMeatP2) * 10) / 10);

    document.getElementById('kpiMeatTotal').textContent = adjMeatTotal.toFixed(1);
    document.getElementById('phase1Meat').textContent = `${adjP1Meat.toFixed(1)} kg`;
    document.getElementById('phase2Meat').textContent = `${adjP2Meat.toFixed(1)} kg`;

    // Đồng bộ thẻ Kim chi (SKU 10009804) & Trứng gà tươi (SKU 10001236) nếu có sửa tay
    const kimchiOv = overrides['10009804'];
    const kimchiKg = (kimchiOv && kimchiOv.isOverridden)
        ? Number(kimchiOv.manualTotal).toFixed(1)
        : (finalPax * 0.1220).toFixed(1);
    document.getElementById('kpiKimchi').textContent = `${kimchiKg} kg Kim chi`;

    const eggsOv = overrides['10001236'];
    const eggsCount = (eggsOv && eggsOv.isOverridden)
        ? Math.round(eggsOv.manualTotal)
        : Math.round(finalPax * 0.4634);
    document.getElementById('kpiEggs').textContent = `${eggsCount} quả trứng`;
}

function updateOverrideStatusUI() {
    const overrides = loadOverrides();
    const count = Object.keys(overrides).length;
    const toolbar = document.getElementById('overrideToolbarStatus');
    const badge = document.getElementById('overrideCountBadge');
    if (toolbar && badge) {
        if (count > 0) {
            toolbar.style.display = 'flex';
            badge.textContent = `✏️ ${count} món đã chỉnh tay`;
        } else {
            toolbar.style.display = 'none';
        }
    }
}

// 5. RENDER TAB 1: BẢNG LỆNH DỰ TRÙ BẾP (LỌC THEO PHÂN QUYỀN TRẠM BẾP & CHO PHÉP SỬA TRỰC TIẾP)
function filterAndRenderKitchenTable() {
    const tbody = document.getElementById('kitchenTableBody');
    const searchVal = document.getElementById('searchInput').value.toLowerCase().trim();
    const onlyPrep = document.getElementById('chkOnlyPrep').checked;
    const activeCat = document.querySelector('.filter-pill.active').dataset.cat;
    
    const finalPax = currentCalculation ? currentCalculation.finalPax : 100;
    const currentCfg = STATIONS_CONFIG[currentStationKey] || STATIONS_CONFIG['STATION_CHEF'];
    const overrides = loadOverrides();

    let filtered = ERP_CATALOG.filter(item => {
        // 1. Lọc theo Phân Quyền Khu Vực Bếp Đăng Nhập
        if (currentCfg.allowedGroups !== 'ALL') {
            const isAllowed = currentCfg.allowedGroups.some(g => item.group.includes(g));
            if (!isAllowed) return false;
        }

        // 2. Lọc theo checkbox Prep
        if (onlyPrep && item.type !== 'Prep') return false;

        // 3. Lọc theo Danh mục thủ công (Khớp chính xác 15 nhóm chuẩn)
        if (activeCat !== 'ALL') {
            if (item.group !== activeCat) return false;
        }

        // 4. Tìm kiếm từ khóa
        if (searchVal) {
            const matchSku = item.sku.toLowerCase().includes(searchVal);
            const matchName = item.name.toLowerCase().includes(searchVal);
            const matchNote = item.note.toLowerCase().includes(searchVal);
            if (!matchSku && !matchName && !matchNote) return false;
        }
        return true;
    });

    document.getElementById('itemCountBadge').textContent = `${filtered.length} mã (Theo quyền ${currentCfg.title})`;

    if (filtered.length === 0) {
        tbody.innerHTML = `<tr><td colspan="11" class="text-center" style="padding: 40px; color: #8c9ba5;">Khu vực <strong>${currentCfg.title}</strong> không có mặt hàng nào phù hợp với bộ lọc hiện tại.</td></tr>`;
        return;
    }

    let html = '';
    let currentGroup = '';

    const fmtComma = (val) => {
        if (val === '-' || val === undefined || val === null) return '—';
        return String(val).replace('.', ',');
    };

    filtered.forEach((item, index) => {
        // Group Header Row by Category
        if (item.group !== currentGroup) {
            currentGroup = item.group;
            const countInGroup = filtered.filter(f => f.group === currentGroup).length;
            html += `
                <tr class="erp-category-row">
                    <td colspan="11">
                        <strong>- ${currentGroup}</strong> <span class="erp-category-count">${countInGroup} mã</span>
                    </td>
                </tr>
            `;
        }

        const skuStr = String(item.sku);
        const override = overrides[skuStr];
        const isInteger = isIntegerUom(item.uom);

        let formulaTotal = 0;
        if (item.rate_per_pax > 0) {
            formulaTotal = isInteger ? Math.round(finalPax * item.rate_per_pax) : (finalPax * item.rate_per_pax);
        }
        
        let totalQty = formulaTotal;
        let p1 = isInteger ? Math.round(totalQty * 0.70) : (totalQty * 0.70);
        let p2 = isInteger ? (totalQty - p1) : (totalQty * 0.30);
        let isEdited = false;

        if (override && override.isOverridden) {
            totalQty = override.manualTotal;
            p1 = override.manualP1 !== undefined ? override.manualP1 : (isInteger ? Math.round(totalQty * 0.70) : totalQty * 0.70);
            p2 = override.manualP2 !== undefined ? override.manualP2 : (isInteger ? (totalQty - p1) : totalQty * 0.30);
            isEdited = true;
        }

        let displayTotal = totalQty > 0 ? (isInteger ? String(Math.round(totalQty)) : totalQty.toFixed(1)) : '';
        let displayP1 = p1 > 0 ? (isInteger ? String(Math.round(p1)) : p1.toFixed(1)) : '';
        let displayP2 = p2 > 0 ? (isInteger ? String(Math.round(p2)) : p2.toFixed(1)) : '';
        
        let begStock = '';
        if (isInteger) {
            let bVal = Math.round(item.rate_per_pax * finalPax * 0.25);
            if (bVal === 0 && item.rate_per_pax > 0) bVal = 1;
            begStock = String(bVal);
        } else {
            let bVal = (item.rate_per_pax * finalPax * 0.25).toFixed(1);
            if (parseFloat(bVal) === 0) bVal = '0,5';
            else bVal = fmtComma(bVal);
            begStock = bVal;
        }

        const stepAttr = isInteger ? '1' : '0.1';
        const calcAttr = isInteger ? String(Math.round(formulaTotal)) : formulaTotal.toFixed(1);

        let badgeClass = item.type === 'Prep' ? 'badge-prep' : 'badge-ton';
        let badgeLabel = item.type === 'Prep' ? 'Prep' : 'Tồn NVL';

        html += `
            <tr data-sku="${skuStr}">
                <td class="text-center" style="color: #64748b; font-size: 11px;">${index + 1}</td>
                <td class="item-sub-sku">${item.sku}</td>
                <td>
                    <div class="item-cell">
                        <div class="item-main-row">
                            <span class="item-icon-plus">+</span>
                            <span class="item-name-text">${item.name}</span>
                            <span class="erp-badge ${badgeClass}">${badgeLabel}</span>
                            ${item.substitute ? `<span class="erp-badge badge-alt">+ Thay thế</span>` : ''}
                        </div>
                        <div class="item-sub-sku">${item.note ? `[${item.note}]` : ''}</div>
                    </div>
                </td>
                <td class="text-center">
                    <span class="erp-badge ${badgeClass}">${badgeLabel}</span>
                </td>
                <td class="unit-cell">${item.uom.toUpperCase()}</td>
                <td class="num-right">${begStock}</td>
                <td class="col-peach col-editable ${isEdited ? 'cell-edited' : ''}">
                    <div class="edit-cell-wrap">
                        <input type="number" 
                               class="erp-cell-input input-phase" 
                               data-sku="${skuStr}" 
                               data-field="p1" 
                               data-calc="${calcAttr}"
                               step="${stepAttr}" 
                               min="0" 
                               value="${displayP1}" 
                               title="Dự trù Sáng (Ca 1). Nhấp để sửa theo thực tế"
                               placeholder="—">
                    </div>
                </td>
                <td class="col-peach col-editable ${isEdited ? 'cell-edited' : ''}">
                    <div class="edit-cell-wrap">
                        <input type="number" 
                               class="erp-cell-input input-phase" 
                               data-sku="${skuStr}" 
                               data-field="p2" 
                               data-calc="${calcAttr}"
                               step="${stepAttr}" 
                               min="0" 
                               value="${displayP2}" 
                               title="Dự trù Tối (Ca 2). Nhấp để sửa theo thực tế"
                               placeholder="—">
                    </div>
                </td>
                <td class="col-peach col-editable ${isEdited ? 'cell-edited' : ''}">
                    <div class="edit-cell-wrap">
                        <input type="number" 
                               class="erp-cell-input input-total" 
                               data-sku="${skuStr}" 
                               data-field="total" 
                               data-calc="${calcAttr}"
                               step="${stepAttr}" 
                               min="0" 
                               value="${displayTotal}" 
                               title="Tổng cả ngày. Nhấp để sửa theo thực tế chuẩn bị của bếp"
                               placeholder="—">
                        ${isEdited ? `<button class="btn-revert-override" data-sku="${skuStr}" title="Khôi phục lại số máy tính tự động: ${calcAttr}">↺</button>` : ''}
                    </div>
                    ${isEdited ? `<div class="override-tag">Đã sửa (${override.staff || 'NV'})</div>` : ''}
                </td>
                <td class="num-right" style="font-family: var(--font-mono); font-size: 11px; color: #475569;">
                    ${item.rate_per_pax > 0 ? fmtComma(item.rate_per_pax.toFixed(4)) : '—'}
                </td>
                <td>
                    ${item.substitute ? `<span style="font-size: 12px; color: #0284c7;">↳ Thay: ${item.substitute}</span>` : '<span style="color:#94a3b8;">—</span>'}
                </td>
            </tr>
        `;
    });

    tbody.innerHTML = html;

    // Gán sự kiện chỉnh sửa cho từng ô input
    tbody.querySelectorAll('.erp-cell-input').forEach(input => {
        input.addEventListener('change', (e) => {
            const sku = e.target.dataset.sku;
            const field = e.target.dataset.field;
            const formulaTotal = parseFloat(e.target.dataset.calc) || 0;
            const val = e.target.value;
            saveOverride(sku, field, val, formulaTotal);
            filterAndRenderKitchenTable();
        });
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                e.target.blur();
            }
        });
    });

    // Gán sự kiện hoàn tác cho nút ↺
    tbody.querySelectorAll('.btn-revert-override').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const sku = btn.dataset.sku;
            removeOverride(sku);
        });
    });

    updateOverrideStatusUI();
}

// ==========================================================================
// 6. QUẢN LÝ & RENDER TAB 2: ĐẶT HÀNG BẾP TRUNG TÂM (INTERACTIVE CK ORDER)
// ==========================================================================
const KEY_CK_ITEMS = [
    { sku: 'NVL-BO-01', name: 'Ba chỉ bò Mỹ cuộn nướng', uom: 'kg', isInt: false, cost: 185000, rate: 0.0500, pkg: 'Túi hút chân không (5 kg)', pkgSize: 5, pkgUnit: 'túi' },
    { sku: '35001769', name: 'Rẻ sườn bò ngắn lọc gân sơ', uom: 'kg', isInt: false, cost: 320000, rate: 0.0632, pkg: 'Túi hút chân không (5 kg)', pkgSize: 5, pkgUnit: 'túi' },
    { sku: '35001491', name: 'Lõi vai bò sơ chế - thịt lạnh', uom: 'kg', isInt: false, cost: 295000, rate: 0.0179, pkg: 'Túi hút chân không (5 kg)', pkgSize: 5, pkgUnit: 'túi' },
    { sku: '35002978', name: 'Gù bò bào 1.6-1.8mm', uom: 'kg', isInt: false, cost: 260000, rate: 0.0302, pkg: 'Túi hút chân không (5 kg)', pkgSize: 5, pkgUnit: 'túi' },
    { sku: '35001994', name: 'Ba chỉ heo cắt lát 3.5cm - thịt lạnh', uom: 'kg', isInt: false, cost: 168000, rate: 0.0215, pkg: 'Túi hút chân không (5 kg)', pkgSize: 5, pkgUnit: 'túi' },
    { sku: '10001139', name: 'Má heo đông lạnh', uom: 'kg', isInt: false, cost: 175000, rate: 0.0300, pkg: 'Túi hút chân không (5 kg)', pkgSize: 5, pkgUnit: 'túi' },
    { sku: '10007108', name: 'Bạch tuộc ĐL 3 con/kg', uom: 'kg', isInt: false, cost: 195000, rate: 0.0101, pkg: 'Túi cấp đông (3 kg)', pkgSize: 3, pkgUnit: 'túi' },
    { sku: '35002968', name: 'Xốt nướng Galbi/Bulgogi', uom: 'Lít', isInt: false, cost: 48000, rate: 0.0250, pkg: 'Can tiêu chuẩn (5 Lít)', pkgSize: 5, pkgUnit: 'can' },
    { sku: '10009804', name: 'Kim Chi Cải Thảo Nhập Khẩu', uom: 'kg', isInt: false, cost: 42000, rate: 0.1220, pkg: 'Thùng nhựa (10 kg)', pkgSize: 10, pkgUnit: 'thùng' },
    { sku: '10001236', name: 'Trứng gà tươi', uom: 'quả', isInt: true, cost: 3200, rate: 0.4634, pkg: 'Vỉ nhựa (30 quả)', pkgSize: 30, pkgUnit: 'vỉ' },
    { sku: '10011828', name: 'Phô mai bào Mozzarella 1kg', uom: 'kg', isInt: false, cost: 165000, rate: 0.0132, pkg: 'Gói nguyên (1 kg)', pkgSize: 1, pkgUnit: 'gói' },
    { sku: 'NL-01', name: 'Than mùn cưa ép không khói', uom: 'kg', isInt: false, cost: 18000, rate: 0.1250, pkg: 'Thùng carton (10 kg)', pkgSize: 10, pkgUnit: 'thùng' },
    { sku: 'NL-02', name: 'Cồn thạch không khói', uom: 'cốc', isInt: true, cost: 2500, rate: 0.4200, pkg: 'Thùng (60 cốc)', pkgSize: 60, pkgUnit: 'thùng' },
    { sku: 'DU-13', name: 'Bia Tiger Bạc', uom: 'lon', isInt: true, cost: 16500, rate: 0.6500, pkg: 'Thùng (24 lon)', pkgSize: 24, pkgUnit: 'thùng' },
    { sku: 'DU-17', name: 'Rượu Soju HIM trái cây', uom: 'chai', isInt: true, cost: 42000, rate: 0.1400, pkg: 'Thùng (20 chai)', pkgSize: 20, pkgUnit: 'thùng' }
];

function getCKStorageKey(customBranch) {
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
    const outletId = customBranch || (document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN1');
    return `KBBQ_CK_ORDER_${targetDate}_${outletId}`;
}

function loadCKState(customBranch) {
    try {
        const raw = localStorage.getItem(getCKStorageKey(customBranch));
        if (!raw) return { status: 'DRAFT', sentTime: null, sentBy: null, poCode: null, items: {} };
        const parsed = JSON.parse(raw);
        if (!parsed.items) parsed.items = {};
        return parsed;
    } catch (e) {
        return { status: 'DRAFT', sentTime: null, sentBy: null, poCode: null, items: {} };
    }
}

function saveCKState(state, customBranch) {
    localStorage.setItem(getCKStorageKey(customBranch), JSON.stringify(state));
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
    const outletId = customBranch || (document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN1');
    pushToBackend('/api/ck-order', {
        date: targetDate,
        outletId: outletId,
        state: state
    });
}

function saveCKItemOverride(sku, field, value) {
    const state = loadCKState();
    if (state.status === 'SENT') {
        alert('Đơn hàng này đã chốt gửi về Bếp Trung Tâm! Vui lòng bấm nút "Mở khóa sửa lại đơn" ở góc trên bên phải nếu cần điều chỉnh.');
        renderCKOrderTable();
        return;
    }

    sku = String(sku);
    const item = KEY_CK_ITEMS.find(i => String(i.sku) === sku);
    if (!item) return;

    const numVal = parseFloat(value);
    if (isNaN(numVal) || numVal < 0) {
        renderCKOrderTable();
        return;
    }

    if (!state.items[sku]) {
        state.items[sku] = {};
    }

    if (field === 'stock') {
        state.items[sku].customStock = item.isInt ? Math.round(numVal) : Math.round(numVal * 10) / 10;
        // Khi đổi tồn kho hiện tại, tự động tính lại số kiện đề xuất theo nhu cầu thực
        delete state.items[sku].customPkgCount;
    } else if (field === 'pkg') {
        state.items[sku].customPkgCount = Math.max(0, Math.round(numVal));
    }

    state.items[sku].staff = currentStaffName;
    state.items[sku].time = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });

    saveCKState(state);
    renderCKOrderTable();
    renderEODTable();
}

function removeCKItemOverride(sku) {
    const state = loadCKState();
    if (state.status === 'SENT') {
        alert('Đơn hàng đã khóa. Vui lòng mở khóa đơn hàng trước khi hoàn tác.');
        return;
    }
    sku = String(sku);
    if (state.items[sku]) {
        delete state.items[sku];
        saveCKState(state);
    }
    renderCKOrderTable();
    renderEODTable();
}

function resetAllCKOverrides() {
    const state = loadCKState();
    if (state.status === 'SENT') {
        alert('Đơn hàng đã khóa. Vui lòng mở khóa đơn hàng trước khi khôi phục mặc định.');
        return;
    }
    if (confirm('Khôi phục toàn bộ Tồn kho hiện tại và Số lượng đặt ở Tab 2 về mức tính toán mặc định?')) {
        state.items = {};
        saveCKState(state);
        renderCKOrderTable();
        renderEODTable();
    }
}

function handleSendOrderCK() {
    const state = loadCKState();
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : '';
    const outletId = document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN1';

    if (state.status === 'SENT') {
        if (confirm(`Đơn hàng ${state.poCode} đã được gửi lúc ${state.sentTime}. Bạn có muốn MỞ KHÓA để chỉnh sửa và gửi lại không?`)) {
            state.status = 'DRAFT';
            saveCKState(state);
            renderCKOrderTable();
        }
        return;
    }

    const poCode = `PO-CK-${outletId}-${targetDate.replace(/-/g, '')}`;
    const nowTime = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
    state.status = 'SENT';
    state.poCode = poCode;
    state.sentTime = nowTime;
    state.sentBy = currentStaffName;
    saveCKState(state);
    renderCKOrderTable();

    alert(`✅ Đã ký duyệt & truyền đơn hàng [${poCode}] thành công về Bếp Trung Tâm!\n• Người gửi: ${currentStaffName}\n• Giờ chốt: ${nowTime}\n• Lịch xe lạnh xuất kho: 06:00 sáng mai.`);
}

function renderCKOrderTable() {
    const tbody = document.getElementById('ckOrderTableBody');
    const finalPax = currentCalculation ? currentCalculation.finalPax : 100;
    const overrides = loadOverrides();
    const ckState = loadCKState();
    const isSent = ckState.status === 'SENT';

    // Cập nhật thanh trạng thái & nút gửi đơn
    const statusBadge = document.getElementById('ckOrderStatusBadge');
    const sendBtn = document.getElementById('btnSendOrderCK');
    if (statusBadge && sendBtn) {
        if (isSent) {
            statusBadge.className = 'erp-badge badge-ton';
            statusBadge.style.background = '#dcfce7';
            statusBadge.style.color = '#15803d';
            statusBadge.style.borderColor = '#86efac';
            statusBadge.textContent = `✅ Đã gửi đơn ${ckState.poCode} (${ckState.sentTime} - ${ckState.sentBy})`;
            sendBtn.textContent = '🔓 Mở Khóa Sửa Đơn';
            sendBtn.classList.add('btn-sent-locked');
        } else {
            statusBadge.className = 'erp-badge badge-prep';
            statusBadge.style.background = '';
            statusBadge.style.color = '';
            statusBadge.style.borderColor = '';
            statusBadge.textContent = '📝 Bản nháp (Đang mở chỉnh sửa)';
            sendBtn.textContent = '🚀 Gửi Đơn Về Bếp TT';
            sendBtn.classList.remove('btn-sent-locked');
        }
    }

    const ckEditCount = Object.keys(ckState.items || {}).length;
    const ckToolbar = document.getElementById('ckOverrideToolbar');
    const ckCountBadge = document.getElementById('ckOverrideCountBadge');
    if (ckToolbar && ckCountBadge) {
        if (ckEditCount > 0) {
            ckToolbar.style.display = 'inline-flex';
            ckCountBadge.textContent = `✏️ ${ckEditCount} mục đã chỉnh`;
        } else {
            ckToolbar.style.display = 'none';
        }
    }

    let totalValue = 0;
    let html = '';

    KEY_CK_ITEMS.forEach(item => {
        const skuStr = String(item.sku);
        const tab1Ov = overrides[skuStr];
        const isTab1Edited = tab1Ov && tab1Ov.isOverridden;

        const ckItemOv = ckState.items[skuStr] || {};
        const hasStockEdit = ckItemOv.customStock !== undefined;
        const hasPkgEdit = ckItemOv.customPkgCount !== undefined;
        const isRowEdited = isTab1Edited || hasStockEdit || hasPkgEdit;

        const baseDemand = item.isInt ? Math.round(finalPax * item.rate) : Math.round(finalPax * item.rate * 10) / 10;
        const tomorrowDemand = isTab1Edited
            ? (item.isInt ? Math.round(tab1Ov.manualTotal) : Math.round(tab1Ov.manualTotal * 10) / 10)
            : baseDemand;

        const minSS = item.isInt ? Math.round(baseDemand * 0.8) : Math.round(baseDemand * 0.8 * 10) / 10;
        const defaultStock = item.isInt ? Math.round(minSS * 0.4) : Math.round(minSS * 0.4 * 10) / 10;
        const currentStock = hasStockEdit ? ckItemOv.customStock : defaultStock;

        const netNeeded = Math.max(0, item.isInt
            ? Math.round(tomorrowDemand + minSS - currentStock)
            : Math.round((tomorrowDemand + minSS - currentStock) * 10) / 10);

        const autoPkgCount = Math.ceil(netNeeded / item.pkgSize);
        const pkgCount = hasPkgEdit ? ckItemOv.customPkgCount : autoPkgCount;
        const finalOrderQty = pkgCount * item.pkgSize;
        const lineTotal = finalOrderQty * item.cost;
        totalValue += lineTotal;

        const stepAttr = item.isInt ? '1' : '0.5';

        let statusHtml = '';
        if (isSent) {
            statusHtml = `<span class="status-dot green"></span> <strong style="color:#15803d;">Đã chốt (${ckState.sentTime})</strong>`;
        } else if (pkgCount === 0) {
            statusHtml = `<span class="status-dot"></span> <span style="color:#64748b;">Đủ tồn (Không đặt)</span>`;
        } else {
            statusHtml = `<span class="status-dot green"></span> Chờ gửi đơn`;
        }

        html += `
            <tr class="${isRowEdited ? 'cell-edited' : ''}" data-sku="${skuStr}">
                <td class="col-sku">${item.sku}</td>
                <td>
                    <strong>${item.name}</strong>
                    ${isTab1Edited ? `<div class="override-tag" style="text-align:left;">🔗 Đồng bộ từ sửa dự trù Tab 1 (${tab1Ov.staff || 'NV'})</div>` : ''}
                    ${(hasStockEdit || hasPkgEdit) ? `<div class="override-tag" style="text-align:left;">✏️ Đã chỉnh đơn CK (${ckItemOv.staff || 'NV'} - ${ckItemOv.time || ''})</div>` : ''}
                </td>
                <td class="col-peach col-editable ${hasStockEdit ? 'cell-edited' : ''}">
                    <div class="edit-cell-wrap">
                        <input type="number"
                               class="erp-cell-input ck-stock-input"
                               data-sku="${skuStr}"
                               step="${stepAttr}"
                               min="0"
                               ${isSent ? 'disabled' : ''}
                               value="${currentStock}"
                               title="Nhập số lượng tồn thực tế hiện có tại kho chi nhánh (${item.uom})">
                        <span style="font-size:11px; color:#64748b; min-width:24px;">${item.uom}</span>
                    </div>
                </td>
                <td class="text-right" style="color:#d97706; font-weight:600;">${minSS} ${item.uom}</td>
                <td class="text-right">
                    <strong>${tomorrowDemand} ${item.uom}</strong>
                    ${isTab1Edited ? '<span title="Số lượng đã sửa tay ở Tab 1">✏️</span>' : ''}
                </td>
                <td class="text-right" style="color:#dc2626;"><strong>${netNeeded} ${item.uom}</strong></td>
                <td><span class="badge-tag badge-prep">${item.pkg}</span></td>
                <td class="col-peach col-editable ${hasPkgEdit ? 'cell-edited' : ''}">
                    <div class="edit-cell-wrap">
                        <div class="ck-pkg-stepper">
                            <button type="button" class="btn-pkg-step" data-sku="${skuStr}" data-dir="-1" ${isSent || pkgCount <= 0 ? 'disabled' : ''} title="Giảm 1 ${item.pkgUnit}">−</button>
                            <input type="number"
                                   class="erp-cell-input ck-pkg-input"
                                   data-sku="${skuStr}"
                                   step="1"
                                   min="0"
                                   ${isSent ? 'disabled' : ''}
                                   value="${pkgCount}"
                                   title="Số ${item.pkgUnit} đặt Bếp Trung Tâm (Mặc định đề xuất: ${autoPkgCount} ${item.pkgUnit})">
                            <button type="button" class="btn-pkg-step" data-sku="${skuStr}" data-dir="1" ${isSent ? 'disabled' : ''} title="Tăng 1 ${item.pkgUnit}">+</button>
                        </div>
                        ${(hasStockEdit || hasPkgEdit) && !isSent ? `<button type="button" class="btn-revert-override btn-revert-ck" data-sku="${skuStr}" title="Khôi phục mặc định dòng này">↺</button>` : ''}
                    </div>
                    <div class="ck-unit-sub">= <strong>${finalOrderQty} ${item.uom}</strong> (${pkgCount} ${item.pkgUnit})</div>
                </td>
                <td class="text-right">${item.cost.toLocaleString('vi-VN')} đ</td>
                <td class="text-right val-total">${lineTotal.toLocaleString('vi-VN')} đ</td>
                <td>${statusHtml}</td>
            </tr>
        `;
    });

    document.getElementById('ckTotalOrderValue').textContent = `${totalValue.toLocaleString('vi-VN')} VNĐ`;
    document.getElementById('orderCountBadge').textContent = `${KEY_CK_ITEMS.length} mặt hàng`;
    tbody.innerHTML = html;

    // Gán sự kiện chỉnh sửa Tồn Kho Hiện Tại
    tbody.querySelectorAll('.ck-stock-input').forEach(input => {
        input.addEventListener('change', (e) => {
            saveCKItemOverride(e.target.dataset.sku, 'stock', e.target.value);
        });
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') e.target.blur();
        });
    });

    // Gán sự kiện chỉnh sửa trực tiếp ô Số Kiện Đặt
    tbody.querySelectorAll('.ck-pkg-input').forEach(input => {
        input.addEventListener('change', (e) => {
            saveCKItemOverride(e.target.dataset.sku, 'pkg', e.target.value);
        });
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') e.target.blur();
        });
    });

    // Gán sự kiện nút cộng/trừ (+/-) số kiện đặt
    tbody.querySelectorAll('.btn-pkg-step').forEach(btn => {
        btn.addEventListener('click', () => {
            const sku = btn.dataset.sku;
            const dir = parseInt(btn.dataset.dir) || 0;
            const input = tbody.querySelector(`.ck-pkg-input[data-sku="${sku}"]`);
            if (!input) return;
            const currentPkg = parseInt(input.value) || 0;
            const nextPkg = Math.max(0, currentPkg + dir);
            saveCKItemOverride(sku, 'pkg', nextPkg);
        });
    });

    // Gán sự kiện hoàn tác dòng CK
    tbody.querySelectorAll('.btn-revert-ck').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            removeCKItemOverride(btn.dataset.sku);
        });
    });
}

// ==========================================================================
// 7. QUẢN LÝ & RENDER TAB 3: PHIẾU VAY MƯỢN NỘI BỘ (PERSISTENT IST & EOD SYNC)
// ==========================================================================
function getISTStorageKey() {
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
    return `KBBQ_IST_LIST_${targetDate}`;
}

function loadISTList() {
    try {
        const raw = localStorage.getItem(getISTStorageKey());
        if (!raw) {
            // Khởi tạo từ bản sao DEFAULT_IST_LIST cho ngày mới
            return JSON.parse(JSON.stringify(DEFAULT_IST_LIST));
        }
        return JSON.parse(raw);
    } catch (e) {
        return JSON.parse(JSON.stringify(DEFAULT_IST_LIST));
    }
}

function saveISTList(list) {
    localStorage.setItem(getISTStorageKey(), JSON.stringify(list));
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
    pushToBackend('/api/ist', {
        date: targetDate,
        action: 'SAVE',
        list: list
    });
}

function confirmISTDelivery(istId) {
    const list = loadISTList();
    const target = list.find(i => i.id === istId);
    if (!target) return;

    target.statusCode = 'COMPLETED';
    target.status = `✅ Đã nhận đủ hàng & Cấn trừ EOD (${new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })})`;
    saveISTList(list);
    renderISTCards();
    renderEODTable();
}

function deleteISTItem(istId) {
    if (!confirm(`Bạn có chắc muốn hủy / xóa phiếu điều chuyển [${istId}]? Số liệu Mượn/Cho mượn bên Tab 4 sẽ tự động hoàn trả.`)) {
        return;
    }
    const list = loadISTList().filter(i => i.id !== istId);
    saveISTList(list);
    renderISTCards();
    renderEODTable();
}

function resetISTToDefault() {
    if (confirm('Khôi phục danh sách Phiếu Vay Mượn Nội Bộ về 2 phiếu mẫu mặc định?')) {
        localStorage.removeItem(getISTStorageKey());
        const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
        pushToBackend('/api/ist', {
            date: targetDate,
            action: 'RESET'
        });
        renderISTCards();
        renderEODTable();
    }
}

function renderISTCards() {
    const container = document.getElementById('istCardsContainer');
    const filterByOutlet = document.getElementById('chkFilterISTByOutlet') ? document.getElementById('chkFilterISTByOutlet').checked : false;
    const currentOutlet = document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN2';
    const allList = loadISTList();

    let displayList = allList;
    if (filterByOutlet && ['CN1', 'CN2', 'CN3', 'CN4'].includes(currentOutlet)) {
        displayList = allList.filter(ist => ist.lenderCode === currentOutlet || ist.borrowerCode === currentOutlet);
    }

    const badge = document.getElementById('istCountBadge');
    if (badge) {
        badge.textContent = `${allList.length} phiếu`;
    }

    if (displayList.length === 0) {
        container.innerHTML = `
            <div style="grid-column: 1 / -1; text-align: center; padding: 36px; background: #ffffff; border: 1px dashed #cbd5e1; border-radius: 12px; color: #64748b;">
                Không có phiếu điều chuyển nội bộ nào ${filterByOutlet ? `liên quan đến <strong>${currentOutlet}</strong>` : ''} trong ngày này.
            </div>
        `;
        return;
    }

    let html = '';
    displayList.forEach(ist => {
        const isTransit = ist.statusCode === 'IN_TRANSIT';
        html += `
            <div class="ist-card ${ist.urgency}" data-id="${ist.id}">
                <div class="ist-card-top">
                    <div>
                        <span class="ist-code">${ist.id}</span>
                        <span style="font-size:0.75rem; color:#64748b; margin-left:8px;">Giờ: ${ist.time}</span>
                        ${ist.sku ? `<span class="erp-badge badge-prep" style="margin-left:6px;">SKU: ${ist.sku}</span>` : ''}
                    </div>
                    <span class="ist-urgency-badge ${ist.urgency}">${ist.urgencyText}</span>
                </div>

                <div class="ist-route">
                    <div class="route-node">
                        <div class="route-label">Chi Nhánh Xuất (Cho mượn -)</div>
                        <div class="route-name">${ist.lender}</div>
                    </div>
                    <div class="route-arrow">➔</div>
                    <div class="route-node">
                        <div class="route-label">Chi Nhánh Nhận (Mượn +)</div>
                        <div class="route-name">${ist.borrower}</div>
                    </div>
                </div>

                <div class="ist-details">
                    <div class="ist-item-row">
                        <span>Mặt hàng mượn: <strong>${ist.item}</strong></span>
                        <span class="ist-item-qty">${ist.qty}</span>
                    </div>
                    <div class="ist-reason">Lý do: "${ist.reason}"</div>
                    ${ist.staff ? `<div style="font-size:11px; color:#64748b; margin-top:4px;">Người lập/duyệt: <strong>${ist.staff}</strong></div>` : ''}
                </div>

                <div class="ist-footer">
                    <span>Trạng thái: <strong class="status-accounting" style="color:${isTransit ? '#d97706' : '#15803d'};">${ist.status}</strong></span>
                    <span>🔗 Đã liên kết Tab 4 (EOD)</span>
                </div>

                <div class="ist-action-bar">
                    ${isTransit ? `<button type="button" class="btn-ist-confirm" data-id="${ist.id}">✅ Xác nhận Đã Nhận Hàng</button>` : ''}
                    <button type="button" class="btn-ist-delete" data-id="${ist.id}" title="Hủy phiếu này và hoàn lại tồn kho EOD">🗑️ Hủy phiếu</button>
                </div>
            </div>
        `;
    });

    container.innerHTML = html;

    container.querySelectorAll('.btn-ist-confirm').forEach(btn => {
        btn.addEventListener('click', () => confirmISTDelivery(btn.dataset.id));
    });
    container.querySelectorAll('.btn-ist-delete').forEach(btn => {
        btn.addEventListener('click', () => deleteISTItem(btn.dataset.id));
    });
}

// ==========================================================================
// 8. QUẢN LÝ & RENDER TAB 4: KIỂM KÊ CUỐI NGÀY & THẤT THOÁT (CROSS-TAB EOD ENGINE)
// ==========================================================================
const BASE_EOD_SKUS = [
    'NVL-BO-01', // Ba chỉ bò Mỹ cuộn nướng (kg)
    '35001769',  // Rẻ sườn bò ngắn lọc gân sơ (kg)
    '35001491',  // Lõi vai bò sơ chế - thịt lạnh (kg)
    '10001139',  // Má heo đông lạnh (kg)
    '10009804',  // Kim Chi Cải Thảo Nhập Khẩu (kg)
    '10001236',  // Trứng gà tươi (quả)
    'NL-01',     // Than mùn cưa ép không khói (kg)
    'DU-13',     // Bia Tiger Bạc (lon)
    'DU-17'      // Rượu Soju HIM trái cây (chai)
];

function getEODStorageKey() {
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
    return `KBBQ_EOD_AUDIT_${targetDate}`;
}

function loadEODState() {
    try {
        const raw = localStorage.getItem(getEODStorageKey());
        if (!raw) return { locked: false, lockedTime: null, lockedBy: null, records: {} };
        const parsed = JSON.parse(raw);
        if (!parsed.records) parsed.records = {};
        return parsed;
    } catch (e) {
        return { locked: false, lockedTime: null, lockedBy: null, records: {} };
    }
}

function saveEODState(state) {
    localStorage.setItem(getEODStorageKey(), JSON.stringify(state));
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : 'default';
    pushToBackend('/api/eod', {
        date: targetDate,
        state: state
    });
}

function saveEODOverride(branchCode, sku, field, value) {
    const state = loadEODState();
    if (state.locked) {
        alert('Biên bản kiểm kê 22h30 đã khóa sổ! Vui lòng bấm nút "Mở Khóa Sổ" ở góc trên bên phải nếu cần sửa lại.');
        renderEODTable();
        return;
    }

    const item = KEY_CK_ITEMS.find(i => String(i.sku) === String(sku));
    if (!item) return;

    const numVal = parseFloat(value);
    if (isNaN(numVal) || numVal < 0) {
        renderEODTable();
        return;
    }

    const recKey = `${branchCode}_${sku}`;
    if (!state.records[recKey]) {
        state.records[recKey] = {};
    }

    const cleanVal = item.isInt ? Math.round(numVal) : Math.round(numVal * 10) / 10;
    if (field === 'rcv') {
        state.records[recKey].customRcv = cleanVal;
    } else if (field === 'act') {
        state.records[recKey].customAct = cleanVal;
    }

    state.records[recKey].staff = currentStaffName;
    state.records[recKey].time = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });

    saveEODState(state);
    renderEODTable();
    renderAnalyticsTab();
}

function removeEODOverride(branchCode, sku) {
    const state = loadEODState();
    if (state.locked) {
        alert('Biên bản kiểm kê đã khóa sổ. Vui lòng mở khóa trước khi hoàn tác.');
        return;
    }
    const recKey = `${branchCode}_${sku}`;
    if (state.records[recKey]) {
        delete state.records[recKey];
        saveEODState(state);
    }
    renderEODTable();
    renderAnalyticsTab();
}

function resetAllEODOverrides() {
    const state = loadEODState();
    if (state.locked) {
        alert('Biên bản kiểm kê đã khóa sổ. Vui lòng mở khóa trước khi khôi phục mặc định.');
        return;
    }
    if (confirm('Khôi phục toàn bộ số liệu Nhập CK và Đếm Thực Tế ở Tab 4 về mức đối soát mặc định?')) {
        state.records = {};
        saveEODState(state);
        renderEODTable();
        renderAnalyticsTab();
    }
}

function handleLockEOD() {
    const state = loadEODState();
    if (state.locked) {
        if (confirm(`Sổ kiểm kê cuối ngày đã chốt lúc ${state.lockedTime} bởi ${state.lockedBy}. Bạn có muốn MỞ KHÓA để chỉnh sửa lại không?`)) {
            state.locked = false;
            saveEODState(state);
            renderEODTable();
        }
        return;
    }

    const nowTime = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
    state.locked = true;
    state.lockedTime = nowTime;
    state.lockedBy = currentStaffName;
    saveEODState(state);
    renderEODTable();
    alert(`✍️ Đã ký xác nhận & khóa sổ Kiểm Kê Cuối Ngày (EOD 22h30) thành công!\n• Người chốt sổ: ${currentStaffName}\n• Thời gian: ${nowTime}`);
}

function syncEodActualToCKStock() {
    const currentOutlet = document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN2';
    const targetBranches = ['CN1', 'CN2', 'CN3', 'CN4'].includes(currentOutlet) ? [currentOutlet] : ['CN1', 'CN2', 'CN3', 'CN4'];

    const lastComputed = window.__LAST_EOD_COMPUTED_MAP || {};
    let syncedCount = 0;

    targetBranches.forEach(brCode => {
        const ckState = loadCKState(brCode);
        if (ckState.status === 'SENT') return; // Không ghi đè đơn đã khóa gửi

        KEY_CK_ITEMS.forEach(item => {
            const key = `${brCode}_${item.sku}`;
            if (lastComputed[key] !== undefined) {
                if (!ckState.items[item.sku]) ckState.items[item.sku] = {};
                ckState.items[item.sku].customStock = lastComputed[key];
                delete ckState.items[item.sku].customPkgCount;
                ckState.items[item.sku].staff = `${currentStaffName} (Từ EOD Tab 4)`;
                ckState.items[item.sku].time = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
                syncedCount++;
            }
        });
        saveCKState(ckState, brCode);
    });

    renderCKOrderTable();
    alert(`🔄 Đã đồng bộ tồn kho thực tế cuối ngày (Tab 4) sang Tồn Kho Hiện Tại của Bếp Trung Tâm (Tab 2) cho ${targetBranches.join(', ')}!\n• Số lượng đặt hàng ngày mai ở Tab 2 đã được tính toán lại tương ứng.`);
}

function renderEODTable() {
    const tbody = document.getElementById('eodTableBody');
    if (!tbody) return;

    const finalPax = currentCalculation ? currentCalculation.finalPax : 100;
    const istList = loadISTList();
    const eodState = loadEODState();
    const isLocked = eodState.locked;

    // Cập nhật trạng thái khóa sổ trên Header Tab 4
    const statusBadge = document.getElementById('eodStatusBadge');
    const lockBtn = document.getElementById('btnLockEOD');
    if (statusBadge && lockBtn) {
        if (isLocked) {
            statusBadge.className = 'erp-badge badge-ton';
            statusBadge.style.background = '#dcfce7';
            statusBadge.style.color = '#15803d';
            statusBadge.style.borderColor = '#86efac';
            statusBadge.textContent = `🔒 Đã chốt sổ 22h30 (${eodState.lockedTime} - ${eodState.lockedBy})`;
            lockBtn.textContent = '🔓 Mở Khóa Sổ';
            lockBtn.classList.add('btn-sent-locked');
        } else {
            statusBadge.className = 'erp-badge badge-prep';
            statusBadge.style.background = '';
            statusBadge.style.color = '';
            statusBadge.style.borderColor = '';
            statusBadge.textContent = '📝 Đang mở kiểm kê (Chưa khóa sổ)';
            lockBtn.textContent = '✍️ Chốt Sổ 22h30';
            lockBtn.classList.remove('btn-sent-locked');
        }
    }

    const editCount = Object.keys(eodState.records || {}).length;
    const eodToolbar = document.getElementById('eodOverrideToolbar');
    const eodEditBadge = document.getElementById('eodEditCountBadge');
    if (eodToolbar && eodEditBadge) {
        if (editCount > 0) {
            eodToolbar.style.display = 'inline-flex';
            eodEditBadge.textContent = `✏️ ${editCount} dòng đã kiểm`;
        } else {
            eodToolbar.style.display = 'none';
        }
    }

    // Tự động bao gồm mọi mặt hàng có phát sinh phiếu IST trong ngày vào danh sách kiểm kê
    const activeSkusSet = new Set(BASE_EOD_SKUS);
    istList.forEach(ist => {
        if (ist.sku) activeSkusSet.add(String(ist.sku));
    });
    const eodItems = KEY_CK_ITEMS.filter(item => activeSkusSet.has(String(item.sku)));

    // Lọc chi nhánh hiển thị
    const filterMode = document.getElementById('eodOutletFilter') ? document.getElementById('eodOutletFilter').value : 'ALL';
    const currentHeaderOutlet = document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN2';
    const onlyVariance = document.getElementById('chkOnlyVarianceEOD') ? document.getElementById('chkOnlyVarianceEOD').checked : false;

    let branchesToRender = OUTLETS_META;
    if (filterMode === 'CURRENT' && ['CN1', 'CN2', 'CN3', 'CN4'].includes(currentHeaderOutlet)) {
        branchesToRender = OUTLETS_META.filter(o => o.code === currentHeaderOutlet);
    }

    const eodTabBadge = document.getElementById('eodCountBadge');
    if (eodTabBadge) {
        eodTabBadge.textContent = `${branchesToRender.length} CN (${ branchesToRender.length * eodItems.length } dòng)`;
    }

    // Hệ số quy mô mẫu nhẹ giữa 4 chi nhánh khi xem toàn chuỗi
    const branchScale = { 'CN1': 1.05, 'CN2': 1.00, 'CN3': 0.90, 'CN4': 0.85 };

    let totalVarianceVnd = 0;
    let html = '';
    const computedActualMap = {};

    branchesToRender.forEach(branch => {
        const brCode = branch.code;
        const scale = (brCode === currentHeaderOutlet) ? 1.0 : (branchScale[brCode] || 1.0);
        const brPax = Math.round(finalPax * scale);

        const tab1Overrides = loadOverrides(brCode);
        const tab2CKState = loadCKState(brCode);

        eodItems.forEach((item, idx) => {
            const skuStr = String(item.sku);
            const recKey = `${brCode}_${skuStr}`;
            const eodRec = eodState.records[recKey] || {};

            // 1. Lấy dữ liệu Dự trù / Bán POS từ Tab 1 (có tính override của Tab 1)
            const tab1Ov = tab1Overrides[skuStr];
            const isTab1Edited = tab1Ov && tab1Ov.isOverridden;
            const rawForecast = brPax * item.rate;
            const soldQty = isTab1Edited
                ? (item.isInt ? Math.round(tab1Ov.manualTotal) : Math.round(tab1Ov.manualTotal * 10) / 10)
                : (item.isInt ? Math.round(rawForecast) : Math.round(rawForecast * 10) / 10);

            // 2. Tồn đầu ca (25% định mức chuẩn như Tab 1)
            let begQty = item.isInt ? Math.round(rawForecast * 0.25) : Math.round(rawForecast * 0.25 * 10) / 10;
            if (begQty <= 0) begQty = item.isInt ? 2 : 1.0;

            // 3. Nhập Bếp Trung Tâm (Lấy từ Số Lượng Đặt ở Tab 2 hoặc chỉnh tay ở Tab 4)
            const minSS = item.isInt ? Math.round(rawForecast * 0.8) : Math.round(rawForecast * 0.8 * 10) / 10;
            const ckItemOv = (tab2CKState.items && tab2CKState.items[skuStr]) ? tab2CKState.items[skuStr] : {};
            const ckStock = ckItemOv.customStock !== undefined ? ckItemOv.customStock : (item.isInt ? Math.round(minSS * 0.4) : Math.round(minSS * 0.4 * 10) / 10);
            const netNeedCK = Math.max(0, soldQty + minSS - ckStock);
            const autoPkgCK = Math.ceil(netNeedCK / item.pkgSize);
            const pkgCountCK = ckItemOv.customPkgCount !== undefined ? ckItemOv.customPkgCount : autoPkgCK;
            const defaultRcvFromTab2 = pkgCountCK * item.pkgSize;

            const hasRcvEdit = eodRec.customRcv !== undefined;
            const rcvQty = hasRcvEdit ? eodRec.customRcv : defaultRcvFromTab2;

            // 4. Tổng hợp Mượn (+) và Cho Mượn (-) trực tiếp từ danh sách Phiếu IST ở Tab 3
            let borIn = 0;
            let borOut = 0;
            const borInIds = [];
            const borOutIds = [];
            istList.forEach(ist => {
                if (String(ist.sku) === skuStr) {
                    const q = parseFloat(ist.qtyNum) || 0;
                    if (ist.borrowerCode === brCode) {
                        borIn += q;
                        borInIds.push(ist.id);
                    }
                    if (ist.lenderCode === brCode) {
                        borOut += q;
                        borOutIds.push(ist.id);
                    }
                }
            });
            borIn = item.isInt ? Math.round(borIn) : Math.round(borIn * 10) / 10;
            borOut = item.isInt ? Math.round(borOut) : Math.round(borOut * 10) / 10;

            // 5. Tính Tồn Lý Thuyết = Tồn Đầu + Nhập CK + Mượn - Cho Mượn - Bán POS
            const rawTheo = begQty + rcvQty + borIn - borOut - soldQty;
            const theoQty = item.isInt ? Math.round(rawTheo) : Math.round(rawTheo * 10) / 10;

            // 6. Số Đếm Thực Tế (Mặc định mô phỏng hao hụt cắt thái nhẹ ở 1-2 món để demo trực quan, hoặc lấy từ eodRec.customAct)
            let defaultAct = theoQty;
            if (!item.isInt && idx === 0 && brCode === 'CN1') defaultAct = Math.round((theoQty - 0.3) * 10) / 10;
            if (item.isInt && skuStr === 'DU-13' && brCode === 'CN2') defaultAct = theoQty - 2;

            const hasActEdit = eodRec.customAct !== undefined;
            const actQty = hasActEdit ? eodRec.customAct : defaultAct;
            computedActualMap[recKey] = actQty;

            // 7. Tính Chênh Lệch & Giá trị tiền kiểm toán
            const diffNum = item.isInt ? Math.round(actQty - theoQty) : Math.round((actQty - theoQty) * 10) / 10;
            const diffVnd = Math.round(diffNum * item.cost);
            totalVarianceVnd += diffVnd;

            if (onlyVariance && Math.abs(diffNum) < 0.001) {
                return;
            }

            const diffDisplay = diffNum === 0 ? '0' : (diffNum > 0 ? `+${diffNum}` : `${diffNum}`);
            const diffColor = diffNum < 0 ? '#dc2626' : (diffNum > 0 ? '#d97706' : '#15803d');

            let statusText = '';
            let valBadgeClass = 'eod-val-ok';
            let rowHighlightClass = '';

            if (diffNum === 0) {
                statusText = '✅ Khớp 100%';
                valBadgeClass = 'eod-val-ok';
            } else if (Math.abs(diffVnd) <= 60000 && !item.isInt) {
                statusText = `✅ Trong ngưỡng cắt thái (${diffDisplay} ${item.uom})`;
                valBadgeClass = 'eod-val-ok';
            } else if (diffVnd < 0) {
                statusText = `🚨 Hao hụt / Thất thoát (${diffDisplay} ${item.uom})`;
                valBadgeClass = 'eod-val-loss';
                rowHighlightClass = 'eod-row-loss';
            } else {
                statusText = `⚠️ Dư tồn / Cắt non định lượng (${diffDisplay} ${item.uom})`;
                valBadgeClass = 'eod-val-gain';
                rowHighlightClass = 'eod-row-surplus';
            }

            if (hasRcvEdit || hasActEdit) {
                rowHighlightClass = 'cell-edited';
            }

            const vndFormatted = diffVnd === 0 ? '0 đ' : `${diffVnd > 0 ? '+' : ''}${diffVnd.toLocaleString('vi-VN')} đ`;
            const stepAttr = item.isInt ? '1' : '0.1';

            html += `
                <tr class="${rowHighlightClass}" data-branch="${brCode}" data-sku="${skuStr}">
                    <td><strong>${branch.label}</strong></td>
                    <td class="col-sku">${item.sku}</td>
                    <td>
                        <strong>${item.name}</strong>
                        ${isTab1Edited ? `<div class="override-tag" style="text-align:left;">🔗 Bán POS theo dự trù sửa tay Tab 1</div>` : ''}
                        ${(ckItemOv.customPkgCount !== undefined && !hasRcvEdit) ? `<div class="override-tag" style="text-align:left;">🚚 Nhập CK đồng bộ từ đơn đặt Tab 2</div>` : ''}
                        ${(hasRcvEdit || hasActEdit) ? `<div class="override-tag" style="text-align:left;">✏️ Đã kiểm (${eodRec.staff || 'NV'} - ${eodRec.time || ''})</div>` : ''}
                    </td>
                    <td class="text-center">${item.uom}</td>
                    <td class="text-right">${begQty}</td>
                    <td class="col-peach col-editable ${hasRcvEdit ? 'cell-edited' : ''}">
                        <div class="edit-cell-wrap">
                            <input type="number"
                                   class="erp-cell-input eod-rcv-input"
                                   data-branch="${brCode}"
                                   data-sku="${skuStr}"
                                   step="${stepAttr}"
                                   min="0"
                                   ${isLocked ? 'disabled' : ''}
                                   value="${rcvQty}"
                                   title="Lượng nhập từ Bếp Trung Tâm (Mặc định lấy từ Tab 2: ${defaultRcvFromTab2} ${item.uom})">
                        </div>
                    </td>
                    <td class="text-right" style="color:#15803d; font-weight:700;" title="${borInIds.length ? 'Phiếu IST: ' + borInIds.join(', ') : 'Không có phiếu mượn vào'}">
                        ${borIn > 0 ? `+${borIn} 🔗` : '—'}
                    </td>
                    <td class="text-right" style="color:#dc2626; font-weight:700;" title="${borOutIds.length ? 'Phiếu IST: ' + borOutIds.join(', ') : 'Không có phiếu cho mượn'}">
                        ${borOut > 0 ? `-${borOut} 🔗` : '—'}
                    </td>
                    <td class="text-right" title="Lượng tiêu thụ theo khách đón & định mức Tab 1">${soldQty}</td>
                    <td class="text-right"><strong>${theoQty}</strong></td>
                    <td class="col-peach col-editable ${hasActEdit ? 'cell-edited' : ''}">
                        <div class="edit-cell-wrap">
                            <input type="number"
                                   class="erp-cell-input eod-act-input"
                                   data-branch="${brCode}"
                                   data-sku="${skuStr}"
                                   step="${stepAttr}"
                                   min="0"
                                   ${isLocked ? 'disabled' : ''}
                                   value="${actQty}"
                                   title="Nhập số đếm tồn kho thực tế lúc 22h30 (${item.uom})">
                            ${(hasRcvEdit || hasActEdit) && !isLocked ? `<button type="button" class="btn-revert-override btn-revert-eod" data-branch="${brCode}" data-sku="${skuStr}" title="Khôi phục dòng này">↺</button>` : ''}
                        </div>
                    </td>
                    <td class="text-right" style="color:${diffColor}; font-weight:800;">${diffDisplay}</td>
                    <td>
                        <span style="font-size:0.75rem;">${statusText}</span>
                        <span class="eod-val-tag ${valBadgeClass}">${vndFormatted}</span>
                    </td>
                </tr>
            `;
        });
    });

    window.__LAST_EOD_COMPUTED_MAP = computedActualMap;

    const totalVarEl = document.getElementById('eodTotalVarianceValue');
    if (totalVarEl) {
        const prefix = totalVarianceVnd > 0 ? '+' : '';
        totalVarEl.textContent = `${prefix}${totalVarianceVnd.toLocaleString('vi-VN')} VNĐ`;
        totalVarEl.style.color = totalVarianceVnd < 0 ? '#dc2626' : (totalVarianceVnd > 0 ? '#d97706' : '#15803d');
    }

    if (!html) {
        tbody.innerHTML = `<tr><td colspan="13" class="text-center" style="padding: 32px; color: #64748b;">Không có dòng kiểm kê nào bị lệch so với tồn lý thuyết!</td></tr>`;
        return;
    }

    tbody.innerHTML = html;

    // Gán sự kiện chỉnh sửa Nhập CK tại Tab 4
    tbody.querySelectorAll('.eod-rcv-input').forEach(input => {
        input.addEventListener('change', (e) => {
            saveEODOverride(e.target.dataset.branch, e.target.dataset.sku, 'rcv', e.target.value);
        });
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') e.target.blur();
        });
    });

    // Gán sự kiện chỉnh sửa Đếm Thực Tế 22h30 tại Tab 4
    tbody.querySelectorAll('.eod-act-input').forEach(input => {
        input.addEventListener('change', (e) => {
            saveEODOverride(e.target.dataset.branch, e.target.dataset.sku, 'act', e.target.value);
        });
        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') e.target.blur();
        });
    });

    // Gán sự kiện hoàn tác dòng EOD
    tbody.querySelectorAll('.btn-revert-eod').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            removeEODOverride(btn.dataset.branch, btn.dataset.sku);
        });
    });
}

// ==========================================================================
// 8.5. QUẢN LÝ & RENDER TAB 5: PHÂN TÍCH MENU ENGINEERING & AI TỰ HỌC BOM
// ==========================================================================
const KBBQ_MENU_DISHES = [
    { sku: '35001769', dishName: 'Dẻ sườn bò Mỹ nướng sốt Galbi Hoàng Gia', portionG: 180, unitLabel: 'đĩa (180g)', rawCostPerKg: 320000, sellingPrice: 169000, baseOrderRate: 0.35 },
    { sku: 'NVL-BO-01', dishName: 'Ba chỉ bò Mỹ cuộn nấm kim châm nướng', portionG: 160, unitLabel: 'đĩa (160g)', rawCostPerKg: 185000, sellingPrice: 89000, baseOrderRate: 0.42 },
    { sku: '35001491', dishName: 'Lõi vai bò Mỹ thượng hạng (Chuck Eye Roll)', portionG: 150, unitLabel: 'đĩa (150g)', rawCostPerKg: 295000, sellingPrice: 149000, baseOrderRate: 0.22 },
    { sku: '35002978', dishName: 'Gù bò Mỹ hoa tuyết nướng bơ tỏi', portionG: 150, unitLabel: 'đĩa (150g)', rawCostPerKg: 260000, sellingPrice: 129000, baseOrderRate: 0.25 },
    { sku: '35001994', dishName: 'Ba chỉ heo tươi nướng tảng Samgyeopsal', portionG: 180, unitLabel: 'đĩa (180g)', rawCostPerKg: 168000, sellingPrice: 79000, baseOrderRate: 0.38 },
    { sku: '10001139', dishName: 'Má heo Iberico nướng muối ớt Hàn Quốc', portionG: 150, unitLabel: 'đĩa (150g)', rawCostPerKg: 175000, sellingPrice: 115000, baseOrderRate: 0.16 },
    { sku: '10007108', dishName: 'Bạch tuộc đại dương nướng sốt cay Gochujang', portionG: 150, unitLabel: 'đĩa (150g)', rawCostPerKg: 195000, sellingPrice: 69000, baseOrderRate: 0.12 },
    { sku: '10011828', dishName: 'Khay Phô mai Mozzarella kéo sợi đút lò', portionG: 100, unitLabel: 'khay (100g)', rawCostPerKg: 165000, sellingPrice: 59000, baseOrderRate: 0.18 },
    { sku: '10009804', dishName: 'Thố Canh Kim Chi đậu phụ non thịt heo (Jjigae)', portionG: 200, unitLabel: 'thố (200g)', rawCostPerKg: 42000, sellingPrice: 45000, baseOrderRate: 0.34 },
    { sku: '10001236', dishName: 'Thố Trứng hấp phồng kiểu Hàn (Gyeran-jjim)', portionG: 2, unitLabel: 'thố (2 quả)', rawCostPerKg: 3200, sellingPrice: 39000, baseOrderRate: 0.15, isPiece: true },
    { sku: 'DU-13', dishName: 'Bia Tiger Bạc ướp lạnh (Crystal Cold)', portionG: 1, unitLabel: 'lon (330ml)', rawCostPerKg: 16500, sellingPrice: 39000, baseOrderRate: 0.65, isPiece: true },
    { sku: 'DU-17', dishName: 'Rượu Soju HIM vị Đào / Nho xanh', portionG: 1, unitLabel: 'chai (360ml)', rawCostPerKg: 42000, sellingPrice: 119000, baseOrderRate: 0.19, isPiece: true }
];

function loadBOMCalibrations() {
    try {
        const raw = localStorage.getItem('KBBQ_BOM_CALIBRATIONS');
        return raw ? JSON.parse(raw) : {};
    } catch (e) {
        return {};
    }
}

function saveBOMCalibrationsState(calMap) {
    localStorage.setItem('KBBQ_BOM_CALIBRATIONS', JSON.stringify(calMap));
}

function syncBOMCalibrationsToMemory() {
    const calMap = loadBOMCalibrations();

    ERP_CATALOG.forEach(item => {
        if (item.base_rate === undefined) {
            item.base_rate = item.rate_per_pax;
        }
        const sku = String(item.sku);
        if (calMap[sku] && calMap[sku].calibratedRate !== undefined) {
            item.rate_per_pax = Number(calMap[sku].calibratedRate);
        } else {
            item.rate_per_pax = Number(item.base_rate);
        }
    });

    KEY_CK_ITEMS.forEach(item => {
        if (item.base_rate === undefined) {
            item.base_rate = item.rate;
        }
        const sku = String(item.sku);
        if (calMap[sku] && calMap[sku].calibratedRate !== undefined) {
            item.rate = Number(calMap[sku].calibratedRate);
        } else {
            item.rate = Number(item.base_rate);
        }
    });
}

function applyAICalibration(sku, baseRate, suggestedRate) {
    sku = String(sku);
    const calMap = loadBOMCalibrations();
    const nowStr = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });

    calMap[sku] = {
        sku: sku,
        baseRate: Number(baseRate),
        calibratedRate: Number(suggestedRate),
        staff: currentStaffName,
        time: nowStr
    };

    saveBOMCalibrationsState(calMap);
    syncBOMCalibrationsToMemory();

    pushToBackend('/api/calibrate-bom', {
        action: 'UPSERT',
        calibration: calMap[sku]
    });

    calculateAndRender();
}

function revertSingleAICalibration(sku) {
    sku = String(sku);
    const calMap = loadBOMCalibrations();
    if (calMap[sku]) {
        delete calMap[sku];
        saveBOMCalibrationsState(calMap);
        syncBOMCalibrationsToMemory();
        pushToBackend('/api/calibrate-bom', {
            action: 'DELETE_ONE',
            sku: sku
        });
        calculateAndRender();
    }
}

function applyAllAICalibrations() {
    const candidates = window.__LAST_AI_CALIBRATION_CANDIDATES || [];
    if (candidates.length === 0) {
        alert('Hiện chưa có đề xuất hiệu chỉnh BOM mới nào! Hãy chỉnh sửa số thực tế ở Tab 1 hoặc bấm nút "🧪 Giả Lập Mẫu Học Máy".');
        return;
    }

    const calMap = loadBOMCalibrations();
    const nowStr = new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });

    candidates.forEach(c => {
        calMap[c.sku] = {
            sku: c.sku,
            baseRate: Number(c.baseRate),
            calibratedRate: Number(c.suggestedRate),
            staff: currentStaffName,
            time: nowStr
        };
        pushToBackend('/api/calibrate-bom', {
            action: 'UPSERT',
            calibration: calMap[c.sku]
        });
    });

    saveBOMCalibrationsState(calMap);
    syncBOMCalibrationsToMemory();
    calculateAndRender();
    alert(`⚡ Đã áp dụng thành công ${candidates.length} định mức BOM mới do AI đề xuất!\n• Toàn bộ Dự trù Bếp (Tab 1), Đặt hàng CK (Tab 2) và Kiểm kê EOD (Tab 4) đã tự động cập nhật theo định mức mới.`);
}

function resetAllAICalibrations() {
    const calMap = loadBOMCalibrations();
    if (Object.keys(calMap).length === 0) {
        alert('Toàn bộ Định mức BOM hiện đang ở trạng thái chuẩn gốc ban đầu.');
        return;
    }
    if (confirm('Bạn có chắc muốn khôi phục toàn bộ Định mức/Khách (BOM Rate) về công thức gốc ban đầu của hệ thống?')) {
        localStorage.removeItem('KBBQ_BOM_CALIBRATIONS');
        syncBOMCalibrationsToMemory();
        pushToBackend('/api/calibrate-bom', {
            action: 'RESET_ALL'
        });
        calculateAndRender();
    }
}

function seedAIDemoOverrides() {
    const finalPax = currentCalculation ? currentCalculation.finalPax : 100;
    const demoSpecs = [
        { sku: '35001769', factor: 1.22 }, // Rẻ sườn bò khách gọi vượt +22%
        { sku: 'NVL-BO-01', factor: 1.18 }, // Ba chỉ bò Mỹ vượt +18%
        { sku: '10009804', factor: 1.25 }, // Kim chi cải thảo vượt +25%
        { sku: '35001994', factor: 0.84 }  // Ba chỉ heo giảm -16%
    ];

    demoSpecs.forEach(spec => {
        const item = ERP_CATALOG.find(i => String(i.sku) === spec.sku);
        if (!item) return;
        const isInt = isIntegerUom(item.uom);
        const formulaTotal = isInt ? Math.round(finalPax * item.rate_per_pax) : Math.round(finalPax * item.rate_per_pax * 10) / 10;
        const simManual = isInt ? Math.round(formulaTotal * spec.factor) : Math.round(formulaTotal * spec.factor * 10) / 10;
        saveOverride(spec.sku, 'total', simManual, formulaTotal);
    });

    filterAndRenderKitchenTable();
    renderAnalyticsTab();
    alert('🧪 Đã giả lập 4 tín hiệu thực tế từ Bếp (Tab 1) sang hệ thống AI Tự Học BOM (Tab 5)!\n• Bạn có thể bấm nút "⚡ Áp Dụng BOM Mới" ở từng dòng hoặc "⚡ Áp Dụng Tất Cả Đề Xuất AI".');
}

function computeMenuEngineeringData() {
    const finalPax = currentCalculation ? currentCalculation.finalPax : 100;
    const overrides = loadOverrides();

    const rawDishes = KBBQ_MENU_DISHES.map(d => {
        const sku = String(d.sku);
        const erpItem = ERP_CATALOG.find(i => String(i.sku) === sku);
        const ckItem = KEY_CK_ITEMS.find(i => String(i.sku) === sku);
        const currentBomRate = erpItem ? erpItem.rate_per_pax : (ckItem ? ckItem.rate : 0.05);
        const baseBomRate = (erpItem && erpItem.base_rate !== undefined) ? erpItem.base_rate : ((ckItem && ckItem.base_rate !== undefined) ? ckItem.base_rate : currentBomRate);

        // Nếu món có sửa tay ở Tab 1 hoặc đã hiệu chỉnh BOM, số đĩa bán phản ánh sát thực tế
        let demandMultiplier = baseBomRate > 0 ? (currentBomRate / baseBomRate) : 1.0;
        const ov = overrides[sku];
        if (ov && ov.isOverridden && ov.formulaTotal > 0) {
            demandMultiplier = (ov.manualTotal / ov.formulaTotal) * demandMultiplier;
        }

        const platesSold = Math.max(1, Math.round(finalPax * d.baseOrderRate * demandMultiplier));
        const unitFoodCost = d.isPiece
            ? Math.round(d.portionG * d.rawCostPerKg)
            : Math.round((d.portionG / 1000) * d.rawCostPerKg * 1.08); // +8% gia vị & sốt ướp
        const unitCM = d.sellingPrice - unitFoodCost;
        const totalRevenue = platesSold * d.sellingPrice;
        const totalCost = platesSold * unitFoodCost;
        const totalProfit = platesSold * unitCM;
        const foodCostPct = ((unitFoodCost / d.sellingPrice) * 100).toFixed(1);

        return {
            ...d,
            platesSold,
            unitFoodCost,
            unitCM,
            totalRevenue,
            totalCost,
            totalProfit,
            foodCostPct
        };
    });

    const totalPlatesAll = rawDishes.reduce((acc, x) => acc + x.platesSold, 0);
    const avgPlatesThreshold = totalPlatesAll / rawDishes.length;
    const avgCMThreshold = rawDishes.reduce((acc, x) => acc + x.unitCM, 0) / rawDishes.length;

    return rawDishes.map(d => {
        const sharePct = totalPlatesAll > 0 ? ((d.platesSold / totalPlatesAll) * 100).toFixed(1) : '0.0';
        const isHighPop = d.platesSold >= avgPlatesThreshold;
        const isHighCM = d.unitCM >= avgCMThreshold;

        let quadCode = 'DOG';
        let quadLabel = '🐕 DOG (Kẻ thù kho)';
        let badgeClass = 'dog';
        let strategy = 'Bán chậm & lãi thấp; Cắt giảm lượng rã đông ca sáng hoặc tái cấu trúc định lượng.';

        if (isHighPop && isHighCM) {
            quadCode = 'STAR';
            quadLabel = '⭐ STAR (Ngôi sao)';
            badgeClass = 'star';
            strategy = 'Món chủ lực vừa chạy vừa lời cao; Cấm tuyệt đối đứt hàng (Tăng Safety Stock +15%).';
        } else if (isHighPop && !isHighCM) {
            quadCode = 'PLOWHORSE';
            quadLabel = '🐎 PLOWHORSE (Ngựa thồ)';
            badgeClass = 'plowhorse';
            strategy = 'Khách gọi rất nhiều nhưng biên lãi mỏng; Tối ưu hao hụt cắt thái & đẩy kèm đồ uống.';
        } else if (!isHighPop && isHighCM) {
            quadCode = 'PUZZLE';
            quadLabel = '🧩 PUZZLE (Câu đố)';
            badgeClass = 'puzzle';
            strategy = 'Biên lãi rất tốt nhưng ít khách gọi; Đưa lên trang đầu Menu & thưởng nhân viên Upsell.';
        }

        return {
            ...d,
            sharePct,
            quadCode,
            quadLabel,
            badgeClass,
            strategy
        };
    }).sort((a, b) => b.totalProfit - a.totalProfit);
}

function renderAnalyticsTab() {
    const aiTbody = document.getElementById('aiCalibrationTableBody');
    const menuTbody = document.getElementById('menuEngineeringTableBody');
    const matrixCardsEl = document.getElementById('menuMatrixCards');
    if (!aiTbody || !menuTbody || !matrixCardsEl) return;

    syncBOMCalibrationsToMemory();

    const finalPax = currentCalculation ? currentCalculation.finalPax : 100;
    const currentOutlet = document.getElementById('outletSelect') ? document.getElementById('outletSelect').value : 'CN2';
    const overrides = loadOverrides();
    const eodState = loadEODState();
    const calMap = loadBOMCalibrations();

    // ----------------------------------------------------------------------
    // 1. RENDER MODULE A: HỆ THỐNG AI TỰ HỌC & HIỆU CHỈNH ĐỊNH MỨC BOM
    // ----------------------------------------------------------------------
    const skuSet = new Set([
        ...Object.keys(overrides),
        ...Object.keys(calMap),
        '35001769', 'NVL-BO-01', '10009804', '35001994', '35001491', '10001236'
    ]);

    const aiRowsData = [];
    const activeCandidates = [];

    skuSet.forEach(sku => {
        const erpItem = ERP_CATALOG.find(i => String(i.sku) === String(sku));
        const ckItem = KEY_CK_ITEMS.find(i => String(i.sku) === String(sku));
        if (!erpItem && !ckItem) return;

        const name = erpItem ? erpItem.name : ckItem.name;
        const uom = erpItem ? erpItem.uom : ckItem.uom;
        const isInt = isIntegerUom(uom);
        const currentRate = erpItem ? erpItem.rate_per_pax : ckItem.rate;
        const baseRate = (erpItem && erpItem.base_rate !== undefined)
            ? erpItem.base_rate
            : ((ckItem && ckItem.base_rate !== undefined) ? ckItem.base_rate : currentRate);

        const ov = overrides[sku];
        const isTab1Overridden = ov && ov.isOverridden;
        const eodRec = (eodState.records && eodState.records[`${currentOutlet}_${sku}`]) ? eodState.records[`${currentOutlet}_${sku}`] : null;
        const calEntry = calMap[sku];

        const formulaQty = isInt ? Math.round(finalPax * currentRate) : Math.round(finalPax * currentRate * 10) / 10;
        let observedQty = formulaQty;
        let signalSource = '📊 Theo dõi chuẩn';
        let hasSignal = false;

        if (isTab1Overridden) {
            observedQty = ov.manualTotal;
            signalSource = `✏️ Sửa tay Tab 1 (${ov.staff || 'NV'})`;
            hasSignal = true;
        } else if (eodRec && eodRec.customAct !== undefined) {
            signalSource = `⚖️ Kiểm kê EOD Tab 4`;
            hasSignal = true;
        } else if (calEntry) {
            signalSource = `🤖 Đã hiệu chỉnh AI (${calEntry.time || ''})`;
        }

        const observedRate = finalPax > 0 ? (observedQty / finalPax) : currentRate;
        // Công thức San bằng mũ (Exponential Smoothing alpha = 0.30):
        const alpha = 0.30;
        const rawSuggestedRate = (1 - alpha) * currentRate + alpha * observedRate;
        const suggestedRate = Number(rawSuggestedRate.toFixed(4));

        if (hasSignal && Math.abs(suggestedRate - currentRate) >= 0.0002) {
            activeCandidates.push({
                sku: String(sku),
                baseRate: baseRate,
                suggestedRate: suggestedRate
            });
        }

        aiRowsData.push({
            sku: String(sku),
            name,
            uom,
            signalSource,
            formulaQty,
            observedQty,
            baseRate,
            currentRate,
            observedRate,
            suggestedRate,
            hasSignal,
            isCalibrated: Boolean(calEntry)
        });
    });

    window.__LAST_AI_CALIBRATION_CANDIDATES = activeCandidates;

    const aiCountBadge = document.getElementById('aiCountBadge');
    if (aiCountBadge) {
        const calCount = Object.keys(calMap).length;
        aiCountBadge.textContent = activeCandidates.length > 0
            ? `${activeCandidates.length} đề xuất AI`
            : (calCount > 0 ? `${calCount} BOM đã học` : 'AI Ready');
    }

    let aiHtml = '';
    aiRowsData.forEach(r => {
        const deltaPct = r.baseRate > 0 ? (((r.suggestedRate - r.baseRate) / r.baseRate) * 100).toFixed(1) : '0.0';
        const deltaPrefix = Number(deltaPct) > 0 ? '+' : '';
        const deltaColor = Number(deltaPct) > 0 ? '#dc2626' : (Number(deltaPct) < 0 ? '#0284c7' : '#15803d');

        let actionCellHtml = '';
        if (r.hasSignal && Math.abs(r.suggestedRate - r.currentRate) >= 0.0002) {
            actionCellHtml = `
                <button type="button" class="btn-ai-apply" data-sku="${r.sku}" data-base="${r.baseRate}" data-suggested="${r.suggestedRate}">
                    ⚡ Áp dụng (${r.suggestedRate.toFixed(4)})
                </button>
            `;
        } else if (r.isCalibrated) {
            actionCellHtml = `
                <span class="erp-badge badge-ton" style="background:#f3e8ff; color:#6d28d9; border-color:#d8b4fe;">✅ Đã học (${r.currentRate.toFixed(4)})</span>
                <button type="button" class="btn-revert-override btn-revert-ai-bom" data-sku="${r.sku}" title="Khôi phục về định mức gốc: ${r.baseRate.toFixed(4)}">↺</button>
            `;
        } else {
            actionCellHtml = `<span style="font-size:11px; color:#64748b;">✅ Ổn định (Khớp chuẩn)</span>`;
        }

        aiHtml += `
            <tr class="${r.isCalibrated ? 'ai-calibrated-row' : (r.hasSignal ? 'cell-edited' : '')}">
                <td class="col-sku">${r.sku}</td>
                <td><strong>${r.name}</strong> <span style="font-size:11px; color:#64748b;">(${r.uom})</span></td>
                <td><span class="erp-badge badge-prep">${r.signalSource}</span></td>
                <td class="text-right">${r.formulaQty} ${r.uom}</td>
                <td class="text-right"><strong>${r.observedQty} ${r.uom}</strong></td>
                <td class="text-right" style="font-family:var(--font-mono);">${r.baseRate.toFixed(4)}</td>
                <td class="text-right" style="font-family:var(--font-mono); color:${deltaColor}; font-weight:700;">${r.observedRate.toFixed(4)}</td>
                <td class="text-right" style="font-family:var(--font-mono); font-weight:800; color:#6d28d9;">
                    ${r.suggestedRate.toFixed(4)} <span style="font-size:10px; color:${deltaColor};">(${deltaPrefix}${deltaPct}%)</span>
                </td>
                <td class="text-center">${actionCellHtml}</td>
            </tr>
        `;
    });

    aiTbody.innerHTML = aiHtml;

    aiTbody.querySelectorAll('.btn-ai-apply').forEach(btn => {
        btn.addEventListener('click', () => {
            applyAICalibration(btn.dataset.sku, parseFloat(btn.dataset.base), parseFloat(btn.dataset.suggested));
        });
    });

    aiTbody.querySelectorAll('.btn-revert-ai-bom').forEach(btn => {
        btn.addEventListener('click', () => {
            revertSingleAICalibration(btn.dataset.sku);
        });
    });

    // ----------------------------------------------------------------------
    // 2. RENDER MODULE B: MA TRẬN MENU ENGINEERING (4 QUADRANTS)
    // ----------------------------------------------------------------------
    const menuItems = computeMenuEngineeringData();
    const totalProfitAll = menuItems.reduce((acc, m) => acc + m.totalProfit, 0);

    const totalProfitEl = document.getElementById('menuTotalProfitValue');
    if (totalProfitEl) {
        totalProfitEl.textContent = `${totalProfitAll.toLocaleString('vi-VN')} VNĐ`;
    }

    const quadMeta = [
        { code: 'STAR', title: '⭐ STAR (Ngôi Sao)', cls: 'quad-star', desc: 'Độ phổ biến CAO • Lãi gộp CAO. Món trụ cột mang lại lợi nhuận lớn nhất.' },
        { code: 'PLOWHORSE', title: '🐎 PLOWHORSE (Ngựa Thồ)', cls: 'quad-plowhorse', desc: 'Độ phổ biến CAO • Lãi gộp THẤP. Món hút khách nhưng cần kiểm soát hao hụt.' },
        { code: 'PUZZLE', title: '🧩 PUZZLE (Câu Đố)', cls: 'quad-puzzle', desc: 'Độ phổ biến THẤP • Lãi gộp CAO. Cần đẩy mạnh nhân viên tư vấn (Upsell).' },
        { code: 'DOG', title: '🐕 DOG (Kẻ Thù Kho)', cls: 'quad-dog', desc: 'Độ phổ biến THẤP • Lãi gộp THẤP. Dễ tồn đọng, giảm lượng rã đông.' }
    ];

    let cardsHtml = '';
    quadMeta.forEach(qm => {
        const itemsInQuad = menuItems.filter(m => m.quadCode === qm.code);
        const profitInQuad = itemsInQuad.reduce((acc, m) => acc + m.totalProfit, 0);
        const profitShare = totalProfitAll > 0 ? Math.round((profitInQuad / totalProfitAll) * 100) : 0;

        cardsHtml += `
            <div class="matrix-quad-card ${qm.cls}" data-quad="${qm.code}" title="Nhấp để lọc các món thuộc nhóm ${qm.title}">
                <div class="quad-title-row">
                    <span class="quad-title">${qm.title}</span>
                    <span class="quad-count-pill">${itemsInQuad.length} món</span>
                </div>
                <div class="quad-desc">${qm.desc}</div>
                <div class="quad-profit">Lãi gộp: ${profitInQuad.toLocaleString('vi-VN')} đ (${profitShare}%)</div>
            </div>
        `;
    });
    matrixCardsEl.innerHTML = cardsHtml;

    matrixCardsEl.querySelectorAll('.matrix-quad-card').forEach(card => {
        card.addEventListener('click', () => {
            const qCode = card.dataset.quad;
            document.querySelectorAll('.menu-q-pill').forEach(p => {
                p.classList.toggle('active', p.dataset.quad === qCode);
            });
            renderAnalyticsTab();
        });
    });

    const activeQuadPill = document.querySelector('.menu-q-pill.active');
    const activeQuad = activeQuadPill ? activeQuadPill.dataset.quad : 'ALL';
    const filteredMenu = activeQuad === 'ALL' ? menuItems : menuItems.filter(m => m.quadCode === activeQuad);

    let menuHtml = '';
    filteredMenu.forEach(m => {
        menuHtml += `
            <tr>
                <td class="col-sku">${m.sku}</td>
                <td><strong>${m.dishName}</strong></td>
                <td class="text-center">${m.unitLabel}</td>
                <td class="text-right"><strong>${m.platesSold}</strong></td>
                <td class="text-right">${m.sharePct}%</td>
                <td class="text-right">${m.unitFoodCost.toLocaleString('vi-VN')} đ <span style="font-size:10px; color:#64748b;">(${m.foodCostPct}%)</span></td>
                <td class="text-right">${m.sellingPrice.toLocaleString('vi-VN')} đ</td>
                <td class="text-right" style="color:#0284c7; font-weight:700;">+${m.unitCM.toLocaleString('vi-VN')} đ</td>
                <td class="text-right" style="color:#15803d; font-weight:800;">${m.totalProfit.toLocaleString('vi-VN')} đ</td>
                <td class="text-center"><span class="quad-badge ${m.badgeClass}">${m.quadLabel}</span></td>
                <td style="font-size:11px; color:#334155;">${m.strategy}</td>
            </tr>
        `;
    });

    menuTbody.innerHTML = menuHtml;
}

// ==========================================================================
// 9. XUẤT BÁO CÁO EXCEL 5 SHEETS THỰC TẾ (MULTI-SHEET SPREADSHEETML ENGINE)
// ==========================================================================
function escapeXml(unsafe) {
    if (unsafe === null || unsafe === undefined) return '';
    return String(unsafe)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&apos;');
}

function buildXmlCell(val, type = 'String', styleId = 'sCell') {
    if (type === 'Number' && (val === '' || val === null || val === undefined || isNaN(Number(val)))) {
        return `<Cell ss:StyleID="${styleId}"><Data ss:Type="String">—</Data></Cell>`;
    }
    return `<Cell ss:StyleID="${styleId}"><Data ss:Type="${type}">${escapeXml(val)}</Data></Cell>`;
}

function exportFullERPWorkbook() {
    const targetDate = document.getElementById('targetDate') ? document.getElementById('targetDate').value : '2026-10-29';
    const outletSelect = document.getElementById('outletSelect');
    const outletCode = outletSelect ? outletSelect.value : 'CN2';
    const outletName = (outletSelect && outletSelect.selectedOptions[0]) ? outletSelect.selectedOptions[0].text : outletCode;
    const finalPax = currentCalculation ? currentCalculation.finalPax : 100;
    const tablesServed = currentCalculation ? currentCalculation.tablesServed : 24;
    const currentCfg = STATIONS_CONFIG[currentStationKey] || STATIONS_CONFIG['STATION_CHEF'];

    const tab1Overrides = loadOverrides();
    const ckState = loadCKState();
    const istList = loadISTList();
    const eodState = loadEODState();

    // ----------------------------------------------------------------------
    // SHEET 1: DỰ TRÙ BẾP CHUẨN ERP (THEO PHÂN QUYỀN TRẠM HIỆN TẠI)
    // ----------------------------------------------------------------------
    let sheet1Rows = '';
    sheet1Rows += `
        <Row ss:Height="24">
            <Cell ss:MergeAcross="10" ss:StyleID="sTitle"><Data ss:Type="String">BẢNG LỆNH DỰ TRÙ NGUYÊN VẬT LIỆU BẾP (CHUẨN ERP) - ${escapeXml(outletName.toUpperCase())}</Data></Cell>
        </Row>
        <Row ss:Height="18">
            <Cell ss:MergeAcross="10" ss:StyleID="sSubTitle"><Data ss:Type="String">Ngày vận hành: ${escapeXml(targetDate)} | Dự báo khách: ${finalPax} khách (${tablesServed} lượt bàn) | Trạm xuất: ${escapeXml(currentCfg.title)} (${escapeXml(currentStaffName)})</Data></Cell>
        </Row>
        <Row ss:Height="22">
            ${buildXmlCell('STT', 'String', 'sHeader')}
            ${buildXmlCell('Nhóm Bếp', 'String', 'sHeader')}
            ${buildXmlCell('Mã SKU', 'String', 'sHeader')}
            ${buildXmlCell('Tên Nguyên Vật Liệu / Món Bếp', 'String', 'sHeader')}
            ${buildXmlCell('Phân Loại', 'String', 'sHeader')}
            ${buildXmlCell('ĐVT', 'String', 'sHeader')}
            ${buildXmlCell('Tồn Đầu Ca', 'String', 'sHeader')}
            ${buildXmlCell('Sáng (Ca 1)', 'String', 'sHeader')}
            ${buildXmlCell('Tối (Ca 2)', 'String', 'sHeader')}
            ${buildXmlCell('Tổng Chốt Cả Ngày', 'String', 'sHeader')}
            ${buildXmlCell('Ghi Chú & Trạng Thái Chỉnh Sửa', 'String', 'sHeader')}
        </Row>
    `;

    let stt1 = 0;
    ERP_CATALOG.forEach(item => {
        if (currentCfg.allowedGroups !== 'ALL') {
            const isAllowed = currentCfg.allowedGroups.some(g => item.group.includes(g));
            if (!isAllowed) return;
        }
        stt1++;
        const skuStr = String(item.sku);
        const ov = tab1Overrides[skuStr];
        const isInt = isIntegerUom(item.uom);
        const formulaTotal = item.rate_per_pax > 0
            ? (isInt ? Math.round(finalPax * item.rate_per_pax) : Math.round(finalPax * item.rate_per_pax * 10) / 10)
            : 0;

        let totalQty = formulaTotal;
        let p1 = isInt ? Math.round(totalQty * 0.70) : Math.round(totalQty * 0.70 * 10) / 10;
        let p2 = isInt ? (totalQty - p1) : Math.round(totalQty * 0.30 * 10) / 10;
        let isEdited = false;

        if (ov && ov.isOverridden) {
            totalQty = ov.manualTotal;
            p1 = ov.manualP1 !== undefined ? ov.manualP1 : (isInt ? Math.round(totalQty * 0.70) : Math.round(totalQty * 0.70 * 10) / 10);
            p2 = ov.manualP2 !== undefined ? ov.manualP2 : (isInt ? (totalQty - p1) : Math.round(totalQty * 0.30 * 10) / 10);
            isEdited = true;
        }

        let begVal = isInt ? Math.round(item.rate_per_pax * finalPax * 0.25) : Math.round(item.rate_per_pax * finalPax * 0.25 * 10) / 10;
        if (begVal === 0 && item.rate_per_pax > 0) begVal = isInt ? 1 : 0.5;

        const rowStyle = isEdited ? 'sCellEdited' : 'sCell';
        const numStyle = isEdited ? 'sNumEdited' : 'sNum';
        const noteStr = isEdited
            ? `[ĐÃ SỬA TAY: ${ov.staff || 'NV'} lúc ${ov.time || ''} | Số máy gốc: ${formulaTotal}] ${item.note || ''}`
            : (item.note || '');

        sheet1Rows += `
            <Row ss:Height="18">
                ${buildXmlCell(stt1, 'Number', rowStyle)}
                ${buildXmlCell(item.group, 'String', rowStyle)}
                ${buildXmlCell(item.sku, 'String', rowStyle)}
                ${buildXmlCell(item.name, 'String', rowStyle)}
                ${buildXmlCell(item.type, 'String', rowStyle)}
                ${buildXmlCell(item.uom.toUpperCase(), 'String', rowStyle)}
                ${buildXmlCell(begVal, 'Number', numStyle)}
                ${buildXmlCell(p1, 'Number', numStyle)}
                ${buildXmlCell(p2, 'Number', numStyle)}
                ${buildXmlCell(totalQty, 'Number', numStyle)}
                ${buildXmlCell(noteStr, 'String', rowStyle)}
            </Row>
        `;
    });

    // ----------------------------------------------------------------------
    // SHEET 2: ĐƠN ĐẶT HÀNG BẾP TRUNG TÂM (CK ORDER)
    // ----------------------------------------------------------------------
    let sheet2Rows = '';
    const ckStatusTitle = ckState.status === 'SENT'
        ? `ĐÃ GỬI ĐƠN (${ckState.poCode} lúc ${ckState.sentTime} - ${ckState.sentBy})`
        : 'BẢN NHÁP (Đang mở chỉnh sửa)';

    sheet2Rows += `
        <Row ss:Height="24">
            <Cell ss:MergeAcross="10" ss:StyleID="sTitle"><Data ss:Type="String">ĐƠN ĐẶT HÀNG TẬP TRUNG BẾP TRUNG TÂM (CENTRAL KITCHEN ORDER)</Data></Cell>
        </Row>
        <Row ss:Height="18">
            <Cell ss:MergeAcross="10" ss:StyleID="sSubTitle"><Data ss:Type="String">Chi nhánh: ${escapeXml(outletName)} | Ngày: ${escapeXml(targetDate)} | Trạng thái: ${escapeXml(ckStatusTitle)}</Data></Cell>
        </Row>
        <Row ss:Height="22">
            ${buildXmlCell('Mã SKU', 'String', 'sHeader')}
            ${buildXmlCell('Tên Mặt Hàng', 'String', 'sHeader')}
            ${buildXmlCell('ĐVT', 'String', 'sHeader')}
            ${buildXmlCell('Tồn Hiện Tại', 'String', 'sHeader')}
            ${buildXmlCell('Min An Toàn', 'String', 'sHeader')}
            ${buildXmlCell('Dự Báo Ngày Mai', 'String', 'sHeader')}
            ${buildXmlCell('Cần Bổ Sung', 'String', 'sHeader')}
            ${buildXmlCell('Quy Cách Đóng Gói', 'String', 'sHeader')}
            ${buildXmlCell('Số Kiện Đặt', 'String', 'sHeader')}
            ${buildXmlCell('Tổng Lượng Đặt', 'String', 'sHeader')}
            ${buildXmlCell('Thành Tiền (VNĐ)', 'String', 'sHeader')}
        </Row>
    `;

    let totalCKValue = 0;
    KEY_CK_ITEMS.forEach(item => {
        const skuStr = String(item.sku);
        const tab1Ov = tab1Overrides[skuStr];
        const isTab1Edited = tab1Ov && tab1Ov.isOverridden;
        const ckItemOv = (ckState.items && ckState.items[skuStr]) ? ckState.items[skuStr] : {};
        const isEdited = isTab1Edited || ckItemOv.customStock !== undefined || ckItemOv.customPkgCount !== undefined;

        const baseDemand = item.isInt ? Math.round(finalPax * item.rate) : Math.round(finalPax * item.rate * 10) / 10;
        const tomorrowDemand = isTab1Edited
            ? (item.isInt ? Math.round(tab1Ov.manualTotal) : Math.round(tab1Ov.manualTotal * 10) / 10)
            : baseDemand;
        const minSS = item.isInt ? Math.round(baseDemand * 0.8) : Math.round(baseDemand * 0.8 * 10) / 10;
        const defaultStock = item.isInt ? Math.round(minSS * 0.4) : Math.round(minSS * 0.4 * 10) / 10;
        const currentStock = ckItemOv.customStock !== undefined ? ckItemOv.customStock : defaultStock;
        const netNeeded = Math.max(0, item.isInt ? Math.round(tomorrowDemand + minSS - currentStock) : Math.round((tomorrowDemand + minSS - currentStock) * 10) / 10);
        const autoPkg = Math.ceil(netNeeded / item.pkgSize);
        const pkgCount = ckItemOv.customPkgCount !== undefined ? ckItemOv.customPkgCount : autoPkg;
        const finalOrderQty = pkgCount * item.pkgSize;
        const lineTotal = finalOrderQty * item.cost;
        totalCKValue += lineTotal;

        const rowStyle = isEdited ? 'sCellEdited' : 'sCell';
        const numStyle = isEdited ? 'sNumEdited' : 'sNum';

        sheet2Rows += `
            <Row ss:Height="18">
                ${buildXmlCell(item.sku, 'String', rowStyle)}
                ${buildXmlCell(item.name, 'String', rowStyle)}
                ${buildXmlCell(item.uom, 'String', rowStyle)}
                ${buildXmlCell(currentStock, 'Number', numStyle)}
                ${buildXmlCell(minSS, 'Number', numStyle)}
                ${buildXmlCell(tomorrowDemand, 'Number', numStyle)}
                ${buildXmlCell(netNeeded, 'Number', numStyle)}
                ${buildXmlCell(item.pkg, 'String', rowStyle)}
                ${buildXmlCell(pkgCount, 'Number', numStyle)}
                ${buildXmlCell(finalOrderQty, 'Number', numStyle)}
                ${buildXmlCell(lineTotal, 'Number', numStyle)}
            </Row>
        `;
    });

    sheet2Rows += `
        <Row ss:Height="20">
            <Cell ss:MergeAcross="9" ss:StyleID="sHeader"><Data ss:Type="String">TỔNG GIÁ TRỊ ĐƠN HÀNG BẾP TRUNG TÂM (VNĐ)</Data></Cell>
            ${buildXmlCell(totalCKValue, 'Number', 'sNumEdited')}
        </Row>
    `;

    // ----------------------------------------------------------------------
    // SHEET 3: PHIẾU VAY MƯỢN NỘI BỘ (IST)
    // ----------------------------------------------------------------------
    let sheet3Rows = '';
    sheet3Rows += `
        <Row ss:Height="24">
            <Cell ss:MergeAcross="9" ss:StyleID="sTitle"><Data ss:Type="String">DANH SÁCH PHIẾU VAY MƯỢN &amp; ĐIỀU CHUYỂN NỘI BỘ (IST)</Data></Cell>
        </Row>
        <Row ss:Height="18">
            <Cell ss:MergeAcross="9" ss:StyleID="sSubTitle"><Data ss:Type="String">Ngày vận hành: ${escapeXml(targetDate)} | Tổng số phiếu: ${istList.length} phiếu</Data></Cell>
        </Row>
        <Row ss:Height="22">
            ${buildXmlCell('Mã Phiếu IST', 'String', 'sHeader')}
            ${buildXmlCell('Giờ Lập', 'String', 'sHeader')}
            ${buildXmlCell('Chi Nhánh Xuất (-)', 'String', 'sHeader')}
            ${buildXmlCell('Chi Nhánh Nhận (+)', 'String', 'sHeader')}
            ${buildXmlCell('Mã SKU', 'String', 'sHeader')}
            ${buildXmlCell('Tên Mặt Hàng', 'String', 'sHeader')}
            ${buildXmlCell('Số Lượng', 'String', 'sHeader')}
            ${buildXmlCell('ĐVT', 'String', 'sHeader')}
            ${buildXmlCell('Lý Do Điều Chuyển', 'String', 'sHeader')}
            ${buildXmlCell('Trạng Thái & Người Duyệt', 'String', 'sHeader')}
        </Row>
    `;

    istList.forEach(ist => {
        sheet3Rows += `
            <Row ss:Height="18">
                ${buildXmlCell(ist.id, 'String', 'sCell')}
                ${buildXmlCell(ist.time, 'String', 'sCell')}
                ${buildXmlCell(ist.lender, 'String', 'sCell')}
                ${buildXmlCell(ist.borrower, 'String', 'sCell')}
                ${buildXmlCell(ist.sku || '', 'String', 'sCell')}
                ${buildXmlCell(ist.item, 'String', 'sCell')}
                ${buildXmlCell(ist.qtyNum !== undefined ? ist.qtyNum : ist.qty, 'Number', 'sNum')}
                ${buildXmlCell(ist.uom || '', 'String', 'sCell')}
                ${buildXmlCell(ist.reason, 'String', 'sCell')}
                ${buildXmlCell(`${ist.status} (${ist.staff || ''})`, 'String', 'sCell')}
            </Row>
        `;
    });

    // ----------------------------------------------------------------------
    // SHEET 4: ĐỐI SOÁT KIỂM KÊ CUỐI NGÀY (EOD 22H30)
    // ----------------------------------------------------------------------
    let sheet4Rows = '';
    sheet4Rows += `
        <Row ss:Height="24">
            <Cell ss:MergeAcross="12" ss:StyleID="sTitle"><Data ss:Type="String">BẢNG ĐỐI SOÁT &amp; KIỂM KÊ TỒN KHO CUỐI NGÀY (CHỐT CA 22H30)</Data></Cell>
        </Row>
        <Row ss:Height="18">
            <Cell ss:MergeAcross="12" ss:StyleID="sSubTitle"><Data ss:Type="String">Ngày: ${escapeXml(targetDate)} | Công thức: Tồn Lý Thuyết = Tồn Đầu + Nhập CK + Mượn (+) - Cho Mượn (-) - Bán POS</Data></Cell>
        </Row>
        <Row ss:Height="22">
            ${buildXmlCell('Chi Nhánh', 'String', 'sHeader')}
            ${buildXmlCell('Mã SKU', 'String', 'sHeader')}
            ${buildXmlCell('Tên Hàng Hóa', 'String', 'sHeader')}
            ${buildXmlCell('ĐVT', 'String', 'sHeader')}
            ${buildXmlCell('Tồn Đầu', 'String', 'sHeader')}
            ${buildXmlCell('Nhập CK', 'String', 'sHeader')}
            ${buildXmlCell('Mượn (+)', 'String', 'sHeader')}
            ${buildXmlCell('Cho Mượn (-)', 'String', 'sHeader')}
            ${buildXmlCell('Bán POS', 'String', 'sHeader')}
            ${buildXmlCell('Tồn Lý Thuyết', 'String', 'sHeader')}
            ${buildXmlCell('Đếm Thực Tế', 'String', 'sHeader')}
            ${buildXmlCell('Chênh Lệch', 'String', 'sHeader')}
            ${buildXmlCell('Giá Trị Lệch (VNĐ)', 'String', 'sHeader')}
        </Row>
    `;

    const activeSkusSet = new Set(BASE_EOD_SKUS);
    istList.forEach(ist => {
        if (ist.sku) activeSkusSet.add(String(ist.sku));
    });
    const eodItems = KEY_CK_ITEMS.filter(item => activeSkusSet.has(String(item.sku)));
    const branchScale = { 'CN1': 1.05, 'CN2': 1.00, 'CN3': 0.90, 'CN4': 0.85 };

    OUTLETS_META.forEach(branch => {
        const brCode = branch.code;
        const scale = (brCode === outletCode) ? 1.0 : (branchScale[brCode] || 1.0);
        const brPax = Math.round(finalPax * scale);
        const brTab1Ov = loadOverrides(brCode);
        const brCKState = loadCKState(brCode);

        eodItems.forEach((item, idx) => {
            const skuStr = String(item.sku);
            const recKey = `${brCode}_${skuStr}`;
            const eodRec = (eodState.records && eodState.records[recKey]) ? eodState.records[recKey] : {};

            const t1Ov = brTab1Ov[skuStr];
            const rawForecast = brPax * item.rate;
            const soldQty = (t1Ov && t1Ov.isOverridden)
                ? (item.isInt ? Math.round(t1Ov.manualTotal) : Math.round(t1Ov.manualTotal * 10) / 10)
                : (item.isInt ? Math.round(rawForecast) : Math.round(rawForecast * 10) / 10);

            let begQty = item.isInt ? Math.round(rawForecast * 0.25) : Math.round(rawForecast * 0.25 * 10) / 10;
            if (begQty <= 0) begQty = item.isInt ? 2 : 1.0;

            const minSS = item.isInt ? Math.round(rawForecast * 0.8) : Math.round(rawForecast * 0.8 * 10) / 10;
            const ckItemOv = (brCKState.items && brCKState.items[skuStr]) ? brCKState.items[skuStr] : {};
            const ckStock = ckItemOv.customStock !== undefined ? ckItemOv.customStock : (item.isInt ? Math.round(minSS * 0.4) : Math.round(minSS * 0.4 * 10) / 10);
            const netNeedCK = Math.max(0, soldQty + minSS - ckStock);
            const pkgCountCK = ckItemOv.customPkgCount !== undefined ? ckItemOv.customPkgCount : Math.ceil(netNeedCK / item.pkgSize);
            const rcvQty = eodRec.customRcv !== undefined ? eodRec.customRcv : (pkgCountCK * item.pkgSize);

            let borIn = 0;
            let borOut = 0;
            istList.forEach(ist => {
                if (String(ist.sku) === skuStr) {
                    const q = parseFloat(ist.qtyNum) || 0;
                    if (ist.borrowerCode === brCode) borIn += q;
                    if (ist.lenderCode === brCode) borOut += q;
                }
            });
            borIn = item.isInt ? Math.round(borIn) : Math.round(borIn * 10) / 10;
            borOut = item.isInt ? Math.round(borOut) : Math.round(borOut * 10) / 10;

            const theoQty = item.isInt ? Math.round(begQty + rcvQty + borIn - borOut - soldQty) : Math.round((begQty + rcvQty + borIn - borOut - soldQty) * 10) / 10;
            let defaultAct = theoQty;
            if (!item.isInt && idx === 0 && brCode === 'CN1') defaultAct = Math.round((theoQty - 0.3) * 10) / 10;
            if (item.isInt && skuStr === 'DU-13' && brCode === 'CN2') defaultAct = theoQty - 2;

            const actQty = eodRec.customAct !== undefined ? eodRec.customAct : defaultAct;
            const diffNum = item.isInt ? Math.round(actQty - theoQty) : Math.round((actQty - theoQty) * 10) / 10;
            const diffVnd = Math.round(diffNum * item.cost);

            const isRowEdited = eodRec.customRcv !== undefined || eodRec.customAct !== undefined;
            const rowStyle = isRowEdited ? 'sCellEdited' : (diffVnd < -60000 ? 'sCellLoss' : 'sCell');
            const numStyle = isRowEdited ? 'sNumEdited' : (diffVnd < -60000 ? 'sNumLoss' : 'sNum');

            sheet4Rows += `
                <Row ss:Height="18">
                    ${buildXmlCell(branch.label, 'String', rowStyle)}
                    ${buildXmlCell(item.sku, 'String', rowStyle)}
                    ${buildXmlCell(item.name, 'String', rowStyle)}
                    ${buildXmlCell(item.uom, 'String', rowStyle)}
                    ${buildXmlCell(begQty, 'Number', numStyle)}
                    ${buildXmlCell(rcvQty, 'Number', numStyle)}
                    ${buildXmlCell(borIn, 'Number', numStyle)}
                    ${buildXmlCell(borOut, 'Number', numStyle)}
                    ${buildXmlCell(soldQty, 'Number', numStyle)}
                    ${buildXmlCell(theoQty, 'Number', numStyle)}
                    ${buildXmlCell(actQty, 'Number', numStyle)}
                    ${buildXmlCell(diffNum, 'Number', numStyle)}
                    ${buildXmlCell(diffVnd, 'Number', numStyle)}
                </Row>
            `;
        });
    });

    // ----------------------------------------------------------------------
    // SHEET 5: PHÂN TÍCH MENU ENGINEERING & AI TỰ HỌC BOM (TAB 5)
    // ----------------------------------------------------------------------
    const menuItems = computeMenuEngineeringData();
    let sheet5Rows = '';
    sheet5Rows += `
        <Row ss:Height="24">
            <Cell ss:MergeAcross="8" ss:StyleID="sTitle"><Data ss:Type="String">PHÂN TÍCH MA TRẬN THỰC ĐƠN K-BBQ (KASAVANA &amp; SMITH MENU ENGINEERING)</Data></Cell>
        </Row>
        <Row ss:Height="18">
            <Cell ss:MergeAcross="8" ss:StyleID="sSubTitle"><Data ss:Type="String">Ngày: ${escapeXml(targetDate)} | Quy mô khách: ${finalPax} khách | Phân hạng tự động: STAR, PLOWHORSE, PUZZLE, DOG</Data></Cell>
        </Row>
        <Row ss:Height="22">
            ${buildXmlCell('Mã SKU', 'String', 'sHeader')}
            ${buildXmlCell('Tên Món Thực Đơn K-BBQ', 'String', 'sHeader')}
            ${buildXmlCell('Định Lượng', 'String', 'sHeader')}
            ${buildXmlCell('Số Đĩa Bán', 'String', 'sHeader')}
            ${buildXmlCell('Giá Vốn / Đĩa (VNĐ)', 'String', 'sHeader')}
            ${buildXmlCell('Giá Bán Quy Đổi (VNĐ)', 'String', 'sHeader')}
            ${buildXmlCell('Lãi Gộp / Đĩa CM (VNĐ)', 'String', 'sHeader')}
            ${buildXmlCell('Tổng Lãi Gộp (VNĐ)', 'String', 'sHeader')}
            ${buildXmlCell('Phân Hạng & Chiến Lược AI', 'String', 'sHeader')}
        </Row>
    `;

    menuItems.forEach(m => {
        sheet5Rows += `
            <Row ss:Height="18">
                ${buildXmlCell(m.sku, 'String', 'sCell')}
                ${buildXmlCell(m.dishName, 'String', 'sCell')}
                ${buildXmlCell(m.unitLabel, 'String', 'sCell')}
                ${buildXmlCell(m.platesSold, 'Number', 'sNum')}
                ${buildXmlCell(m.unitFoodCost, 'Number', 'sNum')}
                ${buildXmlCell(m.sellingPrice, 'Number', 'sNum')}
                ${buildXmlCell(m.unitCM, 'Number', 'sNum')}
                ${buildXmlCell(m.totalProfit, 'Number', 'sNumEdited')}
                ${buildXmlCell(`${m.quadLabel}: ${m.strategy}`, 'String', 'sCell')}
            </Row>
        `;
    });

    const workbookXml = `<?xml version="1.0" encoding="UTF-8"?>
<?mso-application progid="Excel.Sheet"?>
<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet"
 xmlns:o="urn:schemas-microsoft-com:office:office"
 xmlns:x="urn:schemas-microsoft-com:office:excel"
 xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet">
 <Styles>
  <Style ss:ID="Default" ss:Name="Normal">
   <Alignment ss:Vertical="Center"/>
   <Font ss:FontName="Arial" ss:Size="10"/>
  </Style>
  <Style ss:ID="sTitle">
   <Alignment ss:Horizontal="Left" ss:Vertical="Center"/>
   <Font ss:FontName="Arial" ss:Size="13" ss:Bold="1" ss:Color="#FFFFFF"/>
   <Interior ss:Color="#1E293B" ss:Pattern="Solid"/>
  </Style>
  <Style ss:ID="sSubTitle">
   <Alignment ss:Horizontal="Left" ss:Vertical="Center"/>
   <Font ss:FontName="Arial" ss:Size="10" ss:Italic="1" ss:Color="#334155"/>
   <Interior ss:Color="#F1F5F9" ss:Pattern="Solid"/>
  </Style>
  <Style ss:ID="sHeader">
   <Alignment ss:Horizontal="Center" ss:Vertical="Center" ss:WrapText="1"/>
   <Borders>
    <Border ss:Position="Bottom" ss:LineStyle="Continuous" ss:Weight="1"/>
    <Border ss:Position="Left" ss:LineStyle="Continuous" ss:Weight="1"/>
    <Border ss:Position="Right" ss:LineStyle="Continuous" ss:Weight="1"/>
    <Border ss:Position="Top" ss:LineStyle="Continuous" ss:Weight="1"/>
   </Borders>
   <Font ss:FontName="Arial" ss:Size="10" ss:Bold="1" ss:Color="#0F172A"/>
   <Interior ss:Color="#E2E8F0" ss:Pattern="Solid"/>
  </Style>
  <Style ss:ID="sCell">
   <Borders>
    <Border ss:Position="Bottom" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CBD5E1"/>
    <Border ss:Position="Left" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CBD5E1"/>
    <Border ss:Position="Right" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CBD5E1"/>
    <Border ss:Position="Top" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CBD5E1"/>
   </Borders>
  </Style>
  <Style ss:ID="sNum">
   <Alignment ss:Horizontal="Right" ss:Vertical="Center"/>
   <Borders>
    <Border ss:Position="Bottom" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CBD5E1"/>
    <Border ss:Position="Left" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CBD5E1"/>
    <Border ss:Position="Right" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CBD5E1"/>
    <Border ss:Position="Top" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#CBD5E1"/>
   </Borders>
  </Style>
  <Style ss:ID="sCellEdited">
   <Borders>
    <Border ss:Position="Bottom" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#F59E0B"/>
    <Border ss:Position="Left" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#F59E0B"/>
    <Border ss:Position="Right" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#F59E0B"/>
    <Border ss:Position="Top" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#F59E0B"/>
   </Borders>
   <Font ss:FontName="Arial" ss:Size="10" ss:Bold="1" ss:Color="#B45309"/>
   <Interior ss:Color="#FEF3C7" ss:Pattern="Solid"/>
  </Style>
  <Style ss:ID="sNumEdited">
   <Alignment ss:Horizontal="Right" ss:Vertical="Center"/>
   <Borders>
    <Border ss:Position="Bottom" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#F59E0B"/>
    <Border ss:Position="Left" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#F59E0B"/>
    <Border ss:Position="Right" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#F59E0B"/>
    <Border ss:Position="Top" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#F59E0B"/>
   </Borders>
   <Font ss:FontName="Arial" ss:Size="10" ss:Bold="1" ss:Color="#B45309"/>
   <Interior ss:Color="#FEF3C7" ss:Pattern="Solid"/>
  </Style>
  <Style ss:ID="sCellLoss">
   <Borders>
    <Border ss:Position="Bottom" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#FCA5A5"/>
    <Border ss:Position="Left" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#FCA5A5"/>
    <Border ss:Position="Right" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#FCA5A5"/>
    <Border ss:Position="Top" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#FCA5A5"/>
   </Borders>
   <Font ss:FontName="Arial" ss:Size="10" ss:Bold="1" ss:Color="#B91C1C"/>
   <Interior ss:Color="#FEE2E2" ss:Pattern="Solid"/>
  </Style>
  <Style ss:ID="sNumLoss">
   <Alignment ss:Horizontal="Right" ss:Vertical="Center"/>
   <Borders>
    <Border ss:Position="Bottom" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#FCA5A5"/>
    <Border ss:Position="Left" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#FCA5A5"/>
    <Border ss:Position="Right" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#FCA5A5"/>
    <Border ss:Position="Top" ss:LineStyle="Continuous" ss:Weight="1" ss:Color="#FCA5A5"/>
   </Borders>
   <Font ss:FontName="Arial" ss:Size="10" ss:Bold="1" ss:Color="#B91C1C"/>
   <Interior ss:Color="#FEE2E2" ss:Pattern="Solid"/>
  </Style>
 </Styles>
 <Worksheet ss:Name="1_Du_Tru_Bep_ERP">
  <Table>${sheet1Rows}</Table>
 </Worksheet>
 <Worksheet ss:Name="2_Dat_Hang_Bep_TT">
  <Table>${sheet2Rows}</Table>
 </Worksheet>
 <Worksheet ss:Name="3_Vay_Muon_IST">
  <Table>${sheet3Rows}</Table>
 </Worksheet>
 <Worksheet ss:Name="4_Kiem_Ke_EOD_22h30">
  <Table>${sheet4Rows}</Table>
 </Worksheet>
 <Worksheet ss:Name="5_Menu_Engineering_AI">
  <Table>${sheet5Rows}</Table>
 </Worksheet>
</Workbook>`;

    const blob = new Blob(['\uFEFF', workbookXml], { type: 'application/vnd.ms-excel;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Bao_Cao_ERP_KBBQ_${outletCode}_${targetDate}.xls`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1500);
}

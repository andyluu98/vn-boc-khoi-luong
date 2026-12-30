# Hướng dẫn sử dụng

[Về trang chính](../README.md)


## 1. Quy trình bóc khối lượng cho học viên

Ví dụ: bóc bê tông sàn, xây tường, lát nền cho một nhà phố từ bản vẽ PDF `D:\DuAn\NhaPho\KT-01.pdf`.

**Bước 1. Tạo dự án và thêm bản vẽ.**

```text
Tạo dự án bóc khối lượng ở D:\DuAn\NhaPho\boc-khoi-luong, tên "Nhà phố mẫu".
Thêm bản vẽ D:\DuAn\NhaPho\KT-01.pdf, đặt tên "KT-01 Mặt bằng". Cho tôi biết có mấy trang, khổ giấy, tỷ lệ ghi trên bản vẽ.
```

**Bước 2. Hiệu chỉnh tỷ lệ** (bước quan trọng nhất: sai tỷ lệ thì mọi số đều sai).

```text
Trang 1 hiệu chỉnh tỷ lệ bằng đường kích thước tổng giữa trục 1 và trục 5 (ghi 15000).
So với tỷ lệ ghi trên khung tên, lệch bao nhiêu?
```

Hoặc tự làm trên giao diện: bấm **Tỷ lệ 2 điểm**, nhấp hai đầu đường kích thước, nhập `15`. Trang có tỷ lệ khác (chi tiết 1:20) phải hiệu chỉnh riêng.

**Bước 3. Lập danh mục hạng mục.** Mở tệp `ma-cong-tac-mau.csv` trong thư mục dự án, điền mã hiệu theo định mức đơn vị anh chị áp dụng (tệp mẫu chỉ có tên công tác, **không có mã định mức thật**).

```text
Thêm các hạng mục theo tệp ma-cong-tac-mau.csv tôi đã điền: bê tông sàn (m3), xây tường 220 (m3),
trát tường trong (m2), lát nền 600x600 (m2). Nhóm theo Khung và Hoàn thiện.
```

**Bước 4. Tính khối lượng.** Ưu tiên kích thước ghi trên bản vẽ; đo trên trang để đối chiếu hoặc khi không có kích thước ghi:

- Tính theo kích thước ghi: *"Tính diện tích lát nền phòng khách theo kích thước ghi trên bản vẽ, tường dày 220, đối chiếu với số đo trên trang."* Kết quả có dạng `(5,05 - 0,22) x (6,75 - 0,22) = 31,54 m2`.
- Nhờ Claude đo những chỗ không ghi kích thước: *"Đo diện tích sàn theo mép ngoài tường bao, dày 0,12 m, gắn hạng mục bê tông sàn. Đo xong xem lại ảnh để kiểm."*
- Tự đo trên giao diện những chỗ cần mắt người: *"Mở giao diện đo cho dự án này."* Claude trả đường dẫn `http://127.0.0.1:...`, mở bằng trình duyệt, chọn hạng mục bên trái, vẽ.

**Bước 5. Tổng hợp và kiểm tra.**

```text
Tổng hợp khối lượng theo hạng mục và chạy kiểm tra dự án. Liệt kê lỗi, cảnh báo; chưa sửa gì khi tôi chưa đồng ý.
```

**Bước 6. Xuất Excel.**

```text
Xuất bảng khối lượng ra Excel vào D:\DuAn\NhaPho\KhoiLuong.
```

Mở tệp Excel, điền **mã hiệu** (cột B) và **đơn giá** (cột G, ô tô vàng). Thành tiền tự tính. Kỹ sư kiểm tra, ký duyệt trước khi dùng.

**Bước 7 (tùy chọn). Đối chiếu DXF, IFC.**

```text
Đọc D:\DuAn\NhaPho\KC-01.dxf, cho tôi danh sách layer và số block. Đếm block COT-220 rồi so với số cột tôi đã đếm trên PDF.
```

### Tính theo kích thước ghi: các điểm cần biết

| Nội dung | Quy định |
|---|---|
| Đơn vị | Số không ghi đơn vị được hiểu là mm, hoặc mét khi khai báo. Số nhỏ hơn 50 mm hoặc có phần thập phân phải ghi rõ đơn vị |
| Cách viết số | Dấu phẩy là phần thập phân, dấu chấm là phần nghìn. Số hiểu được hai cách, ví dụ `6,750` khi đơn vị là mm, bị từ chối |
| Nguồn từng số | Đọc trên bản vẽ (tờ, trang, vị trí) hoặc do người dùng cho biết. Số chưa có nguồn thì chương trình không tính |
| Thiếu kích thước | Claude hỏi trong hội thoại, ví dụ chiều dày tường hoặc chiều cao tầng |
| Đối chiếu | So với số đo trên trang. Ngưỡng 1%, bản scan 2%, có thể thay đổi theo yêu cầu. Lệch quá ngưỡng thì cảnh báo và nêu cả hai số |
| Không đối chiếu | Phép đo được ghi "Chưa đối chiếu" ở kết quả kiểm tra và trong Excel |

Khi lệch, bảng khối lượng vẫn ghi số theo kích thước ghi kèm nhãn "Cần xác nhận lại" cho đến khi kỹ sư quyết định.

## 2. Câu lệnh mẫu cho Claude

1. *"Trong bản vẽ KT-01 trang 2, tìm tất cả ký hiệu D1, D2, S1 và đếm từng loại. Gắn vào hạng mục cửa đi, cửa sổ."*
2. *"Đo chiều dài tường bao tầng 1 theo trục, cao 3,3 m, dày 0,22 m, trừ cửa D1 1,4x2,4 và hai cửa sổ S1 1,2x1,5. Gắn hạng mục xây tường 220."*
3. *"Trát tường trong phòng khách: chu vi mép trong, cao 3,0 m, trừ cửa, hệ số 1. Báo diễn giải cách tính."*
4. *"Lát nền khu vệ sinh tầng 2: đo đa giác theo mép trong, trừ lỗ hộp kỹ thuật 0,6x0,6."*
5. *"Ván khuôn cột tầng 1: 12 cột 220x220, cao 3,3 m. Hạng mục tính theo 100m2."* (Claude đo chu vi một cột, dùng hệ số 12; code tự chia 100.)
6. *"Đọc mô hình D:\DuAn\NhaPho\KC.ifc, tổng thể tích bê tông theo cấu kiện và tầng. Cấu kiện nào thiếu số liệu thì liệt kê."*
7. *"Phép đo pd7 sai hạng mục, chuyển sang lát nền. Phép đo pd9 vẽ nhầm, xem trước rồi xóa khi tôi đồng ý."*
8. *"Kiểm tra dự án lần cuối rồi xuất Excel. Báo tôi các dòng còn [Chờ bổ sung]."*
9. *"Đọc danh mục bản vẽ, tự đọc tỷ lệ từng trang. Trang nào không chắc thì hỏi tôi."*
10. *"Trang điện tầng 1: đếm ký hiệu theo bảng chú thích, báo số đếm và các điểm nghi ngờ để tôi xem trên giao diện."*
11. *"Đếm cửa trên mặt bằng KT-01 rồi so với bảng thống kê cửa. Tìm diện tích tất cả các phòng, phòng nào lệch diện tích ghi thì báo."*
12. *"Gợi ý mã hiệu theo Thông tư 38 cho các hạng mục đang trống, liệt kê để tôi chọn, chưa điền."*
13. *"Đọc file KT-01.dxf, bóc 10 hạng mục theo layer tôi chốt rồi xuất Excel trong một lượt."*
14. *"Xuất Excel kèm sheet dự toán theo bảng đơn giá D:\DuAn\don-gia-2026.xlsx."*
15. *"Tính diện tích các phòng tầng 1 theo kích thước ghi, đối chiếu từng phòng với số đo. Phòng nào lệch hoặc thiếu kích thước thì báo tôi."*

## 3. Giao diện đo

Công cụ mặc định chạy ngầm; giao diện chỉ mở khi có yêu cầu. Mở bằng câu *"Mở giao diện đo"* (Claude gọi `mo_giao_dien_do`) hoặc lệnh `boc-khoi-luong giao-dien <thư-mục-dự-án>`.

| Vùng | Nội dung |
|---|---|
| Trái | Danh sách bản vẽ, trang (kèm tình trạng tỷ lệ); hạng mục kèm khối lượng; thêm, sửa, xóa hạng mục |
| Giữa | Thanh công cụ và bản vẽ |
| Phải | Phép đo trên trang (chọn để sửa: tên, hạng mục, chiều cao, dày, hệ số, trừ, ghi chú, xóa); thẻ Tổng hợp; thẻ Kiểm tra |

| Công cụ | Phím | Cách dùng |
|---|---|---|
| Chọn | V | Kéo để di chuyển bản vẽ; nhấp phép đo để chọn; kéo ô vuông để sửa điểm |
| Tỷ lệ 2 điểm | K | Nhấp hai đầu một kích thước đã biết, nhập khoảng cách thật (m) |
| Tỷ lệ 1:N | | Nhập tỷ lệ ghi trên khung tên (chỉ đúng khi PDF in đúng khổ) |
| Dài | L | Nhấp từng điểm; nhấp đúp, chuột phải hoặc Enter để kết thúc |
| Diện tích | A | Nhấp các đỉnh đa giác; Enter để khép kín |
| Thể tích | T | Vẽ như diện tích, rồi nhập chiều cao hoặc chiều dày |
| Đếm | C | Mỗi cú nhấp một cái; Enter để lưu |
| Lỗ mở | O | Chọn trước một phép đo diện tích, vẽ đa giác lỗ để trừ |

Phím chung: lăn chuột để phóng to, thu nhỏ; giữ **Shift** để vẽ ngang, dọc; **Backspace** xóa điểm cuối; **Esc** hủy nét đang vẽ; **0** vừa khung; giữ **Space** và kéo để di chuyển khi đang vẽ.

Phép đo theo kích thước ghi không có hình vẽ trên trang: giao diện liệt kê biểu thức, nguồn từng số và kết quả đối chiếu; cho sửa tên, hạng mục, hệ số, ghi chú. Biểu thức được sửa qua Claude.

Số "tạm tính" khi đang vẽ chỉ để xem trước; số chính thức do chương trình tính khi lưu. Giao diện chạy offline, không tải thư viện từ Internet.

## 4. Bóc tự động

Với **PDF xuất thẳng từ CAD** (AutoCAD, Revit...), mỗi nét vẽ trong PDF vẫn là một đường thẳng, đường cong thật. Chương trình đọc các nét đó (không nhìn ảnh, không gọi dịch vụ AI nào, không mất phí) để tự đếm, tự đo. Claude chỉ chọn việc, đọc chữ và báo cáo.

| Chức năng | Cách làm | Công cụ MCP | Nút trên giao diện |
|---|---|---|---|
| Danh mục bản vẽ | Đọc khung tên từng trang: ký hiệu, tên bản vẽ, tỷ lệ ghi | `muc_luc_ban_ve` | |
| Tự đọc tỷ lệ | Đọc chữ "TỶ LỆ 1:100", "TL 1/50"; kiểm bằng các kích thước ghi đo trên nét vẽ. Hai nguồn khớp thì áp dụng; nhiều tỷ lệ, lệch hoặc "NHƯ HÌNH" thì hỏi | `tu_doc_ty_le` | Tự đọc tỷ lệ |
| Đếm ký hiệu theo chú thích | Mỗi dòng chú thích là một mẫu; tìm mọi chỗ giống mẫu, kể cả xoay 90 độ, lật gương; chỗ gần giống ghi nghi ngờ, không đếm | `dem_ky_hieu` | Bóc tự động cả trang |
| Đếm giống mẫu | Kéo khung quanh một ký hiệu trên mặt bằng, đếm mọi ký hiệu giống nó (khi bản vẽ không có chú thích) | `dem_giong_mau` | Đếm giống mẫu (M) |
| Diện tích phòng | Bấm vào trong phòng: tô loang theo nét tường, tự đóng khe cửa theo cung cửa; hoặc tìm mọi phòng có ghi tên và so với diện tích ghi "S = ... m2". Phòng hở thì báo, không trả số | `tim_phong` | Bấm tìm phòng (P) |
| Đếm cửa đi | Cung mở cửa một phần tư vòng kèm lá cửa; gom cửa đôi; nhóm theo bề rộng | `dem_cua` | Bóc tự động cả trang |
| Vật liệu sàn | So mẫu gạch chéo trong từng phòng với ô mẫu ở chú thích vật liệu; không khớp rõ thì để trống | `vat_lieu_san` | Bóc tự động cả trang |
| Đọc bảng | Bảng kẻ ô (thống kê cửa, thép, vật tư) thành hàng, ô | `doc_bang` | Đọc bảng |

**Mọi kết quả tự động là đề xuất chờ duyệt**, giống nét bút chì: hiện nét đứt màu cam trên bản vẽ, điểm nghi ngờ màu xám, chưa tính vào bảng khối lượng. Người xem rồi bấm **Duyệt** (thành phép đo thật) hoặc **Bỏ**, từng cái hoặc cả lượt, ở thẻ "Đề xuất" của giao diện. Qua Claude: `xem_de_xuat`, `duyet_de_xuat`, `bo_de_xuat` (hai công cụ sau chỉ chạy thật khi bạn đồng ý).

Kiểm thử trên bộ bản vẽ mẫu có đáp án (`tests/ban_ve_mau.py`): đếm đúng 6 đèn, 6 ổ cắm (4 cái xoay), 3 công tắc, không đếm nhầm vòng tròn trơn; 3 bộ cửa (0,9 m; 0,8 m; cửa đôi 1,4 m); diện tích 3 phòng lệch dưới 0,01%; gán đúng 3 mã vật liệu sàn; đọc đúng bảng thống kê cửa; trang hai tỷ lệ và trang in thu nhỏ đều được hỏi lại, không áp dụng sai.

**Giới hạn cần biết:**

- Bản scan (chỉ có ảnh): các chức năng trong bảng trên không áp dụng. Claude đọc kích thước ghi từ ảnh trang, chương trình tính khối lượng và đối chiếu với số đo; kỹ sư cần kiểm tra lại các số đã đọc.
- Nét tường được chọn theo độ dày nét. PDF xuất mọi nét cùng độ dày thì phòng có thể vỡ vụn (có cảnh báo).
- Ký hiệu chỉ xét xoay bội số 90 độ, cỡ lệch mẫu trong khoảng 0,85 đến 1,18 lần. Chú thích vẽ to hơn ký hiệu trên mặt bằng thì dùng "Đếm giống mẫu".
- Cửa chỉ nhận dạng cửa đi có vẽ cung mở. Cửa trượt, cửa không vẽ cung phải đếm tay hoặc đối chiếu bảng thống kê.
- Nên so kết quả với bóc tay ở vài tờ đầu của mỗi hồ sơ.

**So với OpenTakeoff:** OpenTakeoff là phần mềm cài đặt đầy đủ (dự toán, hồ sơ thầu, 3D, làm việc nhóm) và có các mô hình AI đọc bản vẽ chạy trên nền tảng trả phí của họ. boc-khoi-luong chỉ làm phần bóc khối lượng, chạy hoàn toàn trên máy, phần tự động dùng thuật toán đọc nét vẽ, trợ lý là Claude của chính bạn. Mã nguồn viết mới, không dùng mã OpenTakeoff.

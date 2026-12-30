---
name: boc-khoi-luong
description: Bóc khối lượng xây dựng từ bản vẽ PDF, DXF, mô hình IFC bằng MCP boc-khoi-luong, ra bảng khối lượng Excel chuẩn Việt Nam (STT, mã hiệu, tên công tác, đơn vị, diễn giải, khối lượng). Dùng khi người dùng nói "bóc khối lượng", "đo bản vẽ", "tính diện tích sàn, chiều dài tường trên PDF", "tính theo kích thước ghi trên bản vẽ", "lập bảng khối lượng", "xuất Excel khối lượng", "đếm cột, cửa trên bản vẽ".
---

# Bóc khối lượng với MCP boc-khoi-luong

Skill này hướng dẫn Claude dùng các công cụ của MCP `boc-khoi-luong` đúng thứ tự, đúng cách làm của kỹ sư dự toán Việt Nam.

## Nguyên tắc không được bỏ

1. **AI chọn việc, code tính.** Claude chọn bản vẽ, vị trí đo, hạng mục. Mọi chiều dài, diện tích, thể tích, tổng cộng, đổi đơn vị lấy từ kết quả công cụ (`khoi_luong`, `hien_thi`). Không tự nhẩm, không tự cộng, không làm tròn lại.
2. **Kích thước ghi trước, đo điểm sau.** Bản vẽ có ghi kích thước thì tính theo số ghi bằng `them_phep_do_kich_thuoc`; đo điểm trên trang để đối chiếu. Chỉ dùng số đo điểm (`them_phep_do`) ở chỗ không ghi kích thước và nêu rõ trong `ghi_chu`.
3. **Thiếu số thì hỏi.** Bản vẽ không ghi chiều dày tường, chiều cao tầng... thì hỏi người dùng trong chat. Không đoán, không lấy số quen dùng.
4. **Tỷ lệ trước, đo điểm sau.** Trang chưa hiệu chỉnh tỷ lệ thì chưa có số đo điểm. Hiệu chỉnh bằng hai điểm của một kích thước ghi trên bản vẽ. Chi tiết phóng to (1:20, 1:10) có tỷ lệ riêng.
5. **Không bịa mã hiệu, đơn giá, hao hụt.** Mã hiệu do người dùng cung cấp (tệp `ma-cong-tac-mau.csv` trong dự án là mẫu để họ tự điền). Chỗ thiếu ghi `[Chờ bổ sung]`. Có thể gọi `goi_y_ma_hieu` (Thông tư 38/2026/TT-BXD) để đưa vài mã cho người dùng chọn; tên không ra kết quả thì thử lại bằng tên ngắn theo cách gọi của định mức; chỉ `sua_hang_muc` khi họ đã chốt mã.
6. **Ghi xong đọc lại.** Sau mỗi lần thêm phép đo, gọi `xem_trang` có lớp phủ hoặc `liet_ke_phep_do` để kiểm.
7. **Xóa phải hỏi.** `xoa_phep_do` mặc định xem trước; chỉ `xac_nhan=true` khi người dùng đồng ý rõ.
8. **Mặc định làm ngầm.** Không gọi `mo_giao_dien_do` khi người dùng chưa yêu cầu. Không chắc vị trí thì phóng to bằng `xem_trang` (`vung`), vẫn chưa rõ thì hỏi trong chat; có thể nhắc rằng họ được nói "mở giao diện đo" để tự xem.

## Việc nhiều bước từ DXF, IFC: viết một kịch bản

Từ 3 hạng mục trở lên lấy số từ DXF, IFC, và chạy được lệnh trên máy: viết một tệp `.py`, chạy một lần, thay cho gọi `them_hang_muc`, `gan_khoi_luong_tu_tep` từng mục. Ít token hơn nhiều, số vẫn do code tính. Không chạy được lệnh thì dùng công cụ MCP như dưới.

```python
from boc_khoi_luong import kich_ban as kb

kb.xem_dxf(r"D:\DuAn\KT-01.dxf")          # lượt 1: chỉ dòng này, để xem layer, block, đơn vị

da = kb.DuAn(r"D:\DuAn\khoi-luong", "Nhà phố")   # lượt 2: sau khi người dùng chốt layer nào là công tác nào
da.tu_tep(r"D:\DuAn\KT-01.dxf", [
    # tên công tác, đơn vị, chỉ số (dai, dien_tich, so_block), layer hoặc tên block, tùy chọn
    ("Lát nền 600x600", "m2", "dien_tich", "NEN", {"nhom": "Hoàn thiện"}),
    ("Lắp cửa đi D1", "bộ", "so_block", "CUA-D1"),
])                                          # bản vẽ không ghi đơn vị: thêm don_vi_ban_ve="mm" khi người dùng xác nhận
kb.goi_y_ma("Lát nền gạch 600x600")        # tùy chọn: gợi ý mã hiệu để người dùng chọn
da.bao_cao()
da.xuat()                                   # hoặc da.xuat(r"D:\DuAn\KhoiLuong")
```

Chạy: `uvx --from git+https://github.com/andyluu98/vn-boc-khoi-luong boc-khoi-luong chay boc.py` (báo không có lệnh `chay` thì thêm `--refresh` sau `uvx`).

- Tùy chọn mỗi mục: `he_so`, `nhom`, `ma_hieu`, `ghi_chu`, `layer` (lọc block). IFC: chỉ số `the_tich`, `dien_tich`, `dai`, `so_luong`, đối tượng là loại (`"IfcSlab"`), thêm `tang`, `vat_lieu`.
- Có mục lỗi thì không ghi mục nào. Sửa rồi chạy lại; số đã ghi không bị cộng trùng.
- Không gõ số khối lượng vào kịch bản, không sửa `du-an.json`. Xóa phép đo, duyệt đề xuất vẫn dùng công cụ MCP và phải hỏi người dùng.
- Bản vẽ PDF: theo quy trình dưới, vì cần xem ảnh từng bước. Đã đọc xong kích thước của nhiều phòng thì ghi một lượt: `da.theo_kich_thuoc("bv1", 1, "Phòng khách", "(5050 - 220) x (6750 - 220)", "m2", hm, [{"ghi": "5050"}, {"ghi": "6750"}, {"ghi": "220", "nguon": "nguoi_dung"}], doi_chieu={"diem": [...]})`, với `hm = da.hang_muc("Lát nền", "m2")`.

## Quy trình chuẩn

```text
kiem_tra_moi_truong
tao_du_an (hoặc mo_du_an)
them_ban_ve  ->  thong_tin_ban_ve  ->  doc_chu_trang(tu_khoa = kích thước, "1:100")
hieu_chinh_ty_le (cach=hai_diem, hai đầu đường kích thước, khoang_cach_m)
them_hang_muc (tên công tác, đơn vị; mã hiệu nếu người dùng đưa)
them_phep_do_kich_thuoc (chỗ có ghi kích thước, kèm doi_chieu_diem)
them_phep_do (chỗ không ghi kích thước)  ->  xem_trang (kiểm lớp phủ)
tong_hop_khoi_luong  ->  kiem_tra_du_an  ->  báo lỗi, cảnh báo cho người dùng
xuat_excel  ->  báo đường dẫn tệp
```

## Tính theo kích thước ghi

1. Đọc số: `doc_chu_trang` (`tu_khoa`) cho PDF có lớp chữ, `xem_trang` (`vung`) để biết số đó thuộc đường kích thước nào: tim trục, mép tường hay thông thủy.
2. Đủ số chưa: kích thước theo tim trục cần thêm chiều dày tường. Không thấy trên bản vẽ thì hỏi người dùng, chờ trả lời rồi mới tính.
3. Gọi `them_phep_do_kich_thuoc`: chép nguyên số ghi vào `bieu_thuc`, không tính trước. Liệt kê đủ số đã dùng trong `kich_thuoc`.
4. Kèm `doi_chieu_diem` khi trang đã có tỷ lệ: đa giác đúng hình của biểu thức (mép trong nếu biểu thức đã trừ tường).
5. `trang_thai = lech`: đọc lại số, xem lại điểm và tỷ lệ. Vẫn lệch thì báo người dùng cả hai số, không tự chọn. Không nới `nguong_lech` khi người dùng chưa đồng ý.

| Việc | `bieu_thuc` | `don_vi_ket_qua` | Thêm |
|---|---|---|---|
| Lát nền theo tim trục, trừ tường | `(5050 - 220) x (6750 - 220)` | `m2` | |
| Phòng chữ L | `5050 x 6750 - 1200 x 2400` | `m2` | |
| Xây tường | `2 lần x (10000 + 6000)` | `m3` | `chieu_cao`, `day`, `tru` |
| Bê tông cột | `220 x 220` | `m3` | `chieu_cao`, `so_luong` |
| Đếm theo lưới | `3 x 4` | `cái` | |

Biểu thức dùng mm; `chieu_cao`, `day`, `tru` dùng mét. Phép đo có sẵn dùng làm `doi_chieu_phep_do` thì không để cùng hạng mục, tránh cộng hai lần.

## Bóc tự động (PDF xuất từ CAD)

Bản vẽ PDF xuất thẳng từ CAD thì nên chạy phần tự động trước, đo tay sau cho phần còn thiếu:

```text
muc_luc_ban_ve                          biết trang nào là mặt bằng nào, trang nào là bản scan
tu_doc_ty_le (từng trang)               "ap_dung": hỏi người dùng rồi gọi lại ap_dung=true
                                        "hoi": đưa các lựa chọn cho người dùng chọn, KHÔNG tự chọn
dem_ky_hieu                             đếm theo bảng chú thích (điện, nước, thiết bị)
dem_cua  +  doc_bang("thống kê cửa")    đối chiếu số cửa đếm được với bảng; lệch thì báo cả hai số
tim_phong(tat_ca=true)                  diện tích phòng, so với diện tích ghi trên bản vẽ
vat_lieu_san                            diện tích sàn theo mã vật liệu
xem_trang (lớp phủ: cam = đề xuất, xám = nghi ngờ)  ->  tóm tắt trong chat để người dùng quyết định
duyet_de_xuat / bo_de_xuat              chỉ xac_nhan=true khi người dùng đồng ý rõ
```

- Kết quả tự động là **đề xuất chờ duyệt**, chưa vào bảng khối lượng. Báo người dùng: số đếm, số điểm nghi ngờ, độ tin cậy, đề xuất nào lệch diện tích ghi.
- Điểm nghi ngờ (xám) không được đếm. Nhắc người dùng xem từng điểm nghi ngờ trước khi duyệt.
- Chú thích vẽ khác cỡ, cửa không vẽ cung: tự động không làm được, chuyển sang `dem_giong_mau` (kéo khung quanh một ký hiệu trên mặt bằng) hoặc đo tay.
- Khi duyệt, gắn hạng mục (`hang_muc`) để số vào đúng dòng công tác.

## Bản vẽ scan (chỉ có ảnh)

Các công cụ tự động không đọc được bản scan. Claude tự nhìn ảnh, tính ngầm theo kích thước ghi:

1. `xem_trang` cả trang để biết bố cục và hệ số đổi tọa độ, rồi phóng to từng vùng bằng `vung` để đọc kích thước.
2. `them_phep_do_kich_thuoc` cho những chỗ có ghi kích thước.
3. Để đối chiếu và đo chỗ không ghi: `hieu_chinh_ty_le` hai điểm theo kích thước ghi **dài nhất** trên trang.
4. Đo thử một kích thước ghi khác. Lệch quá 2% thì chọn lại điểm; vẫn lệch thì báo người dùng, không đo tiếp.
5. Lấy điểm theo từng mép tường, `xem_trang` có lớp phủ để kiểm hình nằm đúng chỗ.
6. Báo rõ số nào lấy từ bản scan và chữ nào mờ, không chắc. Không đoán kích thước đọc không rõ: hỏi người dùng.

## Chọn loại phép đo bằng điểm

| Công tác | Đơn vị | Loại phép đo | Ghi chú |
|---|---|---|---|
| Bê tông sàn, móng băng, giằng | m3 | `the_tich` (đa giác x chiều dày) hoặc `dai` + `chieu_cao` + `day` | chiều dày, chiều cao tính bằng mét |
| Xây tường | m3 | `dai` + `chieu_cao` + `day`, `tru` cửa | trừ cửa theo kích thước thông thủy |
| Trát, sơn tường | m2 | `dai` + `chieu_cao`, `he_so=2` nếu hai mặt, `tru` cửa | |
| Lát nền, trần | m2 | `dien_tich`, `lo_mo` cho phần không lát | đo theo mép trong tường |
| Ván khuôn | m2 hoặc 100m2 | `dai` (chu vi) + `chieu_cao` | hạng mục 100m2 thì code tự chia 100 |
| Cột, cọc, thiết bị, cửa | cái, bộ | `dem` | |
| Cốt thép | kg, tấn | không đo trên mặt bằng | lấy từ bảng thống kê thép của bản vẽ kết cấu |

Tọa độ điểm là pixel của ảnh trang ở DPI của bản vẽ. Lấy vị trí ký hiệu, kích thước bằng `doc_chu_trang` với `tu_khoa`; xem ảnh bằng `xem_trang` (có thể cắt `vung` để phóng to). Ảnh trả về có thể đã thu nhỏ: đổi tọa độ theo hướng dẫn đi kèm ảnh.

## DXF và IFC

- `boc_dxf`: tổng chiều dài, diện tích hình kín theo layer, đếm block. Bản vẽ không ghi đơn vị thì hỏi người dùng (mm, cm, m), không đoán. DWG cần lưu sang DXF.
- `boc_ifc`: khối lượng theo loại cấu kiện, tầng, vật liệu từ Qto. Thiếu Qto thì báo người dùng xuất lại IFC kèm base quantities.
- `gan_khoi_luong_tu_tep`: ghi số DXF, IFC vào hạng mục; code tính lại từ tệp và lưu bản băm để phát hiện tệp đổi.

## Báo cáo cho người dùng

- Trích đúng `hien_thi` của công cụ, kèm nguồn (bản vẽ, trang, mã phép đo).
- Nêu rõ các mục `kiem_tra_du_an` trả về: lỗi phải sửa, cảnh báo nên xem, nhắc (mã hiệu thiếu).
- Kết thúc bằng đường dẫn tệp Excel và nhắc kỹ sư điền mã hiệu, đơn giá, duyệt trước khi dùng.

## Skill liên quan

`doc-ban-ve`, `boc-tu-cad`, `boc-khoi-luong-ifc`, `cong-tac-lien-quan`, `kiem-tra-du-lieu-khoi-luong`, `bao-cao-khoi-luong`, `lap-du-toan-nhap`, `truy-vet-nguon-so-lieu`.

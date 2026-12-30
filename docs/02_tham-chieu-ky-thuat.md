# Tham chiếu kỹ thuật

[Về trang chính](../README.md)


## 1. Danh sách công cụ MCP

| Công cụ | Việc | Ghi dữ liệu? |
|---|---|---|
| `kiem_tra_moi_truong` | Phiên bản, thư viện PDF, DXF, IFC, Excel đã sẵn sàng chưa | Không |
| `tao_du_an` | Tạo thư mục dự án, `du-an.json`, tệp mẫu mã công tác | Có (tạo mới, không ghi đè) |
| `mo_du_an` | Tóm tắt dự án: bản vẽ, tỷ lệ từng trang, hạng mục, số phép đo | Không |
| `them_ban_ve` | Thêm PDF (chép vào `ban-ve/`, tệp gốc không bị sửa) | Có |
| `thong_tin_ban_ve` | Khổ giấy, kích thước pixel, tỷ lệ đã hiệu chỉnh, tỷ lệ ghi trong chữ | Không |
| `doc_chu_trang` | Chữ của trang; tìm từ khóa và trả vị trí pixel | Không |
| `xem_trang` | Ảnh trang hoặc một vùng, kèm lớp phủ các phép đo | Không |
| `hieu_chinh_ty_le` | Tỷ lệ bằng hai điểm và khoảng cách thật, hoặc tỷ lệ 1:N | Có |
| `them_hang_muc`, `sua_hang_muc` | Dòng công tác: tên, đơn vị, mã hiệu (người dùng cung cấp), nhóm | Có |
| `them_phep_do_kich_thuoc` | Tính từ kích thước ghi trên bản vẽ bằng một biểu thức; lưu nguồn từng số, đối chiếu với số đo | Có |
| `them_phep_do` | Đo bằng điểm: dài, diện tích, thể tích, đếm; trả khối lượng do code tính | Có |
| `sua_phep_do` | Sửa phép đo; trả số mới và số trước khi sửa | Có |
| `xoa_phep_do` | Mặc định chỉ xem trước; xóa thật khi `xac_nhan=true` | Có (sau khi xác nhận) |
| `liet_ke_phep_do` | Phép đo kèm khối lượng, lọc theo bản vẽ, trang, hạng mục | Không |
| `tong_hop_khoi_luong` | Khối lượng theo hạng mục, đã đổi sang đơn vị hạng mục | Không |
| `kiem_tra_du_an` | Soát lỗi trước khi xuất | Không |
| `goi_y_ma_hieu` | Gợi ý mã hiệu nhóm công tác theo Thông tư 38/2026/TT-BXD, kèm phụ lục, trang; không tự gán | Không |
| `boc_dxf` | Chiều dài, diện tích theo layer, đếm block | Không |
| `boc_ifc` | Khối lượng theo loại cấu kiện, tầng, vật liệu (cần `[ifc]`) | Không |
| `gan_khoi_luong_tu_tep` | Ghi số từ DXF, IFC vào hạng mục; lưu bản băm tệp | Có |
| `xuat_excel` | Xuất bảng khối lượng, đọc lại tệp để kiểm | Có (tệp mới) |
| `mo_giao_dien_do` | Chạy giao diện đo trên 127.0.0.1, trả đường dẫn | Không |
| `muc_luc_ban_ve` | Danh mục bản vẽ đọc từ khung tên: ký hiệu, tên, tỷ lệ ghi, trang scan | Không |
| `tu_doc_ty_le` | Tự đọc tỷ lệ, kiểm bằng kích thước ghi; `ap_dung=true` ghi khi kết luận rõ | Có (khi `ap_dung`) |
| `dem_ky_hieu` | Đếm ký hiệu theo bảng chú thích | Đề xuất chờ duyệt |
| `dem_giong_mau` | Đếm ký hiệu giống ký hiệu trong một khung | Đề xuất chờ duyệt |
| `tim_phong` | Diện tích phòng theo nét tường (bấm một điểm, hoặc mọi phòng có tên) | Đề xuất chờ duyệt |
| `dem_cua` | Đếm cửa đi theo cung mở, nhóm theo bề rộng | Đề xuất chờ duyệt |
| `vat_lieu_san` | Diện tích sàn theo mã vật liệu (so mẫu gạch chéo) | Đề xuất chờ duyệt |
| `doc_bang` | Đọc bảng kẻ ô thành hàng, ô | Không |
| `xem_de_xuat` | Đề xuất chờ duyệt theo lượt, kèm khối lượng tính thử | Không |
| `duyet_de_xuat`, `bo_de_xuat` | Duyệt thành phép đo, hoặc bỏ; mặc định chỉ xem trước | Có (sau khi xác nhận) |

**Loại phép đo:**

| `loai` | Kết quả | Tham số thêm |
|---|---|---|
| `dai` | m | có `chieu_cao` thì ra m2 (dài x cao); có thêm `day` thì ra m3; `tru` trừ cửa theo kích thước |
| `dien_tich` | m2 | `lo_mo` (đa giác trừ), `tru` (trừ theo kích thước) |
| `the_tich` | m3 | `chieu_cao` bắt buộc; `lo_mo`, `tru` như diện tích |
| `dem` | cái | không cần tỷ lệ |
| `kich_thuoc` | m, m2, m3, cái | tạo bằng `them_phep_do_kich_thuoc`; không cần tỷ lệ, trừ khi đối chiếu |

Mọi loại có `he_so` (ví dụ 2 cho trát hai mặt, số tầng giống nhau). Đơn vị hạng mục `100m2`, `100m3` được code tự chia 100. Hạng mục tính `kg`, `tấn` không cộng được từ phép đo hình học (thép lấy từ bảng thống kê thép).

### Phép đo theo kích thước ghi

```text
them_phep_do_kich_thuoc(ban_ve="bv1", trang=1, ten="Phòng khách", hang_muc="hm3",
  bieu_thuc="(5050 - 220) x (6750 - 220)", don_vi_ket_qua="m2",
  kich_thuoc=[{"ghi": "5050", "mo_ta": "trục 1-2", "vi_tri": [820, 1410]}, {"ghi": "6750", "mo_ta": "trục A-B"},
              {"ghi": "220", "mo_ta": "dày tường", "nguon": "nguoi_dung"}],
  doi_chieu_diem=[[...], [...], [...], [...]])
-> (5,05 - 0,22) x (6,75 - 0,22) = 31,54 m2
```

- **Biểu thức:** chỉ nhận số, `mm`, `cm`, `m`, `lần`, các dấu `+ - x /` và ngoặc tròn; được tách bằng bộ đọc riêng, không dùng `eval`. Phép chia chỉ nhận số chia là số lần. Số lần nhân viết kèm chữ "lần": `2 lần x (4280 + 5780)`.
- **Kiểm thứ nguyên:** không cộng chiều dài với diện tích; kết quả phải đúng `don_vi_ket_qua`. Phần trong ngoặc bằng 0 hoặc âm bị từ chối.
- **Tùy chọn:** `chieu_cao`, `day`, `tru` tính bằng mét như `them_phep_do`; `so_luong`, `he_so`. Thứ tự tính: dài x cao, trừ lỗ mở, x dày, x số lượng, x hệ số.
- **Nguồn:** mọi kích thước trong biểu thức, `chieu_cao`, `day` phải có trong `kich_thuoc`, với `nguon` là `ban_ve` hoặc `nguoi_dung`. Kích thước đọc ở tờ khác ghi thêm `ban_ve`, `trang`.
- **Đối chiếu:** `doi_chieu_diem` hoặc `doi_chieu_phep_do` (cùng trang). Chương trình so phần hình của biểu thức (m, m2 hoặc số đếm, chưa tính cao, dày, trừ, hệ số) với số đo theo tỷ lệ trang. `nguong_lech` mặc định 1%, bản scan 2%; số đếm phải bằng nhau.
- **Kiểm tra dự án:** `doi_chieu_lech`, `doi_chieu_khong_tinh_duoc` là cảnh báo; `chua_doi_chieu` là nhắc; `cong_trung_doi_chieu` là lỗi khi phép đo dùng để đối chiếu nằm cùng hạng mục nên bị cộng hai lần.
- **Kịch bản:** `da.theo_kich_thuoc(ban_ve, trang, ten, bieu_thuc, don_vi_ket_qua, hang_muc, kich_thuoc, ...)`; chạy lại không cộng trùng theo tên.

## 2. Skill tiếng Việt

| Skill | Dùng khi | Nguồn |
|---|---|---|
| `boc-khoi-luong` | Quy trình chính, thứ tự gọi công cụ, chọn loại phép đo | Viết mới |
| `doc-ban-ve` | Đọc khung tên, tỷ lệ, ký hiệu, chọn điểm hiệu chỉnh | DDC `drawing-analyzer`, `pdf-to-structured` |
| `boc-tu-cad` | Bóc theo layer, block của DXF | DDC `cad-to-data`, `dwg-to-excel` |
| `boc-khoi-luong-ifc` | Bóc từ IFC theo Qto | DDC `ifc-qto-extraction`, `ifc-data-extraction` |
| `cong-tac-lien-quan` | Gợi ý công tác đi kèm để không sót | DDC `cwicr-takeoff-helper` |
| `kiem-tra-du-lieu-khoi-luong` | Soát chất lượng dữ liệu, số bất thường | DDC `data-quality-check`, `data-anomaly-detector` |
| `bao-cao-khoi-luong` | Tổng hợp, trình bày bảng khối lượng | DDC `qto-report`, `bim-qto` |
| `lap-du-toan-nhap` | Thêm đơn giá, thành tiền bằng công thức (không tự điền giá) | DDC `estimate-builder` |
| `truy-vet-nguon-so-lieu` | Số này từ đâu, bản vẽ đổi ảnh hưởng gì | DDC `data-lineage-tracker` |

Các skill DDC đã được dịch và điều chỉnh: bỏ đơn vị Mỹ, hệ số hao hụt, tỷ lệ chi phí, công thức ước lượng nhanh; thay bằng quy trình gọi công cụ và cách làm Việt Nam. Xem [NOTICE.md](../NOTICE.md).

## 3. Dữ liệu dự án và tệp Excel

### du-an.json

```text
<thư-mục-dự-án>/
  du-an.json              bản vẽ, trang, tỷ lệ, hạng mục, phép đo, lịch sử, phép đo đã xóa
  ma-cong-tac-mau.csv     MẪU để tự điền mã hiệu định mức (không có mã thật)
  ban-ve/                 bản sao các PDF đã thêm
  _backup/                bản cũ của du-an.json, tối đa một bản mỗi phút, không tự xóa
  .anh-trang/             ảnh PNG trang để giao diện hiển thị (tạo lại được)
  xuat-excel/             các bảng khối lượng đã xuất
```

- `phien_ban_schema` (hiện là 1): bản mới hơn của chương trình mở được tệp cũ; tệp từ bản mới hơn thì báo cập nhật.
- Mỗi lần ghi: khóa tệp, đọc bản mới nhất, ghi tệp tạm rồi đổi tên (không bao giờ để tệp ghi dở), tăng `ban_sua`, thêm một dòng `lich_su` (ai: `mcp` hay `web`, việc gì, lúc nào).
- Phép đo loại `kich_thuoc` có từ bản 0.4.0. Tệp cũ mở bình thường; bản cũ hơn 0.4.0 không tính được loại phép đo này.
- Phép đo bị xóa được giữ nguyên trong mục `da_xoa`.
- Dự án mẫu dựng sẵn: [`vi-du/nha-mau/`](../vi-du/nha-mau) (bản vẽ mẫu tự tạo bằng code, không phải công trình thật; mã hiệu để trống).

### Tệp Excel

Tên `NN_bang-khoi-luong-<ten-du-an>.xlsx`, số tăng dần, **không ghi đè**. Bốn sheet (thêm sheet `Dự toán` khi bạn đưa bảng đơn giá):

| Sheet | Nội dung |
|---|---|
| `BangKhoiLuong` | Mỗi hạng mục một dòng in đậm: Khối lượng = `SUM` các dòng chi tiết bên dưới; mỗi phép đo một dòng diễn giải (cách tính, trừ, hệ số) và nguồn (bản vẽ, trang, mã phép đo). Mã hiệu trống và Đơn giá ghi `[Chờ bổ sung]` (ô tô vàng); Thành tiền là công thức, tự ra số khi điền đơn giá |
| `TongHop` | Một dòng mỗi hạng mục, tham chiếu sang `BangKhoiLuong`; dòng tổng thành tiền |
| `Dự toán` | Chỉ khi `xuat_excel` có `bang_don_gia` (tệp .xlsx, .csv đơn giá do bạn cung cấp: mã hiệu, tên, đơn vị, VL, NC, M). Khối lượng là công thức trỏ sang `TongHop`; thành tiền là công thức; hạng mục không có giá ghi `[Chờ bổ sung]`. Không tự thêm thuế, chi phí chung, hao hụt |
| `Nguon` | Dự án, thời điểm xuất, tỷ lệ và cách hiệu chỉnh từng trang, biểu thức và nơi đọc từng kích thước ghi, kết quả kiểm tra, lưu ý |
| `ThuyetMinh` | Loại khối lượng, căn cứ, phương pháp, đối chiếu kích thước ghi, truy xuất, phạm vi tránh trùng lặp; trình bày theo Hướng dẫn kèm Quyết định 1041/QĐ-BXD. Phần kỹ sư phải ghi được tô vàng |

Khối lượng tính trên số đầy đủ; Excel chỉ định dạng 3 chữ số thập phân khi hiển thị. Chữ người dùng nhập không bao giờ bị hiểu thành công thức.

## 4. An toàn và dữ liệu

- **Chạy trên máy.** Bản vẽ được đọc trên máy bạn. MCP nói chuyện với Claude qua stdio, không mở cổng mạng.
- **Giao diện đo chỉ nghe 127.0.0.1**, cổng ngẫu nhiên. Mỗi lần chạy có một khóa phiên ngẫu nhiên trong đường dẫn (`#k=...`); trang web khác trên máy không đọc, ghi được dự án. Máy chủ kiểm header Host, chặn yêu cầu quá lớn, chỉ phục vụ tệp của giao diện và ảnh trang của dự án đang mở.
- **Công cụ MCP không chạy code tùy ý.** Mọi công cụ là hàm viết sẵn; lệnh `boc-khoi-luong chay` thì chạy tệp Python được chỉ định, chỉ dùng với kịch bản đã xem nội dung; tham số đều được kiểm (đường dẫn tuyệt đối, không đường dẫn mạng, tọa độ trong trang, số dương).
- **Không ghi đè, không xóa.** Tệp gốc của bạn chỉ được đọc. Excel không ghi đè. `du-an.json` có bản sao lưu. Xóa phép đo cần xác nhận và vẫn giữ bản trong `da_xoa`.
- **Dữ liệu gửi cho nhà cung cấp AI.** Những gì công cụ trả về (chữ trên bản vẽ, ảnh trang khi dùng `xem_trang`, số liệu) được gửi tới mô hình AI bạn đang dùng. Kiểm tra quy định bảo mật của dự án trước khi dùng với hồ sơ khách hàng.
- **Không thay kỹ sư.** Bảng khối lượng là bản nháp có căn cứ; người có trách nhiệm phải kiểm tra, ký duyệt trước khi dùng cho hợp đồng, thanh quyết toán.

## 5. Phát triển

```powershell
git clone https://github.com/andyluu98/vn-boc-khoi-luong
cd vn-boc-khoi-luong
uv sync --extra ifc
uv run pytest
```

| Thư mục, tệp | Nội dung |
|---|---|
| `src/boc_khoi_luong/server.py` | MCP server, 34 công cụ, lệnh dòng lệnh |
| `src/boc_khoi_luong/kich_ban.py`, `nguon_tep.py` | Kịch bản bóc nhiều hạng mục trong một lượt; lấy số từ DXF, IFC |
| `src/boc_khoi_luong/ma_hieu.py`, `scripts/tach_ma_hieu.py` | Gợi ý mã hiệu; tách danh mục mã từ PDF Thông tư 38 |
| `src/boc_khoi_luong/net_ve.py` | Đọc nét vẽ PDF (pdfplumber): đoạn thẳng, đường cong, vùng tô, chữ; raster nét vẽ |
| `src/boc_khoi_luong/ty_le_tu_dong.py`, `muc_luc.py` | Tự đọc tỷ lệ; đọc khung tên, tìm chữ mọi trang |
| `src/boc_khoi_luong/ky_hieu.py`, `bang.py` | Đếm ký hiệu theo mẫu; đọc bảng kẻ ô |
| `src/boc_khoi_luong/cua.py`, `phong.py`, `vat_lieu_san.py` | Cửa, diện tích phòng, vật liệu sàn |
| `src/boc_khoi_luong/tu_dong.py` | Nối thuật toán với dự án, lưu đề xuất chờ duyệt |
| `src/boc_khoi_luong/du_toan.py` | Đọc bảng đơn giá người dùng cung cấp, ghép vào hạng mục |
| `src/boc_khoi_luong/du_an.py` | Thư mục dự án, `du-an.json`, khóa tệp, ghi an toàn, sao lưu |
| `src/boc_khoi_luong/do_luong.py` | Hình học: dài, diện tích (công thức Gauss), đa giác tự cắt, tỷ lệ, đơn vị, làm tròn |
| `src/boc_khoi_luong/kich_thuoc.py` | Đọc biểu thức kích thước ghi, kiểm nguồn, đối chiếu với số đo |
| `src/boc_khoi_luong/pdf.py` | pypdfium2: trang, khổ giấy, chữ, vị trí từ khóa, ảnh PNG |
| `src/boc_khoi_luong/dxf.py` | ezdxf: chiều dài, diện tích (cả đoạn cong bulge), block theo layer |
| `src/boc_khoi_luong/ifc.py` | IfcOpenShell: khối lượng từ Qto theo loại, tầng, vật liệu |
| `src/boc_khoi_luong/tong_hop.py` | Tổng hợp theo hạng mục, kiểm tra dự án |
| `src/boc_khoi_luong/excel.py` | Xuất Excel |
| `src/boc_khoi_luong/giao_dien.py`, `web/` | Máy chủ giao diện đo và HTML, CSS, JavaScript thuần |
| `src/boc_khoi_luong/vi_du.py` | Vẽ PDF mặt bằng mẫu bằng code, tạo dự án mẫu |
| `skills/` | 9 skill tiếng Việt |
| `vi-du/nha-mau/` | Dự án mẫu dựng sẵn |
| `tests/` | 356 phép thử; `tests/ban_ve_mau.py` vẽ bộ bản vẽ mẫu 4 trang có đáp án cho bóc tự động; hình học có ca tính tay, schema dự án, PDF, DXF, IFC (bỏ qua nếu thiếu IfcOpenShell), Excel đọc lại công thức, gọi công cụ MCP, máy chủ web cổng tạm |

## 6. Nguồn tham khảo và giấy phép

boc-khoi-luong dùng giấy phép [MIT](../LICENSE), Copyright (c) 2026 Andy Luu. Mã nguồn viết mới hoàn toàn.

| Nguồn | Giấy phép | Cách dùng |
|---|---|---|
| [Kentucky-ai/opentakeoff](https://github.com/Kentucky-ai/opentakeoff) | AGPL-3.0 | **Chỉ học cấu trúc, không dùng mã**: đọc README, tài liệu agent, danh sách công cụ MCP để học cách tổ chức dự án, trang bản vẽ, cổng tỷ lệ (không đo khi chưa xác nhận tỷ lệ), phép đo, hạng mục, xuất |
| [datadrivenconstruction/DDC_Skills_for_AI_Agents_in_Construction](https://github.com/datadrivenconstruction/DDC_Skills_for_AI_Agents_in_Construction) | MIT | 8 skill đã Việt hóa, điều chỉnh; ghi nguồn trong từng skill; giấy phép gốc chép nguyên văn trong [NOTICE.md](../NOTICE.md) |
| [zeussilver/bim-ifc-mcp](https://github.com/zeussilver/bim-ifc-mcp) | Không ghi giấy phép khi tra | Chỉ học ý tưởng "mô hình đề xuất, code tính" và ghi nguồn từng con số |
| [masoodkaramoozian/ifc-agent-tools](https://github.com/masoodkaramoozian/ifc-agent-tools), [smartaec/ifcMCP](https://github.com/smartaec/ifcMCP) | MIT, Apache-2.0 | Chỉ học cách chia công cụ MCP cho IFC |

Thư viện khi chạy: [pypdfium2](https://github.com/pypdfium2-team/pypdfium2), [pdfplumber](https://github.com/jsvine/pdfplumber) (MIT), [NumPy](https://numpy.org), [SciPy](https://scipy.org), [ezdxf](https://github.com/mozman/ezdxf), [openpyxl](https://openpyxl.readthedocs.io), [Pillow](https://python-pillow.org), [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk), [IfcOpenShell](https://ifcopenshell.org) (tùy chọn). Các nguồn trên tra ngày 08/12/2026.

Danh mục mã hiệu tách từ phụ lục thay thế của Thông tư 38/2026/TT-BXD, gửi kèm [Công văn 9947/BXD-VPB ngày 29/6/2026](https://dauthaumuasam.vn/wp-content/uploads/2026/06/Cong-van-9947-BXD-VPB-Thay-the-phu-luc-kem-theo-Thong-tu-36-2026-BXD-va-38-2026-BXD.pdf). Chỉ gồm mã nhóm công tác của Phụ lục II, III, VI, đơn vị tính và số trang; không gồm hao phí định mức. Việc tách bằng chương trình có thể sót mã: văn bản gốc là căn cứ.

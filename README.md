<p align="center">
  <img src="docs/anh/bia.png" alt="VN Bóc Khối Lượng: từ bản vẽ PDF, DXF, IFC đến bảng khối lượng Excel" width="100%">
</p>

<h1 align="center">VN Bóc Khối Lượng</h1>

<p align="center">
  <b>Từ bản vẽ PDF, DXF, IFC đến bảng khối lượng Excel, điều khiển bằng tiếng Việt qua Claude.</b><br>
  AI chọn việc, chương trình tính toán, kỹ sư kiểm tra và quyết định.
</p>

<p align="center">
  <a href="https://github.com/andyluu98/vn-boc-khoi-luong/actions/workflows/ci.yml"><img src="https://github.com/andyluu98/vn-boc-khoi-luong/actions/workflows/ci.yml/badge.svg" alt="Kiểm thử tự động"></a>
  <img src="https://img.shields.io/badge/phi%C3%AAn%20b%E1%BA%A3n-0.4.0-0a8ea0" alt="Phiên bản 0.4.0">
  <img src="https://img.shields.io/badge/python-3.10%2B-1b2b4b" alt="Python 3.10 trở lên">
  <img src="https://img.shields.io/badge/gi%E1%BA%A5y%20ph%C3%A9p-MIT-c99a2e" alt="Giấy phép MIT">
</p>

<p align="center">
  <a href="#cài-đặt">Cài đặt</a> ·
  <a href="#cách-hoạt-động">Cách hoạt động</a> ·
  <a href="#hiệu-năng">Hiệu năng</a> ·
  <a href="#căn-cứ-áp-dụng-tại-việt-nam">Căn cứ áp dụng</a> ·
  <a href="docs/01_huong-dan-su-dung.md">Hướng dẫn sử dụng</a>
</p>

---

## Tổng quan

VN Bóc Khối Lượng là công cụ mã nguồn mở hỗ trợ kỹ sư xây dựng xác định khối lượng từ hồ sơ thiết kế. Người dùng nêu yêu cầu bằng tiếng Việt; Claude lựa chọn thao tác; toàn bộ phép tính do chương trình thực hiện trên máy của người dùng.

| Năng lực | Nội dung |
|---|---|
| **Đọc ba loại hồ sơ** | Bản vẽ PDF, bản vẽ CAD (DXF), mô hình BIM (IFC) |
| **Bóc tự động từ PDF xuất từ CAD** | Đọc tỷ lệ, đếm ký hiệu theo chú thích, đếm cửa, tính diện tích phòng, đọc bảng thống kê |
| **Tính theo kích thước ghi** | Khối lượng tính từ các số ghi trên bản vẽ, có đối chiếu với số đo trên trang |
| **Truy xuất nguồn số liệu** | Mỗi khối lượng kèm diễn giải, tên bản vẽ, trang hoặc layer và mã phép đo |
| **Gợi ý mã hiệu định mức** | Tra theo Thông tư 38/2026/TT-BXD, kèm phụ lục và số trang để kỹ sư đối chiếu |
| **Xuất Excel hoàn chỉnh** | Bảng khối lượng có công thức, bảng tổng hợp, nguồn số liệu và thuyết minh |
| **Kiểm soát của kỹ sư** | Kết quả tự động là đề xuất chờ duyệt; mã hiệu và đơn giá không tự điền |

<p align="center">
  <img src="docs/anh/giao-dien-do.png" alt="Giao diện đo trên bản vẽ PDF" width="100%">
  <br><em>Giao diện đo chạy trên máy: khối lượng hiển thị ngay trên bản vẽ và theo từng hạng mục (bản vẽ mẫu).</em>
</p>

## Cách hoạt động

### Quy trình từ bản vẽ đến bảng khối lượng

```mermaid
flowchart LR
    A["Hồ sơ thiết kế<br/>PDF, DXF, IFC"] --> B["Đọc tỷ lệ, layer,<br/>ký hiệu, cấu kiện"]
    B --> C["Đo và đếm<br/>theo hạng mục"]
    C --> D{"Kỹ sư<br/>kiểm tra"}
    D -- Điều chỉnh --> C
    D -- Chấp thuận --> E["Kiểm tra lỗi,<br/>đơn vị, trùng lặp"]
    E --> F["Bảng khối lượng<br/>Excel"]

    classDef vao fill:#1b2b4b,stroke:#1b2b4b,color:#ffffff
    classDef xuly fill:#e6f4f5,stroke:#0a8ea0,color:#1b2b4b
    classDef nguoi fill:#fff2cc,stroke:#c99a2e,color:#1b2b4b
    class A,F vao
    class B,C,E xuly
    class D nguoi
```

### Phân vai giữa kỹ sư, Claude và chương trình

```mermaid
%%{init: {"theme": "base", "themeVariables": {"actorBkg": "#e6f4f5", "actorBorder": "#0a8ea0", "actorTextColor": "#1b2b4b", "actorLineColor": "#0a8ea0", "signalColor": "#1b2b4b", "signalTextColor": "#1b2b4b", "primaryColor": "#e6f4f5", "primaryBorderColor": "#0a8ea0"}}}%%
sequenceDiagram
    actor K as Kỹ sư
    participant C as Claude
    participant P as Chương trình
    participant X as Tệp Excel

    K->>C: Yêu cầu bằng tiếng Việt
    C->>P: Chọn bản vẽ, hạng mục, thao tác
    P->>P: Tính từ kích thước ghi, tọa độ và tỷ lệ
    P-->>C: Khối lượng kèm nguồn
    C-->>K: Trình kết quả, nêu điểm cần xác nhận
    K->>C: Chấp thuận hoặc điều chỉnh
    C->>P: Xuất bảng khối lượng
    P->>X: Ghi công thức, nguồn, thuyết minh
```

### Truy xuất một con số về bản vẽ nguồn

```mermaid
flowchart LR
    S["Xây tường 220<br/><b>21,701 m3</b>"] --> T["Diễn giải<br/>(32,00 x 3,30 - 6,96)<br/>x 0,220"]
    T --> U["Phép đo pd2<br/>Tường bao theo trục"]
    U --> V["Bản vẽ MB-01<br/>trang 1, tỷ lệ 1:50"]

    classDef so fill:#1b2b4b,stroke:#1b2b4b,color:#ffffff
    classDef buoc fill:#e6f4f5,stroke:#0a8ea0,color:#1b2b4b
    class S so
    class T,U,V buoc
```

Ví dụ trên lấy từ dự án mẫu [`vi-du/nha-mau`](vi-du/nha-mau).

## Tính theo kích thước ghi trên bản vẽ

Khi bản vẽ có ghi kích thước, khối lượng được tính từ chính các số đó. Số đo trên trang dùng để đối chiếu, hoặc để tính cho những vị trí không ghi kích thước.

```text
Phòng khách: (5,05 - 0,22) x (6,75 - 0,22) = 31,54 m2
```

- Claude đọc các số ghi và chọn phép tính; chương trình đổi đơn vị, tính kết quả và lập diễn giải.
- Mỗi kích thước được lưu kèm nơi đọc. Kích thước còn thiếu, chẳng hạn chiều dày tường, được hỏi người dùng.
- Khi kết quả lệch so với số đo quá 1% (bản scan: 2%), chương trình cảnh báo và nêu cả hai số để kỹ sư quyết định.

## Bóc tự động từ bản vẽ PDF

Với PDF xuất trực tiếp từ phần mềm CAD, chương trình đọc nét vẽ để đếm và đo, không gọi dịch vụ AI trả phí. Kết quả hiển thị màu cam, chỉ được tính vào bảng khối lượng sau khi kỹ sư duyệt.

<p align="center">
  <img src="docs/anh/boc-tu-dong.png" alt="Đề xuất bóc tự động trên mặt bằng mẫu" width="88%">
  <br><em>Đếm ký hiệu điện, đếm cửa và tính diện tích phòng trên bản vẽ mẫu.</em>
</p>

## Kết quả Excel

<p align="center">
  <img src="docs/anh/bang-khoi-luong.png" alt="Bảng tính khối lượng" width="100%">
  <br><em>Bảng khối lượng: diễn giải cách tính và nguồn của từng dòng.</em>
</p>

<p align="center">
  <img src="docs/anh/thuyet-minh.png" alt="Thuyết minh xác định khối lượng" width="100%">
  <br><em>Thuyết minh xác định khối lượng: phần kỹ sư cần bổ sung được tô vàng.</em>
</p>

## Hiệu năng

Thử nghiệm bóc 10 hạng mục và xuất Excel từ một bản vẽ DXF 18.360 đối tượng, ngày 30/12/2026:

| Chỉ tiêu | Gọi từng công cụ | Chạy một kịch bản | Chênh lệch |
|---|---:|---:|---:|
| Số lượt AI phải gọi | 25 | **2** | giảm 92% |
| Token của lệnh gọi và kết quả trả về | 10.102 | **1.486** | giảm 85% |
| Thời gian máy xử lý | **4,9 giây** | 8,4 giây | tăng 3,5 giây |

Khối lượng của hai cách trùng khớp ở cả 10 hạng mục. Claude được hướng dẫn chuyển sang kịch bản khi có từ ba hạng mục trở lên lấy từ DXF hoặc IFC.

<sub>Bản vẽ thử nghiệm được tạo bằng chương trình. Thời gian không gồm phần suy luận của Claude. Số token chưa gồm phần hướng dẫn khoảng 1.100 token nạp cùng skill; tính cả phần này thì mức giảm là 74%.</sub>

## Căn cứ áp dụng tại Việt Nam

| Văn bản | Cách áp dụng trong công cụ |
|---|---|
| [Quyết định 1041/QĐ-BXD](https://phapluatkientrucxaydung.com/wp-content/uploads/2026/07/BXD_1041-QD-BXD_26062026.pdf) ngày 26/6/2026, Hướng dẫn xác định khối lượng công trình | Sheet thuyết minh nêu loại khối lượng, căn cứ, nguồn dữ liệu, phương pháp và các số liệu dùng cho nhiều hạng mục |
| Thông tư 38/2026/TT-BXD, phụ lục thay thế theo [Công văn 9947/BXD-VPB](https://dauthaumuasam.vn/wp-content/uploads/2026/06/Cong-van-9947-BXD-VPB-Thay-the-phu-luc-kem-theo-Thong-tu-36-2026-BXD-va-38-2026-BXD.pdf) | Gợi ý mã nhóm công tác thuộc Phụ lục II, III và VI; kỹ sư chọn mã chi tiết theo văn bản |

Quyết định 1041/QĐ-BXD là hướng dẫn để tham khảo. Công cụ không phải sản phẩm của Bộ Xây dựng và chưa được cơ quan nào chứng nhận.

## Cài đặt

Yêu cầu: Windows 10, 11, macOS hoặc Linux; Claude Code hoặc Claude Desktop. Không yêu cầu AutoCAD, Revit hay phần mềm dự toán.

**Cách 1. Yêu cầu Claude cài đặt.** Mở Claude Code và dán câu lệnh sau:

```text
Cài MCP boc-khoi-luong cho tôi theo README ở https://github.com/andyluu98/vn-boc-khoi-luong.
Kiểm tra máy đã có uv chưa; thiếu thì hướng dẫn tôi từng bước vì tôi không rành terminal.
Cài cả skill (lệnh cai-skill), tạo dự án mẫu ở D:\BocKhoiLuong\nha-mau, rồi nhắc tôi khởi động lại Claude Code.
```

**Cách 2. Tự cài đặt.** Cài [uv](https://docs.astral.sh/uv/getting-started/installation/), sau đó chạy lần lượt trong PowerShell:

```powershell
claude mcp add boc-khoi-luong --scope user '--' uvx --from git+https://github.com/andyluu98/vn-boc-khoi-luong boc-khoi-luong
```

```powershell
uvx --from git+https://github.com/andyluu98/vn-boc-khoi-luong boc-khoi-luong cai-skill
```

Khởi động lại Claude Code để hoàn tất. Hướng dẫn cho Claude Desktop, đọc tệp IFC, cập nhật và gỡ cài đặt: [Cài đặt và xử lý lỗi](docs/03_cai-dat-va-xu-ly-loi.md).

## Câu lệnh mẫu

```text
Tạo dự án bóc khối lượng ở D:\DuAn\NhaPho\boc-khoi-luong, thêm bản vẽ D:\DuAn\NhaPho\KT-01.pdf.
Tự đọc tỷ lệ từng trang, trang nào không chắc thì hỏi tôi.
```

```text
Đọc D:\DuAn\NhaPho\KT-01.dxf, liệt kê layer và block. Tôi sẽ chốt layer nào ứng với công tác nào,
sau đó bóc tất cả trong một lượt và xuất Excel.
```

```text
Gợi ý mã hiệu theo Thông tư 38 cho các hạng mục đang trống. Liệt kê để tôi chọn, chưa điền.
```

Xem đầy đủ quy trình và câu lệnh tại [Hướng dẫn sử dụng](docs/01_huong-dan-su-dung.md).

## Phạm vi và giới hạn

- **Trạng thái:** bản thử nghiệm 0.4.0, đã qua 355 bài kiểm thử tự động trên bộ bản vẽ mẫu có đáp án.
- **Giao diện đo:** công cụ mặc định chạy ngầm, giao diện chỉ mở khi người dùng yêu cầu.
- **Kích thước ghi:** chương trình không tự xác nhận số do Claude đọc; việc đối chiếu với số đo giúp phát hiện số đọc sai.
- **Bản vẽ scan:** Claude đọc kích thước ghi từ ảnh trang; kỹ sư cần đối chiếu kết quả.
- **Tệp DWG:** cần lưu sang DXF trước khi đọc.
- **Cốt thép:** lấy theo bảng thống kê của bản vẽ kết cấu, không đo trên mặt bằng.
- **Bảo mật:** tệp bản vẽ được xử lý trên máy; phần chữ, hình ảnh và số liệu mà công cụ trả về được gửi đến mô hình AI đang sử dụng.
- **Trách nhiệm chuyên môn:** kết quả cần được kỹ sư kiểm tra trước khi dùng cho dự toán, hợp đồng hoặc thanh quyết toán.

## Tài liệu

| Tài liệu | Nội dung |
|---|---|
| [Hướng dẫn sử dụng](docs/01_huong-dan-su-dung.md) | Quy trình từng bước, câu lệnh mẫu, giao diện đo, bóc tự động |
| [Tham chiếu kỹ thuật](docs/02_tham-chieu-ky-thuat.md) | 34 công cụ MCP, 9 skill, cấu trúc dữ liệu, an toàn, phát triển |
| [Cài đặt và xử lý lỗi](docs/03_cai-dat-va-xu-ly-loi.md) | Cài đặt chi tiết, bảng lỗi thường gặp, gỡ cài đặt |

Báo lỗi hoặc đề xuất: [Issues](https://github.com/andyluu98/vn-boc-khoi-luong/issues).

## Giấy phép

Phát hành theo [giấy phép MIT](LICENSE). Một số skill được Việt hóa và điều chỉnh từ DataDrivenConstruction, chi tiết tại [NOTICE.md](NOTICE.md).

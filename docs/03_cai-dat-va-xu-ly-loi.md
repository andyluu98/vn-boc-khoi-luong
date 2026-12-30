# Cài đặt và xử lý lỗi

[Về trang chính](../README.md)

## 1. Cài đặt

### 1.1. Cách nhanh: nhờ Claude cài

Mở Claude Code và dán:

```text
Cài MCP boc-khoi-luong cho tôi theo tài liệu docs/03_cai-dat-va-xu-ly-loi.md ở https://github.com/andyluu98/vn-boc-khoi-luong, mục 1.2.
Kiểm tra máy đã có uv chưa; thiếu thì hướng dẫn tôi từng bước vì tôi không rành terminal.
Cài cả skill (lệnh cai-skill), tạo dự án mẫu ở D:\BocKhoiLuong\nha-mau, rồi nhắc tôi khởi động lại Claude Code.
```

### 1.2. Cách tự làm

Các lệnh chạy trong **PowerShell** (bấm Start, gõ PowerShell).

**Bước 1. Cài uv** (bỏ qua nếu đã có):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Đóng PowerShell, mở cửa sổ mới, kiểm tra: `uv --version`.

**Bước 2. Đăng ký MCP với Claude Code** (cho mọi thư mục):

```powershell
claude mcp add boc-khoi-luong --scope user '--' uvx --from git+https://github.com/andyluu98/vn-boc-khoi-luong boc-khoi-luong
```

Trên PowerShell phải để `'--'` trong ngoặc đơn; trên cmd hoặc bash viết `--` không ngoặc.

Cần đọc **IFC** thì cài kèm tùy chọn `[ifc]` (tải thêm IfcOpenShell, vài chục MB):

```powershell
claude mcp add boc-khoi-luong --scope user '--' uvx --from "boc-khoi-luong[ifc] @ git+https://github.com/andyluu98/vn-boc-khoi-luong" boc-khoi-luong
```

**Claude Desktop:** mở Settings, Developer, Edit Config, thêm vào `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "boc-khoi-luong": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/andyluu98/vn-boc-khoi-luong", "boc-khoi-luong"]
    }
  }
}
```

**Bước 3. Cài skill tiếng Việt** cho Claude Code:

```powershell
uvx --from git+https://github.com/andyluu98/vn-boc-khoi-luong boc-khoi-luong cai-skill
```

Skill được chép vào `%USERPROFILE%\.claude\skills\<tên-skill>`. Bản cũ khác nội dung được **chuyển** vào `Documents\boc-khoi-luong\_backup`, không bị xóa.

**Bước 4. Tạo dự án mẫu để tập** (thư mục cha phải có sẵn):

```powershell
mkdir D:\BocKhoiLuong
uvx --from git+https://github.com/andyluu98/vn-boc-khoi-luong boc-khoi-luong vi-du D:\BocKhoiLuong\nha-mau
```

**Bước 5. Khởi động lại Claude Code**, kiểm tra `claude mcp list` thấy `boc-khoi-luong`, rồi hỏi: *"Kiểm tra môi trường bóc khối lượng"*.

Lệnh dòng lệnh đầy đủ:

| Lệnh | Việc |
|---|---|
| `boc-khoi-luong` | Chạy MCP server (Claude tự gọi, bạn không cần chạy tay) |
| `boc-khoi-luong giao-dien <thư-mục-dự-án>` | Mở giao diện đo, không cần Claude |
| `boc-khoi-luong cai-skill [--chi tên...] [--liet-ke]` | Cài skill cho Claude Code |
| `boc-khoi-luong chay <kịch-bản.py>` | Chạy kịch bản bóc nhiều hạng mục trong một lượt (Claude tự viết và chạy) |
| `boc-khoi-luong vi-du <thư-mục-mới>` | Tạo dự án mẫu |

Khi cài bằng `uvx`, thêm `uvx --from git+https://github.com/andyluu98/vn-boc-khoi-luong` ở đầu mỗi lệnh.

### 1.3. Cập nhật bản mới

Chạy hai lệnh sau rồi khởi động lại Claude Code:

```powershell
uvx --refresh --from git+https://github.com/andyluu98/vn-boc-khoi-luong boc-khoi-luong --version
```

```powershell
uvx --from git+https://github.com/andyluu98/vn-boc-khoi-luong boc-khoi-luong cai-skill
```

Repo trước đây có tên `boc-khoi-luong`. Liên kết cũ được GitHub tự chuyển hướng nên không cần cài lại MCP.

## 2. Xử lý lỗi

| Lỗi, hiện tượng | Nghĩa | Cách xử lý |
|---|---|---|
| `dau_vao_khong_hop_le` | Tham số sai | Đọc `thong_bao` (tiếng Việt) |
| "Không thấy du-an.json" | Chưa tạo dự án hoặc sai thư mục | `tao_du_an`, kiểm đường dẫn tuyệt đối |
| "chưa tính được" | Trang chưa hiệu chỉnh tỷ lệ | `hieu_chinh_ty_le` |
| Tỷ lệ tương đương lệch tỷ lệ khung tên | PDF in không đúng khổ, hoặc chọn sai điểm | Hiệu chỉnh lại bằng kích thước dài nhất |
| "đo ra m2 nhưng hạng mục tính theo m3" | Đơn vị phép đo không khớp hạng mục | Thêm chiều cao, độ dày, hoặc sửa đơn vị hạng mục |
| `xung_dot` / giao diện báo tải lại | Claude và giao diện cùng sửa | Tải lại trang (F5), làm lại thao tác |
| DXF "không ghi đơn vị" | `$INSUNITS = 0` | Cho biết bản vẽ vẽ theo mm, cm hay m (`don_vi`) |
| `thieu_thu_vien_ifc` | Chưa cài phần IFC | Cài lại với `[ifc]` (mục 1.2) |
| IFC "không có Qto" | Mô hình xuất thiếu khối lượng | Xuất lại IFC kèm base quantities |
| Trang không có lớp chữ | PDF scan | Vẫn đo được; chữ đọc từ ảnh phải người xác nhận |
| Ảnh trang quá lớn | Khổ A0 ở DPI cao | Thêm lại bản vẽ với `dpi=100` |
| Mở đường dẫn giao diện báo thiếu khóa | Mở thiếu phần `#k=...` | Mở nguyên đường dẫn Claude trả về |

## 3. Gỡ cài đặt

```powershell
claude mcp remove boc-khoi-luong --scope user
uv cache clean boc-khoi-luong
```

Skill nằm ở `%USERPROFILE%\.claude\skills\` (các thư mục `boc-khoi-luong`, `doc-ban-ve`, `boc-tu-cad`, `boc-khoi-luong-ifc`, `cong-tac-lien-quan`, `kiem-tra-du-lieu-khoi-luong`, `bao-cao-khoi-luong`, `lap-du-toan-nhap`, `truy-vet-nguon-so-lieu`): muốn bỏ thì xóa bằng tay. Dữ liệu dự án của bạn không bị đụng tới.

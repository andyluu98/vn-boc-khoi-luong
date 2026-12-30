"""Khối lượng tính theo kích thước ghi trên bản vẽ: đọc số, kết quả, nguồn, đối chiếu, Excel, kịch bản, giao diện."""

import json
import threading
import urllib.request

import openpyxl
import pytest
from conftest import goi_cong_cu as call

from boc_khoi_luong import du_an, excel, giao_dien, kich_ban as kb, kich_thuoc as kt, tong_hop, vi_du
from boc_khoi_luong.do_luong import LoiDoLuong

PHONG = "(5050 - 220) x (6750 - 220)"
SO = [{"ghi": "5050", "mo_ta": "trục 1-2"}, {"ghi": "6750", "mo_ta": "trục A-B"},
      {"ghi": "220", "mo_ta": "dày tường", "nguon": "nguoi_dung"}]
# phòng khách của dự án mẫu: trục 4500 x 6000, tường 220, tỷ lệ trang 1:50
KHACH = dict(ban_ve="bv1", trang=1, bieu_thuc="(4500 - 220) x (6000 - 220)", don_vi_ket_qua="m2", ten="Phòng khách",
             kich_thuoc=[{"ghi": "4500", "vi_tri": [600, 1500]}, {"ghi": "6000"}, {"ghi": "220", "nguon": "nguoi_dung"}])
HINH = [vi_du.px(0.11, 0.11), vi_du.px(4.39, 0.11), vi_du.px(4.39, 5.89), vi_du.px(0.11, 5.89)]


def _tinh(bieu_thuc, don_vi="mm", dem=False):
    kq = kt.tinh_bieu_thuc(bieu_thuc, don_vi, dem)
    return float(kq["gia_tri"]), kq["bac"]


@pytest.mark.parametrize("bieu_thuc, don_vi, gia_tri, bac", [
    (PHONG, "mm", 31.5399, 2),
    ("(5,05 - 0,22) x (6,75 - 0,22)", "m", 31.5399, 2),
    ("(5,05m - 220mm) X (675cm - 0.22 m)", "mm", 31.5399, 2),
    ("5.050 × 6.750", "mm", 34.0875, 2),          # dấu chấm phần nghìn
    ("6,750", "m", 6.75, 1),                       # dấu phẩy thập phân
    ("0.220", "m", 0.22, 1),
    ("1.234,5mm", "mm", 1.2345, 1),
    ("2 lần x (4280 + 5780)", "mm", 20.12, 1),
    ("4830 x 6530 / 2", "mm", 15.76995, 2),
    ("10000 - 220 - 220", "mm", 9.56, 1),          # trừ từ trái sang
    ("10000 x 20mm x 3000", "mm", 0.6, 3),
])
def test_tinh_dung(bieu_thuc, don_vi, gia_tri, bac):
    assert _tinh(bieu_thuc, don_vi) == (pytest.approx(gia_tri), bac)


def test_dem():
    assert _tinh("3 x 4 + 2", dem=True) == (14, 0)
    with pytest.raises(LoiDoLuong, match="số nguyên"):
        _tinh("1,5 x 4", dem=True)


@pytest.mark.parametrize("bieu_thuc", [
    "__import__('os').system('dir')", "5050 ** 2 ** 9", "abs(5050)", "5050; 6750", "5050 % 220", "5050 = 5050",
    "5050 // 2", "1e9", "0x1F40", "a x b", "5050 6750", "(5050", "5050)", "5050 x", "x 5050", "-5050", "()", "", "   ", None,
    5050, "5050m2", "٥٠٥٠", "(" * 30 + "5050" + ")" * 30, "5050 + " * 100 + "5050",
])
def test_tu_choi_thu_khong_phai_phep_tinh(bieu_thuc):
    with pytest.raises(LoiDoLuong):
        kt.tinh_bieu_thuc(bieu_thuc)


@pytest.mark.parametrize("bieu_thuc, don_vi, loi", [
    ("5050 / 0", "mm", "chia được cho 0"),
    ("5050 / (220 - 220)", "mm", "nhỏ hơn 0"),
    ("5050 x 6750 / 220mm", "mm", "Chỉ chia được"),
    ("0 x 5050", "mm", "."),
    ("220 - 5050", "mm", "nhỏ hơn 0"),
    ("(220 - 5050) x (220 - 6750)", "mm", "nhỏ hơn 0"),   # âm nhân âm ra dương vẫn chặn
    ("5,05 x 6,75", "mm", "đang được hiểu là mm"),
    ("2 x (4280 + 5780)", "mm", "2 lần"),
    ("5050 x 6750", "m", "đang được hiểu là mét"),
    ("6,750 x 5050", "mm", "hai cách"),
    ("6.750", "m", "hai cách"),
    ("1,234,567", "mm", "Không đọc được số"),
    ("1,234.5", "mm", "Không đọc được số"),
    ("5050 x 6750 - 220", "mm", "Không cộng trừ được"),
    ("5050 x 6750 x 3000 x 220", "mm", "quá ba chiều dài"),
    ("5050", "inch", "don_vi_ghi"),
])
def test_loi_so_va_don_vi(bieu_thuc, don_vi, loi):
    with pytest.raises(LoiDoLuong, match=loi):
        kt.tinh_bieu_thuc(bieu_thuc, don_vi)


def test_dien_giai_va_tuy_chon():
    pd = {"bieu_thuc": PHONG, "don_vi_ket_qua": "m2", "kich_thuoc": SO}
    kq = kt.tinh(pd)
    assert kq["dien_giai"] == "(5,05 - 0,22) x (6,75 - 0,22) = 31,54 m2" and kq["kieu"] == "dien_tich"
    san = kt.tinh({**pd, "don_vi_ket_qua": "m3", "day": 0.12, "kich_thuoc": SO + [{"ghi": "120"}]})
    assert san["gia_tri"] == pytest.approx(31.5399 * 0.12)
    tuong = kt.tinh({"bieu_thuc": "2 lần x (10000 + 6000)", "don_vi_ket_qua": "m3", "chieu_cao": 3.3, "day": 0.22,
                     "tru": [{"ten": "D1", "rong": 1.4, "cao": 2.4}], "so_luong": 2, "he_so": 1.5,
                     "kich_thuoc": [{"ghi": g} for g in ("10000", "6000", "3300", "220")]})
    assert tuong["gia_tri"] == pytest.approx((32 * 3.3 - 3.36) * 0.22 * 3)
    assert tuong["dien_giai"].startswith("2 x (10,00 + 6,00) = 32,00 m; x cao 3,30 m; trừ D1 1,40 x 2,40 = 3,36 m2; x dày 0,22 m")
    assert kt.tinh({"bieu_thuc": "3 x 4", "don_vi_ket_qua": "cái"})["dien_giai"] == "3 x 4 = 12 cái"
    assert kt.tinh({"bieu_thuc": "5050", "don_vi_ket_qua": "m", "kich_thuoc": SO})["dien_giai"] == "5,05 m"


@pytest.mark.parametrize("doi, loi", [
    ({"don_vi_ket_qua": "m"}, "ra m2, không phải m"),
    ({"don_vi_ket_qua": "kg"}, "don_vi_ket_qua"),
    ({"kich_thuoc": SO[:2]}, "220.*hỏi người dùng"),            # thiếu dày tường thì phải hỏi
    ({"kich_thuoc": []}, "Chưa ghi nguồn"),
    ({"day": 0.12, "don_vi_ket_qua": "m3"}, "độ dày 0,12m"),
    ({"day": 120, "don_vi_ket_qua": "m3"}, "tính bằng mét"),
    ({"chieu_cao": 3300, "don_vi_ket_qua": "m3"}, "tính bằng mét"),
    ({"tru": [{"rong": 900, "cao": 2200}]}, "tính bằng mét"),
    ({"tru": [{"rong": 10, "cao": 10}]}, "không nhỏ hơn"),
    ({"bieu_thuc": "5050", "day": 0.22, "don_vi_ket_qua": "m2"}, "Chiều dài cần chieu_cao"),
])
def test_tinh_bao_loi(doi, loi):
    with pytest.raises(LoiDoLuong, match=loi):
        kt.tinh({"bieu_thuc": PHONG, "don_vi_ket_qua": "m2", "kich_thuoc": SO, **doi})


def test_danh_sach_kich_thuoc_sai():
    for ds in ("5050", [{"mo_ta": "x"}], [{"ghi": "D1"}], [{"ghi": "5050", "nguon": "doan"}], [{"ghi": "5050", "la": 1}]):
        with pytest.raises(LoiDoLuong):
            kt.kiem_danh_sach(ds, "mm")


# ---------------------------------------------------------------- qua công cụ MCP, dự án

def _van_de(tm):
    kq = tong_hop.kiem_tra(du_an.doc(tm))
    return {v["ma"]: v for loai in ("loi", "canh_bao", "nhac") for v in kq[loai]}


def test_cong_cu_doi_chieu_dat(du_an_mau):
    tm = du_an_mau["thu_muc"]
    kq = call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH, doi_chieu_diem=HINH)
    assert kq["khoi_luong"] == pytest.approx(4.28 * 5.78) and kq["hien_thi"] == "24,74 m2"
    dc = kq["ket_qua_doi_chieu"]
    assert dc["trang_thai"] == "khop" and dc["nguong_phan_tram"] == 1 and abs(dc["lech_phan_tram"]) < 0.01
    assert "so_diem" not in kq
    assert not {"doi_chieu_lech", "chua_doi_chieu"} & set(_van_de(tm))


def test_doi_chieu_lech_khong_tu_chon(du_an_mau):
    tm = du_an_mau["thu_muc"]
    lech = HINH[:1] + [vi_du.px(4.50, 0.11), vi_du.px(4.50, 5.89)] + HINH[3:]
    kq = call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH, hang_muc="hm3", doi_chieu_diem=lech)
    assert kq["khoi_luong"] == pytest.approx(4.28 * 5.78)      # số theo kích thước ghi giữ nguyên
    dc = kq["ket_qua_doi_chieu"]
    assert dc["trang_thai"] == "lech" and dc["gia_tri_do"] == pytest.approx(4.39 * 5.78, rel=1e-3)
    v = _van_de(tm)["doi_chieu_lech"]
    assert "24,74 m2" in v["noi_dung"] and "25,37 m2" in v["noi_dung"] and "2,57%" in v["noi_dung"]
    assert sum(v["noi_dung"].count("Đối chiếu lệch") for v in tong_hop.kiem_tra(du_an.doc(tm))["canh_bao"]) == 1
    # người dùng nới ngưỡng thì đạt
    sua = call("sua_phep_do", thu_muc=tm, phep_do=kq["id"], doi_chieu_diem=lech, nguong_lech=3)
    assert sua["ket_qua_doi_chieu"]["trang_thai"] == "khop"
    assert "loi" in call("sua_phep_do", thu_muc=tm, phep_do=kq["id"], doi_chieu_diem=lech, nguong_lech=50)
    assert "loi" in call("sua_phep_do", thu_muc=tm, phep_do=kq["id"], nguong_lech=2)


def test_doi_chieu_theo_phep_do_co_san(du_an_mau):
    tm = du_an_mau["thu_muc"]  # pd3: đa giác phòng khách, đang ở hm3
    kq = call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH, hang_muc="hm3", doi_chieu_phep_do="pd3")
    assert kq["ket_qua_doi_chieu"]["trang_thai"] == "khop"
    assert "pd3" in _van_de(tm)["cong_trung_doi_chieu"]["noi_dung"]   # hai số cùng hạng mục: cộng hai lần
    call("sua_phep_do", thu_muc=tm, phep_do="pd3", bo_truong=["hang_muc"])
    vd = _van_de(tm)
    assert "cong_trung_doi_chieu" not in vd and "chua_gan_hang_muc" not in vd
    for ma in ("pd2", "pd99"):                                       # khác loại, không có
        assert "loi" in call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH, doi_chieu_phep_do=ma)
    call("xoa_phep_do", thu_muc=tm, phep_do="pd3", xac_nhan=True)
    assert "pd3 không còn" in _van_de(tm)["doi_chieu_khong_tinh_duoc"]["noi_dung"]
    assert call("sua_phep_do", thu_muc=tm, phep_do=kq["id"], ten="Khách")["ten"] == "Khách"


def test_chua_doi_chieu_va_chua_co_ty_le(tmp_path, pdf_mau):
    tm = str(tmp_path / "a")
    du_an.tao(tm)
    du_an.them_ban_ve(tm, str(pdf_mau))
    a = call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH)
    assert a["khoi_luong"] and a["ket_qua_doi_chieu"]["trang_thai"] == "chua_doi_chieu"   # không cần tỷ lệ trang
    b = call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH, doi_chieu_diem=HINH)
    assert b["ket_qua_doi_chieu"]["trang_thai"] == "khong_tinh_duoc"
    vd = _van_de(tm)
    assert a["id"] in vd["chua_doi_chieu"]["noi_dung"] and b["id"] not in vd["chua_doi_chieu"]["noi_dung"]
    assert "chưa hiệu chỉnh tỷ lệ" in vd["doi_chieu_khong_tinh_duoc"]["noi_dung"] and "chua_hieu_chinh_ty_le" not in vd
    call("hieu_chinh_ty_le", thu_muc=tm, ban_ve="bv1", trang=1, cach="ty_le", ty_le="1:50")
    assert "doi_chieu_khong_tinh_duoc" not in _van_de(tm)


def test_nguong_ban_scan(du_an_tu_dong):
    tm, _ = du_an_tu_dong
    dc = {"diem": [[10, 10], [20, 20]]}
    assert du_an._dat_nguong_doi_chieu(tm, "bv1", 1, dc)["nguong_phan_tram"] == 1
    scan = du_an._dat_nguong_doi_chieu(tm, "bv1", 3, dc)
    assert scan["nguong_phan_tram"] == 2 and scan["ban_scan"] is True


def test_sua_xoa_liet_ke_va_dau_vao_sai(du_an_mau):
    tm = du_an_mau["thu_muc"]
    ma = call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH, doi_chieu_diem=HINH)["id"]
    sua = call("sua_phep_do", thu_muc=tm, phep_do=ma, bieu_thuc="4500 x 6000")
    assert sua["khoi_luong"] == pytest.approx(27) and sua["truoc_khi_sua"]["khoi_luong"] == pytest.approx(4.28 * 5.78)
    assert sua["ket_qua_doi_chieu"]["trang_thai"] == "lech"
    assert call("sua_phep_do", thu_muc=tm, phep_do=ma, bo_truong=["doi_chieu"])["ket_qua_doi_chieu"]["trang_thai"] == "chua_doi_chieu"
    for sai in ({"bieu_thuc": "4500 x 7000"}, {"diem": [[1, 1]]}, {"so_luong": 0}, {"don_vi_ket_qua": "m3"}):
        assert "loi" in call("sua_phep_do", thu_muc=tm, phep_do=ma, **sai), sai
    assert "loi" in call("sua_phep_do", thu_muc=tm, phep_do="pd1", bieu_thuc="5050")   # phép đo bằng điểm
    ds = call("liet_ke_phep_do", thu_muc=tm, ban_ve="bv1", trang=1, kem_toa_do=True)["phep_do"]
    assert next(p for p in ds if p["id"] == ma)["bieu_thuc"] == "4500 x 6000"
    for sai in ({"trang": 9}, {"kich_thuoc": KHACH["kich_thuoc"][1:] + [{"ghi": "4500", "vi_tri": [99999, 1]}]},
                {"doi_chieu_diem": HINH, "doi_chieu_phep_do": "pd3"}, {"doi_chieu_diem": HINH[:2]}, {"hang_muc": "hm99"}):
        assert "loi" in call("them_phep_do_kich_thuoc", thu_muc=tm, **{**KHACH, **sai}), sai
    with pytest.raises(du_an.LoiDuAn):
        du_an.them_de_xuat(tm, [{**KHACH, "loai": "kich_thuoc"}], "thu")
    assert call("xoa_phep_do", thu_muc=tm, phep_do=ma, xac_nhan=True)["kiem_lai"] == "đã xóa"
    assert len(du_an.doc(tm)["phep_do"]) == 4


def test_tong_hop_doi_don_vi_va_anh_lop_phu(du_an_mau):
    import asyncio

    from boc_khoi_luong.server import mcp

    tm = du_an_mau["thu_muc"]
    hm = call("them_hang_muc", thu_muc=tm, ten="Trát trần", don_vi="100m2")["id"]
    call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH, hang_muc=hm, doi_chieu_diem=HINH)
    g = next(g for g in call("tong_hop_khoi_luong", thu_muc=tm)["theo_hang_muc"] if g["id"] == hm)
    assert g["khoi_luong"] == pytest.approx(4.28 * 5.78 / 100)
    kq = asyncio.run(mcp.call_tool("xem_trang", {"thu_muc": tm, "ban_ve": "bv1", "trang": 1}))
    assert any(c.type == "image" for c in kq.content)


def test_du_an_cu_van_mo_duoc(tmp_path):
    import shutil

    goc = du_an.Path(__file__).parent.parent / "vi-du" / "nha-mau"
    tm = tmp_path / "cu"
    shutil.copytree(goc, tm, ignore=shutil.ignore_patterns("_backup", ".anh-trang"))
    data = du_an.doc(tm)
    assert all(p["khoi_luong"] for p in tong_hop.tinh(data)["phep_do"]) and "chua_doi_chieu" not in _van_de(tm)
    assert call("them_phep_do_kich_thuoc", thu_muc=str(tm), **KHACH)["khoi_luong"]


# ---------------------------------------------------------------- Excel, kịch bản, giao diện

def test_excel(du_an_mau):
    tm = du_an_mau["thu_muc"]
    dat = call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH, hang_muc="hm3", doi_chieu_diem=HINH)["id"]
    chua = call("them_phep_do_kich_thuoc", thu_muc=tm, **{**KHACH, "ten": "Phòng ngủ"}, hang_muc="hm3")["id"]
    lech = call("them_phep_do_kich_thuoc", thu_muc=tm, **{**KHACH, "ten": "Bếp"}, hang_muc="hm3",
                doi_chieu_diem=[vi_du.px(0, 0), vi_du.px(3, 0), vi_du.px(3, 3)])["id"]
    wb = openpyxl.load_workbook(excel.xuat(tm)["tep"])
    ws = wb["BangKhoiLuong"]
    dong = {ma: next(r for r in ws.iter_rows(min_row=6) if f"({ma})" in str(r[8].value)) for ma in (dat, chua, lech)}
    assert dong[dat][4].value == "- Phòng khách: (4,50 - 0,22) x (6,00 - 0,22) = 24,74 m2"
    assert dong[dat][5].value == pytest.approx(4.28 * 5.78)
    nguon = dong[dat][8].value
    assert "trang 1" in nguon and "Kích thước ghi: 4500" in nguon and "Người dùng cho biết: 220" in nguon and "đạt" in nguon
    assert "Chưa đối chiếu" in dong[chua][8].value and "Cần xác nhận lại" in dong[lech][8].value
    ng = {r[0].value: r[1].value for r in wb["Nguon"].iter_rows()}
    assert KHACH["bieu_thuc"] in ng[f"Kích thước ghi {dat}"] and "tại điểm 600, 1500" in ng[f"Kích thước ghi {dat}"]
    tm_ = {r[0].value: r[1].value for r in wb["ThuyetMinh"].iter_rows(min_row=4)}
    o = tm_["Đối chiếu kích thước ghi"]
    assert "3 phép đo tính theo kích thước ghi, 4 phép đo" in o
    assert f"trong ngưỡng: {dat}." in o and f"Chưa đối chiếu: {chua}." in o and f"{lech}: Đối chiếu lệch quá ngưỡng" in o
    assert "kích thước ghi" in tm_["Phương pháp xác định"] and "tọa độ" in tm_["Phương pháp xác định"]
    assert tm_["Phạm vi tính, tránh trùng lặp"].startswith("Không có")
    for sheet in wb:
        for r in sheet.iter_rows(values_only=True):
            assert not any(chr(0x2014) in str(v) or chr(0x2013) in str(v) for v in r)


def test_kich_ban(du_an_mau, capsys):
    tm = du_an_mau["thu_muc"]
    da = kb.DuAn(tm)
    a = dict(ban_ve="bv1", trang=1, ten="Phòng khách", don_vi_ket_qua="m2", hang_muc="hm3",
             bieu_thuc=KHACH["bieu_thuc"], kich_thuoc=["4500", "6000", {"ghi": "220", "nguon": "nguoi_dung"}])
    da.theo_kich_thuoc(**a, doi_chieu={"diem": HINH})
    da.theo_kich_thuoc(**a, doi_chieu={"diem": HINH})
    assert "24,74 m2" in capsys.readouterr().out and len(du_an.doc(tm)["phep_do"]) == 5
    da.theo_kich_thuoc(**{**a, "bieu_thuc": "4500 x 6000"})
    assert "CHƯA GHI Phòng khách" in capsys.readouterr().out and len(du_an.doc(tm)["phep_do"]) == 5
    for sai in ({"ten": ""}, {"kich_thuoc": ["4500"], "ten": "B"}, {"la": 1}):
        with pytest.raises(ValueError):
            da.theo_kich_thuoc(**{**a, **sai})
    da.bao_cao()


def test_giao_dien(du_an_mau):
    tm = du_an_mau["thu_muc"]
    ma = call("them_phep_do_kich_thuoc", thu_muc=tm, **KHACH, hang_muc="hm3")["id"]
    may = giao_dien.MayChu(du_an.Path(tm))
    threading.Thread(target=may.serve_forever, daemon=True).start()

    def goi(method, path, body=None):
        req = urllib.request.Request(f"http://127.0.0.1:{may.cong}{path}", method=method,
                                     data=json.dumps(body).encode() if body is not None else None,
                                     headers={"X-Khoa": may.khoa, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())

    try:
        p = next(p for p in goi("GET", "/api/du-an")["phep_do"] if p["id"] == ma)
        assert p["loai"] == "kich_thuoc" and p["trang"] == 1 and p["hien_thi"] == "24,74 m2" and "diem" not in p
        assert p["ket_qua_doi_chieu"]["trang_thai"] == "chua_doi_chieu"
        # đúng các trường mà ô sửa trên giao diện gửi
        kq = goi("PUT", f"/api/phep-do/{ma}", {"ten": "Khách", "hang_muc": None, "ghi_chu": "", "he_so": 2})["ket_qua"]
        assert kq["khoi_luong"] == pytest.approx(2 * 4.28 * 5.78) and kq["bieu_thuc"] == KHACH["bieu_thuc"]
        goi("DELETE", f"/api/phep-do/{ma}")
        assert len(du_an.doc(tm)["phep_do"]) == 4
    finally:
        may.shutdown()
        may.server_close()
    js = (giao_dien.thu_muc_web() / "app.js").read_text(encoding="utf-8")
    assert 'kich_thuoc: "Kích thước ghi"' in js and "if (!coHinh(p)) continue;" in js


def test_so_qua_dai_bao_ro():
    from boc_khoi_luong import do_luong, kich_thuoc

    with pytest.raises(do_luong.LoiDoLuong, match="dài bất thường"):
        kich_thuoc.tinh_bieu_thuc("9" * 180 + " x 5050")

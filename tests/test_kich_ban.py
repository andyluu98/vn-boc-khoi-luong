import json

import ezdxf
import pytest
from conftest import goi_cong_cu

from boc_khoi_luong import du_an, dxf, kich_ban as kb, tong_hop

MUC = [
    ("Lát nền", "m2", "dien_tich", "NEN", {"nhom": "Hoàn thiện"}),
    ("Xây tường", "m", "dai", "TUONG", {"he_so": 0.5}),
    ("Lắp cửa D1", "bộ", "so_block", "D1"),
]


def _ban_ve(path, dai=5000, insunits=4):
    doc = ezdxf.new("R2018")
    doc.header["$INSUNITS"] = insunits
    msp = doc.modelspace()
    msp.add_line((0, 0), (dai, 0), dxfattribs={"layer": "TUONG"})
    msp.add_lwpolyline([(0, 0), (4000, 0), (4000, 3000), (0, 3000)], close=True, dxfattribs={"layer": "NEN"})
    doc.blocks.new("D1")
    for x, lay in ((0, "CUA"), (1, "CUA"), (2, "CUA-CU")):
        msp.add_blockref("D1", (x, 0), dxfattribs={"layer": lay})
    doc.saveas(path)
    return str(path)


def _so(thu_muc):
    return {g["ten"]: g["khoi_luong"] for g in tong_hop.tinh(du_an.doc(thu_muc))["theo_hang_muc"]}


def test_kich_ban_khop_cong_cu_mcp(tmp_path):
    tep = _ban_ve(tmp_path / "a.dxf")
    da = kb.DuAn(str(tmp_path / "kb"), "A")
    da.tu_tep(tep, MUC)
    goi_cong_cu("tao_du_an", thu_muc=str(tmp_path / "mcp"))
    for ten, dv, cs, dt, *tc in MUC:
        tc = tc[0] if tc else {}
        hm = goi_cong_cu("them_hang_muc", thu_muc=str(tmp_path / "mcp"), ten=ten, don_vi=dv)
        ma = hm.get("id") or hm["hang_muc"]["id"]
        goi_cong_cu("gan_khoi_luong_tu_tep", thu_muc=str(tmp_path / "mcp"), tep=tep, chi_so=cs, hang_muc=ma,
                    he_so=tc.get("he_so", 1.0), **({"ten_block": dt} if cs == "so_block" else {"layer": dt}))
    assert _so(tmp_path / "kb") == _so(tmp_path / "mcp") == {
        "Lát nền": pytest.approx(12), "Xây tường": pytest.approx(2.5), "Lắp cửa D1": 3}


def test_chay_lai_khong_cong_trung(tmp_path):
    tep = _ban_ve(tmp_path / "a.dxf")
    for _ in range(2):
        kb.DuAn(str(tmp_path / "kb")).tu_tep(tep, MUC)
    assert _so(tmp_path / "kb")["Lắp cửa D1"] == 3
    assert len(du_an.doc(tmp_path / "kb")["phep_do"]) == 3


def test_mot_muc_loi_thi_khong_ghi_gi(tmp_path):
    tep = _ban_ve(tmp_path / "a.dxf")
    da = kb.DuAn(str(tmp_path / "kb"))
    with pytest.raises(ValueError, match="mục 4.*KHONG-CO.*mục 5"):
        da.tu_tep(tep, [*MUC, ("X", "m", "dai", "KHONG-CO"), ("Y", "m3", "dai", "TUONG")])
    data = du_an.doc(tmp_path / "kb")
    assert data["phep_do"] == [] and data["hang_muc"] == []


def test_tep_doi_thi_bao_khong_cong_them(tmp_path, capsys):
    tep = _ban_ve(tmp_path / "a.dxf")
    da = kb.DuAn(str(tmp_path / "kb"))
    da.tu_tep(tep, MUC)
    _ban_ve(tmp_path / "a.dxf", dai=8000)
    da.tu_tep(tep, MUC)
    assert "CHƯA GHI Xây tường" in capsys.readouterr().out
    assert _so(tmp_path / "kb")["Xây tường"] == pytest.approx(2.5)
    da.bao_cao()
    assert "LOI:" in capsys.readouterr().out


def test_khong_doan_don_vi(tmp_path):
    tep = _ban_ve(tmp_path / "a.dxf", insunits=0)
    da = kb.DuAn(str(tmp_path / "kb"))
    with pytest.raises(ValueError, match="không ghi đơn vị"):
        da.tu_tep(tep, MUC)
    da.tu_tep(tep, MUC, don_vi_ban_ve="mm")
    assert _so(tmp_path / "kb")["Lát nền"] == pytest.approx(12)


def test_loc_block_theo_layer(tmp_path):
    tep = _ban_ve(tmp_path / "a.dxf")
    da = kb.DuAn(str(tmp_path / "kb"))
    da.tu_tep(tep, [("Cửa mới", "bộ", "so_block", "D1", {"layer": "cua"})])
    assert _so(tmp_path / "kb") == {"Cửa mới": 2}


def test_du_an_hong_khong_bi_tao_de(tmp_path):
    (tmp_path / "kb").mkdir()
    (tmp_path / "kb" / "du-an.json").write_text("{hong", encoding="utf-8")
    with pytest.raises(du_an.LoiDuAn):
        kb.DuAn(str(tmp_path / "kb"))
    assert (tmp_path / "kb" / "du-an.json").read_text(encoding="utf-8") == "{hong"


def test_do_toa_do_khong_trung(du_an_mau):
    thu_muc = du_an_mau["thu_muc"]
    data = du_an.doc(thu_muc)
    cu = next(p for p in data["phep_do"] if p["loai"] == "dien_tich" or p["loai"] == "the_tich")
    kb.DuAn(thu_muc).do(cu["ban_ve"], cu["trang"], cu["loai"], cu["diem"], cu["hang_muc"])
    assert len(du_an.doc(thu_muc)["phep_do"]) == len(data["phep_do"])


def test_lenh_chay(tmp_path, capsys):
    tep = _ban_ve(tmp_path / "a.dxf")
    f = tmp_path / "boc.py"
    f.write_text("from boc_khoi_luong import kich_ban as kb\n"
                 f"kb.xem_dxf({tep!r})\nda = kb.DuAn({str(tmp_path / 'kb')!r})\n"
                 f"da.tu_tep({tep!r}, {MUC!r})\nda.bao_cao()\nda.xuat()\n", encoding="utf-8")
    assert kb.main([str(f)]) == 0
    out = capsys.readouterr().out
    assert "D1 (CUA): 2" in out and "Lát nền | m2 | 12" in out and ".xlsx" in out
    f.write_text("raise ValueError('hong')", encoding="utf-8")
    assert kb.main([str(f)]) == 1
    assert kb.main([str(tmp_path / "khong-co.py")]) == 2


def test_duong_cong_giu_sai_so_theo_khung_bao(tmp_path):
    from ezdxf import bbox

    doc = ezdxf.new("R2018")
    msp = doc.modelspace()
    msp.add_line((0, 0), (90000, 0), dxfattribs={"layer": "A"})
    msp.add_spline([(0, 0), (3000, 5000), (9000, -2000), (12000, 0)], dxfattribs={"layer": "ONG"})
    msp.add_ellipse((0, 0), (4000, 0), 0.4, dxfattribs={"layer": "ONG"})
    doc.saveas(tmp_path / "c.dxf")
    k = bbox.extents(msp, fast=True).size
    ong = lambda kq: next(g for g in kq["theo_layer"] if g["layer"] == "ONG")["dai_don_vi_ban_ve"]  # noqa: E731
    assert ong(dxf.boc(tmp_path / "c.dxf")) == ong(dxf.boc(tmp_path / "c.dxf", sai_so_cung=max(k.x, k.y) * 1e-5))

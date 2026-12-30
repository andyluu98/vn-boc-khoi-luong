import pytest
from conftest import goi_cong_cu

from boc_khoi_luong import ma_hieu

# mã đúng tra tay trong Thông tư 38/2026/TT-BXD (phụ lục thay thế); chỉ cần nằm trong 5 gợi ý đầu
DAP_AN = [
    ("Bê tông lót móng, đá 4x6, vữa mác 100", "AF.11100"), ("Bê tông móng, đá 1x2, mác 250", "AF.11200"),
    ("Bê tông cột", "AF.12200"), ("Bê tông dầm", "AF.12300"), ("Bê tông sàn mái", "AF.12400"),
    ("Ván khuôn móng cột", "AF.81120"), ("Cốp pha cột", "AF.81130"), ("Cốt thép móng", "AF.61100"),
    ("Cốt thép cột", "AF.61400"), ("Trát tường ngoài", "AK.21100"), ("Trát tường trong", "AK.21200"),
    ("Lát nền gạch 600x600", "AK.51200"), ("Ốp tường vệ sinh", "AK.31100"), ("Trần thạch cao", "AK.66000"),
    ("Lắp đặt ổ cắm", "BA.17200"), ("Tháo dỡ khuôn cửa gỗ", "SA.21100"), ("be tong mong", "AF.11200"),
]


@pytest.mark.parametrize("ten, ma", DAP_AN)
def test_goi_y_dung_nhom(ten, ma):
    assert ma in [g["ma_hieu"] for g in ma_hieu.goi_y(ten)["goi_y"]]


def test_dam_khac_dam_va_may_khac_tay():
    assert all("ĐẦM LĂN" not in g["ten"] for g in ma_hieu.goi_y("Bê tông dầm")["goi_y"][:2])
    dau = ma_hieu.goi_y("Đào móng bằng máy")["goi_y"][0]
    assert "THỦ CÔNG" not in " ".join([dau["ten"], *dau["thuoc"]])


def test_khong_co_thi_khong_bia():
    kq = ma_hieu.goi_y("abc xyz")
    assert kq["goi_y"] == [] and "[Chờ bổ sung]" in kq["ghi_chu"]
    with pytest.raises(ValueError):
        ma_hieu.goi_y("  ")


def test_cong_cu_chi_goi_y_co_nguon():
    kq = goi_cong_cu("goi_y_ma_hieu", ten=["Bê tông móng"], don_vi="m3")["ket_qua"][0]
    assert "9947" in kq["van_ban"] and "không tự gán" in kq["ghi_chu"]
    assert all("trang" in g["nguon"] for g in kq["goi_y"])

"""Lấy một khối lượng từ tệp DXF, IFC (code tính, không nhập số tay). Dùng chung cho MCP và kịch bản."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any


@lru_cache(maxsize=4)
def _boc_dxf(path: str, sua_luc: int, kich_co: int, don_vi: str | None) -> dict[str, Any]:
    from . import dxf

    return dxf.boc(path, None, don_vi)


def boc_dxf(path: Path, don_vi: str | None = None) -> dict[str, Any]:
    """Kết quả dxf.boc của cả bản vẽ, nhớ lại khi tệp chưa đổi để nhiều hạng mục chỉ đọc tệp một lần.

    Kết quả dùng chung: không sửa trực tiếp.
    """
    st = Path(path).stat()
    return _boc_dxf(str(path), st.st_mtime_ns, st.st_size, don_vi)


def so_tu_tep(path: Path, chi_so: str, layer: str | None, ten_block: str | None, don_vi: str | None,
               loai_ifc: str | None, tang: str | None, vat_lieu: str | None) -> tuple[float, str, str]:
    """(giá trị, kiểu đo, mô tả nguồn) do code tính lại từ tệp."""
    if path.suffix.lower() == ".dxf":
        kq = boc_dxf(path, don_vi)
        if kq["m_moi_don_vi"] is None:
            raise ValueError(kq["canh_bao"])
        if chi_so == "so_block":
            if not ten_block:
                raise ValueError("chi_so=so_block cần ten_block.")
            so = sum(b["so_luong"] for b in kq["block"] if b["ten_block"] == ten_block
                     and (not layer or b["layer"].lower() == layer.lower()))
            if not so:
                raise ValueError(f"Không có block '{ten_block}'" + (f" trên layer {layer}." if layer else "."))
            return float(so), "dem", f"block {ten_block}" + (f", layer {layer}" if layer else "")
        if not layer:
            raise ValueError("Lấy chiều dài, diện tích từ DXF cần chỉ rõ layer.")
        g = next((x for x in kq["theo_layer"] if x["layer"].lower() == layer.lower()), None)
        if g is None:
            raise ValueError(f"Layer '{layer}' không có đối tượng đo được.")
        if chi_so == "dai":
            return g["dai_m"], "dai", f"tổng chiều dài layer {layer} ({g['so_doi_tuong']} đối tượng)"
        if chi_so == "dien_tich":
            if not g["so_hinh_kin"]:
                raise ValueError(f"Layer '{layer}' không có hình kín.")
            return g["dien_tich_hinh_kin_m2"], "dien_tich", f"diện tích hình kín layer {layer} ({g['so_hinh_kin']} hình)"
        raise ValueError("Với DXF, chi_so là dai, dien_tich hoặc so_block.")
    from . import ifc

    if not loai_ifc:
        raise ValueError("Lấy số từ IFC cần loai_ifc, ví dụ IfcSlab.")
    kq = ifc.boc(path, [loai_ifc])
    nhom = [g for g in kq["theo_loai_tang_vat_lieu"]
            if (tang is None or g["tang"] == tang) and (vat_lieu is None or g["vat_lieu"] == vat_lieu)]
    if not nhom:
        raise ValueError("Không có cấu kiện khớp loai_ifc, tang, vat_lieu đã chọn.")
    truong = {"the_tich": ("the_tich_m3", "thieu_the_tich"), "dien_tich": ("dien_tich_m2", "thieu_dien_tich"),
              "dai": ("dai_m", "thieu_dai")}
    if chi_so == "so_luong":
        return float(sum(g["so_luong"] for g in nhom)), "dem", f"số cấu kiện {loai_ifc}"
    if chi_so not in truong:
        raise ValueError("Với IFC, chi_so là the_tich, dien_tich, dai hoặc so_luong.")
    f, thieu = truong[chi_so]
    so_thieu = sum(g[thieu] for g in nhom)
    if so_thieu:
        raise ValueError(f"{so_thieu} cấu kiện {loai_ifc} không có số {chi_so} trong Qto. Xuất lại IFC kèm base quantities.")
    gia_tri = sum(g[f] for g in nhom)
    mo_ta = f"{loai_ifc} {chi_so}" + (f", tầng {tang}" if tang else "") + (f", vật liệu {vat_lieu}" if vat_lieu else "")
    return gia_tri, chi_so, mo_ta

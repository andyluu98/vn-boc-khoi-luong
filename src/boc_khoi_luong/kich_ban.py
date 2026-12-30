"""Kịch bản: làm trọn một việc bóc khối lượng nhiều bước trong một lượt chạy, chỉ in bảng tóm tắt.

    from boc_khoi_luong import kich_ban as kb

    kb.xem_dxf(r"D:\\DuAn\\KT-01.dxf")                 # lượt 1: xem layer, block

    da = kb.DuAn(r"D:\\DuAn\\khoi-luong", "Nhà phố")   # lượt 2: bóc và xuất Excel
    da.tu_tep(r"D:\\DuAn\\KT-01.dxf", [
        # (tên công tác, đơn vị, chỉ số, layer hoặc block, tùy chọn)
        ("Lát nền 600x600", "m2", "dien_tich", "NEN"),
        ("Lắp cửa đi D1", "bộ", "so_block", "CUA-D1"),
    ])
    da.bao_cao()
    da.xuat()

Mọi con số do code tính từ tệp hoặc từ tọa độ. Chạy lại kịch bản không cộng trùng: số đã có thì bỏ qua.
Cố ý không có lệnh xóa, duyệt đề xuất: hai việc này phải hỏi người dùng, làm bằng công cụ MCP.
"""

from __future__ import annotations

import runpy
import sys
from pathlib import Path
from typing import Any, Iterable

from . import do_luong, du_an, tong_hop
from .nguon_tep import boc_dxf, so_tu_tep


def _so(x: float | None) -> str:
    return "-" if x is None else do_luong.so_vn(x, 3)


def xem_dxf(tep: str, don_vi: str | None = None, toi_da: int = 60) -> dict[str, Any]:
    """In gọn layer (chiều dài, diện tích hình kín) và số block của bản vẽ DXF."""
    path = du_an.kiem_tep(tep, (".dxf",))
    kq = boc_dxf(path, don_vi)
    dv = kq["m_moi_don_vi"] is not None
    print(f"{path.name} | đơn vị: {kq['don_vi_ban_ve']}")
    if not dv:
        print("CẢNH BÁO:", kq["canh_bao"], "Số dưới đây theo đơn vị bản vẽ.")
    print("layer | dài", "(m)" if dv else "", "| diện tích hình kín", "(m2)" if dv else "", "| số hình kín | số đối tượng")
    for g in kq["theo_layer"][:toi_da]:
        dai, dt = (g["dai_m"], g["dien_tich_hinh_kin_m2"]) if dv else (g["dai_don_vi_ban_ve"], g["dien_tich_don_vi_ban_ve"])
        print(f"{g['layer']} | {_so(dai)} | {_so(dt) if g['so_hinh_kin'] else '-'} | {g['so_hinh_kin']} | {g['so_doi_tuong']}")
    if len(kq["theo_layer"]) > toi_da:
        print(f"... còn {len(kq['theo_layer']) - toi_da} layer, tăng toi_da để xem hết")
    if kq["block"]:
        print("block (layer): số lượng")
        for b in kq["block"][:toi_da]:
            print(f"{b['ten_block']} ({b['layer']}): {b['so_luong']}")
        if len(kq["block"]) > toi_da:
            print(f"... còn {len(kq['block']) - toi_da} dòng block, tăng toi_da để xem hết")
    if kq["doi_tuong_bo_qua"]:
        print("không tính:", ", ".join(f"{k} {v}" for k, v in kq["doi_tuong_bo_qua"].items()))
    return kq


def goi_y_ma(*ten: str, so_luong: int = 3) -> None:
    """In mã hiệu nhóm công tác gợi ý theo Thông tư 38/2026/TT-BXD để người dùng chọn (không tự gán)."""
    from . import ma_hieu

    for t in ten:
        kq = ma_hieu.goi_y(t, None, so_luong)
        print(f"{t}:", "" if kq["goi_y"] else kq["ghi_chu"])
        for g in kq["goi_y"]:
            thuoc = f" < {g['thuoc'][0]}" if g["thuoc"] else ""
            print(f"  {g['ma_hieu']} {g['ten']}{thuoc} ({g['don_vi_dinh_muc']}; {g['nguon']})")
            for c in g["gom_ma"][:6]:
                print(f"      {c}")


class DuAn:
    """Một dự án bóc khối lượng: mở nếu đã có, chưa có thì tạo."""

    def __init__(self, thu_muc: str, ten: str | None = None):
        path = du_an.kiem_thu_muc(thu_muc, phai_co=False)
        try:
            du_an.doc(path)
        except (du_an.LoiDuAn, OSError):
            if (path / "du-an.json").exists():
                raise  # tệp dự án hỏng: báo lỗi, không tạo đè
            du_an.tao(path, ten)
        self.thu_muc = path

    def _doc(self) -> dict[str, Any]:
        return du_an.doc(self.thu_muc)

    def hang_muc(self, ten: str, don_vi: str, nhom: str = "", ma_hieu: str = "", ghi_chu: str = "") -> str:
        """Mã hạng mục; dùng lại hạng mục cùng tên, đơn vị nếu đã có."""
        for h in self._doc()["hang_muc"]:
            if h["ten"].strip().lower() == ten.strip().lower() and h["don_vi"].strip().lower() == don_vi.strip().lower():
                return h["id"]
        return du_an.them_hang_muc(self.thu_muc, ten, don_vi, ma_hieu=ma_hieu, ghi_chu=ghi_chu, nhom=nhom)["id"]

    def tu_tep(self, tep: str, muc: Iterable[tuple], don_vi_ban_ve: str | None = None) -> None:
        """Lấy số từ DXF, IFC vào hạng mục. Mỗi mục: (tên công tác, đơn vị, chỉ số, đối tượng, tùy chọn).

        DXF: chỉ số "dai", "dien_tich" (đối tượng = layer) hoặc "so_block" (đối tượng = tên block).
        IFC: chỉ số "the_tich", "dien_tich", "dai", "so_luong" (đối tượng = loại, ví dụ "IfcSlab").
        Tùy chọn (dict): he_so, nhom, ma_hieu, ghi_chu, layer (với so_block), tang, vat_lieu (với IFC).
        Tính thử hết mọi mục trước; có mục lỗi thì báo đủ các lỗi và không ghi gì.
        """
        path = du_an.kiem_tep(tep, (".dxf", ".ifc"))
        dxf = path.suffix.lower() == ".dxf"
        tinh, loi = [], []
        for i, m in enumerate(muc, 1):
            try:
                ten, don_vi, chi_so, doi_tuong, *con_lai = m
                tc = dict(con_lai[0]) if con_lai else {}
                la = {k: tc.pop(k) for k in ("he_so", "nhom", "ma_hieu", "ghi_chu", "layer", "tang", "vat_lieu") if k in tc}
                if tc:
                    raise ValueError(f"tùy chọn không có: {', '.join(tc)}")
                he_so = float(la.get("he_so", 1.0))
                if he_so <= 0:
                    raise ValueError("he_so phải lớn hơn 0")
                block = dxf and chi_so == "so_block"
                gia_tri, kieu, mo_ta = so_tu_tep(
                    path, chi_so, la.get("layer") if block else doi_tuong if dxf else None, doi_tuong if block else None,
                    don_vi_ban_ve, None if dxf else doi_tuong, la.get("tang"), la.get("vat_lieu"))
                if do_luong.quy_doi(1.0, kieu, don_vi) is None:
                    raise ValueError(f"đơn vị {don_vi} không hợp với số {kieu}")
                tinh.append((ten, don_vi, la, he_so, gia_tri, kieu, mo_ta))
            except Exception as exc:  # noqa: BLE001
                loi.append(f"mục {i} {m[0] if m else ''}: {exc}")
        if loi:
            raise ValueError("Chưa ghi gì vào dự án. " + " | ".join(loi))
        bam = du_an.bam_tep(path)
        moi = cu = 0
        for ten, don_vi, la, he_so, gia_tri, kieu, mo_ta in tinh:
            hm = self.hang_muc(ten, don_vi, la.get("nhom", ""), la.get("ma_hieu", ""))
            nguon = f"{path.name}: {mo_ta}"
            trung = [p for p in self._doc()["phep_do"] if p["loai"] == "tep" and p["hang_muc"] == hm
                     and p["tep"] == str(path) and p["nguon_so_lieu"] == nguon]
            if any(p["bam_sha256"] == bam and p["he_so"] == he_so for p in trung):
                cu += 1
            elif trung:
                print(f"CHƯA GHI {ten}: đã có phép đo {trung[0]['id']} cùng nguồn nhưng tệp hoặc hệ số đã đổi. "
                      "Hỏi người dùng rồi xóa phép đo cũ trước khi lấy lại số.")
            else:
                du_an.them_phep_do_tep(self.thu_muc, path, mo_ta, kieu, gia_tri, hm, "", he_so, la.get("ghi_chu", ""),
                                       nguon="kich_ban")
                moi += 1
        print(f"{path.name}: ghi {moi} số mới" + (f", {cu} số đã có từ trước (không cộng trùng)" if cu else ""))

    def do(self, ban_ve: str, trang: int, loai: str, diem: list, hang_muc: str, **tuy_chon: Any) -> None:
        """Thêm phép đo tọa độ trên PDF (trang đã hiệu chỉnh tỷ lệ). Trùng hệt phép đo đã có thì bỏ qua."""
        bv = du_an.tim_ban_ve(self._doc(), ban_ve)["id"]
        hm = du_an.tim_hang_muc(self._doc(), hang_muc)["id"]
        d = [[float(x), float(y)] for x, y in diem]
        for p in self._doc()["phep_do"]:
            if (p.get("ban_ve"), p.get("trang"), p["loai"], p["hang_muc"]) == (bv, trang, loai, hm) and \
                    [[float(x), float(y)] for x, y in p.get("diem") or []] == d:
                print(f"{p['id']}: đã có, không cộng trùng")
                return
        kq = du_an.them_phep_do(self.thu_muc, dict(ban_ve=bv, trang=trang, loai=loai, diem=d, hang_muc=hm, **tuy_chon),
                                nguon="kich_ban")
        print(f"{kq['id']}: {kq.get('hien_thi')}")

    def theo_kich_thuoc(self, ban_ve: str, trang: int, ten: str, bieu_thuc: str, don_vi_ket_qua: str, hang_muc: str,
                        kich_thuoc: list, **tuy_chon: Any) -> None:
        """Thêm số tính từ kích thước ghi trên bản vẽ PDF, ví dụ bieu_thuc="(5050 - 220) x (6750 - 220)".

        ten: tên riêng của từng chỗ (phòng, trục), dùng để nhận ra số đã có khi chạy lại kịch bản.
        kich_thuoc: các số đã đọc, [{"ghi": "5050", "mo_ta": "trục 1-2"}, {"ghi": "220", "nguon": "nguoi_dung"}].
        Tùy chọn: don_vi_ghi ("mm", "m"), chieu_cao, day, tru, so_luong, he_so, ghi_chu,
        doi_chieu ({"diem": [[x, y], ...]} hoặc {"phep_do": "pd3"}, thêm "nguong_phan_tram" nếu cần).
        """
        if not str(ten or "").strip():
            raise ValueError("Cần ten riêng cho từng số tính theo kích thước ghi.")
        la = set(tuy_chon) - {"don_vi_ghi", "chieu_cao", "day", "tru", "so_luong", "he_so", "ghi_chu", "doi_chieu"}
        if la:
            raise ValueError(f"tùy chọn không có: {', '.join(sorted(la))}")
        data = self._doc()
        moi = dict(ban_ve=du_an.tim_ban_ve(data, ban_ve)["id"], trang=trang, loai="kich_thuoc", ten=ten.strip(),
                   bieu_thuc=bieu_thuc, don_vi_ket_qua=don_vi_ket_qua,
                   kich_thuoc=du_an.kich_thuoc.kiem_danh_sach(kich_thuoc, tuy_chon.get("don_vi_ghi", "mm")),
                   hang_muc=du_an.tim_hang_muc(data, hang_muc)["id"], **tuy_chon)
        for p in data["phep_do"]:
            if p["loai"] == "kich_thuoc" and all(p[k] == moi[k] for k in ("ban_ve", "trang", "ten", "hang_muc")):
                cu, thu = du_an.ket_qua_phep_do(data, p), do_luong.tinh_phep_do(moi, None)
                if (cu["khoi_luong"], cu["dien_giai"]) == (thu["gia_tri"], thu["dien_giai"]):
                    print(f"{p['id']}: đã có, không cộng trùng")
                else:
                    print(f"CHƯA GHI {ten}: đã có {p['id']} cùng tên nhưng khác số ({cu['hien_thi']}). "
                          "Hỏi người dùng rồi sửa phép đo đó, hoặc đặt tên khác.")
                return
        kq = du_an.them_phep_do(self.thu_muc, moi, nguon="kich_ban")
        print(f"{kq['id']}: {kq['dien_giai']} | {kq['ket_qua_doi_chieu']['noi_dung']}")

    def bao_cao(self) -> dict[str, Any]:
        """In khối lượng theo hạng mục và mọi lỗi, cảnh báo của dự án."""
        data = self._doc()
        kq = tong_hop.tinh(data)
        print("hạng mục | đơn vị | khối lượng")
        for g in kq["theo_hang_muc"]:
            print(f"{g['ten']} | {g['don_vi']} | {g['hien_thi']}")
        if kq["phep_do_chua_gan_hang_muc"]:
            print("phép đo chưa gắn hạng mục:", len(kq["phep_do_chua_gan_hang_muc"]))
        kiem = tong_hop.kiem_tra(data, self.thu_muc)
        for loai in ("loi", "canh_bao", "nhac"):
            for v in kiem[loai]:
                if v["ma"] != "thieu_ma_hieu":
                    print(f"{loai.upper()}: {v['noi_dung']}")
        thieu = sum(v["ma"] == "thieu_ma_hieu" for v in kiem["nhac"])
        if thieu:
            print(f"NHAC: {thieu} hạng mục chưa có mã hiệu: [Chờ bổ sung].")
        return kq

    def xuat(self, thu_muc_xuat: str | None = None, bang_don_gia: str | None = None) -> str:
        """Xuất Excel (tệp mới, không ghi đè), in đường dẫn."""
        from . import excel

        kq = excel.xuat(str(self.thu_muc), thu_muc_xuat, bang_don_gia)
        print("Excel:", kq["tep"])
        return kq["tep"]


def main(args: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if not args or not Path(args[0]).is_file():
        print("Cần tệp kịch bản, ví dụ: boc-khoi-luong chay boc.py", file=sys.stderr)
        return 2
    sys.argv = args
    try:
        runpy.run_path(args[0], run_name="__main__")
    except (ValueError, OSError, RuntimeError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 1
    return 0

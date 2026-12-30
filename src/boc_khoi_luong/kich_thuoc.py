"""Khối lượng tính từ kích thước GHI trên bản vẽ, ví dụ (5050 - 220) x (6750 - 220).

AI chỉ chép lại các số ghi trên bản vẽ và chọn phép tính; mọi kết quả do code tính. Biểu thức được tách bằng
bộ đọc riêng (không dùng eval): chỉ nhận số, đơn vị mm, cm, m, "lần", các dấu + - x / và ngoặc tròn.

Ba lớp chặn nhầm lẫn:
- thứ nguyên: không cộng mét với mét vuông, kết quả phải đúng đơn vị đã khai (m, m2, m3, cái);
- cách viết số: dấu phẩy là phần thập phân, dấu chấm là phần nghìn; chỗ hiểu được hai cách thì báo lỗi;
- nguồn: mọi kích thước dùng để tính phải nằm trong danh sách `kich_thuoc` (đọc ở bản vẽ hay người dùng cho biết).
"""

from __future__ import annotations

import math
import re
import unicodedata
from fractions import Fraction
from typing import Any

from . import do_luong
from .do_luong import LoiDoLuong, so_vn

DON_VI_GHI = ("mm", "m")
KET_QUA = {"m": 1, "m2": 2, "m3": 3, "cái": 0}
KIEU = {0: "dem", 1: "dai", 2: "dien_tich", 3: "the_tich"}
NGUON = {"ban_ve": "đọc trên bản vẽ", "nguoi_dung": "người dùng cho biết"}
NGUONG_VECTOR, NGUONG_SCAN = 1.0, 2.0  # phần trăm
GIOI_HAN_KY_TU = 500
GIOI_HAN_NGOAC = 20

_MET = {"mm": Fraction(1, 1000), "cm": Fraction(1, 100), "m": Fraction(1)}
_SO = re.compile(r"([0-9]+(?:[.,][0-9]+)*)(?:\s*(mm|cm|m|lần|lan|cái|cai)(?=$|[xX]|\W))?")


# ---------------------------------------------------------------- đọc số, biểu thức

def _gia_tri_so(chu: str, don_vi: str) -> Fraction:
    """Đọc số viết kiểu Việt Nam. Chỗ hiểu được hai cách (6.750 m, 6,750 mm) thì báo lỗi, không đoán."""
    if len(chu) > 12:
        raise LoiDoLuong(f"Số '{chu[:12]}...' dài bất thường. Kiểm tra lại kích thước đã đọc.")
    if re.fullmatch(r"[0-9]+", chu):
        return Fraction(chu)
    if don_vi == "lần":
        raise LoiDoLuong(f"Số lần, số lượng '{chu}' phải là số nguyên, viết không có dấu chấm, phẩy.")
    if re.fullmatch(r"[0-9]+[.,][0-9]+", chu):
        nguyen, le = re.split(r"[.,]", chu)
        phay = "," in chu
        if len(le) == 3 and 0 < len(nguyen) <= 3 and int(nguyen) > 0:
            if phay and don_vi == "mm":
                raise LoiDoLuong(f"Số '{chu}' hiểu được hai cách. Viết {nguyen}{le} nếu là mm, "
                                 f"hoặc {nguyen},{le}m nếu là mét.")
            if not phay and don_vi == "mm":
                return Fraction(nguyen + le)  # 6.750 mm: dấu chấm phần nghìn
            if not phay:
                raise LoiDoLuong(f"Số '{chu}' hiểu được hai cách. Viết {nguyen},{le} nếu là phần thập phân, "
                                 f"hoặc {nguyen}{le}mm nếu là mm.")
        return Fraction(f"{nguyen}.{le}")
    if re.fullmatch(r"[0-9]{1,3}(\.[0-9]{3})+(,[0-9]+)?", chu):
        return Fraction(chu.replace(".", "").replace(",", "."))
    raise LoiDoLuong(f"Không đọc được số '{chu}'. Dấu phẩy là phần thập phân, dấu chấm là phần nghìn: 5050 hoặc 5,05m.")


def _mot_so(chu: str, don_vi: str | None, mac_dinh: str) -> tuple[Fraction, int]:
    """(giá trị, bậc): bậc 1 là chiều dài tính bằng mét, bậc 0 là số lần."""
    if don_vi in ("lần", "lan", "cái", "cai") or (don_vi is None and mac_dinh == "lần"):
        return _gia_tri_so(chu, "lần"), 0
    dv = don_vi or mac_dinh
    v = _gia_tri_so(chu, dv)
    if don_vi is None:
        if dv == "mm" and (v < 50 or v.denominator != 1):
            raise LoiDoLuong(f"Số '{chu}' không ghi đơn vị đang được hiểu là mm. Ghi rõ: {chu}m nếu là mét, "
                             f"{chu}mm nếu đúng là mm, '{chu} lần' nếu là số lần nhân.")
        if dv == "m" and v >= 1000:
            raise LoiDoLuong(f"Số '{chu}' không ghi đơn vị đang được hiểu là mét. Ghi rõ: {chu}mm nếu là mm, "
                             f"{chu}m nếu đúng là mét.")
    return v * _MET[dv], 1


def _chuan_chu(text: Any) -> str:
    text = unicodedata.normalize("NFC", str(text)).strip()
    return text.replace("\u2212", "-").replace("\u2013", "-").replace("\u00d7", "x").replace("*", "x")


def doc_kich_thuoc(ghi: Any, don_vi_ghi: str = "mm") -> Fraction:
    """Một kích thước ghi trên bản vẽ ('5050', '5,05m') sang mét."""
    m = _SO.fullmatch(_chuan_chu(ghi))
    if not m:
        raise LoiDoLuong(f"Kích thước ghi '{ghi}' phải là một số, ví dụ '5050' hoặc '5,05m'.")
    v, bac = _mot_so(m.group(1), m.group(2), don_vi_ghi)
    if bac != 1 or v <= 0:
        raise LoiDoLuong(f"Kích thước ghi '{ghi}' phải là chiều dài lớn hơn 0.")
    return v


def _met(v: Fraction | float) -> str:
    """Số mét để hiển thị: ít nhất 2, nhiều nhất 4 chữ số thập phân."""
    s = so_vn(float(v), 4)
    return s[:-2] if s.endswith("00") else s[:-1] if s.endswith("0") else s


class _Doc:
    """Đọc biểu thức theo thứ tự ưu tiên thông thường; mỗi giá trị mang theo bậc của mét."""

    def __init__(self, text: str, mac_dinh: str):
        self.token: list[tuple[str, Fraction, int]] = []
        self.dai: list[tuple[str, Fraction]] = []
        self.i = 0
        vt = 0
        while vt < len(text):
            c = text[vt]
            if c.isspace():
                vt += 1
            elif c in "+-/()xX":
                self.token.append((c.lower(), Fraction(0), 0))
                vt += 1
            elif m := _SO.match(text, vt):
                sau_chia = bool(self.token) and self.token[-1][0] == "/"
                v, bac = _mot_so(m.group(1), m.group(2), "lần" if sau_chia else mac_dinh)
                if v == 0:
                    raise LoiDoLuong("Không chia được cho 0." if sau_chia else "Biểu thức có số bằng 0.")
                self.token.append(("so", v, bac))
                if bac:
                    self.dai.append((m.group(0).strip(), v))
                vt = m.end()
            else:
                raise LoiDoLuong(f"Biểu thức có ký tự không hợp lệ ở '{text[vt:vt + 12]}'. Chỉ dùng số, mm, cm, m, "
                                 "'lần', các dấu + - x / và ngoặc tròn.")

    def _xem(self) -> str:
        return self.token[self.i][0] if self.i < len(self.token) else ""

    def tong(self, sau: int = 0) -> tuple[Fraction, int, str]:
        v, bac, chu = self._tich(sau)
        while (dau := self._xem()) in ("+", "-"):
            self.i += 1
            v2, bac2, chu2 = self._tich(sau)
            if bac != bac2:
                raise LoiDoLuong(f"Không cộng trừ được hai loại khác nhau: '{chu}' và '{chu2}' "
                                 "(chiều dài, diện tích, số lần). Số lần nhân viết kèm chữ 'lần', ví dụ 2 lần x (4280 + 5780).")
            v = v + v2 if dau == "+" else v - v2
            chu = f"{chu} {dau} {chu2}"
        if v <= 0:
            raise LoiDoLuong(f"Phần '{chu}' bằng 0 hoặc nhỏ hơn 0. Kiểm tra lại thứ tự trừ và các kích thước.")
        return v, bac, chu

    def _tich(self, sau: int) -> tuple[Fraction, int, str]:
        v, bac, chu = self._thua_so(sau)
        while (dau := self._xem()) in ("x", "/"):
            self.i += 1
            v2, bac2, chu2 = self._thua_so(sau)
            if dau == "x":
                v, bac = v * v2, bac + bac2
                if bac > 3:
                    raise LoiDoLuong("Biểu thức nhân quá ba chiều dài. Số lần nhân viết kèm chữ 'lần'.")
            else:
                if bac2:
                    raise LoiDoLuong("Chỉ chia được cho một số lần, ví dụ 4830 x 6530 / 2.")
                v = v / v2
            chu = f"{chu} {dau} {chu2}"
        return v, bac, chu

    def _thua_so(self, sau: int) -> tuple[Fraction, int, str]:
        loai = self._xem()
        if loai == "so":
            _, v, bac = self.token[self.i]
            self.i += 1
            return v, bac, _met(v) if bac else str(v)
        if loai == "(":
            if sau >= GIOI_HAN_NGOAC:
                raise LoiDoLuong("Biểu thức lồng quá nhiều ngoặc.")
            self.i += 1
            v, bac, chu = self.tong(sau + 1)
            if self._xem() != ")":
                raise LoiDoLuong("Biểu thức thiếu dấu đóng ngoặc.")
            self.i += 1
            return v, bac, f"({chu})"
        raise LoiDoLuong(f"Biểu thức thiếu một số {'trước dấu ' + repr(loai) if loai else 'ở cuối'}.")


def tinh_bieu_thuc(bieu_thuc: Any, don_vi_ghi: str = "mm", dem: bool = False) -> dict[str, Any]:
    """Tính biểu thức kích thước. Trả {gia_tri: Fraction (theo mét), bac: 0..3, chu: diễn giải theo mét, dai, co_phep_tinh}.

    dem=True: số không ghi đơn vị là số lượng (3 x 4 cột).
    """
    if don_vi_ghi not in DON_VI_GHI:
        raise LoiDoLuong("don_vi_ghi phải là 'mm' hoặc 'm'.")
    if not isinstance(bieu_thuc, str) or not bieu_thuc.strip():
        raise LoiDoLuong("Thiếu biểu thức kích thước, ví dụ '(5050 - 220) x (6750 - 220)'.")
    if len(bieu_thuc) > GIOI_HAN_KY_TU:
        raise LoiDoLuong(f"Biểu thức dài quá {GIOI_HAN_KY_TU} ký tự. Tách thành nhiều phép đo.")
    doc = _Doc(_chuan_chu(bieu_thuc), "lần" if dem else don_vi_ghi)
    v, bac, chu = doc.tong()
    if doc.i != len(doc.token):
        raise LoiDoLuong(f"Biểu thức thiếu dấu phép tính hoặc thừa ngoặc sau '{chu}'.")
    if v > 10 ** 9:
        raise LoiDoLuong("Kết quả lớn bất thường. Kiểm tra lại đơn vị mm, m.")
    return {"gia_tri": v, "bac": bac, "chu": chu, "dai": doc.dai, "co_phep_tinh": len(doc.token) > 1}


# ---------------------------------------------------------------- danh sách kích thước đã dùng

def kiem_danh_sach(ds: Any, don_vi_ghi: str) -> list[dict[str, Any]]:
    """[{"ghi": "5050", "mo_ta": "trục 1-2", "vi_tri": [x, y], "nguon": "ban_ve"|"nguoi_dung"}] đã chuẩn hóa."""
    if ds in (None, []):
        return []
    if not isinstance(ds, list) or len(ds) > 100:
        raise LoiDoLuong("'kich_thuoc' phải là danh sách tối đa 100 mục {ghi, mo_ta, vi_tri, nguon}.")
    ra = []
    for i, k in enumerate(ds, 1):
        if isinstance(k, (str, int)) and not isinstance(k, bool):
            k = {"ghi": k}
        if not isinstance(k, dict) or k.get("ghi") in (None, ""):
            raise LoiDoLuong(f"Kích thước thứ {i} phải có 'ghi' (số ghi trên bản vẽ), ví dụ {{\"ghi\": \"5050\"}}.")
        la = set(k) - {"ghi", "mo_ta", "vi_tri", "nguon", "ban_ve", "trang"}
        if la:
            raise LoiDoLuong(f"Kích thước thứ {i} có trường không dùng được: {', '.join(sorted(map(str, la)))}.")
        doc_kich_thuoc(k["ghi"], don_vi_ghi)
        nguon = k.get("nguon") or "ban_ve"
        if nguon not in NGUON:
            raise LoiDoLuong("'nguon' của kích thước phải là 'ban_ve' hoặc 'nguoi_dung'.")
        m: dict[str, Any] = {"ghi": str(k["ghi"]).strip(), "nguon": nguon}
        if k.get("mo_ta"):
            m["mo_ta"] = str(k["mo_ta"]).strip()[:200]
        if k.get("vi_tri"):
            m["vi_tri"] = list(do_luong.kiem_diem([k["vi_tri"]], 1, "vi_tri")[0])
        for key in ("ban_ve", "trang"):
            if k.get(key):
                m[key] = k[key]
        ra.append(m)
    return ra


def _kiem_nguon(pd: dict[str, Any], dai: list[tuple[str, Fraction]]) -> None:
    co = {doc_kich_thuoc(k["ghi"], pd.get("don_vi_ghi", "mm")) for k in pd.get("kich_thuoc") or []}
    thieu = [chu for chu, v in dai if v not in co]
    for key, ten in (("chieu_cao", "chiều cao"), ("day", "độ dày")):
        v = pd.get(key)
        if v is not None and not any(math.isclose(float(x), v, abs_tol=1e-9) for x in co):
            thieu.append(f"{ten} {_met(v)}m")
    if thieu:
        raise LoiDoLuong(f"Chưa ghi nguồn của: {', '.join(dict.fromkeys(thieu))}. Mỗi kích thước phải có trong 'kich_thuoc': "
                         "nguon='ban_ve' nếu đọc được trên bản vẽ, nguon='nguoi_dung' nếu người dùng đã cho biết. "
                         "Bản vẽ không ghi thì hỏi người dùng trong chat, không tự đoán.")


def mo_ta_nguon(pd: dict[str, Any], ten_ban_ve: dict[str, str] | None = None) -> str:
    """Chữ cho Excel: các số đã đọc, đọc ở đâu."""
    phan: dict[str, list[str]] = {k: [] for k in NGUON}
    for k in pd.get("kich_thuoc") or []:
        them = [k["mo_ta"]] if k.get("mo_ta") else []
        if k.get("ban_ve") or k.get("trang"):
            bv = k.get("ban_ve") or pd["ban_ve"]
            them.append(f"{(ten_ban_ve or {}).get(bv, bv)}, trang {k.get('trang') or pd['trang']}")
        if k.get("vi_tri"):
            them.append(f"tại điểm {k['vi_tri'][0]:.0f}, {k['vi_tri'][1]:.0f}")
        phan[k["nguon"]].append(k["ghi"] + (f" ({'; '.join(them)})" if them else ""))
    ra = []
    if phan["ban_ve"]:
        ra.append("Kích thước ghi: " + ", ".join(phan["ban_ve"]))
    if phan["nguoi_dung"]:
        ra.append("Người dùng cho biết: " + ", ".join(phan["nguoi_dung"]))
    return ". ".join(ra)


# ---------------------------------------------------------------- tính, đối chiếu

def tinh(pd: dict[str, Any]) -> dict[str, Any]:
    """Khối lượng của phép đo loại 'kich_thuoc'. Dữ liệu sai thì báo LoiDoLuong, không trả số.

    `hinh` là chiều dài, diện tích hoặc số đếm của riêng biểu thức (chưa cao, dày, trừ, nhân): dùng để đối chiếu.
    """
    dvkq = pd.get("don_vi_ket_qua")
    if dvkq not in KET_QUA:
        raise LoiDoLuong("don_vi_ket_qua phải là 'm', 'm2', 'm3' hoặc 'cái'.")
    bt = tinh_bieu_thuc(pd.get("bieu_thuc"), pd.get("don_vi_ghi", "mm"), dvkq == "cái")
    chieu_cao = do_luong._so_duong(pd.get("chieu_cao"), "chieu_cao")
    day = do_luong._so_duong(pd.get("day"), "day")
    tru = do_luong.kiem_tru(pd.get("tru"))
    for v, tran, ten in [(chieu_cao, 100, "chieu_cao"), (day, 5, "day")] + \
            [(t[k], 50, f"{k} của mục trừ") for t in tru for k in ("rong", "cao")]:
        if v is not None and v > tran:
            raise LoiDoLuong(f"{ten} = {v:g} m quá lớn. Trường này tính bằng mét (3300 mm ghi là 3.3).")
    _kiem_nguon(pd, bt["dai"])

    bac = bt["bac"]
    v = hinh = float(bt["gia_tri"])
    dv = {0: "cái", 1: "m", 2: "m2", 3: "m3"}
    buoc: list[str] = []
    if bac == 1 and chieu_cao is not None:
        v, bac = v * chieu_cao, 2
        buoc.append(f"x cao {_met(chieu_cao)} m")
        chieu_cao = None
    if tru:
        if bac != 2:
            raise LoiDoLuong("Mục trừ chỉ dùng khi có diện tích: biểu thức ra m2, hoặc ra m và có chieu_cao.")
        tru_dt = sum(t["rong"] * t["cao"] * t["so_luong"] for t in tru)
        mo_ta = ", ".join(f"{t['ten']} {_met(t['rong'])} x {_met(t['cao'])}" +
                          (f" x {t['so_luong']}" if t["so_luong"] > 1 else "") for t in tru)
        if tru_dt >= v:
            raise LoiDoLuong(f"Phần trừ {so_vn(tru_dt)} m2 không nhỏ hơn diện tích {so_vn(v)} m2.")
        v -= tru_dt
        buoc.append(f"trừ {mo_ta} = {so_vn(tru_dt)} m2")
    for x, ten in ((chieu_cao, "cao"), (day, "dày")):
        if x is None:
            continue
        if bac != 2:
            raise LoiDoLuong(f"Thừa hoặc thiếu kích thước: không nhân thêm '{ten}' vào số đang tính theo {dv[bac]}. "
                             "Chiều dài cần chieu_cao trước rồi mới tới day; diện tích chỉ nhận một trong hai.")
        v, bac = v * x, 3
        buoc.append(f"x {ten} {_met(x)} m")
    if bac != KET_QUA[dvkq]:
        raise LoiDoLuong(f"Biểu thức ra {dv[bac]}, không phải {dvkq}. Kiểm tra lại số chiều; số lần nhân viết kèm "
                         "chữ 'lần', ví dụ 2 lần x (4280 + 5780).")
    so_luong, he_so = int(pd.get("so_luong") or 1), float(pd.get("he_so") or 1)
    if so_luong != 1:
        buoc.append(f"x {so_luong} cấu kiện")
    if he_so != 1:
        buoc.append(f"x hệ số {_met(he_so)}")
    v *= so_luong * he_so

    def ghi(x: float, b: int) -> str:
        return f"{so_vn(x, 0 if b == 0 and x == int(x) else 2)} {dv[b]}"

    dien_giai = f"{bt['chu']} = {ghi(hinh, bt['bac'])}" if bt["co_phep_tinh"] else f"{bt['chu']} {dv[bt['bac']]}"
    if buoc:
        dien_giai += "; " + "; ".join(buoc) + f"; kết quả {ghi(v, bac)}"
    return {"gia_tri": v, "kieu": KIEU[bac], "don_vi": dv[bac], "dien_giai": dien_giai, "canh_bao": [],
            "hinh": hinh, "kieu_hinh": KIEU[bt["bac"]]}


def _do_hinh(pd: dict[str, Any], kieu: str, m: float | None) -> float:
    diem = do_luong.kiem_diem(pd.get("diem"), {"dai": 2, "dien_tich": 3, "dem": 1}[kieu], "điểm đối chiếu")
    if kieu == "dem":
        return float(len(diem))
    if not m:
        raise LoiDoLuong("trang chưa hiệu chỉnh tỷ lệ")
    if kieu == "dai":
        return do_luong.chieu_dai(diem) * m
    if do_luong.da_giac_tu_cat(diem):
        raise LoiDoLuong("đa giác đối chiếu có cạnh vắt chéo nhau")
    lo = sum(do_luong.dien_tich_da_giac(x) for x in pd.get("lo_mo") or [])
    return (do_luong.dien_tich_da_giac(diem) - lo) * m * m


def doi_chieu(pd: dict[str, Any], kq: dict[str, Any], m_moi_px: float | None,
              tham_chieu: dict[str, Any] | None) -> dict[str, Any]:
    """So số tính theo kích thước ghi với số đo trên trang. Chỉ báo độ lệch, không chọn thay người dùng."""
    dc = pd.get("doi_chieu")
    if not dc:
        return {"trang_thai": "chua_doi_chieu", "noi_dung": "Chưa đối chiếu với số đo trên bản vẽ."}
    kieu = kq["kieu_hinh"]
    try:
        if kieu == "the_tich":
            raise LoiDoLuong("biểu thức ra m3, cần tách chiều cao hoặc độ dày sang chieu_cao, day")
        if dc.get("phep_do"):
            if tham_chieu is None:
                raise LoiDoLuong(f"phép đo {dc['phep_do']} không còn")
            if (tham_chieu.get("ban_ve"), tham_chieu.get("trang")) != (pd["ban_ve"], pd["trang"]):
                raise LoiDoLuong(f"phép đo {dc['phep_do']} không nằm trên cùng trang")
            kieu_tc = {"the_tich": "dien_tich"}.get(tham_chieu["loai"], tham_chieu["loai"])
            if kieu_tc != kieu:
                raise LoiDoLuong(f"phép đo {dc['phep_do']} khác loại với biểu thức ({do_luong.DON_VI_GOC[kieu]})")
            do = _do_hinh(tham_chieu, kieu, m_moi_px)
        else:
            do = _do_hinh(dc, kieu, m_moi_px)
        if do <= 0:
            raise LoiDoLuong("hình đối chiếu có độ lớn bằng 0")
    except LoiDoLuong as exc:
        return {"trang_thai": "khong_tinh_duoc", "noi_dung": f"Chưa đối chiếu được: {exc}."}
    ghi, dv = kq["hinh"], do_luong.DON_VI_GOC[kieu]
    lech = (do - ghi) / ghi * 100
    nguong = 0.0 if kieu == "dem" else float(dc.get("nguong_phan_tram") or NGUONG_VECTOR)
    so_le = 0 if kieu == "dem" else 2
    so = (f"kích thước ghi ra {so_vn(ghi, so_le)} {dv}, đo trên trang ra {so_vn(do, so_le)} {dv}, "
          f"lệch {so_vn(abs(lech))}% (ngưỡng {so_vn(nguong, 1)}%)")
    lon = abs(lech) > nguong + 1e-9
    return {"trang_thai": "lech" if lon else "khop", "gia_tri_ghi": ghi, "gia_tri_do": do, "don_vi": dv,
            "lech_phan_tram": lech, "nguong_phan_tram": nguong,
            "noi_dung": (f"Đối chiếu lệch quá ngưỡng: {so}. Bảng đang ghi số theo kích thước ghi; kỹ sư kiểm tra "
                         "kích thước đã đọc, điểm đo, tỷ lệ rồi quyết định." if lon else f"Đối chiếu đạt: {so}.")}

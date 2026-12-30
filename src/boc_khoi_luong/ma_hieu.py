"""Gợi ý mã hiệu nhóm công tác theo Thông tư 38/2026/TT-BXD (phụ lục thay thế theo Công văn 9947/BXD-VPB).

Chỉ gợi ý để kỹ sư chọn, không tự điền. Danh mục gồm mã nhóm (ví dụ AF.11200 Bê tông móng), đơn vị tính, phụ lục và
trang; mã chi tiết theo kích thước, mác, biện pháp thi công phải tra trong bảng định mức ở trang đó.
"""

from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter
from functools import lru_cache
from importlib import resources
from typing import Any

from .do_luong import _khong_dau, phan_tich_don_vi

TEP = "ma-hieu-tt38-2026.json"
TEN_PHU_LUC = {"II": "Phụ lục II, xây dựng công trình", "III": "Phụ lục III, lắp đặt hệ thống kỹ thuật",
               "VI": "Phụ lục VI, sửa chữa và bảo dưỡng"}
BO_QUA = {"các", "bằng", "cho", "và", "của", "trong", "trên", "dưới", "loại", "dày", "mác", "với", "theo", "mm", "cm",
          "tầng", "vữa", "phòng"}
DONG_NGHIA = {"btct": "bê tông", "bt": "bê tông", "cốp pha": "ván khuôn", "cốt pha": "ván khuôn", "coppha": "ván khuôn",
              "sắt thép": "cốt thép", "công tác": " ", "gạch men": "gạch", "trong nhà": "trong nhà", "ngoài nhà": "ngoài nhà"}
# tên gọi quen dùng ở công trường -> tên trong định mức (chỉ áp cho tên người dùng nhập)
TEN_GOI = [
    (r"(?:khu |phòng |nhà )?vệ sinh$", ""), (r"bồn cầu|xí bệt|bệt vệ sinh", "chậu xí"), (r"bồn tiểu", "chậu tiểu"),
    (r"lavabo|bồn rửa(?: mặt)?", "chậu rửa"), (r"bả (?:ma ?tít|ma ?tit|mastic)|bả tường|bả trần", "bả bằng bột bả vào các kết cấu"),
    (r"gạch (?:đặc|thẻ đặc)", "gạch đất sét nung"),
    (r"(?:lắp đặt |lắp )?ống (?:cấp nước |thoát nước |nhựa )*(?:u?pvc)", "lắp đặt ống nhựa pvc"),
    (r"(?:lắp đặt |lắp )?ống (?:luồn dây(?: điện)?|ruột gà|gen)", "lắp đặt ống nhựa đặt chìm bảo hộ dây dẫn"),
    (r"bể (?:tự hoại|phốt)", "bể chứa"), (r"^chống thấm", "quét dung dịch chống thấm"), (r"đào đất móng(?! băng)", "đào móng"),
    (r"granite|gra-nít", "granit"), (r"(?<!xà )dầm(?!.*cầu)", "xà dầm"), (r"đèn (?:led|downlight|âm trần|ốp trần)", "đèn"),
    (r"máy lạnh", "máy điều hoà"), (r"điều hòa", "điều hoà"), (r"cb\b|át tô mát|áp tô mát", "aptomat"),
]
SUA_CHUA = ("sửa chữa", "cải tạo", "tháo dỡ", "phá dỡ", "phá lớp", "cạo bỏ", "đục")

# công tác hạ tầng, thủy lợi: xếp sau công tác dân dụng khi tên không nhắc tới
CHUYEN_NGANH = [re.compile(r) for r in (r"\bcau\b(?! thang)", r"\bham\b", r"\bthuy cong\b|\bdap\b(?! dat)|\bkenh\b",
                                        r"\bduong sat\b|\bmat duong\b|\bnen duong\b", r"\bduc san\b")]


def _tu(text: str, dau: bool) -> list[str]:
    """Tách từ. dau=True giữ dấu ("dầm" khác "đầm"); dau=False khi người dùng gõ không dấu."""
    t = " " + re.sub(r"[\W_]+", " ", unicodedata.normalize("NFC", str(text)).lower()) + " "
    for a, b in DONG_NGHIA.items():
        a, b = (a, b) if dau else (_khong_dau(a), _khong_dau(b) or " ")
        t = t.replace(f" {a} ", f" {b} ")
    bo = BO_QUA if dau else {_khong_dau(w) for w in BO_QUA}
    if not dau:
        t = _khong_dau(t)
    return [w for w in t.split() if w not in bo and not re.fullmatch(r"\d+(?:x\d+)*|[dm]\d+", w)]


def _cap(tu: list[str]) -> set[str]:
    """Từ đơn và cặp từ liền nhau: tiếng Việt cần cặp ("bê tông", "ván khuôn") mới đúng nghĩa."""
    return set(tu) | {f"{a} {b}" for a, b in zip(tu, tu[1:])}


@lru_cache(maxsize=2)
def danh_muc(dau: bool = True) -> tuple[str, list[dict[str, Any]], dict[str, float]]:
    d = json.loads((resources.files("boc_khoi_luong") / "mau" / TEP).read_text(encoding="utf-8"))
    theo_ma = {x["ma"]: x for x in d["muc"]}
    dem: Counter[str] = Counter()
    co_con = {x["ma"][:3] + x["ma"][3:3 + i].ljust(5, "0") for x in d["muc"] for i in range(1, 5)
              if x["ma"][3:3 + i].ljust(5, "0") != x["ma"][3:]}
    for x in d["muc"]:
        so = x["ma"][3:]
        cha = [theo_ma[m] for i in range(1, 5) if (m := x["ma"][:3] + so[:i].ljust(5, "0")) in theo_ma and m != x["ma"]]
        x["thuoc"] = [c["ten"] for c in cha]
        x["_la"] = x["ma"] not in co_con  # mã không còn mã nhóm con
        goc = x["ma"][:3] + so.rstrip("0")
        x["ma_con"] = [] if x["_la"] else [f"{y['ma']} {y['ten']}" for y in d["muc"] if y["ma"].startswith(goc) and y["ma"] != x["ma"]]
        x["_ten"] = _cap(_tu(x["ten"], dau))
        x["_cha"] = set().union(*(_cap(_tu(c["ten"], dau)) for c in cha)) if cha else set()
        dem.update(x["_ten"] | x["_cha"])
    n = len(d["muc"])
    return d["van_ban"], d["muc"], {w: math.log(1 + n / c) for w, c in dem.items()}


def goi_y(ten: str, don_vi: str | None = None, so_luong: int = 5) -> dict[str, Any]:
    """Các mã nhóm công tác gần tên nhất, xếp theo độ khớp. Không khớp đủ thì trả danh sách trống."""
    thuong = unicodedata.normalize("NFC", ten).lower()
    dau = _khong_dau(ten) != thuong.strip()
    van_ban, muc, idf = danh_muc(dau)
    goc = ten
    ten = thuong.strip() if dau else _khong_dau(ten)
    for mau, thay in TEN_GOI:
        thu = re.sub(mau if dau else _khong_dau(mau), thay if dau else _khong_dau(thay), ten).strip()
        ten = thu or ten
    hoi = _cap(_tu(ten, dau))
    if not hoi:
        raise ValueError("Tên công tác cần có chữ mô tả, ví dụ 'bê tông móng'.")
    sua = any((k if dau else _khong_dau(k)) in thuong for k in SUA_CHUA)
    may, tay = (("bằng máy", "thủ công") if dau else ("bang may", "thu cong"))
    ky = "" if may not in thuong and tay not in thuong else ("thủ công" if may in thuong else "bằng máy")
    dv = phan_tich_don_vi(don_vi) if don_vi else None
    # từ lạ kéo điểm xuống vừa phải; cặp từ không có trong danh mục thì bỏ qua
    tong = sum(idf.get(w, 0.0 if " " in w else 3.0) for w in hoi)
    rieng = [r for r in CHUYEN_NGANH if not r.search(_khong_dau(ten))]
    diem = []
    for x in muc:
        trung = sum(idf[w] for w in hoi & x["_ten"]) + 0.6 * sum(idf[w] for w in (hoi & x["_cha"]) - x["_ten"])
        if not trung or not hoi & x["_ten"]:
            continue
        thua = sum(idf[w] for w in x["_ten"] - hoi if " " not in w)
        d = trung / (tong + 0.35 * thua)
        if (x["phu_luc"] == "VI") != sua:
            d *= 0.6
        if any(r.search(_khong_dau(" ".join([x["ten"], *x["thuoc"]]))) for r in rieng):
            d *= 0.6
        if ky and ky in " ".join([x["ten"], *x["thuoc"]]).lower():
            continue  # người dùng đã nói rõ bằng máy hay thủ công
        if dv and x["don_vi"]:
            xd = phan_tich_don_vi(re.sub(r"^1\s*(?=\D)", "", x["don_vi"]))
            d *= 1.15 if xd and xd[0] == dv[0] else 0.75
        diem.append((d, x))
    diem.sort(key=lambda t: (-t[0], t[1]["ma"]))
    nguong = max(0.3, 0.5 * diem[0][0]) if diem else 0
    ds = [{"ma_hieu": x["ma"], "ten": x["ten"], "don_vi_dinh_muc": x["don_vi"] or ("theo mã con" if x["ma_con"] else "xem trang định mức"), "thuoc": x["thuoc"],
           "gom_ma": x["ma_con"][:12], "nguon": f"{TEN_PHU_LUC[x['phu_luc']]}, trang {x['trang']}", "do_khop": round(min(d, 1.0), 2)}
          for d, x in diem[:max(1, min(so_luong, 20))] if d >= nguong]
    return {"ten_cong_tac": goc, "goi_y": ds, "van_ban": van_ban,
            "ghi_chu": ("Chỉ là gợi ý mã nhóm. Kỹ sư mở đúng trang để chọn mã chi tiết theo kích thước, mác, biện pháp thi "
                        "công; Claude không tự gán." if ds else "Không có mã đủ gần. Thử tên ngắn gọn hơn hoặc để [Chờ bổ sung].")}

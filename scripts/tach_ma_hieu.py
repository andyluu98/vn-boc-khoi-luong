"""Tách danh mục mã hiệu nhóm công tác từ PDF định mức (Thông tư 38/2026/TT-BXD) ra JSON cho lệnh gợi ý mã hiệu.

    python scripts/tach_ma_hieu.py thong-tu-38.pdf src/boc_khoi_luong/mau/ma-hieu-tt38-2026.json

Chỉ lấy tiêu đề nhóm (ví dụ AF.11200 BÊ TÔNG MÓNG), đơn vị tính và số trang in. Không lấy hao phí định mức.
"""

from __future__ import annotations

import json
import re
import sys

import pypdfium2 as pdfium

PHU_LUC = {"II": "Xây dựng công trình", "III": "Lắp đặt hệ thống kỹ thuật", "VI": "Sửa chữa và bảo dưỡng"}
KY_HIEU = {0xF0A3: "≤", 0xF0B3: "≥", 0xF0B8: "÷", 0xF046: "Φ", 0xF066: "Φ", 0xF0C6: "Φ", 0xF0B4: "x", 0xF0B1: "±", 0xF0B0: "°"}
MA = re.compile(r"^([A-Z]{2}\.\d{5})\b(?!\s*(?:÷|-|\+|đến|và|,)\s*(?:[A-Z]{2}\.)?\d)\s*[.:]?\s*(.*)$")
KHOANG = re.compile(r"^([A-Z]{2}\.\d{5})\s*(?:÷|-)\s*[A-Z]{2}\.\d{5}\s+(.*)$")  # AE.11400 ÷ AE.11500 XÂY MỐ, TRỤ, CỘT
DONG_BANG = re.compile(r"^(AM\.\d{5})\s+(.+?)\s+(m3|m2|10m2|100m2|tấn|1000v)\s+[\d,]+\s+[\d,]+$")  # bảng bốc xếp vật liệu
MUC_LUC = re.compile(r"^([A-Z]{2}\.\d{5})\s+(.*\D)\s*?(\d{1,3})$")
DUNG = re.compile(r"^(?:Thành phần|Đơn vị|Mã hiệu|Mã$|Ghi chú|Quy định|Công tác|Hướng dẫn|[-+*•]|\d+$|[a-zđ]\)|[A-Z]{2}\.\d)", re.I)
DON_VI = re.compile(r"^Đơn vị tính\s*:?\s*(.+)$", re.I)


def sach(t: str) -> str:
    t = "".join(KY_HIEU.get(ord(c), chr(ord(c) - 0xF000) if 0xF020 <= ord(c) <= 0xF07E else c) for c in t)
    t = re.sub(r"\b([A-Z]{2})\.\s+(?=\d{5}\b)", r"\1.", t)
    return re.sub(r"\s+", " ", t.replace("\u2013", "-").replace("\u2014", "-")).strip(" .;,")


def hoa(t: str) -> bool:
    chu = [c for c in t if c.isalpha()]
    return bool(chu) and sum(c.isupper() for c in chu) >= 0.6 * len(chu)


def main(pdf: str, dich: str) -> None:
    doc = pdfium.PdfDocument(pdf)
    pl, ket, muc_luc = None, {}, {}
    for i in range(len(doc)):
        text = doc[i].get_textpage().get_text_range().replace("\r", "")
        m = re.search(r"\(\s*Phụ lục ([IVX]+) kèm theo", text)
        if m:
            pl = m.group(1)
            continue
        if pl not in PHU_LUC:
            continue
        dong = [sach(x) for x in text.split("\n") if x.strip()]
        if sum(bool(re.match(r"[A-Z]{2}\.\d{5}.*\s\d{1,3}$", x)) for x in dong) >= 5 and not any(DON_VI.match(x) for x in dong):
            for x in dong:  # trang mục lục: dùng để bù các mã nhóm lớn không tách được ở thân bài
                if m := MUC_LUC.match(x):
                    muc_luc.setdefault(m.group(1), {"ma": m.group(1), "ten": sach(m.group(2)).upper(), "don_vi": None,
                                                    "phu_luc": pl, "trang": int(m.group(3))})
            continue
        trang = next((int(x) for x in dong[:2] if x.isdigit()), None)
        cho: list[dict] = []  # mã chờ đơn vị tính
        n = 0
        while n < len(dong):
            if (b := DONG_BANG.match(dong[n])) and b.group(1) not in ket:
                ket[b.group(1)] = {"ma": b.group(1), "ten": "BỐC XẾP " + b.group(2).upper(), "don_vi": b.group(3),
                                   "phu_luc": pl, "trang": trang}
            m = KHOANG.match(dong[n]) or MA.match(dong[n])
            if m and hoa(m.group(2)):
                ten = [m.group(2)]
                while n + 1 < len(dong) and not DUNG.match(dong[n + 1]) and hoa(dong[n + 1]):
                    n += 1
                    ten.append(dong[n])
                muc = {"ma": m.group(1), "ten": sach(" ".join(ten)), "don_vi": None, "phu_luc": pl, "trang": trang}
                if m.group(1) not in ket:
                    ket[m.group(1)] = muc
                    cho.append(muc)
            elif (d := DON_VI.match(dong[n])) and cho:
                cho[-1]["don_vi"] = d.group(1)[:20]
                cho = []
            n += 1
    ket = muc_luc | ket
    ds = [ket[k] for k in sorted(ket)]
    with open(dich, "w", encoding="utf-8", newline="\n") as f:
        f.write('{"van_ban": "Thông tư 38/2026/TT-BXD, phụ lục thay thế theo Công văn 9947/BXD-VPB ngày 29/6/2026", "muc": [\n' + ",\n".join(json.dumps(x, ensure_ascii=False) for x in ds) + "\n]}\n")
    print(len(ds), "mã;", sum(x["don_vi"] is not None for x in ds), "có đơn vị;", {k: sum(x["phu_luc"] == k for x in ds) for k in PHU_LUC})


if __name__ == "__main__":
    main(*sys.argv[1:3])

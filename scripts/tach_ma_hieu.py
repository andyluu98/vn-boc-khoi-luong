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
    pl, ket = None, {}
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
            continue  # trang mục lục
        trang = next((int(x) for x in dong[:2] if x.isdigit()), None)
        cho: list[dict] = []  # mã chờ đơn vị tính
        n = 0
        while n < len(dong):
            m = MA.match(dong[n])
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
    ds = [ket[k] for k in sorted(ket)]
    with open(dich, "w", encoding="utf-8", newline="\n") as f:
        f.write('{"van_ban": "Thông tư 38/2026/TT-BXD, phụ lục thay thế theo Công văn 9947/BXD-VPB ngày 29/6/2026", "muc": [\n' + ",\n".join(json.dumps(x, ensure_ascii=False) for x in ds) + "\n]}\n")
    print(len(ds), "mã;", sum(x["don_vi"] is not None for x in ds), "có đơn vị;", {k: sum(x["phu_luc"] == k for x in ds) for k in PHU_LUC})


if __name__ == "__main__":
    main(*sys.argv[1:3])

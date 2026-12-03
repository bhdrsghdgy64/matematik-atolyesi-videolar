"""Bölüm 003 — Paradoks (perşembe): 1/2 + 1/4 + 1/8 + … = 1 (kareyi doldurarak görsel gösterim).
Çalıştırınca aynı klasöre spec.json yazar ve bütün matematiği doğrular."""
import os, json
from fractions import Fraction as F

# --- Matematik ---------------------------------------------------------------
for n in range(1, 40):
    S = sum(F(1, 2 ** k) for k in range(1, n + 1))
    assert S == 1 - F(1, 2 ** n)                       # n terimden sonra kalan boşluk = 1/2^n
assert 1 - sum(F(1, 2 ** k) for k in range(1, 11)) == F(1, 1024)
a, r = F(1, 2), F(1, 2)
assert a / (1 - r) == 1                                # sonsuz geometrik toplam S = a/(1−r), |r| < 1

# --- Kare ve parçalar (diyagram koordinatı) ------------------------------------
OX, OY, S_ = 200, 40, 600
def rect(x0, y0, x1, y1): return [[OX + x0, OY + y0], [OX + x1, OY + y0], [OX + x1, OY + y1], [OX + x0, OY + y1]]
RECTS = [(0, 0, 300, 600), (300, 0, 600, 300), (300, 300, 450, 600), (450, 300, 600, 450),
         (450, 450, 525, 600), (525, 450, 600, 525), (525, 525, 562.5, 600), (562.5, 525, 600, 562.5)]
LABELS = ["1/2", "1/4", "1/8", "1/16", "1/32", "", "", ""]
SIZES = [72, 60, 44, 34, 24, 0, 0, 0]
COLS = ["cyan", "magenta", "yellow", "green", "cyan", "magenta", "yellow", "green"]
for k, (x0, y0, x1, y1) in enumerate(RECTS, start=1):
    assert F(int((x1 - x0) * 2), 2) * F(int((y1 - y0) * 2), 2) / (S_ * S_) == F(1, 2 ** k), k   # alan = 1/2^k
    assert 0 <= x0 < x1 <= S_ and 0 <= y0 < y1 <= S_
for i in range(len(RECTS)):                            # parçalar üst üste binmez
    for j in range(i + 1, len(RECTS)):
        A, B = RECTS[i], RECTS[j]
        assert A[2] <= B[0] or B[2] <= A[0] or A[3] <= B[1] or B[3] <= A[1], (i, j)

def pieces(times, dy=-40):
    out = []
    for (x0, y0, x1, y1), lab, sz, col, t0 in zip(RECTS, LABELS, SIZES, COLS, times):
        d = {"type": "piece", "pts": rect(x0, y0, x1, y1), "fill": col, "alpha": 0.45, "stroke": col, "width": 3,
             "from": {"x": 0, "y": dy}, "to": {"x": 0, "y": 0}, "t0": t0, "t1": t0 + 0.35, "show": t0, "hidden_before": True}
        if lab: d.update(label=lab, size=sz)
        out.append(d)
    return out

PTS = {"Q1": [OX, OY], "Q2": [OX + S_, OY], "Q3": [OX + S_, OY + S_], "Q4": [OX, OY + S_]}
SQUARE = {"type": "poly", "pts": ["Q1", "Q2", "Q3", "Q4"], "color": "white", "width": 5, "t0": 0.1, "t1": 0.6}
C = 500
def T(x, y, s, size, color="white", **k):
    d = {"type": "text", "at": [x, y], "text": s, "size": size, "color": color}; d.update(k); return d

spec = {
  "topic": "Sonsuz Toplam", "rule_count": 3, "format": "paradoks", "publish_date": "2026-12-03",
  "caption": "Sonsuz tane sayı topluyorsun ama sonuç sadece 1 🤯\n\n"
             "1/2 + 1/4 + 1/8 + 1/16 + … Bir kareyi önce yarıya, sonra kalanın yarısına… doldur: "
             "her adımda kalan boşluk yarıya iner ve sıfıra yaklaşır. Kare tamamen dolar → toplam = 1.\n"
             "AYT formülüyle de aynı: S = a ÷ (1 − r) = (1/2) ÷ (1/2) = 1 ✅\n\n"
             "Buna inanıyor musun? Yorumlara yaz! Kaydet, arkadaşına gönder 📌",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet",
               "#paradoks", "#sonsuzluk"],
  "cover_big": "SONSUZ = 1", "cover_sub": "sezgiye ters gerçek", "cover_pill": "TYT • AYT • KPSS",
  "scenes": [
    {"kind": "intro", "hook": "Bu imkânsız gibi ama doğru!", "big": "SONSUZ TOPLAM = 1", "accent": "1",
     "button": "1/2 + 1/4 + …", "sub": "TYT • AYT • KPSS", "hook_style": "imkansiz",
     "say": "Sonsuz sayı topla, sonuç tam bir!",
     "sub_text": "Sonsuz sayı topla, sonuç tam 1!"},
    {"kind": "rule", "rule_index": 1, "badge": "GÖRSEL", "title": "Alanı 1 olan kareyi doldur", "dur": 7.6, "anim_end": 4.8,
     "points": PTS, "items": [SQUARE] + pieces([0.8, 1.7, 2.5, 3.2, 3.8, 4.2, 4.5, 4.7]),
     "formula": [["1/2", "cyan"], [" + ", "white"], ["1/4", "magenta"], [" + ", "white"], ["1/8", "yellow"],
                 [" + ", "white"], ["1/16", "green"], [" + …", "white"]], "formula_size": 72,
     "note": "Her adımda kalan boşluğun yarısını doldur",
     "say": "Kareyi yarıya böl, sonra kalanın yarısını ekle, hep böyle devam et.",
     "sub_text": "Kareyi yarıya böl, sonra kalanın yarısını ekle, hep böyle devam et."},
    {"kind": "rule", "rule_index": 2, "badge": "NEDEN?", "title": "Geriye ne kalıyor?", "points": {},
     "items": [
       T(C, 90, "1 adım  →  kalan 1/2", 60, "white"),
       T(C, 190, "2 adım  →  kalan 1/4", 60, "white"),
       T(C, 290, "3 adım  →  kalan 1/8", 60, "white"),
       T(C, 390, "10 adım  →  kalan 1/1024", 60, "cyan"),
       T(C, 540, "Kalan  →  0", 100, "yellow")],
     "formula": [["Toplam = 1 − ", "white"], ["kalan", "yellow"], [" → ", "white"], ["1", "yellow"]], "formula_size": 80,
     "note": "Boşluk sıfıra yaklaşır, kare tamamen dolar",
     "say": "Kalan boşluk her adımda yarıya iner ve sıfıra yaklaşır.",
     "sub_text": "Kalan boşluk her adımda yarıya iner ve sıfıra yaklaşır."},
    {"kind": "rule", "rule_index": 3, "badge": "AYT FORMÜLÜ", "title": "Sonsuz geometrik toplam", "points": {},
     "items": [
       T(C, 110, "S = a ÷ (1 − r)", 84, "white"),
       T(C, 240, "a = 1/2  (ilk terim)", 56, "cyan"),
       T(C, 330, "r = 1/2  (ortak çarpan)", 56, "magenta"),
       T(C, 450, "S = (1/2) ÷ (1 − 1/2)", 64, "white"),
       T(C, 570, "= (1/2) ÷ (1/2) = 1", 76, "yellow")],
     "formula": [["1/2 + 1/4 + 1/8 + … = ", "white"], ["1", "yellow"]], "formula_size": 72,
     "note": "Sonsuz terim, sonlu sonuç!",
     "say": "Formülle de aynı: yarım bölü yarım, tam bir!",
     "sub_text": "Formülle de aynı: 1/2 ÷ 1/2 = 1!"},
    {"kind": "question", "badge": "SENCE?", "title": "Buna inanıyor musun?", "subtitle": "Sonsuz parça, tek bir kare",
     "countdown": False, "points": PTS,
     "items": [dict(SQUARE, t0=0.0, t1=0.3)] + pieces([0.2, 0.35, 0.5, 0.6, 0.7, 0.8, 0.85, 0.9], dy=0),
     "note": "Yorumlara yaz!",
     "say": "Sonsuz parça, ama toplam sadece bir. İnanıyor musun? Yorumlara yaz!",
     "sub_text": "Sonsuz parça, ama toplam sadece 1. İnanıyor musun? Yorumlara yaz!"},
    {"kind": "outro", "next": "5 saniyede çöz: Hız testi", "say": "Kaydet, arkadaşına gönder!"}]
}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı, matematik doğrulandı.")

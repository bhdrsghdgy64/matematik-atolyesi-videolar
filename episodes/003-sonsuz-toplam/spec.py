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
  "topic": "Sonsuz Toplam", "rule_count": 4, "format": "paradoks", "publish_date": "2026-12-03", "motion": True,
  "caption": "Sonsuz tane sayı toplarsan sonuç sonsuz olur… değil mi? 🤯\n\n"
             "Bir çikolata düşün: yarısını al, kalanın yarısını al, sonra yine kalanın yarısını… "
             "1/2 + 1/4 + 1/8 + 1/16 + … Her adımda kalan parça yarıya iner ve sıfıra yaklaşır; sonunda çikolatanın tamamı senin → toplam = 1.\n"
             "AYT formülüyle de aynı: S = a ÷ (1 − r) = (1/2) ÷ (1/2) = 1 ✅\n\n"
             "Buna inanıyor musun? Yorumlara yaz! Kaydet, arkadaşına gönder 📌",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet",
               "#paradoks", "#sonsuzluk"],
  "cover_big": "SONSUZ = 1", "cover_sub": "sezgiye ters gerçek", "cover_pill": "TYT • AYT • KPSS",
  "scenes": [
    {"kind": "intro", "hook": "Sence sonuç kaç?", "big": "SONSUZ TOPLAM", "accent": "SONSUZ",
     "button": "1/2 + 1/4 + …", "sub": "TYT • AYT • KPSS", "hook_style": "soru",
     "say": "Sonsuz tane sayı toplarsan, sonuç sonsuz olur... değil mi?",
     "sub_text": "Sonsuz tane sayı toplarsan, sonuç sonsuz olur... değil mi?"},
    {"kind": "rule", "rule_index": 1, "badge": "HAYIR!", "title": "Bir çikolata düşün", "dur": 7.4, "anim_end": 4.8,
     "points": PTS, "items": [SQUARE] + pieces([0.9, 1.8, 2.6, 3.2, 3.8, 4.2, 4.5, 4.7]),
     "formula": [["1/2", "cyan"], [" + ", "white"], ["1/4", "magenta"], [" + ", "white"], ["1/8", "yellow"],
                 [" + ", "white"], ["1/16", "green"], [" + …", "white"]], "formula_size": 72,
     "note": "Her seferinde kalanın yarısını al",
     "say": "Hayır! Bir çikolata düşün. Yarısını al, kalanın yarısını al, sonra yine...",
     "sub_text": "Hayır! Bir çikolata düşün. Yarısını al, kalanın yarısını al, sonra yine..."},
    {"kind": "rule", "rule_index": 2, "badge": "NE KALDI?", "title": "Geriye ne kalıyor?", "points": {},
     "items": [
       T(C, 90, "1 adım  →  kalan 1/2", 60, "white"),
       T(C, 190, "2 adım  →  kalan 1/4", 60, "white"),
       T(C, 290, "3 adım  →  kalan 1/8", 60, "white"),
       T(C, 390, "10 adım  →  kalan 1/1024", 60, "cyan"),
       T(C, 540, "Kalan  →  0", 100, "yellow")],
     "formula": [["Kalan parça → ", "white"], ["0", "yellow"]], "formula_size": 80,
     "note": "Hiç bitmez ama sıfıra yaklaşır",
     "say": "Kalan parça her seferinde yarıya iner. Sıfıra yaklaşır!",
     "sub_text": "Kalan parça her seferinde yarıya iner. Sıfıra yaklaşır!"},
    {"kind": "rule", "rule_index": 3, "badge": "SONUÇ", "title": "Peki sende ne birikti?", "points": PTS,
     "items": [dict(SQUARE, t0=0.0, t1=0.3)] + pieces([0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.7], dy=0),
     "anim_end": 2.4,
     "formula": [["1/2 + 1/4 + 1/8 + … = ", "white"], ["1", "yellow"]], "formula_size": 76,
     "note": "Çikolatanın TAMAMI senin!",
     "say": "Sonunda çikolatanın tamamı senin. Yani toplam tam bir!",
     "sub_text": "Sonunda çikolatanın tamamı senin. Yani toplam tam 1!"},
    {"kind": "rule", "rule_index": 4, "badge": "AYT FORMÜLÜ", "title": "Sonsuz geometrik toplam", "points": {},
     "items": [
       T(C, 110, "S = a ÷ (1 − r)", 84, "white"),
       T(C, 240, "a = 1/2  (ilk terim)", 56, "cyan"),
       T(C, 330, "r = 1/2  (ortak çarpan)", 56, "magenta"),
       T(C, 450, "S = (1/2) ÷ (1 − 1/2)", 64, "white"),
       T(C, 570, "= (1/2) ÷ (1/2) = 1", 76, "yellow")],
     "formula": [["S = ", "white"], ["1", "yellow"]], "formula_size": 90,
     "note": "Sınavda bu formülle 5 saniyede bulursun",
     "say": "A, ye, te formülü de aynısını söyler: yarım bölü yarım, bir!",
     "sub_text": "AYT formülü de aynısını söyler: 1/2 ÷ 1/2 = 1!"},
    {"kind": "question", "badge": "SENCE?", "title": "Buna inanıyor musun?", "subtitle": "Sonsuz parça, tek çikolata",
     "countdown": False, "points": {},
     "items": [
       T(C, 250, "∞ parça", 120, "white"),
       T(C, 420, "↓", 90, "gray"),
       T(C, 600, "= 1 çikolata", 120, "yellow")],
     "note": "Yorumlara yaz!",
     "say": "Sonsuz parça, tek çikolata. İnanıyor musun? Yorumlara yaz!",
     "sub_text": "Sonsuz parça, tek çikolata. İnanıyor musun? Yorumlara yaz!"},
    {"kind": "outro", "next": "5 saniyede çöz: Hız testi", "say": "Takip et, yarın beş saniyelik test var!",
     "sub_text": "Takip et, yarın 5 saniyelik test var!"}]
}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı, matematik doğrulandı.")

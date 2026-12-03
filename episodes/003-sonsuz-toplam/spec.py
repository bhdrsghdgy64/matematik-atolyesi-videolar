"""Bölüm 003 — Paradoks (perşembe): 1/2 + 1/4 + 1/8 + … = 1. HİKÂYE TARZI (engine/story.py).
Çalıştırınca spec.json yazar ve bütün matematiği doğrular."""
import os, json
from fractions import Fraction as F

# --- Matematik ---------------------------------------------------------------
for n in range(1, 40):
    assert sum(F(1, 2 ** k) for k in range(1, n + 1)) == 1 - F(1, 2 ** n)   # n parçadan sonra kalan = 1/2^n
a, r = F(1, 2), F(1, 2)
assert a / (1 - r) == 1                                                    # S = a / (1 − r)
PARTIAL = [1 - F(1, 2 ** n) for n in range(1, 11)]
assert PARTIAL[:3] == [F(1, 2), F(3, 4), F(7, 8)] and all(p < 1 for p in PARTIAL)   # %50, %75, %87,5 ; 1'i hiç geçmez
def pct(f):
    v = float(f) * 100; s = f"{v:.2f}".rstrip("0").rstrip(".") if v < 95 else f"{v:.1f}"
    return "%" + s.replace(".", ",")
LABELS = [pct(p) for p in PARTIAL]
assert LABELS[:4] == ["%50", "%75", "%87,5", "%93,75"], LABELS

# kare parçaları (birim kare içinde), alanları 1/2^k ve üst üste binmez
RECTS = [(0, 0, .5, 1), (.5, 0, 1, .5), (.5, .5, .75, 1), (.75, .5, 1, .75), (.75, .75, .875, 1), (.875, .75, 1, .875),
         (.875, .875, .9375, 1), (.9375, .875, 1, .9375)]
for k, (x0, y0, x1, y1) in enumerate(RECTS, 1):
    assert F(x1 - x0).limit_denominator(64) * F(y1 - y0).limit_denominator(64) == F(1, 2 ** k)
LAB = ["1/2", "1/4", "1/8", "1/16", "", "", "", ""]; LS = [96, 72, 52, 36, 0, 0, 0, 0]
CUES = [{"at": "yarısını", "n": 1}, {"at": "kalanın", "n": 1}, {"at": "yine"}, {"at": "hep"}, {"at": "devam"},
        {"at": "devam", "dt": 0.2}, {"at": "devam", "dt": 0.35}, {"at": "devam", "dt": 0.5}]

spec = {
  "style": "story", "theme": "light", "topic": "Sonsuz Toplam", "format": "paradoks", "publish_date": "2026-12-10",
  "yt_title": "Sonsuz tane sayıyı topla, sonuç 1 çıkıyor! 🤯 #shorts", "tt_title": "Sonsuz toplam = 1?!",
  "first_comment": "Sence de akıl almaz mı? 👇 Yorumlara yaz!",
  "caption": "Sonsuz tane sayıyı toplarsan sonuç ne olur? 🤯\n\n"
             "Bir çikolata düşün: önce yarısını ye, sonra kalanın yarısını, sonra yine kalanın yarısını… "
             "1/2 + 1/4 + 1/8 + 1/16 + … Toplam %50, %75, %87,5 diye büyür ama 1'i asla geçemez. "
             "Sonsuz parça, toplam tam 1.\n"
             "AYT formülü: S = a ÷ (1 − r) = (1/2) ÷ (1/2) = 1 ✅\n\n"
             "Sence de akıl almaz değil mi? Yorumlara yaz, takip etmeyi unutma 📌",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#paradoks", "#sonsuzluk"],
  "beats": [
    {"label": "BİR SORU", "text": "Sonsuz tane sayıyı toplarsan, sonuç ne olur? Sonsuz, değil mi?",
     "hl": ["sonsuz", "toplarsan"],
     "visual": {"type": "big", "seq": [{"text": "∞", "size": 360}, {"text": "?", "size": 360, "cue": {"at": "değil"}}]}},
    {"label": "BİR ÇİKOLATA", "title": "Tek bir kural",
     "text": "Bir çikolata düşün. Önce yarısını ye. Sonra kalanın yarısını. Sonra yine kalanın yarısını. Hep böyle devam et.",
     "hl": ["çikolata", "yarısını"],
     "visual": {"type": "square", "y": 520, "size": 620,
                "pieces": [{"rect": list(r), "label": l, "ls": s, "cue": c} for r, l, s, c in zip(RECTS, LAB, LS, CUES)]}},
    {"label": "TOPLAM", "title": "Yediğin parçalar",
     "text": "Yediğin parçalar: yarım, artı çeyrek, artı sekizde bir, artı on altıda bir... sonsuza kadar.",
     "sub": "Yediğin parçalar: 1/2, artı 1/4, artı 1/8, artı 1/16... sonsuza kadar.",
     "hl": ["sonsuza"],
     "visual": {"type": "lines", "y": 560, "gap": 125, "lines": [
        {"text": "1/2", "cue": {"at": "yarım"}}, {"text": "+ 1/4", "cue": {"at": "çeyrek"}},
        {"text": "+ 1/8", "cue": {"at": "sekizde"}}, {"text": "+ 1/16", "cue": {"at": "altıda"}},
        {"text": "+ …", "cue": {"at": "sonsuza"}, "color": "gold"}]}},
    {"label": "YOLCULUK", "title": "Toplam büyüyor",
     "text": "Toplam her adımda büyüyor: yüzde elli, yüzde yetmiş beş, yüzde seksen yedi buçuk... Ama bir çizgiyi asla geçemiyor.",
     "sub": "Toplam her adımda büyüyor: %50, %75, %87,5... Ama bir çizgiyi asla geçemiyor.",
     "hl": ["asla", "çizgiyi"],
     "visual": {"type": "graph", "values": [float(p) for p in PARTIAL], "labels": LABELS,
                "cues": [{"at": "elli"}, {"at": "yetmiş"}, {"at": "seksen"}], "step": 0.22,
                "line_cue": {"at": "çizgiyi"}, "line_label": "1"}},
    {"label": "SONUÇ", "text": "Çünkü yiyebileceğin en fazla şey, tek bir çikolata. Sonsuz parça, ama toplam tam olarak bir.",
     "hl": ["tek", "bir.", "olarak"],
     "visual": {"type": "big", "seq": [{"text": "∞", "size": 300, "color": "ink", "caption": "sonsuz parça"},
                                       {"text": "1", "size": 380, "cue": {"at": "toplam"}, "caption": "tek bir çikolata"}]}},
    {"label": "SINAVDA", "title": "AYT formülü",
     "text": "Sınavda bunun formülü bile var: ilk terim bölü, bir eksi oran. Yarım bölü yarım: bir.",
     "sub": "Sınavda bunun formülü bile var: ilk terim bölü, 1 eksi oran. 1/2 ÷ 1/2 = 1.",
     "hl": ["formülü"],
     "visual": {"type": "lines", "y": 640, "gap": 150, "lines": [
        {"text": "S = a ÷ (1 − r)", "cue": {"at": "formülü"}, "size": 88},
        {"text": "= (1/2) ÷ (1/2)", "cue": {"at": "yarım", "n": 1}, "size": 80},
        {"text": "= 1", "cue": {"at": "yarım", "n": 2, "dt": 0.25}, "size": 120, "color": "gold"}]}},
    {"label": "SENCE?", "text": "Sonsuz tane parçadan, tek bir bütün. Akıl almaz, değil mi? Yorumlara yaz, takip etmeyi unutma.",
     "hl": ["akıl", "almaz,", "yorumlara"],
     "visual": {"type": "end", "big": "∞ = 1", "line": "Sonsuz parça, tek bütün", "follow_cue": {"at": "takip"}}},
  ]
}
for b in spec["beats"]:
    if "sub" in b: assert len(b["sub"].split()) > 0
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı, matematik doğrulandı.", LABELS)

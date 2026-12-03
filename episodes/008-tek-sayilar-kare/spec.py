"""Bölüm 008 — Görsel ispat (salı): 1 + 3 + 5 + … + (2n−1) = n². Hikâye tarzı."""
import os, json
from fractions import Fraction as F
for n in range(1, 60): assert sum(2 * k - 1 for k in range(1, n + 1)) == n * n
assert sum(range(1, 20, 2)) == 100                 # soru: 1+3+…+19 = 100
N = 4; pieces = []; labels = ["1", "3", "5", "7"]
CUES = [{"at": "kare", "n": 1}, {"at": "üç"}, {"at": "beş"}, {"at": "yedi"}]
for k in range(1, N + 1):
    a, b = F(k - 1, N), F(k, N)
    rects = [(a, 0, b, b)] + ([(0, a, a, b)] if k > 1 else [])
    assert sum((r[2] - r[0]) * (r[3] - r[1]) for r in rects) == F(2 * k - 1, N * N)   # k. katman = 2k−1 küçük kare
    for j, r in enumerate(rects):
        pieces.append({"rect": [float(v) for v in r], "label": labels[k - 1] if j == 0 else "", "ls": 70, "cue": CUES[k - 1], "shade": k - 1})
spec = {
  "style": "story", "theme": "light", "topic": "Tek Sayılar ve Kareler", "format": "ispat", "publish_date": "2026-12-08",
  "caption": "1 + 3 + 5 + 7 = 16 = 4² 🤯 Tesadüf değil!\n\n"
             "Bir kare çiz, etrafına 3 kare ekle: 2×2. Sonra 5 kare: 3×3. Sonra 7 kare: 4×4. "
             "Ardışık tek sayıları topladıkça hep bir tam kare çıkar: 1 + 3 + 5 + … + (2n − 1) = n²\n\n"
             "Sıra sende: 1'den 19'a kadar tek sayıların toplamı kaç? Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz! 📌",
  "hashtags": ["#matematik", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#görselispat", "#sayılar"],
  "yt_title": "1+3+5+7 neden hep tam kare? Görsel ispat 🤯 #shorts", "tt_title": "Tek sayıların gizli sırrı",
  "first_comment": "Sen kaç buldun? Yaz bakalım 👇 Doğru bilenleri her akşam tebrik ediyoruz 🎯",
  "answer": {"value": 100, "accept": ["100", "yüz", "10²", "10^2"], "solution": "1'den 19'a 10 tek sayı var → 10² = 100"},
  "beats": [
    {"label": "BİR TOPLAM", "text": "Bir, artı üç, artı beş, artı yedi. Bu toplamın gizli bir sırrı var.",
     "sub": "1, artı 3, artı 5, artı 7. Bu toplamın gizli bir sırrı var.", "hl": ["gizli", "sırrı"],
     "visual": {"type": "big", "seq": [{"text": "1", "size": 300}, {"text": "1 + 3", "size": 220, "cue": {"at": "üç"}},
                                       {"text": "1 + 3 + 5", "size": 170, "cue": {"at": "beş"}},
                                       {"text": "1 + 3 + 5 + 7", "size": 130, "cue": {"at": "yedi"}}]}},
    {"label": "GÖRSEL İSPAT", "title": "Kare ekle",
     "text": "Bir kare çiz. Etrafına üç kare ekle. Sonra beş, sonra yedi.",
     "sub": "1 kare çiz. Etrafına 3 kare ekle. Sonra 5, sonra 7.", "hl": ["3", "5,", "7."],
     "visual": {"type": "square", "y": 520, "size": 640, "pieces": pieces}},
    {"label": "SIR", "text": "Her seferinde yine bir kare çıkıyor! Bir, dört, dokuz, on altı.",
     "sub": "Her seferinde yine bir kare çıkıyor! 1, 4, 9, 16.", "hl": ["kare"],
     "visual": {"type": "big", "seq": [{"text": "1", "size": 320, "cue": {"at": "bir", "n": 2}, "caption": "1 × 1"},
                                       {"text": "4", "size": 320, "cue": {"at": "dört"}, "caption": "2 × 2"},
                                       {"text": "9", "size": 320, "cue": {"at": "dokuz"}, "caption": "3 × 3"},
                                       {"text": "16", "size": 320, "cue": {"at": "on"}, "caption": "4 × 4"}]}},
    {"label": "KURAL", "title": "Genel hali",
     "text": "Yani ardışık tek sayıları topladıkça, hep bir tam kare elde edersin.",
     "hl": ["tam", "kare"],
     "visual": {"type": "lines", "y": 700, "gap": 200, "lines": [
        {"text": "1 + 3 + 5 + … + (2n − 1)", "cue": {"at": "ardışık"}, "size": 70},
        {"text": "= n²", "cue": {"at": "tam"}, "size": 170, "color": "gold"}]}},
    {"label": "SIRA SENDE", "text": "Şimdi sıra sende: birden on dokuza kadar tek sayıların toplamı kaç? Cevabını yorumlara yaz.",
     "sub": "Şimdi sıra sende: 1'den 19'a kadar tek sayıların toplamı kaç? Cevabını yorumlara yaz.", "hl": ["kaç?", "yorumlara"],
     "visual": {"type": "lines", "y": 700, "gap": 210, "lines": [
        {"text": "1 + 3 + 5 + … + 19", "cue": {"at": "birden"}, "size": 96},
        {"text": "= ?", "cue": {"at": "kaç"}, "size": 170, "color": "gold"}]}},
    {"label": "KAYDET", "text": "Kaydet, arkadaşına gönder. Takip etmeyi unutma.", "hl": ["kaydet,"],
     "visual": {"type": "end", "big": "n²", "size": 300, "line": "tek sayıların sırrı", "follow_cue": {"at": "takip"}}},
  ]}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1); print("ok 008")

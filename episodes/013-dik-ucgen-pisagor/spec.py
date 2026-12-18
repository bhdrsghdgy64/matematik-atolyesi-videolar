"""Bölüm 013 — Kural: Dik Üçgen ve Pisagor (5 kural + mini soru). Hikâye tarzı. Geometri kodla doğrulanır."""
import os, sys, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine"))
from geo import foot, dist, midpoint

S = 140.0                                         # 1 birim = 140 px → 3-4-5 üçgeni
A, B, C = (240.0, 1160.0), (240.0, 1160.0 - 3 * S), (240.0 + 4 * S, 1160.0)
H = foot(A, B, C)                                 # A'dan hipotenüse dikme ayağı
AB, AC, BC, AH, BH, HC = dist(A, B), dist(A, C), dist(B, C), dist(A, H), dist(B, H), dist(H, C)
e = 1e-9
# Kural 1 — Pisagor, dik açı A'da
assert abs((B[0] - A[0]) * (C[0] - A[0]) + (B[1] - A[1]) * (C[1] - A[1])) < e
assert abs(AB ** 2 + AC ** 2 - BC ** 2) < 1e-6 and abs(BC / S - 5) < e
# Kural 2 — Pisagor üçlüleri ve katları
for a, b, c in ((3, 4, 5), (5, 12, 13), (8, 15, 17), (6, 8, 10), (15, 20, 25)):
    assert a * a + b * b == c * c
# Kural 3 — yükseklik: AH² = BH · HC ; H, BC üzerinde
assert abs(BH + HC - BC) < 1e-6 and abs(AH ** 2 - BH * HC) < 1e-6
# Kural 4 — dik kenar: AB² = BH · BC, AC² = HC · BC
assert abs(AB ** 2 - BH * BC) < 1e-6 and abs(AC ** 2 - HC * BC) < 1e-6
# Kural 5 — alan iki yoldan: AB · AC = BC · AH
assert abs(AB * AC - BC * AH) < 1e-6
# Mini soru: dik kenarlar 15 ve 20 → hipotenüs 25, yükseklik 15·20/25 = 12 (kontrol: 9 · 16 = 144 = 12²)
hip = math.isqrt(15 ** 2 + 20 ** 2); assert hip * hip == 15 ** 2 + 20 ** 2 == 625
h = 15 * 20 / hip; assert h == 12
assert (15 ** 2 / hip) * (20 ** 2 / hip) == h ** 2 and 15 ** 2 / hip + 20 ** 2 / hip == hip
# çizilen şekil sorudakiyle aynı oranda (15:20:25 = 3:4:5)
assert abs(AB / AC - 15 / 20) < e and abs(BC / AB - 25 / 15) < e

L = lambda p: [round(p[0], 1), round(p[1], 1)]
PTS = {k: L(v) for k, v in dict(
    A=A, B=B, C=C, H=H, f=(540, 560),
    r1=(A[0], A[1] - 40), r2=(A[0] + 40, A[1] - 40), r3=(A[0] + 40, A[1]),
    mAB=midpoint(A, B), mAC=midpoint(A, C), mBC=midpoint(B, C), mBH=midpoint(B, H), mHC=midpoint(H, C), mAH=midpoint(A, H)).items()}
TRI = [{"type": "poly", "pts": ["A", "B", "C"]},
       {"type": "seg", "from": "r1", "to": "r2", "w": 3}, {"type": "seg", "from": "r2", "to": "r3", "w": 3},
       {"type": "label", "at": "A", "text": "A", "off": [-40, 36], "color": "dim"},
       {"type": "label", "at": "B", "text": "B", "off": [-40, -20], "color": "dim"},
       {"type": "label", "at": "C", "text": "C", "off": [40, 36], "color": "dim"}]
ALT = [{"type": "dot", "at": "H", "r": 9},
       {"type": "label", "at": "H", "text": "H", "off": [34, -34], "color": "dim"}]

spec = {
  "style": "story", "theme": "light", "topic": "Dik Üçgen ve Pisagor", "format": "kural", "publish_date": "2026-12-18",
  "hook_style": "tuzak",
  "caption": "Dik üçgen sorusu mu? Bu 5 kuralı kaydet 📌\n\n"
             "• Pisagor: dik kenarların kareleri toplamı = hipotenüsün karesi\n"
             "• Ezberle: 3-4-5, 5-12-13, 8-15-17 (ve katları: 6-8-10, 9-12-15…)\n"
             "• Dik köşeden yükseklik: AH² = BH · HC\n"
             "• Dik kenar: AB² = BH · BC, AC² = HC · BC\n"
             "• Alan iki yoldan: AB · AC = BC · AH\n\n"
             "Sıra sende: dik kenarlar 15 ve 20 ise hipotenüse ait yükseklik kaç? "
             "Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz!",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#pisagor", "#diküçgen"],
  "yt_title": "Dik üçgen ve Pisagor: sınavda kaçırmaman gereken 5 kural 📐 #shorts",
  "tt_title": "Dik üçgende 5 altın kural",
  "first_comment": "Yükseklik kaç çıktı? 👇 Doğru bilenleri her akşam tebrik ediyoruz 🎯",
  "next": "Özel Dik Üçgenler (30-60-90, 45-45-90)",
  "answer": {"value": 12, "accept": ["12", "on iki", "oniki", "h=12", "h = 12", "AH=12", "AH = 12"],
             "solution": "Hipotenüs = 25 (3-4-5'in 5 katı). Alan iki yoldan: 15 · 20 = 25 · h → h = 12"},
  "beats": [
    {"label": "DİK ÜÇGEN", "title": "Tuzak",
     "text": "Kenarlar üç ve dört. Hipotenüs yedi mi? Hayır, beş!",
     "sub": "Kenarlar 3 ve 4. Hipotenüs 7 mi? Hayır, 5!", "hl": ["7", "5!"],
     "visual": {"type": "geo", "pts": PTS, "items": TRI + [
        {"type": "label", "at": "mAB", "text": "3", "off": [-50, 0], "size": 64, "cue": {"at": "üç"}},
        {"type": "label", "at": "mAC", "text": "4", "off": [0, 70], "size": 64, "cue": {"at": "dört"}},
        {"type": "label", "at": "f", "text": "7 ?", "size": 110, "color": "dim", "cue": {"at": "yedi"}},
        {"type": "seg", "from": "B", "to": "C", "color": "gold", "w": 8, "cue": {"at": "hayır"}},
        {"type": "label", "at": "mBC", "text": "5", "off": [50, -50], "size": 90, "color": "gold", "cue": {"at": "beş"}}]}},
    {"label": "KURAL 1", "title": "Pisagor",
     "text": "Kural bir: dik kenarların kareleri toplamı, hipotenüsün karesine eşittir.",
     "sub": "Kural 1: dik kenarların kareleri toplamı, hipotenüsün karesine eşittir.", "hl": ["kareleri", "hipotenüsün"],
     "visual": {"type": "lines", "y": 640, "gap": 200, "lines": [
        {"text": "AB² + AC² = BC²", "cue": {"at": "kareleri"}, "size": 100, "color": "gold"},
        {"text": "3² + 4² = 5²", "cue": {"at": "hipotenüsün"}, "size": 90},
        {"text": "9 + 16 = 25", "cue": {"at": "eşittir"}, "size": 90}]}},
    {"label": "KURAL 2", "title": "Ezberle",
     "text": "Kural iki: üç dört beş, beş on iki on üç, sekiz on beş on yedi ve katları.",
     "sub": "Kural 2: 3-4-5, 5-12-13, 8-15-17 ve katları.", "hl": ["katları."],
     "visual": {"type": "lines", "y": 600, "gap": 190, "lines": [
        {"text": "3 – 4 – 5", "cue": {"at": "dört"}, "size": 110, "color": "gold"},
        {"text": "5 – 12 – 13", "cue": {"at": "on", "n": 1}, "size": 110, "color": "gold"},
        {"text": "8 – 15 – 17", "cue": {"at": "sekiz"}, "size": 110, "color": "gold"},
        {"text": "6 – 8 – 10   9 – 12 – 15", "cue": {"at": "katları"}, "size": 64}]}},
    {"label": "KURAL 3", "title": "Yükseklik",
     "text": "Kural üç: dik köşeden yükseklik in. Yüksekliğin karesi, parçaların çarpımıdır.",
     "sub": "Kural 3: dik köşeden yükseklik in. AH² = BH · HC", "hl": ["AH²"],
     "visual": {"type": "geo", "pts": PTS, "items": TRI + ALT + [
        {"type": "seg", "from": "A", "to": "H", "color": "gold", "w": 6, "cue": {"at": "yükseklik"}},
        {"type": "label", "at": "mAH", "text": "h", "off": [-30, -24], "size": 60, "color": "gold", "cue": {"at": "yüksekliğin"}},
        {"type": "label", "at": "mBH", "text": "p", "off": [40, -44], "size": 60, "cue": {"at": "parçaların"}},
        {"type": "label", "at": "mHC", "text": "k", "off": [40, -44], "size": 60, "cue": {"at": "parçaların"}},
        {"type": "label", "at": "f", "text": "h² = p · k", "size": 100, "color": "gold", "cue": {"at": "çarpımıdır"}}]}},
    {"label": "KURAL 4", "title": "Dik kenar",
     "text": "Kural dört: dik kenarın karesi, kendi parçası çarpı hipotenüstür.",
     "sub": "Kural 4: AB² = BH · BC, kendi parçası çarpı hipotenüs.", "hl": ["AB²"],
     "visual": {"type": "geo", "pts": PTS, "items": [dict(t, color="dim") for t in TRI] + ALT + [
        {"type": "seg", "from": "A", "to": "H", "w": 3, "dash": True},
        {"type": "seg", "from": "A", "to": "B", "color": "gold", "w": 8, "cue": {"at": "kenarın"}},
        {"type": "seg", "from": "B", "to": "H", "color": "gold", "w": 8, "cue": {"at": "parçası"}},
        {"type": "seg", "from": "B", "to": "C", "color": "ink", "w": 4, "cue": {"at": "hipotenüstür"}},
        {"type": "label", "at": "f", "text": "AB² = BH · BC", "size": 96, "color": "gold", "cue": {"at": "hipotenüstür"}}]}},
    {"label": "KURAL 5", "title": "Alan iki yoldan",
     "text": "Kural beş: dik kenarların çarpımı, hipotenüs çarpı yüksekliğe eşittir.",
     "sub": "Kural 5: AB · AC = BC · AH, hipotenüs çarpı yükseklik.", "hl": ["AB", "AH,"],
     "visual": {"type": "geo", "pts": PTS, "items": TRI + ALT + [
        {"type": "seg", "from": "A", "to": "B", "color": "gold", "w": 7, "cue": {"at": "dik"}},
        {"type": "seg", "from": "A", "to": "C", "color": "gold", "w": 7, "cue": {"at": "kenarların"}},
        {"type": "seg", "from": "B", "to": "C", "color": "ink", "w": 7, "cue": {"at": "hipotenüs"}},
        {"type": "seg", "from": "A", "to": "H", "color": "ink", "w": 7, "cue": {"at": "yüksekliğe"}},
        {"type": "label", "at": "f", "text": "AB · AC = BC · AH", "size": 90, "color": "gold", "cue": {"at": "eşittir"}}]}},
    {"label": "SIRA SENDE",
     "text": "Sıra sende! Dik kenarlar on beş ve yirmi. Yükseklik kaç? Yorumlara yaz!",
     "sub": "Sıra sende! Dik kenarlar 15 ve 20. Yükseklik kaç? Yorumlara yaz!", "hl": ["kaç?", "yorumlara"],
     "visual": {"type": "geo", "pts": PTS, "items": TRI + ALT + [
        {"type": "label", "at": "mAB", "text": "15", "off": [-60, 0], "size": 70, "color": "gold", "cue": {"at": "on"}},
        {"type": "label", "at": "mAC", "text": "20", "off": [0, 76], "size": 70, "color": "gold", "cue": {"at": "yirmi"}},
        {"type": "seg", "from": "A", "to": "H", "color": "gold", "w": 6, "dash": True, "cue": {"at": "yükseklik"}},
        {"type": "label", "at": "f", "text": "AH = ?", "size": 130, "color": "gold", "cue": {"at": "kaç"}}]}},
    {"label": "KAYDET", "text": "Kaydet, sınavdan önce bak. Takip etmeyi unutma.", "hl": ["kaydet,"],
     "visual": {"type": "end", "big": "a² + b² = c²", "size": 150, "line": "sıradaki: özel dik üçgenler", "follow_cue": {"at": "takip"}}},
  ]}
json.dump(spec, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "spec.json"), "w"), ensure_ascii=False, indent=1); print("ok 013")

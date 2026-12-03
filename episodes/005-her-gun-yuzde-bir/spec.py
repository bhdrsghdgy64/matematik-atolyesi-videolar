"""Bölüm 005 — Günlük hayat (cumartesi): her gün %1 daha iyi → 1,01^365 ≈ 37,8. Hikâye tarzı."""
import os, json
G = 1.01 ** 365; Lw = 0.99 ** 365; G2 = 1.02 ** 365
assert round(G, 1) == 37.8 and round(Lw * 100, 1) == 2.6 and Lw < 0.03 and round(G2) == 1377
assert round(1.01 ** 182) == 6                              # 6 ayda ~6 kat
DAYS = [0] + [round(30.4 * m) for m in range(1, 12)] + [365]
VALS = [1.01 ** d / 40 for d in DAYS]
LAB = ["×" + f"{1.01 ** d:.1f}".replace(".", ",") for d in DAYS]
assert DAYS[6] == 182 and LAB[-1] == "×37,8"
spec = {
  "style": "story", "theme": "light", "topic": "Her Gün %1", "format": "gunluk", "publish_date": "2026-12-05",
  "caption": "Her gün sadece %1 daha iyi olsan, bir yıl sonra ne olur? 📈\n\n"
             "%1 artış = her gün 1,01 ile çarpmak. 365 gün üst üste: 1,01^365 ≈ 37,8 kat! "
             "Tersi de doğru: her gün %1 kötüleşirsen 0,99^365 ≈ 0,026 → elinde %3 bile kalmaz.\n"
             "Sınavda buna üstel büyüme denir: a · rⁿ\n\n"
             "Peki her gün %2 daha iyi olsan kaç kat olur? Tahminini yorumlara yaz, doğru bilenleri tebrik edeceğiz! 📌",
  "hashtags": ["#matematik", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#motivasyon", "#üstelbüyüme"],
  "yt_title": "Her gün %1 daha iyi olursan 1 yılda ne olur? 🤯 #shorts", "tt_title": "Her gün %1 = yılda 37 kat!",
  "first_comment": "Sence her gün %2 daha iyi olsan kaç kat olur? 👇 Doğru bilenleri her akşam tebrik ediyoruz 🎯",
  "answer": {"value": 1377, "accept": ["1377", "1378", "1377,4", "1.377", "1377 kat", "yaklaşık 1377"],
             "solution": "1,02^365 ≈ 1377,4 → yaklaşık 1377 kat"},
  "beats": [
    {"label": "BİR SORU", "text": "Her gün sadece yüzde bir daha iyi olsan, bir yıl sonra ne olur?",
     "sub": "Her gün sadece %1 daha iyi olsan, bir yıl sonra ne olur?", "hl": ["%1", "yıl"],
     "visual": {"type": "big", "seq": [{"text": "%1", "size": 320, "caption": "her gün"},
                                       {"text": "365", "size": 300, "color": "ink", "cue": {"at": "yıl"}, "caption": "gün"}]}},
    {"label": "HESAP", "title": "Her gün çarp",
     "text": "Yüzde bir artış, her gün bir virgül sıfır birle çarpmak demek. Üç yüz altmış beş gün üst üste.",
     "sub": "%1 artış, her gün 1,01 ile çarpmak demek. 365 gün üst üste.", "hl": ["1,01", "365"],
     "visual": {"type": "lines", "y": 620, "gap": 150, "lines": [
        {"text": "× 1,01", "cue": {"at": "çarpmak"}, "size": 110},
        {"text": "1,01 × 1,01 × … × 1,01", "cue": {"at": "üç"}, "size": 64},
        {"text": "= 1,01 ^ 365", "cue": {"at": "üst"}, "size": 96, "color": "gold"}]}},
    {"label": "SONUÇ", "text": "Sonuç: tam otuz yedi virgül sekiz kat! Bugünkü halinin otuz yedi katı.",
     "sub": "Sonuç: tam 37,8 kat! Bugünkü halinin 37 katı.", "hl": ["37,8", "kat!"],
     "visual": {"type": "big", "seq": [{"text": "×37,8", "size": 250, "cue": {"at": "otuz"}, "caption": "bir yılda"}]}},
    {"label": "GRAFİK", "title": "Önce yavaş, sonra hızlı",
     "text": "Başta neredeyse fark yok. Ama altı ayda altı kat, yıl sonunda otuz yedi kat.",
     "sub": "Başta neredeyse fark yok. Ama 6 ayda 6 kat, yıl sonunda 37 kat.", "hl": ["6", "37"],
     "visual": {"type": "graph", "values": VALS, "labels": LAB, "step": 0.25,
                "cues": [None] * 6 + [{"at": "altı"}] + [None] * 5 + [{"at": "otuz"}],
                "line_cue": {"at": "yıl"}, "line_value": VALS[-1], "line_label": "",
                "xlabels": list(range(13)), "xlabel_title": "AY"}},
    {"label": "TERSİ", "text": "Tersi de doğru: her gün yüzde bir kötüleşirsen, yıl sonunda elinde yüzde üç bile kalmaz.",
     "sub": "Tersi de doğru: her gün %1 kötüleşirsen, yıl sonunda elinde %3 bile kalmaz.", "hl": ["kötüleşirsen,", "%3"],
     "visual": {"type": "big", "seq": [{"text": "0,99 ^ 365", "size": 150, "color": "ink"},
                                       {"text": "%2,6", "size": 280, "cue": {"at": "elinde"}, "caption": "geriye kalan"}]}},
    {"label": "SINAVDA", "title": "Üstel büyüme",
     "text": "Sınavda buna üstel büyüme denir: aynı oranla tekrar tekrar çarpmak.",
     "hl": ["üstel"],
     "visual": {"type": "lines", "y": 680, "gap": 170, "lines": [
        {"text": "a · r ^ n", "cue": {"at": "üstel"}, "size": 130, "color": "gold"},
        {"text": "r = 1,01   n = 365", "cue": {"at": "tekrar"}, "size": 64}]}},
    {"label": "SIRA SENDE", "text": "Peki her gün yüzde iki daha iyi olsan, kaç kat olur? Tahminini yorumlara yaz, takip etmeyi unutma.",
     "sub": "Peki her gün %2 daha iyi olsan, kaç kat olur? Tahminini yorumlara yaz, takip etmeyi unutma.", "hl": ["%2", "yorumlara"],
     "visual": {"type": "end", "big": "1,02 ^ 365", "size": 150, "line": "Kaç kat olur?", "follow_cue": {"at": "takip"}}},
  ]}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1); print("ok 005")

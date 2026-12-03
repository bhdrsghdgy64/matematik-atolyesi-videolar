"""Özel bölüm — Günlük hayat matematiği: Hamamböceği senin boyunda olsaydı ne kadar hızlı koşardı?
Varsayımlar (yuvarlak): böcek boyu 3 cm, en yüksek hız 1,5 m/sn (Amerikan hamamböceği), insan boyu 1,7 m."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../engine"))

BOY_CM, HIZ_MS, INSAN_M = 3, 1.5, 1.7
KAT = HIZ_MS * 100 / BOY_CM
assert abs(KAT - 50) < 1e-9                              # saniyede 50 boy
SEN_MS = INSAN_M * KAT
assert abs(SEN_MS - 85) < 1e-9                           # 85 m/sn
SEN_KMSA = SEN_MS * 3.6
assert abs(SEN_KMSA - 306) < 1e-9                        # 306 km/sa
BOLT = 44.7                                              # Usain Bolt en yüksek hız ≈ 44,7 km/sa
assert round(BOLT) == 45 and round(SEN_KMSA / 45) == 7   # ≈ 7 katı
ANS = 1.6 * KAT * 3.6
assert abs(ANS - 288) < 1e-9                             # soru: 1,6 m → 288 km/sa

C = 500
def T(x, y, s, size, color="white", **k):
    d = {"type": "text", "at": [x, y], "text": s, "size": size, "color": color}; d.update(k); return d

# cetvel: 1,5 m = 840 px
X0, X1, RY = 80, 920, 470
ppm = (X1 - X0) / 1.5
ruler = [{"type": "seg", "from": [X0, RY], "to": [X1, RY], "color": "white", "width": 6, "step": 0}]
for i in range(7):
    xx = X0 + i * 0.25 * ppm; big = i % 2 == 0
    ruler.append({"type": "seg", "from": [xx, RY], "to": [xx, RY + (40 if big else 22)], "color": "white", "width": 4, "step": 0})
for v, lab in ((0, "0"), (0.5, "0,5 m"), (1.0, "1 m"), (1.5, "1,5 m")):
    ruler.append(T(X0 + v * ppm, RY + 95, lab, 40, "gray", step=0))

# çöp adam (1,7 m)
PX, HEAD, FOOT = 260, 110, 640
person = [
  {"type": "circle", "center": [PX, HEAD + 45], "r": 45, "color": "cyan", "width": 6, "step": 0},
  {"type": "seg", "from": [PX, HEAD + 90], "to": [PX, 440], "color": "cyan", "width": 7, "step": 0},
  {"type": "seg", "from": [PX, 270], "to": [PX - 85, 380], "color": "cyan", "width": 7, "step": 0},
  {"type": "seg", "from": [PX, 270], "to": [PX + 85, 380], "color": "cyan", "width": 7, "step": 0},
  {"type": "seg", "from": [PX, 440], "to": [PX - 70, FOOT], "color": "cyan", "width": 7, "step": 0},
  {"type": "seg", "from": [PX, 440], "to": [PX + 70, FOOT], "color": "cyan", "width": 7, "step": 0},
  {"type": "seg", "from": [100, HEAD], "to": [100, FOOT], "color": "gray", "width": 4, "step": 1},
  {"type": "seg", "from": [80, HEAD], "to": [120, HEAD], "color": "gray", "width": 4, "step": 1},
  {"type": "seg", "from": [80, FOOT], "to": [120, FOOT], "color": "gray", "width": 4, "step": 1},
  T(100, HEAD - 25, "1,7 m", 44, "gray", step=1),
]

SC = 600 / 310  # km/sa → px
BX = 120
spec = {
  "topic": "Hamamböceği Hızı", "rule_count": 4, "format": "gunluk", "publish_date": "2026-12-03",
  "caption": "Hamamböceği senin boyunda olsaydı ne kadar hızlı koşardı? 🪳💨\n\n"
             "1️⃣ Saniyede yaklaşık 1,5 m koşar\n2️⃣ Boyu ~3 cm → 150 ÷ 3 = her saniye kendi boyunun 50 katı\n"
             "3️⃣ 1,7 m boyunda olsaydı: 1,7 × 50 = 85 m/sn\n4️⃣ × 3,6 → saatte 306 km! Usain Bolt'un ~7 katı, hızlı trenden hızlı 🚄\n"
             "(Varsayımlar yuvarlak: boy 3 cm, hız 1,5 m/sn)\n\n"
             "Sıra sende: boyun 1,6 m olsaydı saatte kaç km koşardın? Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz!",
  "hashtags": ["#matematik", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#hamamböceği", "#oranorantı"],
  "answer": {"value": 288, "accept": ["288", "288 km", "288 km/sa", "288km"], "solution": "1,6 × 50 = 80 m/sn; 80 × 3,6 = 288 km/sa"},
  "scenes": [
    {"kind": "intro", "hook": "Senin boyunda olsaydı?", "big": "HAMAMBÖCEĞİ HIZI", "accent": "HIZI", "button": "KAÇ KM/SA?",
     "sub": "Oran-Orantı • TYT • LGS", "hook_style": "soru",
     "roach": [[-250, 1480, 1350, 1080, 0.0, 0.8, 280], [1300, 1420, -220, 1500, 1.6, 2.3, 170]],
     "say": "Hamamböceği senin boyunda olsaydı ne kadar hızlı koşardı?",
     "sub_text": "Hamamböceği senin boyunda olsaydı ne kadar hızlı koşardı?"},
    {"kind": "rule", "rule_index": 1, "badge": "ADIM 1", "title": "1 saniyede 1,5 metre", "points": {},
     "items": ruler + [
       {"type": "roach", "from": [X0 - 40, RY - 90], "to": [X1, RY - 90], "size": 110, "t0": 0.9, "t1": 1.9},
       T(C, 200, "1 saniye!", 60, "magenta", show=1.9)],
     "formula": [["1,5 m", "yellow"], [" / saniye", "white"]], "formula_size": 90,
     "note": "Varsayım: iri bir hamamböceği",
     "say": "Bir hamamböceği saniyede bir buçuk metre koşabilir.",
     "sub_text": "Bir hamamböceği saniyede 1,5 metre koşabilir."},
    {"kind": "rule", "rule_index": 2, "badge": "ADIM 2", "title": "Kendi boyunun kaç katı?", "points": {},
     "items": [
       {"type": "roach", "at": [C, 190], "angle": 0, "size": 330},
       {"type": "seg", "from": [C - 150, 380], "to": [C + 150, 380], "color": "gray", "width": 4},
       T(C, 445, "boy ≈ 3 cm", 48, "gray", step=1),
       T(C, 600, "150 cm ÷ 3 cm = 50", 72, "yellow")],
     "formula": [["Her saniye ", "white"], ["50", "yellow"], [" boy!", "white"]], "formula_size": 90,
     "note": "1,5 m = 150 cm",
     "say": "Boyu üç santim. Yani her saniye kendi boyunun elli katı!",
     "sub_text": "Boyu 3 cm. Yani her saniye kendi boyunun 50 katı!"},
    {"kind": "rule", "rule_index": 3, "badge": "ADIM 3", "title": "Senin boyunda olsaydı?", "points": {},
     "items": person + [
       T(700, 260, "1,7 m × 50", 66, "white", step=2),
       T(700, 400, "= 85 m", 100, "yellow", step=3),
       T(700, 480, "her saniye!", 46, "gray", step=3)],
     "formula": [["85 m", "yellow"], [" / saniye", "white"]], "formula_size": 90,
     "note": "Aynı oranla koştuğunu düşün",
     "say": "Boyun bir yetmiş olsaydı: saniyede seksen beş metre!",
     "sub_text": "Boyun 1,70 olsaydı: saniyede 85 metre!"},
    {"kind": "rule", "rule_index": 4, "badge": "ADIM 4", "title": "km/sa'ye çevir: × 3,6", "points": {},
     "items": [
       T(C, 90, "85 × 3,6 = 306 km/sa", 70, "white"),
       T(C, 250, "Usain Bolt ≈ 45 km/sa", 42, "gray", step=1),
       {"type": "seg", "from": [BX, 300], "to": [BX + 45 * SC, 300], "color": "cyan", "width": 30, "step": 1},
       T(C, 400, "Hızlı tren ≈ 300 km/sa", 42, "gray", step=2),
       {"type": "seg", "from": [BX, 450], "to": [BX + 300 * SC, 450], "color": "green", "width": 30, "step": 2},
       T(C, 550, "Böcek-sen ≈ 306 km/sa", 46, "yellow", step=3),
       {"type": "seg", "from": [BX, 600], "to": [BX + 306 * SC, 600], "color": "yellow", "width": 30, "step": 3},
       {"type": "roach", "from": [BX, 600], "to": [BX + 306 * SC + 40, 600], "size": 90, "step": 3, "linear": False}],
     "formula": [["Saatte ", "white"], ["306 km", "yellow"], ["!", "white"]], "formula_size": 96,
     "note": "Usain Bolt'un yaklaşık 7 katı!",
     "say": "Üç virgül altıyla çarp: saatte üç yüz altı kilometre!",
     "sub_text": "3,6 ile çarp: saatte 306 kilometre!"},
    {"kind": "question", "badge": "SEN HESAPLA", "title": "Boyun 1,6 m olsaydı?", "subtitle": "Saatte kaç km koşardın?",
     "countdown": False, "points": {},
     "items": [
       {"type": "roach", "at": [C, 330], "angle": -90, "size": 230},
       T(C, 560, "1,6 m × 50 × 3,6 = ?", 72, "yellow")],
     "note": "Cevabını yorumlara yaz!",
     "say": "Boyun bir altmış olsaydı, saatte kaç kilometre? Yorumlara yaz!",
     "sub_text": "Boyun 1,60 olsaydı, saatte kaç kilometre? Yorumlara yaz!"},
    {"kind": "outro", "next": "Günlük hayat matematiği", "say": "Kaydet, arkadaşına gönder!"}]
}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı, matematik doğrulandı.")

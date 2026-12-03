"""Bölüm 003 — Paradoks (perşembe): Dünyanın etrafına sarılı ipi 1 m uzatınca ip ~16 cm yükselir.
Çalıştırınca aynı klasöre spec.json yazar ve bütün matematiği doğrular."""
import sys, os, json, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../engine"))

# --- Matematik ---------------------------------------------------------------
# İp yarıçapı R olan çembere sıkıca sarılı: uzunluk 2πR. 1 m uzatılıp her yerden eşit h kadar kaldırılıyor:
# 2π(R + h) = 2πR + 1  →  h = 1 / (2π)  (R'den bağımsız)
def gap(R, extra=1.0):
    """Yarıçapı R (m) olan çembere sarılı ip 'extra' m uzatılınca oluşan eşit boşluk (m)."""
    return (2 * math.pi * R + extra) / (2 * math.pi) - R

H = 1 / (2 * math.pi)
assert abs(H - 0.159155) < 1e-6 and round(H * 100) == 16          # ≈ 15,9 cm ≈ 16 cm
R_DUNYA = 6_378_137.0                                              # ekvator yarıçapı (m)
assert abs(2 * math.pi * R_DUNYA / 1000 - 40_075) < 1              # ekvator çevresi ≈ 40 075 km ≈ 40 000 km
R_TOP = 0.11                                                       # futbol topu yarıçapı ≈ 11 cm
for R in (R_TOP, 1.0, 1000.0, R_DUNYA):
    assert abs(gap(R) - H) < 1e-6, R                               # yarıçap ne olursa olsun aynı boşluk
assert H * 100 > 12.2                                              # 12,2 cm'lik kola kutusu/yumruk sığar (yumruk ~10 cm)
# Rule 2 cebiri: 2π(R+h) − 2πR = 2πh
for R in (1.0, 7.0, R_DUNYA):
    assert abs((2 * math.pi * (R + H) - 2 * math.pi * R) - 2 * math.pi * H) < 1e-6
    assert abs(2 * math.pi * H - 1) < 1e-12

C = 500  # diyagram alanının yatay ortası (genişlik 1000)


def T(x, y, s, size, color="white", **k):
    d = {"type": "text", "at": [x, y], "text": s, "size": size, "color": color}; d.update(k); return d


O = [C, 360]; R1, R2 = 250, 300   # çizim abartılı (ölçekli değil)
O1, O2 = [250, 330], [690, 330]
spec = {
  "topic": "Dünyaya İp Sarmak", "rule_count": 3, "format": "paradoks", "publish_date": "2026-12-03",
  "caption": "Dünyanın etrafına sıkıca sarılmış ipi sadece 1 metre uzatsan ip yerden ne kadar kalkar? 🌍\n\n"
             "Cevap şaşırtıcı: yaklaşık 16 cm! Çevre = 2πr olduğu için 2π·h = 1 m → h = 1 ÷ 2π ≈ 16 cm. "
             "Dünya da olsa futbol topu da olsa boşluk aynı 🤯\n\nBuna inanıyor musun? Yorumlara yaz! Kaydet, arkadaşına gönder 📌",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet",
               "#paradoks", "#çember"],
  "cover_big": "+1 METRE", "cover_sub": "sezgiye ters gerçek", "cover_pill": "TYT • KPSS • LGS",
  "scenes": [
    {"kind": "intro", "hook": "Bu imkânsız gibi ama doğru!", "big": "DÜNYAYA İP SAR", "accent": "İP", "button": "+1 METRE",
     "sub": "TYT • KPSS • LGS", "hook_style": "imkansiz",
     "say": "Bu imkânsız gibi ama doğru!",
     "sub_text": "Bu imkânsız gibi ama doğru!"},
    {"kind": "rule", "rule_index": 1, "badge": "İDDİA", "title": "Ekvatora sarılı ipi 1 m uzat", "points": {"O": O},
     "items": [
       {"type": "circle", "center": "O", "r": R1, "color": "cyan", "width": 6},
       T(C, 340, "DÜNYA", 52, "cyan"),
       T(C, 410, "≈ 40 000 km", 40, "gray"),
       {"type": "circle", "center": "O", "r": R2, "color": "yellow", "width": 5},
       {"type": "seg", "from": [C + R1, 360], "to": [C + R2, 360], "color": "magenta", "width": 6},
       T(C + R2 + 40, 375, "h", 50, "magenta"),
       T(C, 360 - R2 - 22, "İP", 40, "yellow"),
       T(C, 720, "(çizim ölçekli değil)", 30, "gray")],
     "formula": [["İp: ", "white"], ["40 000 km", "cyan"], [" + ", "white"], ["1 m", "yellow"]], "formula_size": 80,
     "note": "Altından yumruğun rahatça geçer!",
     "say": "İpi bir metre uzat, altından yumruğun geçer!",
     "sub_text": "İpi 1 metre uzat, altından yumruğun geçer!"},
    {"kind": "rule", "rule_index": 2, "badge": "NEDEN?", "title": "Çevre = 2π · yarıçap", "points": {},
     "items": [
       T(C, 110, "Eski ip:  2πR", 70, "cyan"),
       T(C, 240, "Yeni ip:  2π(R + h)", 70, "yellow"),
       {"type": "seg", "from": [C - 300, 300], "to": [C + 300, 300], "color": "white", "width": 4},
       T(C, 410, "Fark:  2π · h = 1 m", 70, "magenta"),
       T(C, 560, "R sadeleşti!", 60, "white")],
     "formula": [["2π", "white"], [" · ", "white"], ["h", "magenta"], [" = ", "white"], ["1 m", "yellow"]], "formula_size": 90,
     "note": "Dünyanın büyüklüğü hiç önemli değil",
     "say": "Çevre iki pi çarpı yarıçap. Fark sadece iki pi çarpı ha.",
     "sub_text": "Çevre 2π çarpı yarıçap. Fark sadece 2π · h."},
    {"kind": "rule", "rule_index": 3, "badge": "SONUÇ", "title": "Boşluk ne kadar?", "points": {},
     "items": [
       T(C, 130, "h = 1 m ÷ 2π", 80, "white"),
       T(C, 280, "h ≈ 0,159 m", 80, "cyan"),
       T(C, 470, "≈ 16 cm", 150, "yellow")],
     "formula": [["Boşluk ≈ ", "white"], ["16 cm", "yellow"]], "formula_size": 90,
     "note": "Dünya da olsa top da olsa aynı!",
     "say": "Boşluk yaklaşık on altı santim. Dünya da olsa, top da olsa!",
     "sub_text": "Boşluk ≈ 16 cm. Dünya da olsa, top da olsa!"},
    {"kind": "question", "badge": "SENCE?", "title": "Buna inanıyor musun?", "subtitle": "Futbol topu ya da Dünya: boşluk ≈ 16 cm",
     "countdown": False, "points": {"O1": O1, "O2": O2},
     "items": [
       {"type": "circle", "center": "O1", "r": 80, "color": "cyan", "width": 5},
       T(O1[0], O1[1] + 14, "TOP", 40, "cyan"),
       {"type": "circle", "center": "O1", "r": 125, "color": "yellow", "width": 4, "step": 1},
       {"type": "circle", "center": "O2", "r": 205, "color": "cyan", "width": 5},
       T(O2[0], O2[1] + 14, "DÜNYA", 44, "cyan"),
       {"type": "circle", "center": "O2", "r": 250, "color": "yellow", "width": 4, "step": 3},
       T(C, 660, "İkisinde de +1 m ip → h ≈ 16 cm", 44, "white")],
     "note": "Yorumlara yaz!",
     "say": "Buna inanıyor musun? Yorumlara yaz!",
     "sub_text": "Buna inanıyor musun? Yorumlara yaz!"},
    {"kind": "outro", "next": "5 saniyede çöz: Hız testi", "say": "Kaydet, arkadaşına gönder!"}]
}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı, matematik doğrulandı. h =", round(H, 4), "m")

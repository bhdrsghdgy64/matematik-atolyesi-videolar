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


O = [C, 290]; R1, R2 = 190, 240   # çizim abartılı (ölçekli değil)
O1, O2 = [250, 290], [690, 290]
assert abs(1 / 6.28 - 0.159) < 0.001 and abs(2 * math.pi - 6.28) < 0.01   # ekrandaki yuvarlamalar
assert round(gap(0.11) * 100) == 16 and round(gap(R_DUNYA) * 100) == 16 and round(R_DUNYA / 1000) == 6378
spec = {
  "topic": "Dünyaya İp Sarmak", "rule_count": 5, "format": "paradoks", "publish_date": "2026-12-03",
  "caption": "Dünyanın etrafına sıkıca sarılmış ipi sadece 1 metre uzatsan ip yerden ne kadar kalkar? 🌍\n\n"
             "Çoğu kişi \"hiç fark etmez\" der ama cevap yaklaşık 16 cm!\n"
             "1️⃣ Çevre = 2π · yarıçap\n2️⃣ Yeni ip − eski ip = 2π(R + h) − 2πR = 2π · h = 1 m\n"
             "3️⃣ h = 1 ÷ 2π ≈ 1 ÷ 6,28 ≈ 0,159 m ≈ 16 cm\n"
             "Formülde R yok: Dünya da olsa futbol topu da olsa boşluk aynı 🤯\n\n"
             "Buna inanıyor musun? Yorumlara yaz! Kaydet, arkadaşına gönder 📌",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet",
               "#paradoks", "#çember"],
  "cover_big": "+1 METRE", "cover_sub": "sezgiye ters gerçek", "cover_pill": "TYT • KPSS • LGS",
  "scenes": [
    {"kind": "intro", "hook": "Bu imkânsız gibi ama doğru!", "big": "DÜNYAYA İP SAR", "accent": "İP", "button": "+1 METRE",
     "sub": "TYT • KPSS • LGS", "hook_style": "imkansiz",
     "say": "Bu imkânsız gibi ama doğru!",
     "sub_text": "Bu imkânsız gibi ama doğru!"},
    {"kind": "rule", "rule_index": 1, "badge": "SORU", "title": "Ekvatora sarılı ipi 1 m uzat", "points": {"O": [C, 360]},
     "items": [
       {"type": "circle", "center": "O", "r": 250, "color": "cyan", "width": 6},
       T(C, 340, "DÜNYA", 52, "cyan"),
       T(C, 410, "≈ 40 000 km", 40, "gray"),
       {"type": "circle", "center": "O", "r": 300, "color": "yellow", "width": 5},
       {"type": "seg", "from": [C + 250, 360], "to": [C + 300, 360], "color": "magenta", "width": 6},
       T(C + 340, 375, "h", 50, "magenta"),
       T(C, 38, "İP", 40, "yellow"),
       T(C, 720, "(çizim ölçekli değil)", 30, "gray")],
     "formula": [["İp: ", "white"], ["40 000 km", "cyan"], [" + ", "white"], ["1 m", "yellow"]], "formula_size": 80,
     "note": "İp her yerden eşit kalkıyor. h kaç?",
     "say": "Dünyayı saran ipi bir metre uzatsak, ip ne kadar kalkar?",
     "sub_text": "Dünyayı saran ipi 1 metre uzatsak, ip ne kadar kalkar?"},
    {"kind": "rule", "rule_index": 2, "badge": "ADIM 1", "title": "Çevre = 2π · yarıçap", "points": {"O": O},
     "items": [
       {"type": "circle", "center": "O", "r": R1, "color": "cyan", "width": 6},
       {"type": "seg", "from": "O", "to": [C - R1, 290], "color": "cyan", "width": 5},
       T(C - R1 / 2, 268, "R", 50, "cyan"),
       {"type": "circle", "center": "O", "r": R2, "color": "yellow", "width": 5},
       {"type": "seg", "from": "O", "to": [C + R2, 290], "color": "yellow", "width": 5},
       T(C + 110, 268, "R + h", 46, "yellow"),
       {"type": "dot", "at": "O", "color": "white"},
       T(C, 620, "Eski ip = 2πR", 52, "cyan"),
       T(C, 690, "Yeni ip = 2π(R + h)", 52, "yellow")],
     "formula": [["Yeni ip", "yellow"], [" − ", "white"], ["Eski ip", "cyan"], [" = 1 m", "white"]], "formula_size": 76,
     "note": "Çizim ölçekli değil",
     "say": "Çevre, iki pi çarpı yarıçap. Yeni yarıçap er artı ha.",
     "sub_text": "Çevre = 2π · yarıçap. Yeni yarıçap R + h."},
    {"kind": "rule", "rule_index": 3, "badge": "ADIM 2", "title": "Farkı 1 m'ye eşitle", "points": {},
     "items": [
       T(C, 100, "2π(R + h) − 2πR = 1", 64, "white"),
       T(C, 220, "2πR + 2πh − 2πR = 1", 64, "white"),
       T(C, 330, "2πR'ler birbirini götürür", 48, "magenta"),
       T(C, 480, "2π · h = 1 m", 96, "yellow"),
       ],
     "formula": [["R", "cyan"], [" yok oldu!", "white"]], "formula_size": 90,
     "note": "Dünyanın büyüklüğü işe karışmıyor",
     "say": "Parantezi aç: iki pi erler gider, iki pi ha kalır.",
     "sub_text": "Parantezi aç: 2πR'ler gider, 2π · h kalır."},
    {"kind": "rule", "rule_index": 4, "badge": "ADIM 3", "title": "h'yi bul", "points": {},
     "items": [
       T(C, 110, "h = 1 m ÷ 2π", 80, "white"),
       T(C, 230, "2π ≈ 6,28", 60, "gray"),
       T(C, 350, "h ≈ 1 ÷ 6,28 ≈ 0,159 m", 64, "cyan"),
       T(C, 550, "≈ 16 cm", 150, "yellow")],
     "formula": [["Boşluk ≈ ", "white"], ["16 cm", "yellow"]], "formula_size": 90,
     "note": "Altından yumruğun rahatça geçer!",
     "say": "Bir bölü altı virgül yirmi sekiz: yaklaşık on altı santim!",
     "sub_text": "1 ÷ 6,28: yaklaşık 16 cm!"},
    {"kind": "rule", "rule_index": 5, "badge": "KARŞILAŞTIR", "title": "Top mu, Dünya mı?", "points": {"O1": O1, "O2": O2},
     "items": [
       {"type": "circle", "center": "O1", "r": 80, "color": "cyan", "width": 5},
       T(O1[0], O1[1] + 14, "TOP", 40, "cyan"),
       {"type": "circle", "center": "O1", "r": 115, "color": "yellow", "width": 4, "step": 1},
       {"type": "circle", "center": "O2", "r": 200, "color": "cyan", "width": 5},
       T(O2[0], O2[1] + 14, "DÜNYA", 44, "cyan"),
       {"type": "circle", "center": "O2", "r": 240, "color": "yellow", "width": 4, "step": 3},
       T(O1[0], 590, "R ≈ 11 cm", 44, "gray"),
       T(O2[0], 590, "R ≈ 6378 km", 44, "gray", step=4),
       T(O1[0], 655, "h ≈ 16 cm", 50, "yellow", step=5),
       T(O2[0], 655, "h ≈ 16 cm", 50, "yellow", step=5)],
     "formula": [["İkisinde de h ≈ ", "white"], ["16 cm", "yellow"]], "formula_size": 80,
     "note": "Çünkü formülde R yok!",
     "say": "Formülde er yok: futbol topu da, Dünya da aynı!",
     "sub_text": "Formülde R yok: futbol topu da, Dünya da aynı!"},
    {"kind": "question", "badge": "SENCE?", "title": "Buna inanıyor musun?", "subtitle": "İlk tahminin neydi?",
     "countdown": False, "points": {},
     "items": [
       T(C, 250, "+1 m ip", 110, "white"),
       T(C, 420, "↓", 90, "gray"),
       T(C, 600, "≈ 16 cm boşluk", 110, "yellow")],
     "note": "Yorumlara yaz!",
     "say": "Buna inanıyor musun? Yorumlara yaz!",
     "sub_text": "Buna inanıyor musun? Yorumlara yaz!"},
    {"kind": "outro", "next": "5 saniyede çöz: Hız testi", "say": "Kaydet, arkadaşına gönder!"}]
}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı, matematik doğrulandı. h =", round(H, 4), "m")

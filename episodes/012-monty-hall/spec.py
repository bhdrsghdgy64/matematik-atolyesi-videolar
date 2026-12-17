"""Bölüm 012 — Paradoks (perşembe): Monty Hall. Olasılıklar tam sayımla (kesir) ve simülasyonla doğrulanır. Hikâye tarzı."""
import os, json, random
from fractions import Fraction as F

def win(switch, n=3):
    """n kapı, 1 ödül; sen 1 kapı seçersin, ödülün yerini bilen sunucu kalanlardan n-2 BOŞ kapıyı açar. Tam olasılık."""
    p = F(0)
    for prize in range(n):
        for pick in range(n):
            w = F(1, n * n); rest = [d for d in range(n) if d != pick]
            closed = [prize] if prize != pick else rest          # kapalı kalabilecek diğer kapı (pick doğruysa eşit olasılıkla)
            for c in closed:
                assert all(d != prize for d in rest if d != c)   # açılan kapıların hepsi boş
                if (c if switch else pick) == prize: p += w / len(closed)
    return p
assert win(False) == F(1, 3) and win(True) == F(2, 3) and win(True) == 2 * win(False)
assert win(False, 100) == F(1, 100) and win(True, 100) == F(99, 100)
r = random.Random(17); N = 200_000; k = 0
for _ in range(N):
    prize, pick = r.randrange(3), r.randrange(3)
    opened = r.choice([d for d in range(3) if d not in (pick, prize)]); k += ({0, 1, 2} - {pick, opened}).pop() == prize
assert abs(k / N - 2 / 3) < 0.01

Y0, Y1 = 620, 1010; CX = [230, 540, 850]; HW = 120               # üç kapı (ekran koordinatı)
PTS = {}
for i, c in enumerate(CX, 1):
    PTS.update({f"a{i}": [c - HW, Y0], f"b{i}": [c + HW, Y0], f"c{i}": [c + HW, Y1], f"d{i}": [c - HW, Y1], f"m{i}": [c, (Y0 + Y1) / 2], f"u{i}": [c, Y1 + 80]})
def door(i, **k): return {"type": "poly", "pts": [f"a{i}", f"b{i}", f"c{i}", f"d{i}"], "w": 7, **k}
def lab(at, text, **k): return {"type": "label", "at": at, "text": text, "off": [0, 0], "size": 150, **k}

spec = {
  "style": "story", "theme": "light", "topic": "Monty Hall: 3 Kapı", "format": "paradoks", "publish_date": "2026-12-17", "hook_style": "soru",
  "yt_title": "Kapını değiştirirsen şansın 2 KATINA çıkar! Monty Hall 🚪 #shorts", "tt_title": "Kapını değiştirir misin?",
  "first_comment": "Sen olsan değiştirir miydin? 👇",
  "caption": "3 kapı, 1 ödül. Kapını değiştirirsen şansın İKİ KATINA çıkar! 🚪🤯\n\n"
             "İlk seçimin doğru olma ihtimali 1/3, yanlış olma ihtimali 2/3. Ödülün yerini bilen sunucu hep boş bir kapı açar; "
             "ilk seçimin yanlışsa ödül kesinlikle diğer kapalı kapıdadır. Yani değiştirirsen kazanma ihtimalin 2/3 ✅\n\n"
             "Buna inanıyor musun? Sen olsan değiştirir miydin? Yorumlara yaz, kaydetmeyi unutma 📌",
  "hashtags": ["#matematik", "#olasılık", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#paradoks", "#montyhall"],
  "beats": [
    {"label": "ÜÇ KAPI", "text": "Üç kapı var, birinin arkasında araba. Sen birinci kapıyı seçtin.",
     "sub": "3 kapı var, birinin arkasında araba. Sen 1. kapıyı seçtin.", "hl": ["araba.", "1."],
     "visual": {"type": "geo", "pts": PTS, "items": [
        door(1, cue={"t": 0.05}), door(2, cue={"t": 0.15}), door(3, cue={"t": 0.25}),
        lab("m1", "1", cue={"t": 0.2}), lab("m2", "2", cue={"t": 0.3}), lab("m3", "3", cue={"t": 0.4}),
        door(1, color="gold", w=14, cue={"at": "sen"}), lab("u1", "senin kapın", size=46, color="gold", italic=True, cue={"at": "sen"})]}},
    {"label": "TEKLİF", "title": "Değiştirir misin?",
     "text": "Arabanın yerini bilen sunucu, üçüncü kapıyı açıyor: boş! Ve soruyor: kapını değiştirmek ister misin?",
     "sub": "Arabanın yerini bilen sunucu, 3. kapıyı açıyor: boş! Ve soruyor: kapını değiştirmek ister misin?", "hl": ["bilen", "boş!", "değiştirmek"],
     "visual": {"type": "geo", "pts": PTS, "items": [
        door(1, color="gold", w=14, cue={"t": 0}), door(2, cue={"t": 0}), door(3, color="dim", w=5, dash=True, cue={"t": 0}),
        lab("m1", "1", cue={"t": 0}), lab("m2", "2", cue={"t": 0}), lab("u1", "senin kapın", size=46, color="gold", italic=True, cue={"t": 0}),
        lab("m3", "boş", size=90, color="dim", italic=True, cue={"at": "boş"}), lab("u2", "buna geç?", size=46, italic=True, cue={"at": "değiştirmek"})]}},
    {"label": "SEZGİ", "title": "Çoğu kişi ne der?",
     "text": "Çoğu kişi, iki kapı kaldı, şansım yarı yarıya der. Yanlış!",
     "sub": "Çoğu kişi, 2 kapı kaldı, şansım yarı yarıya der. Yanlış!", "hl": ["yarı", "yarıya", "yanlış!"],
     "visual": {"type": "big", "seq": [{"text": "1/2 ?", "size": 280, "color": "dim", "cue": {"at": "şansım"}, "caption": "sezgi"},
                                       {"text": "Yanlış!", "size": 210, "cue": {"at": "yanlış"}}]}},
    {"label": "GERÇEK", "text": "Değiştirirsen kazanma şansın tam iki katına çıkar!",
     "sub": "Değiştirirsen kazanma şansın tam 2 katına çıkar!", "hl": ["2", "katına"],
     "visual": {"type": "lines", "y": 800, "gap": 250, "lines": [
        {"text": "Kalırsan: 1/3", "size": 98, "cue": {"t": 0.1}}, {"text": "Değiştirirsen: 2/3", "size": 98, "color": "gold", "cue": {"at": "iki"}}]}},
    {"label": "NEDEN?", "title": "İlk seçimini düşün",
     "text": "Neden mi? İlk seçimin üçte iki ihtimalle yanlıştı. Yanlışsa, araba kesinlikle öbür kapıda. Çünkü sunucu boş olanı eledi.",
     "sub": "Neden mi? İlk seçimin 2/3 ihtimalle yanlıştı. Yanlışsa, araba kesinlikle öbür kapıda. Çünkü sunucu boş olanı eledi.",
     "hl": ["2/3", "yanlıştı.", "kesinlikle"],
     "visual": {"type": "lines", "y": 620, "gap": 190, "lines": [
        {"text": "İlk seçim doğru: 1/3", "size": 84, "cue": {"at": "ilk"}}, {"text": "İlk seçim yanlış: 2/3", "size": 84, "color": "gold", "cue": {"at": "üçte"}},
        {"text": "yanlışsa: öbür kapı", "size": 84, "cue": {"at": "araba"}}, {"text": "Değiştir = 2/3", "size": 120, "color": "gold", "cue": {"at": "sunucu"}}]}},
    {"label": "YÜZ KAPI", "title": "Hâlâ inanmadın mı?",
     "text": "Yüz kapı düşün. Birini seçtin, sunucu doksan sekiz boş kapıyı açtı. Hâlâ kendi kapında mı kalırsın?",
     "sub": "100 kapı düşün. Birini seçtin, sunucu 98 boş kapıyı açtı. Hâlâ kendi kapında mı kalırsın?", "hl": ["100", "98"],
     "visual": {"type": "lines", "y": 660, "gap": 220, "lines": [
        {"text": "100 kapı", "size": 130, "cue": {"t": 0.05}}, {"text": "98 boş kapı açıldı", "size": 92, "cue": {"at": "doksan"}},
        {"text": "Kal: %1   Değiştir: %99", "size": 80, "color": "gold", "cue": {"at": "hâlâ"}}]}},
    {"label": "SENCE?", "text": "Sen olsan değiştirir miydin? Yorumlara yaz, takip etmeyi unutma.", "hl": ["değiştirir", "yorumlara"],
     "visual": {"type": "end", "big": "2/3", "size": 300, "line": "Değiştirir miydin?", "follow_cue": {"at": "takip"}}},
  ]}
json.dump(spec, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "spec.json"), "w"), ensure_ascii=False, indent=1); print("ok 012", k / N)

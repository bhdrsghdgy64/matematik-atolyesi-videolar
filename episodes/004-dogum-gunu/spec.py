"""Bölüm 004 — Doğum günü paradoksu (hikâye tarzı, engine/story.py). Bütün olasılıklar tam kesirle hesaplanır."""
import os, json
from fractions import Fraction as F
from math import comb

def p_same(n, d=365):
    """n kişiden en az ikisinin doğum günü aynı (365 eşit olası gün, 29 Şubat yok)."""
    q = F(1)
    for k in range(n): q *= F(d - k, d)
    return 1 - q

P23 = p_same(23); P22 = p_same(22)
assert P22 < F(1, 2) < P23                          # 23, %50'yi geçen en küçük sayı
assert round(float(P23) * 100, 1) == 50.7
assert round(float(1 - P23), 3) == 0.493
assert comb(23, 2) == 253                           # 23 kişiden 253 ikili
assert round(float(p_same(50)) * 100) == 97 and float(p_same(70)) > 0.999
assert round(23 / 365 * 100) == 6                   # "sezgi": 23/365 ≈ %6

NS = [5, 10, 15, 20, 23, 30, 40, 50, 60, 70]
VALS = [float(p_same(n)) for n in NS]
def pct(x): return "%" + (f"{x*100:.1f}".replace(".", ",") if x < 0.995 else f"{x*100:.2f}".replace(".", ","))
LABELS = [pct(v) for v in VALS]
assert LABELS[4] == "%50,7" and LABELS[7] == "%97,0", LABELS

spec = {
  "style": "story", "theme": "light", "topic": "Doğum Günü Paradoksu", "format": "paradoks", "publish_date": "2026-12-04",
  "yt_title": "23 kişide aynı doğum günü ihtimali %50! Doğum günü paradoksu 🎂 #shorts", "tt_title": "Doğum günü paradoksu",
  "first_comment": "Sınıfında kaç kişi var? Aynı gün doğan var mı? 👇",
  "caption": "23 kişilik bir sınıfta iki kişinin doğum gününün aynı olma ihtimali kaç? 🎂\n\n"
             "Çoğu kişi %6 falan der… Gerçek cevap: %50,7! Çünkü kişileri değil, ikilileri saymalısın: "
             "23 kişiden 253 farklı ikili çıkar. 50 kişide ihtimal %97'ye çıkar.\n"
             "TYT olasılık: P(aynı) = 1 − P(hepsi farklı) = 1 − (365/365 · 364/365 · … · 343/365) ≈ 1 − 0,493 = 0,507 ✅\n\n"
             "Sınıfında kaç kişi var? Bir dene, sonucu yorumlara yaz! Takip etmeyi unutma 📌",
  "hashtags": ["#matematik", "#olasılık", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#paradoks", "#doğumgünü"],
  "beats": [
    {"label": "BİR SINIF", "text": "Bir sınıfta yirmi üç kişi var. Sence ikisinin doğum gününün aynı olma ihtimali kaç?",
     "sub": "Bir sınıfta 23 kişi var. Sence ikisinin doğum gününün aynı olma ihtimali kaç?",
     "hl": ["23", "aynı"],
     "visual": {"type": "big", "seq": [{"text": "23", "size": 340, "caption": "kişi"},
                                       {"text": "?", "size": 360, "cue": {"at": "sence"}}]}},
    {"label": "SEZGİ", "title": "Çoğu kişi ne der?",
     "text": "Yılda üç yüz altmış beş gün var. Yirmi üç kişi çok az. Çoğu kişi yüzde altı falan der.",
     "sub": "Yılda 365 gün var. 23 kişi çok az. Çoğu kişi %6 falan der.",
     "hl": ["365", "%6"],
     "visual": {"type": "big", "seq": [{"text": "365", "size": 300, "color": "ink", "caption": "gün"},
                                       {"text": "%6 ?", "size": 260, "color": "dim", "cue": {"at": "yüzde"}, "caption": "sezgi"}]}},
    {"label": "GERÇEK", "text": "Gerçek cevap: yüzde elliden fazla! Yazı tura atmak kadar.",
     "sub": "Gerçek cevap: %50'den fazla! Yazı tura atmak kadar.",
     "hl": ["%50'den", "fazla!"],
     "visual": {"type": "big", "seq": [{"text": "%50,7", "size": 250, "cue": {"at": "yüzde"}, "caption": "yazı tura kadar"}]}},
    {"label": "NEDEN?", "title": "Kişileri değil, ikilileri say",
     "text": "Sır şu: kişileri değil, ikilileri say. Yirmi üç kişiden tam iki yüz elli üç farklı ikili çıkar. Her ikili, yeni bir şans.",
     "sub": "Sır şu: kişileri değil, ikilileri say. 23 kişiden tam 253 farklı ikili çıkar. Her ikili, yeni bir şans.",
     "hl": ["ikilileri", "253"],
     "visual": {"type": "lines", "y": 600, "gap": 150, "lines": [
        {"text": "23 kişi", "cue": {"at": "kişileri"}, "size": 90},
        {"text": "C(23, 2) = 253 ikili", "cue": {"at": "yüz"}, "size": 80, "color": "gold"},
        {"text": "her ikili = yeni bir şans", "cue": {"at": "her"}, "size": 60}]}},
    {"label": "GRAFİK", "title": "Kişi sayısı arttıkça",
     "text": "Kişi sayısı arttıkça ihtimal fırlıyor. Elli kişide yüzde doksan yedi. Yetmiş kişide neredeyse kesin.",
     "sub": "Kişi sayısı arttıkça ihtimal fırlıyor. 50 kişide %97. 70 kişide neredeyse kesin.",
     "hl": ["fırlıyor.", "kesin."],
     "visual": {"type": "graph", "values": VALS, "labels": LABELS, "step": 0.3,
                "cues": [None, None, None, None, None, None, None, {"at": "elli"}, {"at": "yetmiş", "dt": -0.35}, {"at": "yetmiş"}],
                "line_cue": {"at": "ihtimal"}, "line_value": 0.5, "line_label": "½",
                "xlabels": NS, "xlabel_title": "KİŞİ SAYISI"}},
    {"label": "SINAVDA", "title": "Tümleyen ile çöz",
     "text": "Sınavda bunu tümleyenle çözersin: hepsinin farklı olma ihtimalini bul, birden çıkar.",
     "sub": "Sınavda bunu tümleyenle çözersin: hepsinin farklı olma ihtimalini bul, 1'den çıkar.",
     "hl": ["tümleyenle", "çıkar."],
     "visual": {"type": "lines", "y": 600, "gap": 150, "lines": [
        {"text": "P(farklı) = 365/365 · 364/365 · … · 343/365", "cue": {"at": "hepsinin"}, "size": 42},
        {"text": "P(farklı) ≈ 0,493", "cue": {"at": "ihtimalini"}, "size": 72},
        {"text": "P(aynı) = 1 − 0,493 ≈ 0,507", "cue": {"at": "birden"}, "size": 68, "color": "gold"}]}},
    {"label": "SENCE?", "text": "Sınıfında kaç kişi var? Bir dene, sonucu yorumlara yaz. Takip etmeyi unutma.",
     "hl": ["yorumlara"],
     "visual": {"type": "end", "big": "23", "size": 320, "line": "kişide ihtimal %50'yi geçer", "follow_cue": {"at": "takip"}}},
  ]
}
# P(farklı) çarpımının son terimi 343/365 (23 kişi: 365..343)
assert 365 - 22 == 343
assert len(spec["beats"]) == 7
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı, matematik doğrulandı.", LABELS)

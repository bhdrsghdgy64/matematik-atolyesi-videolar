"""Bölüm 007 — Tuzak (pazartesi): %20 zam + %20 indirim ≠ eski fiyat. Hikâye tarzı."""
import os, json
from fractions import Fraction as F
p = 100 * F(12, 10); q = p * F(8, 10)
assert p == 120 and p * F(20, 100) == 24 and q == 96 and 100 - q == 4
assert F(12, 10) * F(8, 10) == F(96, 100)
assert F(15, 10) * F(5, 10) == F(75, 100)         # soru: %50 zam + %50 indirim → %25 düşüş
spec = {
  "style": "story", "theme": "light", "topic": "Zam ve İndirim", "format": "tuzak", "publish_date": "2026-12-07",
  "caption": "%20 zam gelip ardından %20 indirim yapılırsa fiyat eski haline döner mi? 🤔\n\n"
             "Çoğu kişi evet der ama… 100 ₺ → %20 zam → 120 ₺ → %20 indirim → 120'nin %20'si 24 ₺ → 96 ₺. Tam 4 ₺ kayıp!\n"
             "Kısa yol: 1,2 × 0,8 = 0,96 → %4 ucuzladı ✅\n\n"
             "Sıra sende: önce %50 zam, sonra %50 indirim yapılırsa fiyat yüzde kaç düşer? Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz!",
  "hashtags": ["#matematik", "#yks", "#tyt", "#kpss", "#lgs", "#reels", "#keşfet", "#yüzdeproblemleri", "#tuzaksoru"],
  "yt_title": "%20 zam + %20 indirim = aynı fiyat mı? Herkes yanılıyor! #shorts", "tt_title": "Zam + indirim tuzağı",
  "first_comment": "Sen yüzde kaç buldun? 👇 Doğru bilenleri her akşam tebrik ediyoruz 🎯",
  "answer": {"value": 25, "accept": ["25", "%25", "yüzde 25", "yüzde yirmi beş", "25%"], "solution": "1,5 × 0,5 = 0,75 → %25 düşer"},
  "beats": [
    {"label": "TUZAK", "text": "Bir ürüne önce yüzde yirmi zam geliyor, sonra yüzde yirmi indirim. Fiyat eski haline döner mi?",
     "sub": "Bir ürüne önce %20 zam geliyor, sonra %20 indirim. Fiyat eski haline döner mi?", "hl": ["zam", "indirim."],
     "visual": {"type": "big", "seq": [{"text": "+%20", "size": 280, "caption": "zam"},
                                       {"text": "−%20", "size": 280, "color": "ink", "cue": {"at": "indirim"}, "caption": "indirim"},
                                       {"text": "?", "size": 360, "cue": {"at": "döner"}}]}},
    {"label": "SEZGİ", "text": "Çoğu kişi hemen evet der. Ama bir dakika!", "hl": ["evet"],
     "visual": {"type": "big", "seq": [{"text": "EVET?", "size": 230, "color": "dim", "caption": "çoğu kişi"}]}},
    {"label": "HESAPLA", "title": "100 ₺'lik ürün",
     "text": "Yüz liralık bir ürün düşün. Yüzde yirmi zamla yüz yirmi lira olur. Şimdi yüzde yirmi indirim. Ama dikkat: yüz yirminin yüzde yirmisi, yirmi dört lira.",
     "sub": "100 ₺'lik bir ürün düşün. %20 zamla 120 ₺ olur. Şimdi %20 indirim. Ama dikkat: 120'nin %20'si, 24 ₺.",
     "hl": ["120", "dikkat:", "24"],
     "visual": {"type": "lines", "y": 600, "gap": 170, "lines": [
        {"text": "100 ₺", "cue": {"at": "yüz"}, "size": 110},
        {"text": "+ %20  =  120 ₺", "cue": {"at": "zamla"}, "size": 90},
        {"text": "− %20  =  120 − 24", "cue": {"at": "dikkat"}, "size": 90, "color": "gold"}]}},
    {"label": "SONUÇ", "text": "Sonuç: doksan altı lira. Tam dört lira kayıp!",
     "sub": "Sonuç: 96 ₺. Tam 4 ₺ kayıp!", "hl": ["96", "kayıp!"],
     "visual": {"type": "big", "seq": [{"text": "96 ₺", "size": 300, "cue": {"at": "doksan"}, "caption": "4 ₺ kayıp"}]}},
    {"label": "KISA YOL", "title": "Çarpanlarla",
     "text": "Kısa yol: bir virgül iki çarpı sıfır virgül sekiz, sıfır virgül doksan altı. Yani fiyat yüzde dört düştü.",
     "sub": "Kısa yol: 1,2 × 0,8 = 0,96. Yani fiyat %4 düştü.", "hl": ["0,96.", "%4"],
     "visual": {"type": "lines", "y": 700, "gap": 200, "lines": [
        {"text": "1,2 × 0,8 = 0,96", "cue": {"at": "bir"}, "size": 100},
        {"text": "%4 düştü", "cue": {"at": "yüzde"}, "size": 130, "color": "gold"}]}},
    {"label": "SIRA SENDE", "text": "Peki önce yüzde elli zam, sonra yüzde elli indirim yapılırsa, fiyat yüzde kaç düşer? Cevabını yorumlara yaz, takip et.",
     "sub": "Peki önce %50 zam, sonra %50 indirim yapılırsa, fiyat yüzde kaç düşer? Cevabını yorumlara yaz, takip et.",
     "hl": ["kaç", "yorumlara"],
     "visual": {"type": "end", "big": "+%50  −%50", "size": 150, "line": "Fiyat yüzde kaç düşer?", "follow_cue": {"at": "takip"}}},
  ]}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1); print("ok 007")

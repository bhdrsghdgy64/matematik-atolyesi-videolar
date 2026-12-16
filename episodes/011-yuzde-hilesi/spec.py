"""Bölüm 011 — Hile (çarşamba): yüzdeyi ters çevir, b'nin %a'sı = a'nın %b'si. Hikâye tarzı."""
import os, json
from fractions import Fraction as F
def pct(a, b): return F(a, 100) * b          # b sayısının yüzde a'sı
for a in range(0, 201):
    for b in range(0, 201): assert pct(a, b) == pct(b, a) == F(a * b, 100)
assert pct(8, 25) == pct(25, 8) == F(8, 4) == 2
assert pct(12, 75) == pct(75, 12) == F(3 * 12, 4) == 9
assert pct(16, 50) == pct(50, 16) == F(16, 2) == 8
spec = {
  "style": "story", "theme": "light", "topic": "Yüzdeyi Ters Çevir", "format": "hile", "publish_date": "2026-12-16", "hook_style": "hikaye",
  "caption": "Bu yüzde hilesini okulda öğretmediler! 🤯\n\n"
             "Hile: Yüzde ile sayının yerini değiştir, sonuç aynı kalır.\n"
             "25'in %8'i = 8'in %25'i = 2\n75'in %12'si = 12'nin %75'i = 9\n"
             "Neden? İkisi de a × b / 100 ✅\n\n"
             "Sıra sende: 50'nin %16'sı kaç? Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz! 📌",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#yüzdeler", "#hızlıhesap"],
  "yt_title": "Bu yüzde hilesini okulda öğretmediler! 🤯 #shorts", "tt_title": "Yüzdeyi ters çevir!",
  "first_comment": "50'nin %16'sı kaç? 👇 Doğru bilenleri her akşam tebrik ediyoruz 🎯",
  "answer": {"value": 8, "accept": ["8", "sekiz"], "solution": "50'nin %16'sı = 16'nın %50'si = 16 / 2 = 8"},
  "beats": [
    {"label": "MEYDAN OKUMA", "text": "Yirmi beşin yüzde sekizi kaç? Hemen kâğıda sarılma! Bu hileyi okulda öğretmediler.",
     "sub": "25'in %8'i kaç? Hemen kâğıda sarılma! Bu hileyi okulda öğretmediler.", "hl": ["%8'i", "hileyi"],
     "visual": {"type": "lines", "y": 860, "gap": 220, "lines": [
        {"text": "25'in %8'i", "size": 170, "cue": {"t": 0.05}, "color": "gold"},
        {"text": "= ?", "size": 170, "cue": {"at": "kaç"}}]}},
    {"label": "HİLE", "title": "Ters çevir",
     "text": "İki sayının yerini değiştir: sekizin yüzde yirmi beşi. Yani sekizin çeyreği. Cevap: iki!",
     "sub": "İki sayının yerini değiştir: 8'in %25'i. Yani 8'in çeyreği. Cevap: 2!", "hl": ["yerini", "değiştir", "çeyreği", "2!"],
     "visual": {"type": "lines", "y": 600, "gap": 200, "lines": [
        {"text": "25'in %8'i", "size": 110},
        {"text": "= 8'in %25'i", "cue": {"at": "sekizin"}, "size": 120, "color": "gold"},
        {"text": "= 8 ÷ 4", "cue": {"at": "çeyreği"}, "size": 110},
        {"text": "= 2", "cue": {"at": "cevap", "dt": 0.5}, "size": 170, "color": "gold"}]}},
    {"label": "BİR TANE DAHA", "title": "75'in %12'si",
     "text": "Bir tane daha: yetmiş beşin yüzde on ikisi. Çevir: on ikinin dörtte üçü. Cevap: dokuz!",
     "sub": "Bir tane daha: 75'in %12'si. Çevir: 12'nin dörtte üçü. Cevap: 9!", "hl": ["çevir", "9!"],
     "visual": {"type": "lines", "y": 600, "gap": 200, "lines": [
        {"text": "75'in %12'si", "cue": {"at": "yetmiş"}, "size": 110},
        {"text": "= 12'nin %75'i", "cue": {"at": "çevir"}, "size": 120, "color": "gold"},
        {"text": "= 12 · 3/4", "cue": {"at": "dörtte"}, "size": 110},
        {"text": "= 9", "cue": {"at": "cevap", "dt": 0.5}, "size": 170, "color": "gold"}]}},
    {"label": "NEDEN?", "title": "Çarpmanın sırası değişir",
     "text": "Neden çalışıyor? Çünkü yüzde almak, çarpıp yüze bölmektir. Çarpmada sıra değişse de sonuç değişmez.",
     "sub": "Neden çalışıyor? Çünkü yüzde almak, çarpıp 100'e bölmektir. Çarpmada sıra değişse de sonuç değişmez.", "hl": ["çarpıp", "değişmez"],
     "visual": {"type": "lines", "y": 760, "gap": 210, "lines": [
        {"text": "25 × 8 / 100", "cue": {"at": "çarpıp"}, "size": 120},
        {"text": "= 8 × 25 / 100", "cue": {"at": "sıra"}, "size": 120, "color": "gold"}]}},
    {"label": "SIRA SENDE", "text": "Sıra sende: ellinin yüzde on altısı kaç? Cevabını yorumlara yaz, takip etmeyi unutma.",
     "sub": "Sıra sende: 50'nin %16'sı kaç? Cevabını yorumlara yaz, takip etmeyi unutma.", "hl": ["%16'sı", "yorumlara"],
     "visual": {"type": "end", "big": "50'nin %16'sı", "size": 135, "line": "Ters çevir, hemen bul!", "follow_cue": {"at": "takip"}}},
  ]}
json.dump(spec, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "spec.json"), "w"), ensure_ascii=False, indent=1); print("ok 011")

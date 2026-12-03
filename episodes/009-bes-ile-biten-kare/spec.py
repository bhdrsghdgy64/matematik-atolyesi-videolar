"""Bölüm 009 — Hile (çarşamba): 5 ile biten sayının karesi. Hikâye tarzı."""
import os, json
def trick(n):
    a = n // 10; return a * (a + 1) * 100 + 25
for n in range(5, 1000, 10): assert trick(n) == n * n, n
for a in range(0, 100): assert (10 * a + 5) ** 2 == 100 * a * (a + 1) + 25
assert 35 ** 2 == 1225 and 3 * 4 == 12 and 85 ** 2 == 7225 and 8 * 9 == 72 and 65 ** 2 == 4225
spec = {
  "style": "story", "theme": "light", "topic": "5 ile Biten Sayının Karesi", "format": "hile", "publish_date": "2026-12-09",
  "caption": "35²'yi 3 saniyede bul! Hesap makinesi yok 🧠\n\n"
             "Hile: 5'ten önceki rakamı bir fazlasıyla çarp, sonuna 25 ekle.\n"
             "35² → 3 × 4 = 12 → 1225\n85² → 8 × 9 = 72 → 7225\n"
             "Neden? (10a + 5)² = 100·a·(a + 1) + 25 ✅\n\n"
             "Sıra sende: 65² kaç? Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz! 📌",
  "hashtags": ["#matematik", "#yks", "#tyt", "#kpss", "#lgs", "#reels", "#keşfet", "#hızlıhesap", "#matematikhileleri"],
  "yt_title": "5 ile biten sayının karesini 3 saniyede bul! 🧠 #shorts", "tt_title": "35² = 3 saniyede!",
  "first_comment": "65² kaç? 👇 Doğru bilenleri her akşam tebrik ediyoruz 🎯",
  "answer": {"value": 4225, "accept": ["4225", "4.225", "dört bin iki yüz yirmi beş"], "solution": "6 × 7 = 42, sonuna 25 → 4225"},
  "beats": [
    {"label": "MEYDAN OKUMA", "text": "Otuz beşin karesini üç saniyede bulabilir misin? Hesap makinesi yok!",
     "sub": "35'in karesini 3 saniyede bulabilir misin? Hesap makinesi yok!", "hl": ["3", "saniyede"],
     "visual": {"type": "big", "seq": [{"text": "35²", "size": 330}, {"text": "?", "size": 360, "cue": {"at": "bulabilir"}}]}},
    {"label": "HİLE", "title": "Bir fazlasıyla çarp",
     "text": "Hilesi şu: beşten önceki rakamı al, yani üç. Bir fazlasıyla çarp: üç çarpı dört, on iki.",
     "sub": "Hilesi şu: 5'ten önceki rakamı al, yani 3. Bir fazlasıyla çarp: 3 × 4 = 12.", "hl": ["3.", "12."],
     "visual": {"type": "lines", "y": 640, "gap": 200, "lines": [
        {"text": "35²", "size": 150},
        {"text": "3 × 4 = 12", "cue": {"at": "çarp"}, "size": 120, "color": "gold"}]}},
    {"label": "SONUÇ", "title": "Sonuna 25",
     "text": "Sonuna yirmi beş ekle. Cevap: bin iki yüz yirmi beş!", "sub": "Sonuna 25 ekle. Cevap: 1225!", "hl": ["25", "1225!"],
     "visual": {"type": "lines", "y": 680, "gap": 220, "lines": [
        {"text": "12 | 25", "cue": {"at": "sonuna"}, "size": 140},
        {"text": "35² = 1225", "cue": {"at": "cevap"}, "size": 120, "color": "gold"}]}},
    {"label": "BİR TANE DAHA", "title": "85²",
     "text": "Bir tane daha: seksen beşin karesi. Sekiz çarpı dokuz, yetmiş iki. Sonuna yirmi beş: yedi bin iki yüz yirmi beş.",
     "sub": "Bir tane daha: 85'in karesi. 8 × 9 = 72. Sonuna 25: 7225.", "hl": ["72.", "7225."],
     "visual": {"type": "lines", "y": 620, "gap": 190, "lines": [
        {"text": "85²", "cue": {"at": "seksen"}, "size": 140},
        {"text": "8 × 9 = 72", "cue": {"at": "sekiz"}, "size": 110},
        {"text": "= 7225", "cue": {"at": "yedi"}, "size": 130, "color": "gold"}]}},
    {"label": "NEDEN?", "title": "Cebirle",
     "text": "Neden çalışıyor? Cebirle açınca hep aynı şey çıkıyor.", "hl": ["cebirle"],
     "visual": {"type": "lines", "y": 700, "gap": 170, "lines": [
        {"text": "(10a + 5)²", "cue": {"at": "cebirle"}, "size": 110},
        {"text": "= 100 · a · (a + 1) + 25", "cue": {"at": "aynı"}, "size": 66, "color": "gold"}]}},
    {"label": "SIRA SENDE", "text": "Sıra sende: altmış beşin karesi kaç? Cevabını yorumlara yaz, takip etmeyi unutma.",
     "sub": "Sıra sende: 65'in karesi kaç? Cevabını yorumlara yaz, takip etmeyi unutma.", "hl": ["65'in", "yorumlara"],
     "visual": {"type": "end", "big": "65² = ?", "size": 220, "line": "3 saniyede bul!", "follow_cue": {"at": "takip"}}},
  ]}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1); print("ok 009")

"""Gece Bekçisi — Nöbet 1/7 (ikinci kanal, kurallı korku). engine/korku.py ile üretilir.
Seçim: bölüm sonunda A/B sorulur; en çok yorum alan seçenek Nöbet 2'nin başlangıcı olur."""
import os, json

spec = {
  "series": "Gece Bekçisi", "episode": "Nöbet 1/7", "next": "en çok seçilen, 2. nöbette",
  "brand": "GECE DOSYASI", "handle": "@gecedosyasi",
  "caption": "İlk nöbetin. Apartman 6 katlı… ama asansörde 7 düğme var. 🌙\n\n"
             "Kapıyı açar mısın (A), yoksa kurala mı uyarsın (B)? Yorumlara yaz — en çok seçilen, Nöbet 2'de olacak.\n"
             "Bu bir kurgudur. Seslendirme yapay zekâ ile üretilmiştir.",
  "hashtags": ["#korku", "#hikaye", "#gecebekcisi", "#kurallıkorku", "#gerilim", "#shorts", "#keşfet"],
  "end_cue": {"at": "olacak"},
  "beats": [
    {"text": "Gece bekçisi olarak ilk nöbetin. Ama bu apartmanın bir katı, sadece geceleri var.",
     "hl": ["nöbetin."], "red": ["geceleri"],
     "hud": {"time": "23:58", "floors": 6},
     "scene": {"type": "exterior", "cam": [540, 1050, 1.25, 1.0, 540, 960], "ghost7": {"at": "geceleri"}},
     "sfx": [{"kind": "hit", "at": "geceleri"}]},
    {"text": "Saat on iki. Eski bekçi anahtarları verip gidiyor. Giderken tek bir şey söylüyor: Defteri oku.",
     "sub": "Saat 12. Eski bekçi anahtarları verip gidiyor. Giderken tek bir şey söylüyor: Defteri oku.",
     "hl": ["defteri", "oku."],
     "hud": {"time": "00:00", "floors": 6},
     "scene": {"type": "booth", "cam": [330, 1300, 1.9, 2.05], "walk": {"at": "gidiyor"}, "keys": {"at": "anahtarları"}}},
    {"text": "Apartman altı katlı. Ama asansörde yedi düğme var.",
     "sub": "Apartman 6 katlı. Ama asansörde 7 düğme var.",
     "hl": ["6"], "red": ["7"],
     "hud": {"time": "00:04", "floors": 6},
     "scene": {"type": "elevator", "cam": [540, 900, 1.0, 1.08], "seven": {"at": "yedi"}},
     "sfx": [{"kind": "hit", "at": "yedi"}]},
    {"text": "Defterin ilk sayfasında üç kural yazıyor.",
     "sub": "Defterin ilk sayfasında 3 kural yazıyor.", "hl": ["3", "kural"],
     "hud": {"time": "00:09", "floors": 6},
     "scene": {"type": "note", "cam": [540, 900, 1.0, 1.04], "rules": []}},
    {"text": "Bir: Yedinci kattan biri kapını çalarsa, açma.",
     "sub": "Bir: 7. kattan biri kapını çalarsa, açma.", "red": ["açma."],
     "hud": {"time": "00:10", "floors": 6},
     "scene": {"type": "note", "cam": [540, 760, 1.12, 1.18], "rules": [
        {"num": "1", "lines": ["7. kattan biri kapını", "çalarsa, AÇMA."], "cue": {"at": "yedinci"}}]}},
    {"text": "İki: Saat üçte asansör kendiliğinden inerse, içine bakma.",
     "sub": "İki: Saat 3'te asansör kendiliğinden inerse, içine bakma.", "red": ["bakma."],
     "hud": {"time": "00:11", "floors": 6},
     "scene": {"type": "note", "cam": [540, 900, 1.12, 1.18], "rules": [
        {"num": "1", "lines": ["7. kattan biri kapını", "çalarsa, AÇMA."]},
        {"num": "2", "lines": ["Saat 3'te asansör", "kendiliğinden inerse,", "içine BAKMA."], "cue": {"at": "saat"}}]}},
    {"text": "Üç: Her saat başı katları say. Yedi sayarsan, sabaha kadar kulübeden çıkma.",
     "sub": "Üç: Her saat başı katları say. 7 sayarsan, sabaha kadar kulübeden çıkma.", "red": ["çıkma."],
     "hud": {"time": "00:12", "floors": 6},
     "scene": {"type": "note", "cam": [540, 1040, 1.12, 1.18], "rules": [
        {"num": "1", "lines": ["7. kattan biri kapını", "çalarsa, AÇMA."]},
        {"num": "2", "lines": ["Saat 3'te asansör", "kendiliğinden inerse,", "içine BAKMA."]},
        {"num": "3", "lines": ["Her saat başı katları say.", "7 sayarsan, sabaha kadar", "kulübeden ÇIKMA."], "cue": {"at": "her"}}]}},
    {"text": "Saat bir. Sayıyorsun. Bir, iki, üç, dört, beş, altı. Her şey normal.",
     "sub": "Saat 1. Sayıyorsun. 1, 2, 3, 4, 5, 6. Her şey normal.", "hl": ["normal."],
     "hud": {"time": "01:00", "floors": 6},
     "scene": {"type": "count", "cam": [600, 1000, 1.0, 1.03], "cues": {
        "1": {"at": "bir", "n": 2}, "2": {"at": "iki"}, "3": {"at": "üç"}, "4": {"at": "dört"}, "5": {"at": "beş"}, "6": {"at": "altı"}}}},
    {"text": "Saat iki. Yine sayıyorsun. Altı, ve bir tane daha. Yedinci katın ışığı yanıyor.",
     "sub": "Saat 2. Yine sayıyorsun. 6… ve bir tane daha. 7. katın ışığı yanıyor.", "red": ["daha.", "7.", "yanıyor."],
     "hud": {"time": "02:00", "floors": 6, "floors_to": 7, "cue": {"at": "daha"}},
     "scene": {"type": "count", "cam": [600, 1000, 1.0, 1.06, 600, 900], "start": 0.3, "step": 0.12, "seven": {"at": "daha"}},
     "sfx": [{"kind": "hit", "at": "daha"}]},
    {"text": "Saat üç. Asansör iniyor. Kapı açılıyor. Bakmıyorsun. Ama içeriden biri, adını fısıldıyor.",
     "sub": "Saat 3. Asansör iniyor. Kapı açılıyor. Bakmıyorsun. Ama içeriden biri, adını fısıldıyor.", "red": ["adını", "fısıldıyor."],
     "hud": {"time": "03:00", "floors": 7},
     "scene": {"type": "lift", "cam": [540, 960, 1.0, 1.1], "arrive": {"at": "iniyor"}, "open": {"at": "açılıyor"}, "eyes_close": {"at": "bakmıyorsun"}},
     "sfx": [{"kind": "ding", "at": "iniyor", "dt": 0.4}, {"kind": "whisper", "at": "adını"}]},
    {"text": "Sonra kulübenin kapısı çalıyor. Bu ses, eski bekçinin sesi. Aç, diyor. Kuralı yanlış yazdım.",
     "red": ["eski", "bekçinin", "yanlış"],
     "hud": {"time": "03:07", "floors": 7},
     "scene": {"type": "door", "cam": [540, 960, 1.0, 1.12], "knocks": [{"at": "çalıyor", "times": 3}, {"at": "aç", "times": 2}]},
     "sfx": [{"kind": "knock", "at": "çalıyor", "times": 3}, {"kind": "knock", "at": "aç", "times": 2}]},
    {"text": "Kapıyı açar mısın, yoksa kurala mı uyarsın? Yorumlara yaz. En çok seçilen, ikinci nöbette olacak.",
     "sub": "Kapıyı açar mısın, yoksa kurala mı uyarsın? Yorumlara yaz. En çok seçilen, ikinci nöbette olacak.",
     "hl": ["yorumlara"],
     "scene": {"type": "choice", "cam": [540, 960, 1.0, 1.0],
               "q": ["KAPIYI", "AÇAR MISIN,", "YOKSA KURALA", "MI UYARSIN?"], "q_hl": [0, 2],
               "a": "KAPIYI AÇ", "b": "KURALA UY", "ab_cue": {"at": "yoksa"},
               "vote_line": "EN ÇOK SEÇİLEN, NÖBET 2'DE OLACAK", "vote_cue": {"at": "en"}}},
  ]
}
assert sum(len(b["text"].split()) for b in spec["beats"]) < 175, "bölüm 75 sn'yi geçmesin"
json.dump(spec, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı")

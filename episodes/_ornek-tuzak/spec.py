"""ÖRNEK ŞABLON — Tuzak soru (şıklı, 15-20 sn). Yapı: giriş (kanca) → soru + şıklar + geri sayım → çıkış. Cevap gösterilmez."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../engine"))
from geo import *
A, B, C = triangle_from_angles(70, 70, base=460, origin=(270, 520))   # ikizkenar: AB = AC
D = extend(B, C, 0.5)
pts = fit({"A": A, "B": B, "C": C, "D": D}, box=(120, 40, 880, 520))
assert abs(angle_at(pts["C"], pts["A"], pts["D"]) - 110) < 1e-6   # dış açı = 180 - 70
L = lambda p: [round(p[0], 1), round(p[1], 1)]
spec = {
  "topic": "İkizkenar Üçgen", "rule_count": 1, "format": "tuzak",
  "caption": "Herkes C diyor ama… Sen kaç saniyede buldun? 👇 Doğru bilenleri her akşam tebrik ediyoruz 🎯",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#kpss", "#lgs", "#reels", "#keşfet", "#ikizkenarüçgen"],
  "scenes": [
    {"kind": "intro", "hook": "Bu soruda herkes yanılıyor!", "big": "KAÇ SANİYEDE ÇÖZERSİN?", "accent": "KAÇ SANİYEDE", "button": "DENE",
     "hook_style": "tuzak", "say": "Bu soruda herkes yanılıyor! Sen yanılma.", "sub_text": "Bu soruda herkes yanılıyor! Sen yanılma."},
    {"kind": "question", "badge": "TUZAK SORU", "badge_color": "red", "title": "|AB| = |AC|, x kaç derece?", "countdown": True, "countdown_secs": 5, "options_y": 1300,
     "options": ["A) 40°", "B) 55°", "C) 70°", "D) 110°", "E) 140°"], "note": "Cevabını yorumlara yaz!",
     "points": {k: L(v) for k, v in pts.items()},
     "items": [{"type": "poly", "pts": ["A", "B", "C"]},
               {"type": "seg", "from": "C", "to": "D", "dashed": True, "faint": True, "width": 3, "step": 0},
               {"type": "points", "names": ["A", "B", "C"], "off": {"A": [0, -30], "B": [-30, 30], "C": [0, 48]}, "step": 0},
               {"type": "tick", "from": "A", "to": "B", "color": "white"}, {"type": "tick", "from": "A", "to": "C", "color": "white", "step": 1},
               {"type": "angle", "at": "A", "from": "B", "to": "C", "color": "cyan", "label": "40°", "r": 54, "label_r": 92},
               {"type": "angle", "at": "C", "from": "D", "to": "A", "color": "yellow", "label": "x", "r": 54, "label_r": 90, "step": 2}],
     "say": "A be, a ceye eşit. İks kaç derece? Beş saniyen var!", "sub_text": "AB = AC. x kaç derece? 5 saniyen var!"},
    {"kind": "outro", "next": "Görsel ispat", "say": "Cevabını yaz, takip et!", "sub_text": "Cevabını yaz, takip et!"}],
  "answer": {"value": "D", "accept": ["D", "d", "D şıkkı", "110", "110°", "110 derece", "yüz on"], "solution": "Taban açıları (180-40)/2 = 70°, dış açı x = 180-70 = 110°"}
}
assert (180 - 40) / 2 == 70 and 180 - 70 == 110
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("ok")

"""ÖRNEK ŞABLON — 'Bu hatayı yapma!' formatı (çarşamba). Yayınlanmaz; yeni hata bölümleri bunu örnek alır.
Yapı: giriş → SORU → YANLIŞ (✗) → DOĞRU (✓) → KURAL → mini soru → çıkış.  rule_count = 4"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../engine"))
from geo import *

def L(p): return [round(p[0], 1), round(p[1], 1)]
A, B, C = triangle_from_angles(60, 70, base=520, origin=(160, 560))
D = extend(B, C, 0.55)
pts = fit({"A": A, "B": B, "C": C, "D": D}, box=(80, 60, 920, 560))
assert abs(angle_at(pts["A"], pts["B"], pts["C"]) - 50) < 1e-6
assert abs(angle_at(pts["C"], pts["A"], pts["D"]) - 110) < 1e-6   # dış açı = 50 + 60
P_ = {k: L(v) for k, v in pts.items()}
# mini soru için ayrı ve ölçekli şekil: A = 45°, B = x = 80°, C'deki dış açı = 125°
Aq, Bq, Cq = triangle_from_angles(80, 55, base=520, origin=(160, 560)); Dq = extend(Bq, Cq, 0.55)
ptsq = fit({"A": Aq, "B": Bq, "C": Cq, "D": Dq}, box=(80, 60, 920, 560))
assert abs(angle_at(ptsq["A"], ptsq["B"], ptsq["C"]) - 45) < 1e-6 and abs(angle_at(ptsq["C"], ptsq["A"], ptsq["D"]) - 125) < 1e-6
Q_ = {k: L(v) for k, v in ptsq.items()}
base = [
  {"type": "poly", "pts": ["A", "B", "C"]},
  {"type": "seg", "from": "C", "to": "D", "dashed": True, "faint": True, "width": 3, "step": 0},
  {"type": "points", "names": ["A", "B", "C"], "off": {"A": [0, -30], "B": [-30, 30], "C": [0, 48]}, "step": 0},
  {"type": "angle", "at": "A", "from": "B", "to": "C", "color": "cyan", "label": "50°", "r": 54, "label_r": 92},
  {"type": "angle", "at": "B", "from": "C", "to": "A", "color": "magenta", "label": "60°", "r": 54, "label_r": 92, "step": 1},
  {"type": "angle", "at": "C", "from": "D", "to": "A", "color": "yellow", "label": "x", "r": 54, "label_r": 90, "step": 2}]
spec = {
  "topic": "Üçgende Dış Açı", "rule_count": 4, "format": "hata",
  "caption": "Dış açı sorularında en sık yapılan hata 👀 Sen de yapıyor muydun? Kaydet, sınavda hatırla 📌",
  "hashtags": ["#tyt", "#geometri", "#matematik", "#yks", "#dışaçı"],
  "scenes": [
    {"kind": "intro", "hook": "Bu soruda herkes yanılıyor!", "big": "BU HATAYI YAPMA", "accent": "HATAYI", "button": "KAYDET",
     "hook_style": "tuzak", "say": "Bu soruda herkes yanılıyor! Sen yanılma.", "sub_text": "Bu soruda herkes yanılıyor! Sen yanılma."},
    {"kind": "rule", "rule_index": 1, "badge": "SORU", "badge_color": "white", "title": "x kaç derece?", "points": P_, "items": base,
     "card": False, "say": "Soru şu: iks kaç derece?", "sub_text": "Soru şu: x kaç derece?"},
    {"kind": "rule", "rule_index": 2, "badge": "YANLIŞ", "badge_color": "red", "title": "x = 180° − (50° + 60°) = 70°", "points": P_,
     "items": base + [{"type": "mark", "at": [880, 120], "ok": False}],
     "note": "70° iç açıdır, dış açı değil!", "card": False,
     "say": "Çoğu kişi yüz seksenden çıkarır ve yetmiş bulur. Yanlış!", "sub_text": "Çoğu kişi 180'den çıkarır ve 70 bulur. Yanlış!"},
    {"kind": "rule", "rule_index": 3, "badge": "DOĞRU", "badge_color": "green", "title": "x = 50° + 60° = 110°", "points": P_,
     "items": base + [{"type": "mark", "at": [880, 120], "ok": True}],
     "formula": [["x = ", "white"], ["50°", "cyan"], [" + ", "white"], ["60°", "magenta"], [" = 110°", "green"]],
     "say": "Dış açı, komşu olmayan iki iç açının toplamı: yüz on!", "sub_text": "Dış açı, komşu olmayan iki iç açının toplamı: 110°!"},
    {"kind": "rule", "rule_index": 4, "badge": "KURAL", "title": "Dış açı kuralı", "points": P_, "items": base,
     "formula": [["x", "yellow"], [" = ", "white"], ["A", "cyan"], [" + ", "white"], ["B", "magenta"]],
     "note": "Komşu iç açıyı asla ekleme",
     "say": "Kural: dış açı, uzak iki iç açının toplamıdır.", "sub_text": "Kural: dış açı, uzak iki iç açının toplamıdır."},
    {"kind": "question", "title": "Sıra sende!", "countdown": False, "subtitle": "Cevabını yorumlara yaz!", "note": "Cevaplar yorumlarda!",
     "points": Q_, "items": base[:3] + [
       {"type": "angle", "at": "A", "from": "B", "to": "C", "color": "cyan", "label": "45°", "r": 54, "label_r": 92},
       {"type": "angle", "at": "C", "from": "D", "to": "A", "color": "yellow", "label": "125°", "r": 54, "label_r": 96, "step": 1},
       {"type": "angle", "at": "B", "from": "C", "to": "A", "color": "magenta", "label": "x", "r": 54, "label_r": 92, "step": 2}],
     "say": "Şimdi sıra sende! İks kaç derece? Cevabını yorumlara yaz!", "sub_text": "Şimdi sıra sende! x kaç derece? Cevabını yorumlara yaz!"},
    {"kind": "outro", "next": "Kenarortay", "say": "Kaydet, paylaş, takip et!"}],
  "answer": {"value": 80, "accept": ["80", "80°", "80 derece", "seksen"], "solution": "125° = 45° + x → x = 80°"}
}
assert spec["answer"]["value"] == 125 - 45
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("ok")

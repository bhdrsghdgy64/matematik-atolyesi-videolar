"""ÖRNEK ŞABLON — Görsel ispat (konuşmasız, müzikli). Pisagor: dört üçgen kayınca c² = a² + b² görünür.
Yeni görsel ispatlar bu yapıyı örnek alır: hareketli parçalar ('piece', t0/t1 ile zamanlı), show/hide ile beliren etiketler."""
import json, os
a, b = 230, 410; S = a + b; OX, OY = 180, 50
def P(*q): return [[OX + u, OY + v] for u, v in q]
T1 = P((0, 0), (a, 0), (0, b)); T2 = P((S, 0), (S, a), (a, 0)); T3 = P((S, S), (b, S), (S, a)); T4 = P((0, S), (0, b), (b, S))
MOVE0, MOVE1 = 6.4, 8.9
tri = lambda pts, col, to: {"type": "piece", "pts": pts, "fill": col, "alpha": 0.5, "from": {"x": 0, "y": 0}, "to": {"x": to[0], "y": to[1]}, "t0": MOVE0, "t1": MOVE1}
items = [
  {"type": "poly", "pts": ["Q1", "Q2", "Q3", "Q4"], "color": "white", "width": 4, "t0": 0.4, "t1": 1.2},
  dict(tri(T1, "cyan", (0, a)), show=1.4), dict(tri(T2, "magenta", (0, 0)), show=1.9),
  dict(tri(T3, "cyan", (-b, 0)), show=2.4), dict(tri(T4, "magenta", (a, -b)), show=2.9),
  {"type": "piece", "pts": P((a, 0), (S, a), (b, S), (0, b)), "fill": "yellow", "alpha": 0.28, "label": "c²", "size": 64, "show": 3.6, "hide": MOVE0},
  {"type": "piece", "pts": P((0, 0), (a, 0), (a, a), (0, a)), "fill": "yellow", "alpha": 0.28, "label": "a²", "size": 56, "show": MOVE1 + 0.3},
  {"type": "piece", "pts": P((a, a), (S, a), (S, S), (a, S)), "fill": "yellow", "alpha": 0.28, "label": "b²", "size": 64, "show": MOVE1 + 0.6},
]
pts = {"Q1": [OX, OY], "Q2": [OX + S, OY], "Q3": [OX + S, OY + S], "Q4": [OX, OY + S]}
# doğrulama: alanlar korunur → c² = a² + b²
c2 = a * a + b * b; assert abs(((S) ** 2 - 4 * (a * b / 2)) - c2) < 1e-9
spec = {
  "topic": "Görsel İspat", "rule_count": 1, "format": "ispat", "countdown": True,
  "caption": "Pisagor teoremi neden doğru? 4 üçgen yer değiştirince her şey ortada 🤯 Arkadaşına gönder 👇",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#pisagor", "#görselispat"],
  "scenes": [
    {"kind": "intro", "silent": True, "dur": 2.6, "hook": "Okulda bunu göstermediler", "big": "PİSAGOR NEDEN DOĞRU?", "accent": "PİSAGOR", "button": "İZLE",
     "hook_style": "merak", "sub": "Görsel ispat"},
    {"kind": "rule", "rule_index": 1, "badge": "GÖRSEL İSPAT", "title": "Aynı kare, aynı 4 üçgen", "silent": True, "dur": 14.5, "anim_end": 11.0,
     "points": pts, "items": items,
     "formula": [["a²", "yellow"], [" + ", "white"], ["b²", "yellow"], [" = ", "white"], ["c²", "yellow"]], "formula_size": 110,
     "note": "Üçgenler yer değiştirdi, boş alan değişmedi"},
    {"kind": "outro", "silent": True, "dur": 3.4, "title": "Arkadaşına gönder, kaydet!", "next": "Hızlı hesap hilesi"}]
}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("ok")

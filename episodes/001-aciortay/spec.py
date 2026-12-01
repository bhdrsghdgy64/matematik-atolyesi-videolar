"""Bölüm 001 — Üçgende Açıortay. Çalıştırınca aynı klasöre spec.json yazar ve geometriyi doğrular."""
import sys, os, json, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../engine"))
from geo import *

def L(p): return [round(p[0], 1), round(p[1], 1)]

# Kural 1: iç açıortay teoremi
A, B, C = triangle_from_angles(70, 45, base=700, origin=(150, 600))
D = bisector_foot(A, B, C)
pts1 = fit({"A": A, "B": B, "C": C, "D": D}, box=(120, 60, 880, 620))
A1, B1, C1, D1 = (pts1[k] for k in "ABCD")
assert abs(dist(A1, B1)/dist(A1, C1) - dist(B1, D1)/dist(D1, C1)) < 1e-6

# Kural 2: dış açıortay teoremi (AB > AC -> E, C'nin ötesinde)
A, B, C = triangle_from_angles(42, 75, base=360, origin=(100, 560))
b, c_ = dist(A, C), dist(A, B)
E = ((c_*C[0]-b*B[0])/(c_-b), (c_*C[1]-b*B[1])/(c_-b))
F = extend(B, A, 0.45)  # BA'nın A'dan sonraki uzantısı
pts2 = fit({"A": A, "B": B, "C": C, "E": E, "F": F}, box=(60, 60, 940, 620))
A2, B2, C2, E2, F2 = (pts2[k] for k in "ABCEF")
assert abs(dist(A2, B2)/dist(A2, C2) - dist(E2, B2)/dist(E2, C2)) < 1e-6
assert abs(angle_at(A2, F2, E2) - angle_at(A2, E2, C2)) < 1e-6  # AE dış açıyı ikiye böler

# Kural 3: açıortay üzerindeki nokta
V = P(150, 560); R1 = on_circle(V, 760, 0); R2 = on_circle(V, 760, 44); Bis = on_circle(V, 760, 22)
Pp = on_circle(V, 520, 22); H1 = foot(Pp, V, R1); H2 = foot(Pp, V, R2)
pts3 = {"O": V, "R1": R1, "R2": R2, "S": Bis, "P": Pp, "H": H1, "K": H2}
assert abs(dist(Pp, H1) - dist(Pp, H2)) < 1e-6

# Kural 4: iç teğet çember
A, B, C = triangle_from_angles(64, 50, base=700, origin=(150, 600))
I = incenter(A, B, C)
pts4 = fit({"A": A, "B": B, "C": C, "I": I}, box=(120, 60, 880, 640))
A4, B4, C4, I4 = (pts4[k] for k in "ABCI")
r4 = dist(I4, foot(I4, B4, C4))
assert abs(r4 - dist(I4, foot(I4, A4, C4))) < 1e-6
pts4.update({"Da": bisector_foot(A4, B4, C4), "Db": bisector_foot(B4, A4, C4), "Dc": bisector_foot(C4, A4, B4)})

# Kural 5: iki iç açıortay arası açı
A, B, C = triangle_from_angles(72, 54, base=700, origin=(150, 600))
I = incenter(A, B, C)
pts5 = fit({"A": A, "B": B, "C": C, "I": I}, box=(120, 60, 880, 620))
A5, B5, C5, I5 = (pts5[k] for k in "ABCI")
assert abs(angle_at(I5, B5, C5) - (90 + angle_at(A5, B5, C5)/2)) < 1e-6

# Mini soru: A = 40°, B = 80°, C = 60°  ->  x = m(BIC) = 90 + 40/2 = 110
A, B, C = triangle_from_angles(80, 60, base=700, origin=(150, 600))
I = incenter(A, B, C)
ptsq = fit({"A": A, "B": B, "C": C, "I": I}, box=(140, 60, 860, 600))
Aq, Bq, Cq, Iq = (ptsq[k] for k in "ABCI")
assert abs(angle_at(Aq, Bq, Cq) - 40) < 1e-6
ANSWER = 90 + 40/2
assert abs(angle_at(Iq, Bq, Cq) - ANSWER) < 1e-6 and ANSWER == 110

def P_(d): return {k: L(v) for k, v in d.items()}

spec = {
  "topic": "Üçgende Açıortay", "rule_count": 5,
  "caption": "Açıortay sorusu mu? Bu 5 kuralı kaydet 📌\n\nTYT ve AYT geometride açıortay soruları bu kurallarla çözülür. Mini sorunun cevabını yorumlara yaz! 👇",
  "hashtags": ["#tyt", "#ayt", "#geometri", "#matematik", "#yks", "#açıortay", "#yks2027"],
  "scenes": [
    {"kind": "intro", "hook": "Açıortay sorusu mu?", "big": "BU 5 KURALI", "accent": "5", "button": "KAYDET", "sub": "TYT • AYT Geometri",
     "say": "Açıortay sorusu mu? Bu beş kuralı hemen kaydet!"},
    {"kind": "rule", "rule_index": 1, "title": "İç açıortay teoremi", "points": P_(pts1),
     "items": [
       {"type": "poly", "pts": ["A", "B", "C"]},
       {"type": "points", "names": ["A", "B", "C"], "off": {"A": [0, -30], "B": [-30, 30], "C": [30, 30]}, "step": 0},
       {"type": "seg", "from": "A", "to": "D", "color": "white", "width": 4},
       {"type": "points", "names": ["D"], "off": {"D": [0, 48]}, "step": 1},
       {"type": "angle", "at": "A", "from": "B", "to": "D", "color": "yellow", "label": "α", "r": 70},
       {"type": "angle", "at": "A", "from": "D", "to": "C", "color": "yellow", "label": "α", "r": 70, "step": 2},
       {"type": "seg", "from": "A", "to": "B", "color": "cyan", "width": 7, "glow": True},
       {"type": "seg", "from": "B", "to": "D", "color": "cyan", "width": 7, "glow": True, "step": 3},
       {"type": "seg", "from": "A", "to": "C", "color": "magenta", "width": 7, "glow": True},
       {"type": "seg", "from": "D", "to": "C", "color": "magenta", "width": 7, "glow": True, "step": 4}],
     "formula": [["|AB|", "cyan"], [" : ", "white"], ["|AC|", "magenta"], [" = ", "white"], ["|BD|", "cyan"], [" : ", "white"], ["|DC|", "magenta"]], "formula_size": 70,
     "note": "Açıortay, karşı kenarı komşu kenarlar oranında böler",
     "say": "Birinci kural, iç açıortay teoremi: a be bölü a ce, be de bölü de ce'ye eşittir.", "sub_text": "Birinci kural, iç açıortay teoremi: AB / AC = BD / DC"},
    {"kind": "rule", "rule_index": 2, "title": "Dış açıortay teoremi", "points": P_(pts2),
     "items": [
       {"type": "poly", "pts": ["A", "B", "C"]},
       {"type": "points", "names": ["A", "B", "C"], "off": {"A": [-10, -30], "B": [-30, 30], "C": [0, 48]}, "step": 0},
       {"type": "seg", "from": "A", "to": "F", "dashed": True, "faint": True, "width": 3},
       {"type": "seg", "from": "C", "to": "E", "dashed": True, "faint": True, "width": 3, "step": 1},
       {"type": "seg", "from": "A", "to": "E", "color": "white", "width": 4},
       {"type": "points", "names": ["E"], "off": {"E": [10, 48]}, "step": 2},
       {"type": "angle", "at": "A", "from": "F", "to": "E", "color": "yellow", "label": "β", "r": 62},
       {"type": "angle", "at": "A", "from": "E", "to": "C", "color": "yellow", "label": "β", "r": 62, "step": 3},
       {"type": "seg", "from": "A", "to": "B", "color": "cyan", "width": 7, "glow": True},
       {"type": "seg", "from": "A", "to": "C", "color": "magenta", "width": 7, "glow": True, "step": 4}],
     "formula": [["|AB|", "cyan"], [" : ", "white"], ["|AC|", "magenta"], [" = ", "white"], ["|EB|", "white"], [" : ", "white"], ["|EC|", "white"]], "formula_size": 70,
     "note": "Dış açıortay, kenarı dıştan aynı oranda böler",
     "say": "İkinci kural, dış açıortay teoremi: a be bölü a ce, e be bölü e ce'ye eşittir.", "sub_text": "İkinci kural, dış açıortay teoremi: AB / AC = EB / EC"},
    {"kind": "rule", "rule_index": 3, "title": "Açıortay üzerindeki nokta", "points": P_(pts3),
     "items": [
       {"type": "seg", "from": "O", "to": "R1", "width": 5},
       {"type": "seg", "from": "O", "to": "R2", "width": 5, "step": 0},
       {"type": "seg", "from": "O", "to": "S", "dashed": True, "color": "yellow", "width": 4},
       {"type": "angle", "at": "O", "from": "R1", "to": "S", "color": "yellow", "r": 110, "label": "θ"},
       {"type": "angle", "at": "O", "from": "S", "to": "R2", "color": "yellow", "r": 110, "label": "θ", "step": 2},
       {"type": "points", "names": ["P"], "off": {"P": [30, -20]}},
       {"type": "seg", "from": "P", "to": "H", "color": "cyan", "width": 6, "glow": True},
       {"type": "seg", "from": "P", "to": "K", "color": "cyan", "width": 6, "glow": True, "step": 4},
       {"type": "right", "at": "H", "from": "O", "to": "P", "color": "white"},
       {"type": "right", "at": "K", "from": "O", "to": "P", "color": "white", "step": 5},
       {"type": "points", "names": ["H", "K"], "off": {"H": [0, 48], "K": [-34, -10]}, "step": 5},
       {"type": "tick", "from": "P", "to": "H", "color": "cyan", "n": 2},
       {"type": "tick", "from": "P", "to": "K", "color": "cyan", "n": 2, "step": 6}],
     "formula": [["|PH|", "cyan"], [" = ", "white"], ["|PK|", "cyan"]],
     "note": "Kollara inilen dikmeler eşittir",
     "say": "Üçüncü kural: açıortay üzerindeki her nokta, açının kollarına eşit uzaklıktadır."},
    {"kind": "rule", "rule_index": 4, "title": "Açıortaylar iç teğet çemberin merkezinde kesişir", "points": P_(pts4),
     "items": [
       {"type": "poly", "pts": ["A", "B", "C"]},
       {"type": "points", "names": ["A", "B", "C"], "off": {"A": [0, -30], "B": [-30, 30], "C": [30, 30]}, "step": 0},
       {"type": "seg", "from": "A", "to": "Da", "dashed": True, "color": "yellow", "width": 3},
       {"type": "seg", "from": "B", "to": "Db", "dashed": True, "color": "yellow", "width": 3, "step": 1},
       {"type": "seg", "from": "C", "to": "Dc", "dashed": True, "color": "yellow", "width": 3, "step": 1},
       {"type": "dot", "at": "I", "color": "yellow", "r": 11},
       {"type": "text", "at": [pts4["I"][0] + 28, pts4["I"][1] - 18], "text": "I", "color": "yellow", "step": 2},
       {"type": "circle", "center": "I", "r": round(r4, 1), "color": "cyan", "width": 5, "glow": True}],
     "formula": [["I", "yellow"], ["  →  iç teğet çemberin merkezi", "white"]], "formula_size": 52,
     "note": "I noktasının üç kenara uzaklığı eşit: r",
     "say": "Dördüncü kural: iç açıortaylar tek noktada kesişir. Bu nokta, iç teğet çemberin merkezidir."},
    {"kind": "rule", "rule_index": 5, "title": "İki iç açıortay arasındaki açı", "points": P_(pts5),
     "items": [
       {"type": "poly", "pts": ["A", "B", "C"]},
       {"type": "points", "names": ["A", "B", "C"], "off": {"A": [0, -30], "B": [-30, 30], "C": [30, 30]}, "step": 0},
       {"type": "angle", "at": "A", "from": "B", "to": "C", "color": "cyan", "label": "A", "r": 58},
       {"type": "seg", "from": "B", "to": "I", "color": "white", "width": 4},
       {"type": "seg", "from": "C", "to": "I", "color": "white", "width": 4, "step": 2},
       {"type": "text", "at": [pts5["I"][0], pts5["I"][1] - 26], "text": "I", "color": "gray", "step": 2},
       {"type": "angle", "at": "I", "from": "B", "to": "C", "color": "yellow", "r": 50, "label": "?", "label_r": 90}],
     "formula": [["m(BIC)", "yellow"], [" = 90° + ", "white"], ["A", "cyan"], ["/2", "white"]], "formula_size": 70,
     "note": "Dış açıortaylar için: 90° − A/2",
     "say": "Ve beşinci kural: iki iç açıortay arasındaki açı, doksan derece artı a bölü ikidir.", "sub_text": "Ve beşinci kural: iki iç açıortay arasındaki açı, 90° + A/2"},
    {"kind": "question", "title": "x kaç derece?", "points": P_(ptsq),
     "items": [
       {"type": "poly", "pts": ["A", "B", "C"]},
       {"type": "points", "names": ["A", "B", "C"], "off": {"A": [0, -30], "B": [-30, 30], "C": [30, 30]}, "step": 0},
       {"type": "angle", "at": "A", "from": "B", "to": "C", "color": "cyan", "label": "40°", "r": 58, "label_r": 100},
       {"type": "seg", "from": "B", "to": "I", "color": "white", "width": 4},
       {"type": "seg", "from": "C", "to": "I", "color": "white", "width": 4, "step": 2},
       {"type": "text", "at": [ptsq["I"][0], ptsq["I"][1] - 26], "text": "I", "color": "gray", "step": 2},
       {"type": "angle", "at": "I", "from": "B", "to": "C", "color": "magenta", "r": 50, "label": "x", "label_r": 88}],
     "note": "B ve C'den çizilenler açıortay",
     "say": "Şimdi sıra sende! x kaç derece? Cevabını yorumlara yaz!"},
    {"kind": "answer", "title": "x kaç derece?", "subtitle": "Cevap", "points": P_(ptsq),
     "items": "SAME_AS_QUESTION",
     "formula": [["x = ", "white"], ["110°", "green"]], "formula_size": 96,
     "note": "90° + 40°/2 = 110°",
     "say": "Cevap: yüz on derece! Doksan artı kırkın yarısı.", "sub_text": "Cevap: 110°! 90 + 40'ın yarısı."},
    {"kind": "outro", "next": "Kenarortay", "say": "Sınavdan önce tekrar için kaydet, paylaş, takip et!"}
  ]
}
spec["scenes"][7]["items"] = spec["scenes"][6]["items"]
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1)
print("spec.json yazıldı, geometri doğrulandı. Cevap:", ANSWER)

"""Bölüm 010 — Görsel ispat (salı), KONUŞMASIZ + müzikli: Pisagor, 4 eş üçgen yer değiştirir. Hikâye tarzı görünüm.
Ses anahtarı gerekmez. Üretim: python3 episodes/010-pisagor-ispat/render.py [--preview]"""
import json, os
from shapely.geometry import Polygon
from shapely.affinity import translate
from shapely.ops import unary_union

a, b = 230, 410; S = a + b; EPS = 1e-6           # dik kenarlar a, b; dış kare (a+b)
TRI = [                                            # köşeler, kayma, [başlangıç, bitiş] sn
    {"pts": [(0, 0), (a, 0), (0, b)],   "move": (0, a),  "mt": [11.6, 12.6]},
    {"pts": [(S, 0), (S, a), (a, 0)],   "move": (0, 0),  "mt": [0, 0]},
    {"pts": [(S, S), (b, S), (S, a)],   "move": (-b, 0), "mt": [10.4, 11.4]},
    {"pts": [(0, S), (0, b), (b, S)],   "move": (a, -b), "mt": [9.0, 10.2]},
]
SHOW = [3.9, 4.3, 4.7, 5.1]
# ---- doğrulama
sq = Polygon([(0, 0), (S, 0), (S, S), (0, S)]); P = [Polygon(t["pts"]) for t in TRI]
C2 = Polygon([(a, 0), (S, a), (b, S), (0, b)])
for t in P: assert abs(t.area - a * b / 2) < EPS                           # dört üçgen eş alanlı
for t in TRI:                                                              # her biri a, b dik kenarlı dik üçgen
    p, q, r = t["pts"]; u = (q[0]-p[0], q[1]-p[1]); v = (r[0]-p[0], r[1]-p[1])
    assert u[0]*v[0] + u[1]*v[1] == 0 and sorted([abs(u[0]+u[1]), abs(v[0]+v[1])]) == [a, b]
gap0 = sq.difference(unary_union(P)); assert gap0.symmetric_difference(C2).area < EPS
cs = list(C2.exterior.coords)                                              # ortadaki boşluk gerçekten kare, kenarı c
for i in range(4):
    e = (cs[i+1][0]-cs[i][0], cs[i+1][1]-cs[i][1]); f = (cs[(i+1)%4+1][0]-cs[(i+1)%4][0], cs[(i+1)%4+1][1]-cs[(i+1)%4][1])
    assert e[0]**2 + e[1]**2 == a*a + b*b and e[0]*f[0] + e[1]*f[1] == 0
Q = [translate(p, *t["move"]) for p, t in zip(P, TRI)]
gap1 = sq.difference(unary_union(Q))
A2 = Polygon([(0, 0), (a, 0), (a, a), (0, a)]); B2 = Polygon([(a, a), (S, a), (S, S), (a, S)])
assert gap1.symmetric_difference(unary_union([A2, B2])).area < EPS         # kalan boşluk = a² + b²
assert abs(gap0.area - gap1.area) < EPS and abs(C2.area - (a*a + b*b)) < EPS
for k in range(0, 4001):                                                   # kayarken üçgenler asla üst üste binmez / taşmaz
    T = 8.8 + k * 0.001; cur = []
    for p, t in zip(P, TRI):
        m0, m1 = t["mt"]; e = 0 if m1 == 0 else max(0, min(1, (T - m0) / (m1 - m0)))
        cur.append(translate(p, t["move"][0] * e, t["move"][1] * e))
    assert abs(unary_union(cur).area - 2 * a * b) < 1e-3 and unary_union(cur).difference(sq).area < 1e-3

spec = {
  "style": "story", "theme": "light", "silent": True, "renderer": "render.py",
  "topic": "Pisagor: Görsel İspat", "format": "ispat", "publish_date": "2026-12-15", "hook_style": "merak",
  "caption": "a² + b² = c²… Peki neden? 🤯 Formülü herkes ezbere biliyor, nedenini izle!\n\n"
             "Büyük bir karenin içine 4 eş dik üçgen koy: ortada kalan boşluk c². "
             "Şimdi yalnızca üçgenleri kaydır: boşluk bu kez a² + b². Kare aynı, üçgenler aynı, demek ki boşluk da aynı: a² + b² = c² ✅\n\n"
             "Bunu daha önce görmüş müydün? Yorumlara yaz, arkadaşına gönder, kaydetmeyi unutma 📌",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#pisagor", "#görselispat"],
  "yt_title": "Pisagor teoremi NEDEN doğru? Görsel ispat 🤯 #shorts", "tt_title": "Pisagor neden doğru? İzle",
  "geometry": {"a": a, "b": b, "tri": TRI, "show": SHOW},
  "total": 24.0,
  "captions": [[3.2, 6.2, "4 tane eş *dik* *üçgen*"], [6.2, 8.8, "Ortadaki boşluk: *c²*"], [8.8, 12.7, "Şimdi üçgenleri *kaydır*"],
               [12.7, 15.6, "Boşluk artık: *a²* + *b²*"], [15.6, 18.4, "Kare aynı, üçgenler aynı…"]],
}
json.dump(spec, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "spec.json"), "w"), ensure_ascii=False, indent=1); print("ok 010")

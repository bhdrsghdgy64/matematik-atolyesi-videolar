"""Bölüm 006 — Kural (pazar): Kenarortay ve ağırlık merkezi. Hikâye tarzı. Geometri kodla doğrulanır."""
import os, json, math
A, B, C = (420.0, 520.0), (200.0, 1180.0), (900.0, 1180.0)
mid = lambda P, Q: ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)
D, E, F = mid(B, C), mid(A, C), mid(A, B)
G = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
d = math.dist
for V, M in ((A, D), (B, E), (C, F)):              # G her kenarortay üzerinde ve 2:1 böler
    assert abs(d(V, G) - 2 * d(G, M)) < 1e-9 and abs(d(V, G) + d(G, M) - d(V, M)) < 1e-9
# dik üçgen: hipotenüse ait kenarortay = hipotenüsün yarısı
R, P2, Q2 = (230.0, 1180.0), (230.0, 560.0), (880.0, 1180.0)
M2 = mid(P2, Q2); assert abs(d(R, M2) - d(P2, Q2) / 2) < 1e-9
assert 18 * 2 / 3 == 12                            # mini soru: AD = 18 → AG = 12
L = lambda p: [round(p[0], 1), round(p[1], 1)]
PTS = {k: L(v) for k, v in dict(A=A, B=B, C=C, D=D, E=E, F=F, G=G, R=R, P=P2, Q=Q2, M=M2,
                                  r1=(R[0], R[1] - 40), r2=(R[0] + 40, R[1] - 40), r3=(R[0] + 40, R[1]),
                                  ag=((A[0] + G[0]) / 2, (A[1] + G[1]) / 2), gd=((G[0] + D[0]) / 2, (G[1] + D[1]) / 2)).items()}
TRI = [{"type": "poly", "pts": ["A", "B", "C"]},
       {"type": "label", "at": "A", "text": "A", "off": [0, -42], "color": "dim"},
       {"type": "label", "at": "B", "text": "B", "off": [-34, 34], "color": "dim"},
       {"type": "label", "at": "C", "text": "C", "off": [34, 34], "color": "dim"}]
spec = {
  "style": "story", "theme": "light", "topic": "Kenarortay", "format": "kural", "publish_date": "2026-12-06",
  "caption": "Kenarortay sorusu mu? Bu kuralları kaydet 📌\n\n"
             "• Kenarortay: köşeden karşı kenarın orta noktasına çizilen doğru parçası\n"
             "• Üç kenarortay tek noktada kesişir: ağırlık merkezi (G)\n"
             "• G her kenarortayı 2 : 1 böler → AG = 2·GD, AD = 3·GD\n"
             "• Dik üçgende hipotenüse ait kenarortay = hipotenüsün yarısı\n\n"
             "Sıra sende: AD = 18 ise AG kaç? Cevabını yorumlara yaz, doğru bilenleri tebrik edeceğiz!",
  "hashtags": ["#matematik", "#geometri", "#yks", "#tyt", "#ayt", "#kpss", "#lgs", "#reels", "#keşfet", "#kenarortay", "#ağırlıkmerkezi"],
  "yt_title": "Kenarortay: sınavda en çok sorulan 2:1 kuralı 📐 #shorts", "tt_title": "Kenarortay 2:1 kuralı",
  "first_comment": "AG kaç çıktı? 👇 Doğru bilenleri her akşam tebrik ediyoruz 🎯",
  "answer": {"value": 12, "accept": ["12", "on iki", "oniki", "AG=12", "AG = 12"], "solution": "AG = 2/3 · AD = 2/3 · 18 = 12"},
  "beats": [
    {"label": "KENARORTAY", "title": "Tanım",
     "text": "Bir üçgende bir köşeden, karşı kenarın tam ortasına bir çizgi çek. Buna kenarortay denir.",
     "hl": ["ortasına", "kenarortay"],
     "visual": {"type": "geo", "pts": PTS, "items": TRI + [
        {"type": "dot", "at": "D", "cue": {"at": "ortasına"}},
        {"type": "tick", "from": "B", "to": "D", "cue": {"at": "ortasına", "dt": 0.2}},
        {"type": "tick", "from": "D", "to": "C", "cue": {"at": "ortasına", "dt": 0.2}},
        {"type": "label", "at": "D", "text": "D", "off": [0, 50], "cue": {"at": "ortasına"}, "color": "dim"},
        {"type": "seg", "from": "A", "to": "D", "color": "gold", "w": 6, "cue": {"at": "çizgi"}}]}},
    {"label": "AĞIRLIK MERKEZİ", "title": "Tek nokta",
     "text": "Üç kenarortayı da çiz. Hepsi tek bir noktada buluşur. Bu noktaya ağırlık merkezi denir.",
     "hl": ["noktada", "ağırlık", "merkezi"],
     "visual": {"type": "geo", "pts": PTS, "items": TRI + [
        {"type": "seg", "from": "A", "to": "D", "color": "gold", "w": 5},
        {"type": "seg", "from": "B", "to": "E", "color": "gold", "w": 5, "cue": {"at": "üç"}},
        {"type": "seg", "from": "C", "to": "F", "color": "gold", "w": 5, "cue": {"at": "çiz"}},
        {"type": "dot", "at": "G", "r": 14, "cue": {"at": "noktada"}},
        {"type": "label", "at": "G", "text": "G", "off": [44, -10], "size": 56, "cue": {"at": "ağırlık"}}]}},
    {"label": "ORAN", "title": "İkiye bir",
     "text": "Ve ağırlık merkezi, her kenarortayı ikiye bir oranında böler. Köşeye yakın parça, iki kat uzundur.",
     "hl": ["ikiye", "bir", "iki", "kat"],
     "visual": {"type": "geo", "pts": PTS, "items": [dict(t, color="dim") for t in TRI] + [
        {"type": "dot", "at": "G", "r": 13},
        {"type": "label", "at": "G", "text": "G", "off": [44, -10], "size": 52},
        {"type": "seg", "from": "A", "to": "G", "color": "gold", "w": 9, "cue": {"at": "ikiye"}},
        {"type": "label", "at": "ag", "text": "2k", "off": [-70, 0], "size": 64, "color": "gold", "cue": {"at": "ikiye"}},
        {"type": "seg", "from": "G", "to": "D", "color": "ink", "w": 9, "cue": {"at": "bir"}},
        {"type": "label", "at": "gd", "text": "k", "off": [-56, 0], "size": 64, "cue": {"at": "bir"}}]}},
    {"label": "SINAVDA", "title": "Akılda kalsın",
     "text": "Yani a ge, ge de'nin iki katı. Bütün kenarortay ise, ge de'nin üç katı.",
     "sub": "Yani AG, GD'nin 2 katı. Bütün kenarortay ise, GD'nin 3 katı.", "hl": ["2", "3"],
     "visual": {"type": "lines", "y": 700, "gap": 190, "lines": [
        {"text": "AG = 2 · GD", "cue": {"at": "iki"}, "size": 110},
        {"text": "AD = 3 · GD", "cue": {"at": "üç"}, "size": 110, "color": "gold"}]}},
    {"label": "BONUS", "title": "Dik üçgende",
     "text": "Bonus kural: dik üçgende, hipotenüse çizilen kenarortay, hipotenüsün tam yarısıdır.",
     "hl": ["yarısıdır."],
     "visual": {"type": "geo", "pts": PTS, "items": [
        {"type": "poly", "pts": ["R", "P", "Q"]},
        {"type": "seg", "from": "r1", "to": "r2", "w": 3}, {"type": "seg", "from": "r2", "to": "r3", "w": 3},
        {"type": "dot", "at": "M", "cue": {"at": "hipotenüse"}},
        {"type": "seg", "from": "R", "to": "M", "color": "gold", "w": 6, "cue": {"at": "kenarortay,"}},
        {"type": "tick", "from": "P", "to": "M", "n": 2, "color": "gold", "cue": {"at": "yarısıdır"}},
        {"type": "tick", "from": "M", "to": "Q", "n": 2, "color": "gold", "cue": {"at": "yarısıdır"}},
        {"type": "tick", "from": "R", "to": "M", "n": 2, "color": "gold", "cue": {"at": "yarısıdır"}}]}},
    {"label": "SIRA SENDE", "text": "Şimdi sıra sende: a de on sekiz ise, a ge kaç? Cevabını yorumlara yaz.",
     "sub": "Şimdi sıra sende: AD = 18 ise, AG kaç? Cevabını yorumlara yaz.", "hl": ["AG", "yorumlara"],
     "visual": {"type": "lines", "y": 720, "gap": 200, "lines": [
        {"text": "AD = 18", "cue": {"at": "on"}, "size": 120},
        {"text": "AG = ?", "cue": {"at": "kaç"}, "size": 140, "color": "gold"}]}},
    {"label": "KAYDET", "text": "Kaydet, sınavdan önce bak. Takip etmeyi unutma.", "hl": ["kaydet,"],
     "visual": {"type": "end", "big": "2 : 1", "size": 260, "line": "ağırlık merkezi kuralı", "follow_cue": {"at": "takip"}}},
  ]}
json.dump(spec, open(os.path.join(os.path.dirname(__file__), "spec.json"), "w"), ensure_ascii=False, indent=1); print("ok 006")

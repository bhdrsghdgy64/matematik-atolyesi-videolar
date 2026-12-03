"""Hikâye tarzı video motoru (v2, 3 Aralık 2026 — kullanıcının referans videosuna göre).
- Ses: metnin tamamı ElevenLabs'te TEK PARÇA okunur (with-timestamps); kelime zamanları gelir.
- Görüntü: siyah/altın, ekranda tek odak; her görsel söylendiği kelimede belirir (cue).
- Altyazı: 2-4 kelime, anahtar kelime altın rengi, kutusuz.

  python3 engine/story.py episodes/NNN-...            # ses + video + kontrol -> out/final.mp4, report.json
  python3 engine/story.py episodes/NNN-... --preview  # tahmini zamanlamayla her bölümün son karesi -> out/preview.png

Spec (spec.json, "style": "story"):
  beats: [{text, sub?, hl?: [kelime...], label?, title?, visual: {...}}]
  visual türleri: big, square, lines, graph, end   (aşağıda draw_* fonksiyonlarına bakın)
  cue: {"at": "kelime-başı", "n": kaçıncı geçiş (1)}  -> o kelimenin söylendiği an
"""
import os, sys, json, math, re, base64, subprocess, random, urllib.request
import cairo

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
W, H, FPS = 1080, 1920, 30
SERIF, SANS, MONO = "Lora", "Montserrat", "DejaVu Sans Mono"
GOLD = (0.96, 0.62, 0.16); GOLD2 = (1.0, 0.78, 0.38); INK = (0.95, 0.93, 0.89); DIM = (0.55, 0.5, 0.44); SHADOW = (0, 0, 0, 0.55)
THEME = {"name": "dark"}


def set_theme(name):
    """'dark' (siyah/altın, varsayılan) veya 'light' (beyaz kâğıt/koyu altın)."""
    global GOLD, GOLD2, INK, DIM, SHADOW
    THEME["name"] = name
    if name == "light":
        GOLD = (0.84, 0.47, 0.0); GOLD2 = (0.66, 0.36, 0.0); INK = (0.11, 0.1, 0.09); DIM = (0.46, 0.43, 0.39); SHADOW = (1, 1, 1, 0.0)
    else:
        GOLD = (0.96, 0.62, 0.16); GOLD2 = (1.0, 0.78, 0.38); INK = (0.95, 0.93, 0.89); DIM = (0.55, 0.5, 0.44); SHADOW = (0, 0, 0, 0.55)
LEAD_OUT = 1.6  # son kelimeden sonra kalan süre


def ease(t): t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def back(t, k=1.7): t = max(0.0, min(1.0, t)); return 1 + (k + 1) * (t - 1) ** 3 + k * (t - 1) ** 2


# ------------------------------------------------------------------ ses (ElevenLabs, tek parça)
def tts_full(text, out_mp3):
    key = os.environ["ELEVENLABS_API_KEY"]; vid = os.environ["ELEVENLABS_VOICE_ID"]
    model = os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")
    body = {"text": text, "model_id": model,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True, "speed": 1.05}}
    if "multilingual_v2" not in model: body["language_code"] = "tr"
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), headers={"xi-api-key": key, "Content-Type": "application/json"})
    try:
        d = json.loads(urllib.request.urlopen(req, timeout=180).read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ElevenLabs hatası {e.code}: {e.read().decode()[:400]}")
    open(out_mp3, "wb").write(base64.b64decode(d["audio_base64"]))
    al = d["alignment"]; return al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]


def words_from_alignment(chars, st, en):
    words = []; cur = ""; t0 = None; t1 = None
    for ch, a, b in zip(chars, st, en):
        if ch.isspace():
            if cur: words.append((cur, t0, t1)); cur = ""
            continue
        if not cur: t0 = a
        cur += ch; t1 = b
    if cur: words.append((cur, t0, t1))
    return words


def norm(w): return re.sub(r"[^a-zçğıöşü0-9]", "", w.replace("İ", "i").replace("I", "ı").lower())


# ------------------------------------------------------------------ zaman çizelgesi
def timeline(spec, words):
    """words: tüm metnin [(kelime, t0, t1)]. Her bölümün başlangıcı, cue zamanları ve altyazı kelimeleri."""
    k = 0; beats = []
    for b in spec["beats"]:
        n = len(b["text"].split()); ws = words[k:k + n]; k += n
        assert len(ws) == n, "kelime hizalaması tutmadı"
        beats.append({"spec": b, "words": ws})
    for i, bt in enumerate(beats):
        bt["t0"] = 0.0 if i == 0 else beats[i]["words"][0][1] - 0.15
    for i, bt in enumerate(beats):
        bt["t1"] = beats[i + 1]["t0"] if i + 1 < len(beats) else bt["words"][-1][2] + LEAD_OUT
    for bt in beats:
        bt["subs"] = sub_groups(bt)
    return beats, beats[-1]["t1"]


def cue_time(bt, cue, default=None):
    """cue: {'at': kelime başı, 'n': kaçıncı} ya da {'t': bölüm başından sn}. Döner: mutlak zaman."""
    if cue is None: return default
    if "t" in cue: return bt["t0"] + cue["t"]
    want = norm(cue["at"]); n = cue.get("n", 1)
    for w, a, b in bt["words"]:
        if norm(w).startswith(want):
            n -= 1
            if n == 0: return a + cue.get("dt", 0.0)
    raise SystemExit(f"cue bulunamadı: {cue} / {bt['spec']['text']}")


def sub_groups(bt):
    sp = bt["words"]; disp = (bt["spec"].get("sub") or bt["spec"]["text"]).split()
    hl = {norm(h) for h in bt["spec"].get("hl", [])}
    out = []; m = len(sp)
    for i, w in enumerate(disp):  # gösterilen kelimeyi orantılı olarak konuşulan kelimeye eşle
        j = min(m - 1, int(i * m / len(disp))); j2 = min(m - 1, max(j, int((i + 1) * m / len(disp)) - 1))
        out.append([sp[j][1], sp[j2][2], w, norm(w.strip("*")) in hl or (w.startswith("*") and w.rstrip(".,!?:;").endswith("*"))])
    groups = []; cur = []
    for item in out:
        txt = " ".join(x[2] for x in cur + [item])
        if cur and (len(cur) >= 4 or len(txt) > 24): groups.append(cur); cur = []
        cur.append(item)
        if re.search(r"[.!?,:;…]$", item[2].strip("*")): groups.append(cur); cur = []
    if cur: groups.append(cur)
    res = []
    for g in groups:
        res.append({"t0": g[0][0], "t1": g[-1][1], "words": [(x[0], x[2].strip("*"), x[3]) for x in g]})
    for a, b in zip(res, res[1:]): a["t1"] = max(a["t1"], min(b["t0"], a["t1"] + 0.6))
    return res


# ------------------------------------------------------------------ çizim yardımcıları
def face(x, fam, size, bold=False, italic=False):
    x.select_font_face(fam, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); x.set_font_size(size)


def text(x, s, cx, y, size, col=None, a=1.0, fam=SERIF, bold=False, italic=False, align="center", glow=0.0, track=0.0):
    face(x, fam, size, bold, italic); col = INK if col is None else col
    w = x.text_extents(s).x_advance + track * max(0, len(s) - 1)
    sx = cx - w / 2 if align == "center" else (cx - w if align == "right" else cx)
    if THEME["name"] == "light": glow *= 0.35
    if glow > 0:
        for k_, al in ((10, 0.05), (6, 0.08), (3, 0.12)):
            x.set_source_rgba(*col, al * a * glow); x.set_line_width(k_ * 2); x.set_line_join(cairo.LINE_JOIN_ROUND)
            x.move_to(sx, y); _show(x, s, track, path=True); x.stroke()
    x.set_source_rgba(*col, a); x.move_to(sx, y); _show(x, s, track); x.new_path()
    return w


def _show(x, s, track, path=False):
    if track == 0:
        (x.text_path if path else x.show_text)(s); return
    for ch in s:
        X, Y = x.get_current_point(); (x.text_path if path else x.show_text)(ch)
        x.move_to(X + x.text_extents(ch).x_advance + track, Y)


def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); x = cairo.Context(s)
    if THEME["name"] == "light":
        g = cairo.RadialGradient(540, 820, 60, 540, 900, 1300)
        g.add_color_stop_rgb(0, 1.0, 0.995, 0.98); g.add_color_stop_rgb(0.65, 0.975, 0.965, 0.945); g.add_color_stop_rgb(1, 0.92, 0.905, 0.875)
        x.set_source(g); x.paint(); rng = random.Random(1)
        for _ in range(9000):
            X, Y = rng.uniform(0, W), rng.uniform(0, H); x.set_source_rgba(0.3, 0.22, 0.1, rng.uniform(0.01, 0.03)); x.rectangle(X, Y, 1.5, 1.5); x.fill()
        return s
    g = cairo.RadialGradient(540, 820, 60, 540, 900, 1250)
    g.add_color_stop_rgb(0, 0.105, 0.082, 0.058); g.add_color_stop_rgb(0.6, 0.045, 0.036, 0.028); g.add_color_stop_rgb(1, 0.02, 0.016, 0.013)
    x.set_source(g); x.paint()
    rng = random.Random(1)  # hafif film greni
    for _ in range(9000):
        X, Y = rng.uniform(0, W), rng.uniform(0, H); x.set_source_rgba(1, 0.9, 0.7, rng.uniform(0.01, 0.035)); x.rectangle(X, Y, 1.5, 1.5); x.fill()
    return s


_FL = []


def floaters(x, T):
    if not _FL:
        r = random.Random(5)
        for _ in range(22): _FL.append((r.uniform(30, W - 30), r.uniform(0, H + 200), r.uniform(10, 26), r.choice("0123456789"), r.uniform(30, 70), r.uniform(0, 6.3)))
    for X0, Y0, sp, ch, size, ph in _FL:
        y = (Y0 - sp * T) % (H + 200) - 100; a = (0.05 + 0.03 * math.sin(T * 0.8 + ph)) * (1.3 if THEME["name"] == "light" else 1)
        text(x, ch, X0, y, size, GOLD, a)


def header(x, bt, t, prev_label):
    x.arc(72, 85, 7, 0, 2 * math.pi); x.set_source_rgba(*GOLD, 0.9); x.fill()
    text(x, "MATEMATİK ATÖLYESİ", 92, 92, 21, DIM, 0.9, fam=MONO, align="left", track=2.5)
    sp = bt["spec"]; e = ease((t - bt["t0"]) / 0.4)
    if sp.get("label"):
        a = 1.0 if sp.get("label") == prev_label else e
        w = text(x, sp["label"], 60, 150, 19, GOLD, 0.75 * a, fam=MONO, align="left", track=3)
        x.set_source_rgba(*GOLD, 0.45 * a); x.rectangle(60, 164, min(w, 120) * e if a < 1 else min(w, 120), 2); x.fill()
    if sp.get("title"):
        text(x, sp["title"], 60, 238, 50, INK, e, italic=True, align="left")


def subtitles(x, bt, t):
    for g in bt["subs"]:
        if not (g["t0"] - 0.05 <= t < g["t1"] + 0.05): continue
        face(x, SANS, 56, bold=True); sp = x.text_extents(" ").x_advance
        ws = [(w, x.text_extents(w).x_advance, hl, a0) for a0, w, hl in g["words"]]
        tot = sum(w_ for _, w_, _, _ in ws) + sp * (len(ws) - 1); sx = 540 - tot / 2; y = 1590
        k = 0.92 + 0.08 * back((t - g["t0"]) / 0.18)
        x.save(); x.translate(540, y - 18); x.scale(k, k); x.translate(-540, -(y - 18))
        for w, w_, hl, a0 in ws:
            col = GOLD if hl else INK; a = 1.0 if t >= a0 - 0.02 else (0.4 if THEME["name"] == "light" else 0.55)
            if SHADOW[3] > 0: x.set_source_rgba(*SHADOW[:3], SHADOW[3] * a); x.move_to(sx + 2, y + 3); x.show_text(w)
            x.set_source_rgba(*col, a); x.move_to(sx, y); x.show_text(w); sx += w_ + sp
        x.restore(); x.new_path(); return


# ------------------------------------------------------------------ görseller (odak alanı ~ y 380..1400)
def draw_big(x, v, bt, t, a):
    """v: {seq: [{text, cue?, size?, color?, caption?}]} — sırayla değişen büyük yazı/sayı (ortada)."""
    seq = v["seq"]; times = [cue_time(bt, s.get("cue"), bt["t0"] + 0.1) for s in seq]
    cur = max([i for i, tt in enumerate(times) if t >= tt] or [0]); s = seq[cur]; tt = times[cur]
    p = (t - tt) / 0.35; k = 0.85 + 0.15 * back(p); al = min(1, max(0, p * 2.5)) if t >= tt else 0
    if cur > 0 and p < 0.5:  # öncekinin sönmesi
        ps = seq[cur - 1]; text(x, ps["text"], 540, v.get("y", 960), ps.get("size", 300), _c(ps), a * (1 - p * 2), glow=1)
    x.save(); cy = v.get("y", 960) - s.get("size", 300) * 0.35; x.translate(540, cy); x.scale(k, k); x.translate(-540, -cy)
    text(x, s["text"], 540, v.get("y", 960), s.get("size", 300), _c(s), a * al, glow=1.0)
    x.restore()
    if s.get("caption"):
        text(x, s["caption"], 540, v.get("y", 960) + 120, 46, DIM, a * ease((t - tt - 0.2) / 0.4), italic=True)


def _c(s): return {"gold": GOLD, "ink": INK, "dim": DIM}.get(s.get("color", "gold"), GOLD)


def draw_square(x, v, bt, t, a):
    """v: {pieces: [{rect: [x0,y0,x1,y1] (0..1 birim), label, cue}], size} — parçalar söylendiği an dolar."""
    S = v.get("size", 600); X0, Y0 = 540 - S / 2, v.get("y", 560)
    e0 = ease((t - bt["t0"]) / 0.5)
    x.set_source_rgba(*GOLD, 0.7 * a * e0); x.set_line_width(3); x.rectangle(X0, Y0, S, S); x.stroke()
    shades = [0.85, 0.65, 0.5, 0.4, 0.32, 0.26, 0.22, 0.2]
    for i, pc in enumerate(v["pieces"]):
        tt = cue_time(bt, pc.get("cue"), bt["t0"]) if pc.get("cue") else None
        if tt is None or t < tt: continue
        p = ease((t - tt) / 0.35); r = pc["rect"]
        rx, ry, rw, rh = X0 + r[0] * S, Y0 + r[1] * S, (r[2] - r[0]) * S, (r[3] - r[1]) * S
        x.save(); x.translate(0, (1 - p) * -30)
        x.set_source_rgba(*GOLD, shades[pc.get("shade", i) % 8] * 0.55 * a * p); x.rectangle(rx + 3, ry + 3, rw - 6, rh - 6); x.fill()
        x.set_source_rgba(*GOLD2, 0.9 * a * p); x.set_line_width(2); x.rectangle(rx + 3, ry + 3, rw - 6, rh - 6); x.stroke()
        if pc.get("label"): text(x, pc["label"], rx + rw / 2, ry + rh / 2 + pc.get("ls", 60) * 0.35, pc.get("ls", 60), INK, a * p)
        x.restore()


def draw_lines(x, v, bt, t, a):
    """v: {lines: [{text, cue, size?, color?}], y, gap} — satır satır beliren denklemler."""
    y = v.get("y", 620); gap = v.get("gap", 130)
    for i, ln in enumerate(v["lines"]):
        tt = cue_time(bt, ln.get("cue"), bt["t0"] + 0.1)
        if t < tt: continue
        p = (t - tt) / 0.35; k = 0.9 + 0.1 * back(p); yy = y + i * gap; size = ln.get("size", 84)
        x.save(); x.translate(540, yy - size * 0.35); x.scale(k, k); x.translate(-540, -(yy - size * 0.35))
        text(x, ln["text"], 540, yy, size, _c(ln) if ln.get("color") else INK, a * min(1, p * 2.5), glow=0.6 if ln.get("color") == "gold" else 0)
        x.restore()


def draw_graph(x, v, bt, t, a):
    """v: {values: [..], cues: [cue|None...], top: 1, line_cue, fmt} — kısmi toplamların grafiği + üstte büyük sayaç."""
    vals = v["values"]; L, R, B, T = 150, 930, 1250, 700
    cues = v.get("cues", []); times = []
    for i in range(len(vals)):
        c_ = cues[i] if i < len(cues) else None
        times.append(cue_time(bt, c_) if c_ else (times[-1] + v.get("step", 0.28) if times else bt["t0"] + 0.3))
    x.set_source_rgba(*DIM, 0.35 * a); x.set_line_width(2); x.move_to(L, B); x.line_to(R, B); x.stroke()
    if v.get("xlabel_title"): text(x, v["xlabel_title"], 540, B + 100, 26, DIM, a, fam=MONO, track=3)
    lt = cue_time(bt, v.get("line_cue"), bt["t0"] + 0.3)
    if t >= lt:
        e = ease((t - lt) / 0.6); yy = B - (B - T) * v.get("line_value", 1.0)
        x.set_dash([14, 10]); x.set_source_rgba(*GOLD, 0.8 * a * e); x.set_line_width(3); x.move_to(L, yy); x.line_to(L + (R - L) * e, yy); x.stroke(); x.set_dash([])
        text(x, v.get("line_label", "1"), L - 40, yy + 16, 48, GOLD, a * e)
    pts = [(L + (R - L) * (i + 0.5) / len(vals), B - (B - T) * val) for i, val in enumerate(vals)]
    shown = [i for i, tt in enumerate(times) if t >= tt]
    if shown:
        n = shown[-1]; frac = min(1, (t - times[n]) / 0.25)
        x.set_source_rgba(*GOLD, a); x.set_line_width(4); x.set_line_join(cairo.LINE_JOIN_ROUND)
        x.move_to(*pts[0])
        for i in range(1, n + 1):
            if i < n: x.line_to(*pts[i])
            else: x.line_to(pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * frac, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * frac)
        x.stroke()
        for i in shown:
            if v.get("xlabels"): text(x, str(v["xlabels"][i]), pts[i][0], B + 48, 30, DIM, a, fam=MONO)
            x.arc(*pts[i], 7 if i < n else 7 + 5 * (1 - frac), 0, 2 * math.pi); x.set_source_rgba(*(INK if i < n else GOLD2), a); x.fill()
        txt = v["labels"][n] if v.get("labels") else str(vals[n])
        text(x, txt, 540, 560, 170, GOLD, a * min(1, (t - times[n]) / 0.15), glow=1.0)


def draw_end(x, v, bt, t, a):
    e = ease((t - bt["t0"]) / 0.6)
    text(x, v.get("big", "?"), 540, 900, v.get("size", 280), GOLD, a * e, glow=1.0)
    text(x, v.get("line", ""), 540, 1080, 48, INK, a * ease((t - bt["t0"] - 0.5) / 0.5), italic=True)
    if v.get("follow_cue"):
        tt = cue_time(bt, v["follow_cue"]); e2 = ease((t - tt) / 0.5)
        if t >= tt:
            text(x, "TAKİP ET", 540, 1260, 40, GOLD, a * e2, fam=MONO, track=6)
            x.set_source_rgba(*GOLD, 0.6 * a * e2); x.rectangle(540 - 110 * e2, 1280, 220 * e2, 2); x.fill()


def draw_geo(x, v, bt, t, a):
    """v: {pts: {ad: [x, y]} (ekran koordinatı), items: [...]} — üçgen/doğru parçası çizimleri, söylenen kelimede belirir.
    item türleri: poly {pts}, seg {from, to, dash?}, dot {at, r?}, label {at, text, off?, size?}, tick {from, to, n?}.
    Ortak: cue (yoksa bölüm başında sırayla), color: gold|ink|dim, w (çizgi kalınlığı)."""
    P = v["pts"]; base = bt["t0"] + 0.15
    for i, it in enumerate(v["items"]):
        tt = cue_time(bt, it.get("cue"), base + 0.12 * i)
        if t < tt: continue
        p = (t - tt) / 0.5; e = ease(p); col = {"gold": GOLD, "ink": INK, "dim": DIM}.get(it.get("color", "ink"), INK)
        x.set_line_cap(cairo.LINE_CAP_ROUND); x.set_line_join(cairo.LINE_JOIN_ROUND); typ = it["type"]
        if typ in ("seg", "poly"):
            pts = [P[it["from"]], P[it["to"]]] if typ == "seg" else [P[q] for q in it["pts"]] + [P[it["pts"][0]]]
            L = [math.dist(pts[k], pts[k + 1]) for k in range(len(pts) - 1)]; rem = sum(L) * e
            if it.get("dash"): x.set_dash([16, 12])
            x.move_to(*pts[0])
            for k, l in enumerate(L):
                if rem <= 0: break
                f = min(1, rem / l); A_, B_ = pts[k], pts[k + 1]; x.line_to(A_[0] + (B_[0] - A_[0]) * f, A_[1] + (B_[1] - A_[1]) * f); rem -= l
            x.set_source_rgba(*col, a); x.set_line_width(it.get("w", 5)); x.stroke(); x.set_dash([])
        elif typ == "dot":
            Q = P[it["at"]]; r = it.get("r", 11) * (0.6 + 0.4 * back(p))
            x.arc(Q[0], Q[1], r, 0, 2 * math.pi); x.set_source_rgba(*col, a * min(1, p * 3)); x.fill()
        elif typ == "label":
            Q = P[it["at"]]; o = it.get("off", [0, -30]); sz = it.get("size", 46)
            text(x, it["text"], Q[0] + o[0], Q[1] + o[1] + sz * 0.35, sz, col, a * min(1, p * 2.5), italic=it.get("italic", False))
        elif typ == "tick":
            A_, B_ = P[it["from"]], P[it["to"]]; M = ((A_[0] + B_[0]) / 2, (A_[1] + B_[1]) / 2)
            d = (B_[0] - A_[0], B_[1] - A_[1]); n_ = math.hypot(*d); u = (d[0] / n_, d[1] / n_); nr = (-u[1], u[0])
            for k in range(it.get("n", 1)):
                o = (k - (it.get("n", 1) - 1) / 2) * 12; C_ = (M[0] + u[0] * o, M[1] + u[1] * o)
                x.move_to(C_[0] - nr[0] * 16, C_[1] - nr[1] * 16); x.line_to(C_[0] + nr[0] * 16, C_[1] + nr[1] * 16)
            x.set_source_rgba(*col, a * e); x.set_line_width(4); x.stroke()


DRAW = {"big": draw_big, "square": draw_square, "lines": draw_lines, "graph": draw_graph, "end": draw_end, "geo": draw_geo}


def frame(x, bg, beats, i, t):
    bt = beats[i]; x.set_source_surface(bg); x.paint(); floaters(x, t)
    prev_label = beats[i - 1]["spec"].get("label") if i > 0 else None
    header(x, bt, t, prev_label)
    fin = ease((t - bt["t0"]) / 0.3); fout = 1 - ease((t - (bt["t1"] - 0.22)) / 0.22) if i + 1 < len(beats) else 1
    a = min(fin, fout); z = 1 + 0.025 * (t - bt["t0"]) / max(0.1, bt["t1"] - bt["t0"])
    x.save(); x.translate(540, 900); x.scale(z, z); x.translate(-540, -900)
    DRAW[bt["spec"]["visual"]["type"]](x, bt["spec"]["visual"], bt, t, a)
    x.restore()
    subtitles(x, bt, t)


def render(beats, total, out, preview=None):
    bg = make_bg(); surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); x = cairo.Context(surf)
    if preview:
        cols = min(4, len(beats)); rows = math.ceil(len(beats) / cols); s = 0.3
        sh = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * s * cols), int(H * s * rows)); sx = cairo.Context(sh)
        for i, bt in enumerate(beats):
            frame(x, bg, beats, i, bt["t1"] - 0.3 if i + 1 < len(beats) else bt["t1"] - 0.05)
            sx.save(); sx.translate((i % cols) * W * s, (i // cols) * H * s); sx.scale(s, s); sx.set_source_surface(surf); sx.paint(); sx.restore()
        sh.write_to_png(preview); return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    for f in range(int(round(total * FPS))):
        t = f / FPS
        while i + 1 < len(beats) and t >= beats[i + 1]["t0"]: i += 1
        frame(x, bg, beats, i, t); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    if ff.returncode: raise SystemExit("ffmpeg hata verdi")


def mix(silent, voice_mp3, total, out):
    music = os.path.join(ROOT, "assets/music.m4a")
    fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,loudnorm=I=-14:TP=-1.5,aresample=48000,apad=whole_dur={total},asplit=2[vo][sc];"
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},afade=t=in:d=0.5,afade=t=out:st={total-1.2}:d=1.2,volume=0.45[bg];"
          "[bg][sc]sidechaincompress=threshold=0.03:ratio=5:attack=30:release=400[duck];"
          "[duck][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[aout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", voice_mp3, "-stream_loop", "-1", "-i", music, "-filter_complex", fc,
                    "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(total), out], check=True)


def main():
    ep = os.path.abspath(sys.argv[1]); out = os.path.join(ep, "out"); os.makedirs(out, exist_ok=True)
    if os.path.exists(os.path.join(ep, "spec.py")): subprocess.run([sys.executable, os.path.join(ep, "spec.py")], check=True)
    spec = json.load(open(os.path.join(ep, "spec.json")))
    set_theme(spec.get("theme") or json.load(open(os.path.join(ROOT, "config.json"))).get("story_theme", "dark"))
    full = " ".join(b["text"] for b in spec["beats"])
    if "--preview" in sys.argv:  # tahmini zamanlama: kelime başına 0.42 sn
        words = []; t = 0.3
        for w in full.split(): words.append((w, t, t + 0.36)); t += 0.42 + (0.25 if re.search(r"[.!?]$", w) else 0)
        beats, total = timeline(spec, words); render(beats, total, None, preview=os.path.join(out, "preview.png"))
        print(os.path.join(out, "preview.png"), f"tahmini süre {total:.1f} sn"); return
    mp3 = os.path.join(out, "voice_full.mp3"); al = os.path.join(out, "alignment.json")
    if not (os.path.exists(mp3) and os.path.exists(al) and json.load(open(al)).get("text") == full):
        ch, st, en = tts_full(full, mp3); json.dump({"text": full, "chars": ch, "start": st, "end": en}, open(al, "w"), ensure_ascii=False)
    A = json.load(open(al)); words = words_from_alignment(A["chars"], A["start"], A["end"])
    assert len(words) == len(full.split()), (len(words), len(full.split()))
    beats, total = timeline(spec, words)
    json.dump({"total": total, "beats": [{"t0": b["t0"], "t1": b["t1"], "label": b["spec"].get("label")} for b in beats]}, open(os.path.join(out, "timing.json"), "w"), indent=1)
    render(beats, total, None, preview=os.path.join(out, "preview.png"))
    silent = os.path.join(out, "silent.mp4"); render(beats, total, silent)
    final = os.path.join(out, "final.mp4"); mix(silent, mp3, total, final); os.remove(silent)
    # kontrol: bölüm bölüm yazıya dök
    sys.path.insert(0, HERE); import voice, librosa, difflib
    wav = os.path.join(out, "check.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", "16000", wav], check=True)
    y, _ = librosa.load(wav, sr=16000); rep = []
    for b in beats:
        a_, b_ = max(0, b["words"][0][1] - 0.1), b["words"][-1][2] + 0.25
        r = voice.recognizer(); s = r.create_stream(); s.accept_waveform(16000, y[int(a_ * 16000):int(b_ * 16000)]); r.decode_stream(s)
        sim = difflib.SequenceMatcher(None, voice.norm(b["spec"]["text"]), voice.norm(s.result.text)).ratio()
        rep.append({"say": b["spec"]["text"], "heard": s.result.text, "clarity": round(sim, 3)})
    os.remove(wav)
    report = {"duration": round(total, 2), "min_clarity": min(r["clarity"] for r in rep), "scenes": rep, "engine": "story/elevenlabs"}
    json.dump(report, open(os.path.join(out, "report.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"final": final, "duration": report["duration"], "min_clarity": report["min_clarity"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()

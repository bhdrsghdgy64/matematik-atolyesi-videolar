"""Matematik Atölyesi video motoru.
Senaryo (spec.json) + sahne zamanlaması (timing.json) -> sessiz dikey video (1080x1920, 30 fps).

Kullanım:
  python3 render.py spec.json timing.json out.mp4
  python3 render.py spec.json timing.json --preview preview.png   # her sahnenin son halini tek resimde gösterir
"""
import sys, json, math, subprocess, cairo

W, H, FPS = 1080, 1920, 30
FONT = "Poppins"
COL = {
    "white": (1, 1, 1), "gray": (0.55, 0.58, 0.69), "cyan": (0.16, 0.77, 0.96),
    "magenta": (1.0, 0.24, 0.6), "yellow": (1.0, 0.76, 0.2), "green": (0.24, 0.86, 0.52),
    "orange": (1.0, 0.55, 0.2), "purple": (0.66, 0.5, 1.0), "blue": (0.35, 0.55, 1.0),
    "dim": (0.35, 0.39, 0.52),
    "red": (1.0, 0.3, 0.3),
}
DIAG_X, DIAG_Y = 40, 470  # diyagram alanı sol üst köşesi (1000x760)
THEME = {"name": "dark", "ink": (1, 1, 1)}
DARK_COL = dict(COL)
LIGHT_COL = {
    "white": (0.07, 0.09, 0.2), "gray": (0.42, 0.45, 0.55), "cyan": (0.0, 0.45, 0.8), "magenta": (0.85, 0.12, 0.45),
    "yellow": (0.93, 0.58, 0.0), "green": (0.05, 0.6, 0.3), "orange": (0.9, 0.4, 0.05), "purple": (0.45, 0.3, 0.85),
    "blue": (0.15, 0.35, 0.85), "dim": (0.6, 0.63, 0.7), "red": (0.85, 0.15, 0.15),
}


def set_theme(name):
    """'dark' (lacivert) veya 'light' (beyaz). Renk adları temaya göre karşılık bulur."""
    COL.clear(); COL.update(LIGHT_COL if name == "light" else DARK_COL)
    THEME["name"] = name; THEME["ink"] = COL["white"]


def ink(a):
    r, g, b = THEME["ink"]; return (r, g, b, a)


def c(name, a=1.0):
    r, g, b = COL.get(name, COL["white"]) if isinstance(name, str) else name
    return (r, g, b, a)


def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3


MOTION = {"on": False}  # spec["motion"] (varsayılan config.json "motion") ile açılır


def back_out(t, k=2.2):
    """Hafif taşmalı (zıplayan) yumuşatma: 0→1, arada ~1.1'e çıkar."""
    t = max(0.0, min(1.0, t)); c3 = k + 1; return 1 + c3 * (t - 1) ** 3 + k * (t - 1) ** 2


import random as _random
_FLOAT = []


def draw_floaters(x, T):
    """Arka planda yavaşça yükselen soluk matematik sembolleri (sahne geçişlerinde kesintisiz)."""
    if not _FLOAT:
        r = _random.Random(7)
        for _ in range(16):
            _FLOAT.append((r.uniform(40, W - 40), r.uniform(0, H + 200), r.uniform(18, 42), r.choice("π√∑Δ∞%÷×=²∠"),
                           r.uniform(46, 110), r.uniform(0, 6.28)))
    for X0, Y0, sp, sym, size, ph in _FLOAT:
        y = (Y0 - sp * T) % (H + 200) - 100; xx = X0 + 18 * math.sin(T * 0.6 + ph)
        draw_text(x, sym, xx, y, size, "gray", 0.10 if THEME["name"] == "light" else 0.07)


# ---------------------------------------------------------------- arka plan
def make_background():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); x = cairo.Context(s)
    if THEME["name"] == "light":
        g = cairo.RadialGradient(540, 760, 50, 540, 900, 1300)
        g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(1, 0.95, 0.96, 0.98); x.set_source(g); x.paint()
        x.set_line_width(1.2)
        for gx in range(0, W, 60):
            x.set_source_rgba(0.1, 0.2, 0.5, 0.06); x.move_to(gx + 0.5, 0); x.line_to(gx + 0.5, H); x.stroke()
        for gy in range(0, H, 60):
            x.set_source_rgba(0.1, 0.2, 0.5, 0.06); x.move_to(0, gy + 0.5); x.line_to(W, gy + 0.5); x.stroke()
        return s
    g = cairo.RadialGradient(540, 760, 50, 540, 900, 1250)
    g.add_color_stop_rgb(0, 0.08, 0.13, 0.31); g.add_color_stop_rgb(0.55, 0.04, 0.07, 0.17); g.add_color_stop_rgb(1, 0.02, 0.03, 0.08)
    x.set_source(g); x.paint()
    x.set_line_width(1)
    for gx in range(0, W, 60):
        x.set_source_rgba(1, 1, 1, 0.03); x.move_to(gx + 0.5, 0); x.line_to(gx + 0.5, H); x.stroke()
    for gy in range(0, H, 60):
        x.set_source_rgba(1, 1, 1, 0.03); x.move_to(0, gy + 0.5); x.line_to(W, gy + 0.5); x.stroke()
    return s


# ---------------------------------------------------------------- yazı yardımcıları
def font(x, size, bold=True):
    _cur["size"] = size; _cur["bold"] = bold
    x.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    x.set_font_size(size)


from fontTools.ttLib import TTFont
_CMAP = set(TTFont("/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf")["cmap"].getBestCmap().keys())
FALLBACK = "DejaVu Sans"
_cur = {}


def _runs(s):
    runs = []
    for ch in s:
        fb = ord(ch) not in _CMAP
        if runs and runs[-1][1] == fb: runs[-1][0] += ch
        else: runs.append([ch, fb])
    return runs


def _set(x, fb):
    size, bold = _cur.get("size", 40), _cur.get("bold", True)
    x.select_font_face(FALLBACK if fb else FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    x.set_font_size(size)


def text_w(x, s):
    w = 0
    for r, fb in _runs(s): _set(x, fb); w += x.text_extents(r).x_advance
    _set(x, False); return w


def show(x, s):
    for r, fb in _runs(s): _set(x, fb); x.show_text(r)
    _set(x, False)


def draw_text(x, s, cx, y, size, color="white", a=1.0, bold=True, align="center"):
    font(x, size, bold); w = text_w(x, s)
    sx = cx - w / 2 if align == "center" else (cx - w if align == "right" else cx)
    x.new_path(); x.set_source_rgba(*c(color, a)); x.move_to(sx, y); show(x, s); x.new_path()
    return w


def wrap(x, s, size, maxw):
    font(x, size); words = s.split(); lines = []; cur = ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if text_w(x, t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = wd
    lines.append(cur); return lines


def rounded(x, X, Y, w, h, r):
    x.new_sub_path(); x.arc(X + w - r, Y + r, r, -math.pi / 2, 0); x.arc(X + w - r, Y + h - r, r, 0, math.pi / 2)
    x.arc(X + r, Y + h - r, r, math.pi / 2, math.pi); x.arc(X + r, Y + r, r, math.pi, 1.5 * math.pi); x.close_path()


def pill(x, s, cx, cy, size=32, color="white", a=1.0, fill=None, border=None, bold=False, padx=26, pady=14, align="center"):
    lt = THEME["name"] == "light"
    if fill is None: fill = (0.07, 0.09, 0.2, 0.05) if lt else (1, 1, 1, 0.07)
    elif lt and fill[:3] == (1, 1, 1): fill = (0.07, 0.09, 0.2, fill[3] * 0.7)
    if border is None: border = (0.07, 0.09, 0.2, 0.18) if lt else (1, 1, 1, 0.16)
    elif lt and border[:3] == (1, 1, 1): border = (0.07, 0.09, 0.2, border[3])
    if lt and fill[:3] == (1, 0.76, 0.2): fill = (0.93, 0.58, 0.0, fill[3] + 0.04)
    if lt and border[:3] == (1, 0.76, 0.2): border = (0.93, 0.58, 0.0, border[3])
    font(x, size, bold); w = text_w(x, s); h = size + pady * 2
    X = cx - (w + 2 * padx) / 2 if align == "center" else cx
    rounded(x, X, cy - h / 2, w + 2 * padx, h, h / 2)
    x.set_source_rgba(fill[0], fill[1], fill[2], fill[3] * a); x.fill_preserve()
    x.set_source_rgba(border[0], border[1], border[2], border[3] * a); x.set_line_width(2); x.stroke()
    x.set_source_rgba(*c(color, a)); x.move_to(X + padx, cy + size * 0.36); show(x, s); x.new_path()


def colored_line(x, tokens, cy, size, a=1.0):
    """tokens: [[metin, renk], ...] ortalanmış tek satır."""
    font(x, size); total = sum(text_w(x, t) for t, _ in tokens); sx = 540 - total / 2
    for t, col in tokens:
        x.set_source_rgba(*c(col, a)); w_ = text_w(x, t); x.move_to(sx, cy); show(x, t); x.new_path(); sx += w_


# ---------------------------------------------------------------- diyagram öğeleri
def pt(spec_pts, p):
    if isinstance(p, str): p = spec_pts[p]
    return (p[0] + DIAG_X, p[1] + DIAG_Y)


def glow_stroke(x, color, width, a, glow):
    if glow:
        for k, al in ((4.0, 0.06), (2.6, 0.1), (1.7, 0.16)):
            x.set_source_rgba(*c(color, al * a)); x.set_line_width(width * k); x.stroke_preserve()
    x.set_source_rgba(*c(color, a)); x.set_line_width(width); x.stroke()


_NOW = {"t": 0.0}


def roach_shape(x, X, Y, L, ang, phase, a=1.0):
    """Üstten görünen hamamböceği. (X, Y) gövde merkezi, L boy (px), ang yön (radyan), phase bacak salınımı."""
    x.save(); x.translate(X, Y); x.rotate(ang); x.set_line_cap(cairo.LINE_CAP_ROUND); x.set_line_join(cairo.LINE_JOIN_ROUND)
    dark = (0.22, 0.1, 0.03, a); mid = (0.48, 0.24, 0.08, a); lite = (0.72, 0.42, 0.17, a)
    # bacaklar (3 çift), iki parçalı, karşılıklı salınım
    x.set_source_rgba(*dark); x.set_line_width(max(2, L * 0.025))
    for i, (bx, base, tip) in enumerate(((0.13, 70, 35), (0.0, 95, 95), (-0.13, 120, 150))):
        for side in (1, -1):
            sw = math.sin(phase + i * 2.1 + (0 if side > 0 else math.pi)) * 16
            a1 = math.radians(base + sw) * side; a2 = math.radians(tip + sw * 0.6) * side
            P0 = (bx * L, 0); P1 = (P0[0] + math.cos(a1) * L * 0.22, P0[1] + math.sin(a1) * L * 0.22)
            P2 = (P1[0] + math.cos(a2) * L * 0.26, P1[1] + math.sin(a2) * L * 0.26)
            x.move_to(*P0); x.line_to(*P1); x.line_to(*P2); x.stroke()
    # antenler
    x.set_line_width(max(1.5, L * 0.012))
    for side in (1, -1):
        w = math.sin(phase * 0.7) * 0.05 * side
        x.move_to(L * 0.36, side * L * 0.03)
        x.curve_to(L * 0.6, side * L * (0.06 + w), L * 0.75, side * L * (0.2 + w), L * 0.95, side * L * (0.32 + w)); x.stroke()
    # serkuslar
    for side in (1, -1):
        x.move_to(-L * 0.36, side * L * 0.05); x.line_to(-L * 0.47, side * L * 0.1); x.stroke()
    # karın + kanatlar
    x.save(); x.scale(1, 0.5); x.new_path(); x.arc(-0.04 * L, 0, 0.34 * L, 0, 2 * math.pi); x.restore()
    g = cairo.LinearGradient(0, -0.17 * L, 0, 0.17 * L)
    g.add_color_stop_rgba(0, *mid); g.add_color_stop_rgba(0.45, *lite); g.add_color_stop_rgba(1, *mid)
    x.set_source(g); x.fill_preserve(); x.set_source_rgba(*dark); x.set_line_width(max(2, L * 0.015)); x.stroke()
    x.move_to(0.2 * L, 0); x.line_to(-0.36 * L, 0); x.stroke()       # kanat ayrımı
    # göğüs (pronotum) + baş
    x.save(); x.translate(0.25 * L, 0); x.scale(0.75, 1); x.new_path(); x.arc(0, 0, 0.12 * L, 0, 2 * math.pi); x.restore()
    x.set_source_rgba(*mid); x.fill_preserve(); x.set_source_rgba(*dark); x.stroke()
    x.new_path(); x.arc(0.36 * L, 0, 0.05 * L, 0, 2 * math.pi); x.set_source_rgba(*dark); x.fill()
    x.restore(); x.new_path()


def draw_roach_item(x, it, pts, p):
    A = pt(pts, it.get("from", it.get("at"))); B = pt(pts, it.get("to", it.get("from", it.get("at"))))
    if p < 0 and it.get("hidden_before"): return
    if p > 1 and it.get("hide_after"): return
    q = max(0.0, min(1.0, p)); e = q if it.get("linear", True) else ease(q)
    X = A[0] + (B[0] - A[0]) * e; Y = A[1] + (B[1] - A[1]) * e
    ang = math.radians(it["angle"]) if "angle" in it else math.atan2(B[1] - A[1], B[0] - A[0])
    moving = 0 < p < 1
    phase = _NOW["t"] * (40 if moving else 2.5)
    appear = 1.0 if "t0" in it else min(1.0, max(0.0, p) * 3)
    roach_shape(x, X, Y, it.get("size", 120), ang, phase, it.get("alpha", 1.0) * (appear if not moving else 1.0))


def draw_item(x, it, pts, p, labels_done):
    """p: 0..1 animasyon ilerlemesi."""
    if it["type"] == "piece":
        draw_piece(x, it, pts, p); return
    if it["type"] == "roach":
        draw_roach_item(x, it, pts, p); return
    if p <= 0: return
    x.new_path(); e = ease(p); typ = it["type"]; col = it.get("color", "white"); a = it.get("alpha", 1.0)
    x.set_line_cap(cairo.LINE_CAP_ROUND); x.set_line_join(cairo.LINE_JOIN_ROUND)
    if typ in ("seg", "ray"):
        A, B = pt(pts, it["from"]), pt(pts, it["to"])
        E = (A[0] + (B[0] - A[0]) * e, A[1] + (B[1] - A[1]) * e)
        if it.get("dashed"): x.set_dash([14, 12])
        x.move_to(*A); x.line_to(*E)
        glow_stroke(x, col, it.get("width", 5), a * (0.55 if it.get("faint") else 1), it.get("glow", False))
        x.set_dash([])
    elif typ == "poly":
        P_ = [pt(pts, q) for q in it["pts"]] + ([pt(pts, it["pts"][0])] if it.get("closed", True) else [])
        L = [math.dist(P_[i], P_[i + 1]) for i in range(len(P_) - 1)]; tot = sum(L) * e
        x.move_to(*P_[0])
        for i, l in enumerate(L):
            if tot <= 0: break
            f = min(1, tot / l); A, B = P_[i], P_[i + 1]
            x.line_to(A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f); tot -= l
        glow_stroke(x, col, it.get("width", 5), a, it.get("glow", False))
    elif typ == "points":
        for name in it.get("names", list(pts.keys())):
            Q = pt(pts, name); r = 8 * e
            x.new_path(); x.arc(Q[0], Q[1], r, 0, 2 * math.pi); x.set_source_rgba(*ink(a)); x.fill()
            if it.get("labels", True):
                off = it.get("off", {}).get(name, [0, -34])
                if off is not None:
                    draw_text(x, name, Q[0] + off[0], Q[1] + off[1] + 12, 36, "gray", e)
    elif typ == "angle":
        V = pt(pts, it["at"]); A = pt(pts, it["from"]); B = pt(pts, it["to"]); r = it.get("r", 62)
        a1 = math.atan2(A[1] - V[1], A[0] - V[0]); a2 = math.atan2(B[1] - V[1], B[0] - V[0])
        d = (a2 - a1) % (2 * math.pi)
        if d > math.pi and not it.get("reflex"): a1, a2 = a2, a1; d = 2 * math.pi - d
        end = a1 + d * e
        x.move_to(*V); x.arc(V[0], V[1], r, a1, end); x.close_path()
        x.set_source_rgba(*c(col, 0.32 * a)); x.fill()
        x.new_path(); x.arc(V[0], V[1], r, a1, end); x.set_source_rgba(*c(col, a)); x.set_line_width(4); x.stroke()
        if it.get("label"):
            mid = a1 + d / 2; lr = it.get("label_r", r + 34)
            if it.get("label_in"): lr = r * 0.55
            draw_text(x, it["label"], V[0] + lr * math.cos(mid), V[1] + lr * math.sin(mid) + 13, it.get("size", 38), it.get("label_color", col), e)
    elif typ == "right":
        V = pt(pts, it["at"]); A = pt(pts, it["from"]); B = pt(pts, it["to"]); s = 28
        u = ((A[0] - V[0]), (A[1] - V[1])); n = math.hypot(*u); u = (u[0] / n * s, u[1] / n * s)
        v = ((B[0] - V[0]), (B[1] - V[1])); n = math.hypot(*v); v = (v[0] / n * s, v[1] / n * s)
        x.move_to(V[0] + u[0], V[1] + u[1]); x.line_to(V[0] + u[0] + v[0], V[1] + u[1] + v[1]); x.line_to(V[0] + v[0], V[1] + v[1])
        x.set_source_rgba(*c(col, a * e)); x.set_line_width(3.5); x.stroke()
    elif typ == "circle":
        O = pt(pts, it["center"]); r = it["r"]
        x.new_path(); x.arc(O[0], O[1], r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * e)
        glow_stroke(x, col, it.get("width", 4), a, it.get("glow", False))
    elif typ == "arc":  # çember yayı vurgusu; derece, matematiksel yön
        O = pt(pts, it["center"]); r = it["r"]; s0 = -math.radians(it["a0"]); s1 = -math.radians(it["a1"])
        if s1 > s0: s1 -= 2 * math.pi
        x.arc_negative(O[0], O[1], r, s0, s0 + (s1 - s0) * e)
        glow_stroke(x, col, it.get("width", 8), a, it.get("glow", True))
    elif typ == "tick":  # eşit uzunluk işareti
        A, B = pt(pts, it["from"]), pt(pts, it["to"]); M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
        d = (B[0] - A[0], B[1] - A[1]); n = math.hypot(*d); u = (d[0] / n, d[1] / n); nrm = (-u[1], u[0])
        for k in range(it.get("n", 1)):
            o = (k - (it.get("n", 1) - 1) / 2) * 12; Cn = (M[0] + u[0] * o, M[1] + u[1] * o)
            x.move_to(Cn[0] - nrm[0] * 14, Cn[1] - nrm[1] * 14); x.line_to(Cn[0] + nrm[0] * 14, Cn[1] + nrm[1] * 14)
        x.set_source_rgba(*c(col, a * e)); x.set_line_width(4); x.stroke()
    elif typ == "text":
        Q = pt(pts, it["at"]); sz = it.get("size", 36)
        if MOTION["on"] and p < 1:
            k = 0.55 + 0.45 * back_out(p / 0.8); ay = Q[1] - sz * 0.35
            x.save(); x.translate(Q[0], ay); x.scale(k, k); x.translate(-Q[0], -ay)
            draw_text(x, it["text"], Q[0], Q[1], sz, col, min(1, p * 2.5) * a, it.get("bold", True)); x.restore()
        else:
            draw_text(x, it["text"], Q[0], Q[1], sz, col, e * a, it.get("bold", True))
    elif typ == "mark":  # büyük ✓ (ok) / ✗ (wrong) işareti, daire içinde
        Q = pt(pts, it["at"]); r = it.get("r", 46); ok = it.get("ok", True); colr = "green" if ok else (1.0, 0.3, 0.3)
        x.new_path(); x.arc(Q[0], Q[1], r * (0.6 + 0.4 * e), 0, 2 * math.pi); x.set_source_rgba(*c(colr, 0.18 * a)); x.fill_preserve()
        x.set_source_rgba(*c(colr, a)); x.set_line_width(5); x.stroke(); x.set_line_width(9)
        if ok: x.move_to(Q[0] - r * .45, Q[1]); x.line_to(Q[0] - r * .1, Q[1] + r * .35); x.line_to(Q[0] + r * .5, Q[1] - r * .4)
        else: x.move_to(Q[0] - r * .38, Q[1] - r * .38); x.line_to(Q[0] + r * .38, Q[1] + r * .38); x.move_to(Q[0] + r * .38, Q[1] - r * .38); x.line_to(Q[0] - r * .38, Q[1] + r * .38)
        x.stroke()
    elif typ == "dot":
        Q = pt(pts, it["at"]); x.new_path(); x.arc(Q[0], Q[1], it.get("r", 9) * e, 0, 2 * math.pi); x.set_source_rgba(*c(col, a)); x.fill()


def draw_piece(x, it, pts, p):
    """Hareketli dolu çokgen. it: pts (yerel koordinatlar), from/to: {x, y, rot}, fill, alpha, stroke.
    p: 0..1 hareket ilerlemesi (p<0 iken başlangıç konumunda durur)."""
    if p < 0 and it.get("hidden_before", False): return
    e = ease(max(0.0, min(1.0, p))); f = it.get("from", {}); g = it.get("to", f)
    X = f.get("x", 0) + (g.get("x", f.get("x", 0)) - f.get("x", 0)) * e
    Y = f.get("y", 0) + (g.get("y", f.get("y", 0)) - f.get("y", 0)) * e
    R = math.radians(f.get("rot", 0) + (g.get("rot", f.get("rot", 0)) - f.get("rot", 0)) * e)
    cr, sr = math.cos(R), math.sin(R); x.new_path()
    for i, (u, v) in enumerate(it["pts"]):
        Q = (DIAG_X + X + u * cr - v * sr, DIAG_Y + Y + u * sr + v * cr)
        (x.move_to if i == 0 else x.line_to)(*Q)
    x.close_path(); col = it.get("fill", "cyan")
    x.set_source_rgba(*c(col, it.get("alpha", 0.55))); x.fill_preserve()
    x.set_source_rgba(*c(it.get("stroke", col), 1.0)); x.set_line_width(it.get("width", 3)); x.stroke()
    if it.get("label"):
        cx = sum(u for u, _ in it["pts"]) / len(it["pts"]); cy = sum(v for _, v in it["pts"]) / len(it["pts"])
        draw_text(x, it["label"], DIAG_X + X + cx * cr - cy * sr, DIAG_Y + Y + cx * sr + cy * cr + 14, it.get("size", 40), "white")


def item_steps(items):
    """Her öğenin adım numarası (aynı 'step' değerine sahip öğeler birlikte çizilir)."""
    steps = []; cur = -1
    for it in items:
        if "step" in it: s = it["step"]
        else: cur += 1; s = cur
        cur = max(cur, s); steps.append(s)
    return steps


# ---------------------------------------------------------------- sahneler
def tr_upper(s):
    """Türkçe büyük harf: i → İ, ı → I."""
    return s.replace("i", "İ").replace("ı", "I").upper()


def header(x, sc, spec, a):
    n = spec.get("rule_count", 5); idx = sc.get("rule_index", 0)
    segw = (900 - 12 * (n - 1)) / n
    for i in range(n):
        X = 90 + i * (segw + 12); rounded(x, X, 222, segw, 7, 3.5)
        x.set_source_rgba(*ink(0.13)); x.fill()
        fill = 1.0 if i < idx - 1 or sc["kind"] in ("question", "answer", "outro") else (sc.get("_bar", 0) if i == idx - 1 else 0)
        if sc["kind"] == "intro": fill = 0
        if fill > 0:
            rounded(x, X, 222, max(7, segw * fill), 7, 3.5); x.set_source_rgba(*c("yellow")); x.fill()
    if sc["kind"] in ("intro", "outro"): return
    badge = sc.get("badge", f"KURAL {idx}/{n}" if sc["kind"] == "rule" else "MİNİ SORU")
    bc = sc.get("badge_color") or ("green" if sc["kind"] in ("question", "answer") else "yellow")
    col = COL[bc]
    pill(x, badge, 90, 300, 28, bc, a, fill=(col[0], col[1], col[2], 0.12), border=(col[0], col[1], col[2], 0.9), bold=True, padx=18, pady=10, align="left")
    font(x, 26); draw_text(x, tr_upper(spec["topic"]), 990, 310, 26, "gray", a, align="right")


def scene_title(x, sc, a):
    lines = wrap(x, sc["title"], 58, 920)
    for i, l in enumerate(lines): draw_text(x, l, 540, 420 + i * 70, 58, "white", a)
    return len(lines)


def draw_scene(x, sc, spec, t, D):
    """t: sahne içi zaman (sn), D: sahne süresi."""
    fade = min(1, t / 0.25, max(0, (D - t) / 0.25))
    kind = sc["kind"]; _NOW["t"] = t
    sc["_bar"] = ease(t / max(D - 0.3, 0.1))
    header(x, sc, spec, fade)
    if kind == "intro":
        e1, e2, e3, e4 = (ease((t - d) / 0.5) for d in (0.0, 0.35, 0.7, 1.0))
        x.save(); x.new_path(); x.set_source_rgba(*((0.2, 0.3, 0.8, 0.18 * fade) if THEME['name'] == 'light' else (0.45, 0.45, 1, 0.25 * fade)))
        x.move_to(540, 610); x.line_to(820, 1180); x.line_to(260, 1180); x.close_path(); x.set_line_width(3); x.stroke(); x.restore()
        draw_text(x, sc["hook"], 540, 760, 52, "white", e1 * fade)
        big = sc.get("big", "BU 5 KURALI"); acc = sc.get("accent", "5")
        parts = big.split(acc, 1)
        toks = [[parts[0], "white"], [acc, "yellow"], [parts[1] if len(parts) > 1 else "", "white"]]
        bs = 112
        while bs > 60:
            font(x, bs)
            if sum(text_w(x, t_) for t_, _ in toks) <= 960: break
            bs -= 4
        x.save(); x.translate(0, (1 - e2) * 30); colored_line(x, toks, 900, bs, e2 * fade); x.restore()
        btn = sc.get("button", "KAYDET"); btn_s = 104
        while btn_s > 56:
            font(x, btn_s)
            if text_w(x, btn) <= 820: break
            btn_s -= 4
        bw = text_w(x, btn) + 90
        sc_ = 0.6 + 0.4 * e3 + 0.04 * math.sin(max(0, t - 1.3) * 5) * (1 if t > 1.3 else 0)
        x.save(); x.translate(540, 1030); x.rotate(math.radians(-3)); x.scale(sc_, sc_)
        for k, al in ((1.18, 0.05), (1.08, 0.09)):
            rounded(x, -bw / 2 * k, -78 * k, bw * k, 156 * k, 26 * k); x.set_source_rgba(*c("yellow", al * e3 * fade)); x.fill()
        rounded(x, -bw / 2, -78, bw, 156, 26); x.set_source_rgba(*c("yellow", e3 * fade)); x.fill()
        draw_text(x, btn, 0, btn_s * 0.36, btn_s, (0.07, 0.08, 0.15) if THEME['name'] == 'dark' else (1, 1, 1), e3 * fade); x.restore()
        pill(x, sc.get("sub", "TYT • AYT Geometri"), 540, 1200, 32, "white", e4 * fade * 0.9)
        if spec.get("_yks_days"):
            pill(x, f"YKS'ye {spec['_yks_days']} gün", 540, 1290, 34, "yellow", e4 * fade,
                 fill=(1, 0.76, 0.2, 0.1), border=(1, 0.76, 0.2, 0.7), bold=True)
        rc = sc.get("roach")
        if rc:  # ani kanca: ekranın önünden hızla geçen böcek
            for (x0, y0, x1, y1, t0, t1, L) in rc:
                if t0 <= t <= t1:
                    q = (t - t0) / (t1 - t0); a_ = math.atan2(y1 - y0, x1 - x0)
                    wob = math.sin(q * 18) * 0.12
                    roach_shape(x, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q + math.sin(q * 9) * 25, L, a_ + wob, t * 45)
        return
    if kind == "outro":
        e1 = ease(t / 0.5)
        draw_text(x, sc.get("title", "Sınavdan önce tekrar etmek için"), 540, 820, 50, "white", e1 * fade)
        for i, (lab, colr, icon) in enumerate((("KAYDET", "yellow", "bookmark"), ("PAYLAŞ", "cyan", "send"), ("TAKİP ET", "magenta", "user"))):
            ei = ease((t - 0.3 - i * 0.2) / 0.45); X = 300 + i * 240; Y = 1000
            x.new_path(); x.arc(X, Y, 78 * (0.7 + 0.3 * ei), 0, 2 * math.pi); x.set_source_rgba(*c(colr, 0.13 * ei * fade)); x.fill_preserve()
            x.set_source_rgba(*c(colr, ei * fade)); x.set_line_width(4); x.stroke()
            x.set_line_width(6); x.set_line_join(cairo.LINE_JOIN_ROUND); x.set_line_cap(cairo.LINE_CAP_ROUND)
            x.new_path()
            if icon == "bookmark":
                x.move_to(X - 20, Y - 30); x.line_to(X + 20, Y - 30); x.line_to(X + 20, Y + 32); x.line_to(X, Y + 16); x.line_to(X - 20, Y + 32); x.close_path()
            elif icon == "send":
                x.move_to(X - 30, Y + 2); x.line_to(X + 30, Y - 26); x.line_to(X + 6, Y + 32); x.line_to(X - 2, Y + 6); x.close_path()
            else:
                x.new_sub_path(); x.arc(X - 6, Y - 14, 15, 0, 2 * math.pi); x.move_to(X - 34, Y + 34); x.curve_to(X - 30, Y + 4, X + 18, Y + 4, X + 22, Y + 34)
                x.move_to(X + 28, Y - 20); x.line_to(X + 28, Y + 4); x.move_to(X + 16, Y - 8); x.line_to(X + 40, Y - 8)
            x.stroke()
            draw_text(x, lab, X, Y + 130, 30, "white", ei * fade)
        if spec.get("_yks_days"):
            draw_text(x, f"YKS'ye {spec['_yks_days']} gün kaldı", 540, 700, 40, "yellow", e1 * fade)
        if sc.get("next"):
            pill(x, "Sıradaki video: " + sc["next"], 540, 1290, 30, "yellow", ease((t - 1.0) / 0.5) * fade,
                 fill=(1, 0.76, 0.2, 0.08), border=(1, 0.76, 0.2, 0.5))
        return
    # kural / soru / cevap
    nl = scene_title(x, sc, fade)
    off = (nl - 1) * 70
    if kind in ("question", "answer"):
        pill(x, sc.get("subtitle", "Cevabını yorumlara yaz!"), 540, 480 + off, 30, "white", fade * 0.9); off += 50
    items = sc.get("items", []); pts = sc.get("points", {}); steps = item_steps(items); ns = max(steps) + 1 if steps else 1
    win0 = 0.35; win1 = sc.get("_anim_end", max(1.6, D * 0.55))
    if kind == "answer": win1 = win0 + 0.01  # cevap sahnesinde diyagram hazır gelir
    dur = min(0.7, max(0.35, (win1 - win0) / ns * 1.3))
    x.save(); x.translate(0, off)
    for it, s in zip(items, steps):
        if "hide" in it and t >= it["hide"]: continue
        if "show" in it and t < it["show"]: continue
        st = win0 + (win1 - win0) * (s / ns)
        p = 1.0 if kind == "answer" else (t - st) / dur
        if "t0" in it: p = (t - it["t0"]) / max(0.01, it["t1"] - it["t0"])
        x.save(); x.push_group(); draw_item(x, it, pts, p, None); x.pop_group_to_source(); x.paint_with_alpha(fade); x.restore()
    x.restore()
    fy = sc.get("formula_y", 1310) + off
    if sc.get("formula"):
        ef = ease((t - (win1 if kind != "answer" else 0.3)) / 0.45)
        if MOTION["on"]:
            fs = sc.get("formula_size", 78); font(x, fs); tw = sum(text_w(x, t_) for t_, _ in sc["formula"])
            em = ease((t - win1 - 0.25) / 0.45)
            if em > 0:
                rounded(x, 540 - tw / 2 - 24, fy - fs * 0.55, (tw + 48) * em, fs * 0.85, 14)
                x.set_source_rgba(*c("yellow", 0.22 * fade)); x.fill()
            k = 0.6 + 0.4 * back_out((t - win1) / 0.45); cy_ = fy - fs * 0.35
            x.save(); x.translate(540, cy_); x.scale(k, k); x.translate(-540, -cy_)
            colored_line(x, sc["formula"], fy, fs, min(1, max(0, (t - win1) / 0.18)) * fade); x.restore()
        else:
            x.save(); x.translate(0, (1 - ef) * 20); colored_line(x, sc["formula"], fy, sc.get("formula_size", 78), ef * fade); x.restore()
    if sc.get("note"):
        en = ease((t - (win1 if kind != "answer" else 0.3) - 0.35) / 0.45)
        ny = fy + 85
        if sc.get("options"):
            ny = sc.get("options_y", 1290) + off + (2 if len(sc["options"]) > 3 else 1) * 96 + 10
        pill(x, sc["note"], 540, ny, 32, "white", en * fade)
    if sc.get("options"):
        eo = ease((t - sc.get("options_at", win1)) / 0.4); opts = sc["options"]; oy = sc.get("options_y", 1290) + off
        rows = [opts[:3], opts[3:]] if len(opts) > 3 else [opts]
        for ri, row in enumerate(rows):
            font(x, 40); ws = [text_w(x, o) + 70 for o in row]; tot = sum(ws) + 24 * (len(row) - 1); sx = 540 - tot / 2
            for o, w_ in zip(row, ws):
                hl = sc.get("_highlight") == o[:1]
                pill(x, o, sx, oy + ri * 96, 40, "yellow" if hl else "white", eo * fade, bold=True, padx=35, pady=16, align="left",
                     fill=(1, 1, 1, 0.08), border=(1, 0.76, 0.2, 0.9) if hl else (1, 1, 1, 0.25))
                sx += w_ + 24
    if kind == "question" and sc.get("countdown", True):
        cd0 = sc.get("_countdown_start", D - 3.3); left = D - 0.3 - t
        if t >= cd0 and left > 0:
            n = min(3, int(math.ceil(left / ((D - 0.3 - cd0) / 3))))
            frac = (left % ((D - 0.3 - cd0) / 3)) / ((D - 0.3 - cd0) / 3)
            cy = fy - 20 if not sc.get("options") else sc.get("options_y", 1290) + off - 115
            x.new_path(); x.arc(540, cy, 46, 0, 2 * math.pi); x.set_source_rgba(*ink(0.12 * fade)); x.set_line_width(6); x.stroke()
            x.new_path(); x.arc(540, cy, 46, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); x.set_source_rgba(*c("yellow", fade)); x.stroke()
            draw_text(x, str(n), 540, cy + 17, 48, "white", fade)


SUB_Y = 1600


def draw_subs(x, sc, t):
    """Kelime kelime altyazı: o an söylenen kelimenin bulunduğu 2-4 kelimelik grup, aktif kelime sarı."""
    words = sc.get("_subs")
    if not words: return
    cur = next((i for i, w in enumerate(words) if w[0] <= t < w[1]), None)
    if cur is None:
        if t < words[0][0] or t > words[-1][1] + 0.4: return
        cur = max(i for i, w in enumerate(words) if w[0] <= t)
    g = words[cur][3]; grp = [w for w in words if w[3] == g]
    fs = 60 if MOTION["on"] else 54; font(x, fs); toks = []
    WHITE, YEL = (1, 1, 1), (1.0, 0.8, 0.15)   # altyazı kutusu her temada koyu: yazı her zaman açık renk
    for w in grp: toks.append([w[2], YEL if w is words[cur] else WHITE]); toks.append([" ", WHITE])
    toks = toks[:-1]; total = sum(text_w(x, t_) for t_, _ in toks)
    x.save()
    if MOTION["on"]:
        k = 0.8 + 0.2 * back_out((t - grp[0][0]) / 0.22); x.translate(540, SUB_Y - 14); x.scale(k, k); x.translate(-540, -(SUB_Y - 14))
    rounded(x, 540 - total / 2 - 28, SUB_Y - fs, total + 56, fs + 30, 22); x.set_source_rgba(0.02, 0.03, 0.09, 0.82); x.fill()
    sx = 540 - total / 2
    for t_, col in toks:
        w_ = text_w(x, t_); x.new_path()
        x.set_source_rgba(*col, 1.0); x.move_to(sx, SUB_Y); show(x, t_); x.new_path(); sx += w_
    x.restore()


def camera(x, sc, t, D):
    """Yavaş yakınlaşma + formül anında kısa 'punch' + sahne giriş/çıkışında yatay kayma."""
    zoom = 1 + 0.03 * min(1, t / max(D, 0.1))
    fa = sc.get("_anim_end", 99)
    if sc["kind"] in ("rule", "question") and fa <= t <= fa + 0.35: zoom += 0.035 * math.sin(math.pi * (t - fa) / 0.35)
    tx = 0.0
    if t < 0.3: tx = (1 - ease(t / 0.3)) * 160
    elif t > D - 0.22: tx = -ease((t - (D - 0.22)) / 0.22) * 160
    x.translate(540 + tx, 960); x.scale(zoom, zoom); x.translate(-540, -960)


def render(spec, timing, out=None, preview=None):
    set_theme(spec.get("theme", "dark")); MOTION["on"] = bool(spec.get("motion", False))
    bg = make_background(); scenes = spec["scenes"]
    for sc, tm in zip(scenes, timing["scenes"]):
        sc["_anim_end"] = tm.get("anim_end", max(1.6, tm["dur"] * 0.55))
        sc["_subs"] = tm.get("subs")
        if sc["kind"] == "question": sc["_countdown_start"] = tm.get("countdown_start", tm["dur"] - 3.3)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); x = cairo.Context(surf)
    if preview:
        cols = min(5, len(scenes)); rows = math.ceil(len(scenes) / cols); s = 0.3
        sheet = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * s * cols), int(H * s * rows)); sx = cairo.Context(sheet)
        for i, (sc, tm) in enumerate(zip(scenes, timing["scenes"])):
            x.set_source_surface(bg); x.paint(); draw_scene(x, sc, spec, tm["dur"] - 0.35, tm["dur"])
            sx.save(); sx.translate((i % cols) * W * s, (i // cols) * H * s); sx.scale(s, s); sx.set_source_surface(surf); sx.paint(); sx.restore()
        sheet.write_to_png(preview); return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for sc, tm in zip(scenes, timing["scenes"]):
        nf = int(round(tm["dur"] * FPS))
        for f in range(nf):
            t = f / FPS; x.set_source_surface(bg); x.paint()
            if MOTION["on"]:
                draw_floaters(x, tm["start"] + t); x.save(); camera(x, sc, t, tm["dur"])
                draw_scene(x, sc, spec, t, tm["dur"]); x.restore()
            else: draw_scene(x, sc, spec, t, tm["dur"])
            draw_subs(x, sc, t)
            surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    if ff.returncode: raise SystemExit("ffmpeg hata verdi")


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); timing = json.load(open(sys.argv[2]))
    if "--preview" in sys.argv: render(spec, timing, preview=sys.argv[sys.argv.index("--preview") + 1])
    else: render(spec, timing, out=sys.argv[3])

"""Kurallı korku / etkileşimli hikâye motoru (ikinci kanal, "Gece Bekçisi" dizisi).
Ses ve zamanlama story.py ile aynı: metnin tamamı ElevenLabs'te TEK PARÇA okunur, kelime zamanları gelir.
Görüntü: düz vektör gece sahneleri, üstte sayaç (saat / kat), alta 2-4 kelimelik büyük altyazı, sonda A/B seçim kartı.

  python3 engine/korku.py dizi/gece-bekcisi/01            # ses + video -> out/final.mp4  (ElevenLabs gerekir)
  python3 engine/korku.py dizi/gece-bekcisi/01 --draft    # SESSİZ taslak: tahmini zamanlama, ambiyans + efektler
  python3 engine/korku.py dizi/gece-bekcisi/01 --preview  # her bölümün son karesi -> out/preview.png

Spec (spec.json): {series, episode, brand, handle, beats: [{text, sub?, hl?, red?, hud?, sfx?, scene: {type, ...}}]}
  scene türleri: exterior, booth, elevator, note, count, lift, door, choice   (aşağıdaki sc_* fonksiyonları)
  hud: {time, floors, floors_to?, cue?}  — cue anında kat sayısı floors_to olur (kırmızı yanıp söner)
  sfx: [{kind: hit|knock|ding|whisper, at: kelime, n?, dt?}]
"""
import os, sys, json, math, re, random, subprocess
import numpy as np, soundfile as sf
import cairo

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import story as S  # tts_full, words_from_alignment, timeline, cue_time, norm, ease, back

W, H, FPS, SR = 1080, 1920, 30, 48000
DISP, TYPE = "Oswald", "Special Elite"
WHITE = (0.96, 0.95, 0.92); AMBER = (1.0, 0.74, 0.22); RED = (0.93, 0.2, 0.2); DIMW = (0.62, 0.65, 0.74)
SKY0 = (0.035, 0.05, 0.1); SKY1 = (0.08, 0.1, 0.19); WALL = (0.17, 0.19, 0.26); WALL2 = (0.13, 0.145, 0.2)
WIN_ON = (1.0, 0.8, 0.45); WIN_OFF = (0.07, 0.08, 0.12); SKIN = (0.93, 0.8, 0.66)
GROUND, FH, BX0, BX1 = 1480, 140, 330, 870
S.LEAD_OUT = 3.2  # son kelimeden sonra kapanış kartı için süre
ease, back = S.ease, S.back


# ------------------------------------------------------------------ çizim yardımcıları
def txt(x, s, cx, y, size, col=WHITE, a=1.0, fam=DISP, bold=True, align="center", track=0.0, glow=0.0):
    return S.text(x, s, cx, y, size, col, a, fam=fam, bold=bold, align=align, track=track, glow=glow)


def rrect(x, X, Y, w, h, r):
    x.new_sub_path(); x.arc(X + w - r, Y + r, r, -math.pi / 2, 0); x.arc(X + w - r, Y + h - r, r, 0, math.pi / 2)
    x.arc(X + r, Y + h - r, r, math.pi / 2, math.pi); x.arc(X + r, Y + r, r, math.pi, 1.5 * math.pi); x.close_path()


def rgba(x, c, a=1.0): x.set_source_rgba(c[0], c[1], c[2], a)


def flick(t, seed, base=1.0, depth=0.25):
    """ışık titremesi: çoğu zaman sabit, ara sıra kısa sönme."""
    v = math.sin(t * 7.1 + seed * 3.3) * math.sin(t * 2.3 + seed)
    return base - depth * (1 if v > 0.82 else 0)


_STARS = [(random.Random(i).uniform(0, W), random.Random(i * 7 + 1).uniform(0, 1150), random.Random(i * 3 + 2).uniform(0.6, 2.2)) for i in range(140)]


def sky(x, t):
    g = cairo.LinearGradient(0, 0, 0, GROUND); g.add_color_stop_rgb(0, *SKY0); g.add_color_stop_rgb(1, *SKY1)
    x.set_source(g); x.rectangle(-W, -H, 3 * W, GROUND + H); x.fill()
    for i, (X, Y, r) in enumerate(_STARS):
        rgba(x, WHITE, 0.25 + 0.25 * math.sin(t * 1.3 + i)); x.arc(X, Y, r, 0, 2 * math.pi); x.fill()
    mx, my = 860, 330  # ay + hale
    g = cairo.RadialGradient(mx, my, 40, mx, my, 260); g.add_color_stop_rgba(0, 0.9, 0.92, 1, 0.18); g.add_color_stop_rgba(1, 0.9, 0.92, 1, 0)
    x.set_source(g); x.arc(mx, my, 260, 0, 2 * math.pi); x.fill()
    rgba(x, (0.92, 0.93, 0.98)); x.arc(mx, my, 52, 0, 2 * math.pi); x.fill()
    rgba(x, (0.78, 0.8, 0.88), 0.6); x.arc(mx - 15, my + 10, 9, 0, 2 * math.pi); x.fill(); x.arc(mx + 18, my - 14, 6, 0, 2 * math.pi); x.fill()
    rng = random.Random(9); X = -300  # uzak şehir siluetleri
    while X < W + 300:
        w = rng.uniform(60, 150); h = rng.uniform(80, 300); rgba(x, (0.06, 0.075, 0.13)); x.rectangle(X, GROUND - h, w, h); x.fill()
        for _ in range(int(h / 50)):
            if rng.random() < 0.35: rgba(x, WIN_ON, 0.35); x.rectangle(X + rng.uniform(8, w - 14), GROUND - rng.uniform(15, h - 10), 6, 8); x.fill()
        X += w + rng.uniform(5, 40)
    rgba(x, (0.05, 0.055, 0.08)); x.rectangle(-W, GROUND, 3 * W, H); x.fill()          # zemin
    rgba(x, (0.1, 0.11, 0.15)); x.rectangle(-W, GROUND, 3 * W, 14); x.fill()           # kaldırım


def lamp(x, X, t):
    rgba(x, (0.1, 0.11, 0.15)); x.rectangle(X - 5, GROUND - 420, 10, 420); x.fill(); x.rectangle(X - 40, GROUND - 425, 45, 8); x.fill()
    f = flick(t, 4, 1.0, 0.6)
    g = cairo.LinearGradient(0, GROUND - 410, 0, GROUND); g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.22 * f); g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0.0)
    x.set_source(g); x.move_to(X - 48, GROUND - 412); x.line_to(X - 32, GROUND - 412); x.line_to(X + 70, GROUND); x.line_to(X - 150, GROUND); x.close_path(); x.fill()
    rgba(x, (1, 0.9, 0.65), 0.9 * f); x.rectangle(X - 48, GROUND - 417, 20, 6); x.fill()


def window(x, X, Y, w, h, on, t, seed, col=WIN_ON):
    rgba(x, (0.09, 0.1, 0.14)); x.rectangle(X - 5, Y - 5, w + 10, h + 10); x.fill()
    if on > 0:
        rgba(x, col, on * flick(t, seed, 1.0, 0.35)); x.rectangle(X, Y, w, h); x.fill()
        rgba(x, (0.3, 0.2, 0.1), 0.35 * on); x.rectangle(X + w / 2 - 2, Y, 4, h); x.fill()
    else:
        rgba(x, WIN_OFF); x.rectangle(X, Y, w, h); x.fill()
        rgba(x, (0.6, 0.7, 0.9), 0.07); x.move_to(X, Y + h); x.line_to(X + w * 0.6, Y); x.line_to(X + w * 0.8, Y); x.line_to(X + w * 0.2, Y + h); x.fill()


LIT = [[1, 0, 1], [0, 1, 0], [1, 1, 0], [0, 0, 1], [0, 1, 0], [0, 0, 0]]  # hangi pencereler yanık (kat 1..6)


def building(x, t, f7=0.0, marks=None):
    """f7: 7. katın görünürlüğü (0..1). marks: {kat_no: alfa} — sayım rozetleri."""
    top = GROUND - 6 * FH
    if f7 > 0:  # 7. kat: aynı bina ama biraz daha soluk/yeşilimsi, pencereleri kırmızı
        x.save(); x.push_group()
        rgba(x, (0.15, 0.18, 0.2)); x.rectangle(BX0 + 6, top - FH, BX1 - BX0 - 12, FH); x.fill()
        for j in range(3): window(x, BX0 + 70 + 150 * j, top - FH + 32, 100, 78, 0.95 if j != 1 else 0.6, t, 70 + j, (1.0, 0.32, 0.25))
        rgba(x, (0.1, 0.11, 0.15)); x.rectangle(BX0 - 10, top - FH - 16, BX1 - BX0 + 20, 16); x.fill()
        x.pop_group_to_source(); x.paint_with_alpha(f7); x.restore()
        rt = top - FH * f7
    else:
        rt = top
    rgba(x, WALL); x.rectangle(BX0, top, BX1 - BX0, 6 * FH); x.fill()
    rgba(x, WALL2); x.rectangle(BX1 - 40, top, 40, 6 * FH); x.fill()
    if f7 <= 0:
        rgba(x, (0.1, 0.11, 0.15)); x.rectangle(BX0 - 10, top - 16, BX1 - BX0 + 20, 16); x.fill()
        rgba(x, (0.1, 0.11, 0.15)); x.rectangle(BX0 + 60, top - 70, 90, 54); x.fill(); x.rectangle(BX1 - 120, top - 120, 4, 104); x.fill()  # depo + anten
    else:
        rgba(x, (0.1, 0.11, 0.15)); x.rectangle(BX0 + 60, rt - 70, 90, 54); x.fill(); x.rectangle(BX1 - 120, rt - 120, 4, 104); x.fill()
    for i in range(6):
        fy = GROUND - (i + 1) * FH
        rgba(x, (0.11, 0.12, 0.17)); x.rectangle(BX0 - 6, fy + FH - 8, BX1 - BX0 + 12, 8); x.fill()
        if i == 0:
            rgba(x, (0.09, 0.1, 0.14)); x.rectangle(540 - 70, GROUND - 100, 140, 100); x.fill()
            rgba(x, (1, 0.85, 0.55), 0.55); x.rectangle(540 - 58, GROUND - 90, 54, 90); x.fill(); x.rectangle(540 + 4, GROUND - 90, 54, 90); x.fill()
            rgba(x, (0.09, 0.1, 0.14)); x.rectangle(540 - 90, GROUND - 134, 180, 28); x.fill()
            txt(x, "SEDEF APT.", 540, GROUND - 112, 20, (0.85, 0.8, 0.7), 0.9, bold=False, track=2)
            for j in (0, 2): window(x, BX0 + 70 + 150 * j, fy + 30, 100, 78, LIT[i][j], t, i * 3 + j)
        else:
            for j in range(3): window(x, BX0 + 70 + 150 * j, fy + 30, 100, 78, LIT[i][j], t, i * 3 + j)
    if marks:
        for k, al in marks.items():
            if al <= 0: continue
            cy = GROUND - (k - 0.5) * FH; col = RED if k == 7 else AMBER; s = 0.7 + 0.3 * back(min(1, al * 1.5))
            x.save(); x.translate(BX1 + 70, cy); x.scale(s, s)
            rgba(x, col, al); x.arc(0, 0, 36, 0, 2 * math.pi); x.fill()
            txt(x, str(k), 0, 15, 42, (0.06, 0.06, 0.08), al); x.restore()
            rgba(x, col, 0.6 * al); x.set_line_width(3); x.move_to(BX1 + 8, cy); x.line_to(BX1 + 32, cy); x.stroke()


def booth(x, t, inside=True):
    X0, X1, top = 70, 270, GROUND - 210
    rgba(x, (0.2, 0.22, 0.28)); x.rectangle(X0, top, X1 - X0, 210); x.fill()
    rgba(x, (0.1, 0.11, 0.15)); x.rectangle(X0 - 14, top - 18, X1 - X0 + 28, 20); x.fill()
    f = flick(t, 11, 1.0, 0.2)
    rgba(x, (1, 0.84, 0.5), 0.85 * f); x.rectangle(X0 + 20, top + 30, 110, 80); x.fill()
    if inside: person(x, X0 + 75, top + 175, 0.42, cap=True, clip=(X0 + 20, top + 30, 110, 80))
    rgba(x, (0.12, 0.13, 0.18)); x.rectangle(X0 + 145, top + 40, 42, 170); x.fill()
    rgba(x, AMBER, 0.9); x.arc(X0 + 178, top + 130, 3.5, 0, 2 * math.pi); x.fill()
    txt(x, "GÜVENLİK", (X0 + X1) / 2, top - 26, 20, (0.85, 0.8, 0.7), 0.85, track=2)


def person(x, cx, base, s=1.0, coat=(0.16, 0.24, 0.42), cap=True, old=False, a=1.0, clip=None, eyes=True):
    x.save()
    if clip: x.rectangle(*clip); x.clip()
    x.push_group()
    rgba(x, (0.1, 0.1, 0.13)); x.rectangle(cx - 26 * s, base - 95 * s, 20 * s, 95 * s); x.fill(); x.rectangle(cx + 6 * s, base - 95 * s, 20 * s, 95 * s); x.fill()
    hx = cx + (12 * s if old else 0)
    rgba(x, coat); rrect(x, cx - 46 * s, base - 250 * s, 92 * s, 165 * s, 22 * s); x.fill()
    rgba(x, (0, 0, 0), 0.15); x.rectangle(cx - 2 * s, base - 245 * s, 4 * s, 155 * s); x.fill()
    rgba(x, SKIN); x.arc(hx, base - 292 * s, 40 * s, 0, 2 * math.pi); x.fill()
    if old:
        rgba(x, (0.78, 0.78, 0.8)); x.arc(hx, base - 300 * s, 41 * s, math.pi * 1.05, math.pi * 1.95); x.fill()
        rgba(x, (0.4, 0.33, 0.28)); x.rectangle(hx - 20 * s, base - 270 * s, 40 * s, 4 * s); x.fill()  # bıyık
    if cap:
        rgba(x, (0.08, 0.12, 0.25)); x.arc(hx, base - 305 * s, 41 * s, math.pi, 2 * math.pi); x.fill()
        x.rectangle(hx - 41 * s, base - 310 * s, 82 * s, 10 * s); x.fill(); x.rectangle(hx - 8 * s, base - 306 * s, 62 * s, 8 * s); x.fill()
        rgba(x, AMBER); x.arc(hx, base - 322 * s, 6 * s, 0, 2 * math.pi); x.fill()
    if eyes:
        rgba(x, (0.1, 0.08, 0.08)); x.arc(hx - 13 * s, base - 288 * s, 4.5 * s, 0, 2 * math.pi); x.fill(); x.arc(hx + 13 * s, base - 288 * s, 4.5 * s, 0, 2 * math.pi); x.fill()
    x.pop_group_to_source(); x.paint_with_alpha(a); x.restore()


def keys_icon(x, cx, cy, s, a, rot):
    x.save(); x.translate(cx, cy); x.rotate(rot); x.scale(s, s)
    rgba(x, AMBER, a); x.set_line_width(7); x.arc(0, 0, 34, 0, 2 * math.pi); x.stroke()
    for ang, L in ((0.5, 120), (1.25, 95)):
        x.save(); x.rotate(ang); rgba(x, (0.85, 0.75, 0.45), a); x.rectangle(30, -8, L, 16); x.fill()
        x.rectangle(30 + L - 30, 8, 10, 18); x.fill(); x.rectangle(30 + L - 55, 8, 10, 12); x.fill(); x.arc(30, 0, 18, 0, 2 * math.pi); x.fill(); x.restore()
    x.restore()


# ------------------------------------------------------------------ sahneler  (world koordinatları; kamera frame() içinde)
def cue(bt, c, d=None): return S.cue_time(bt, c, d) if c else d


def sc_exterior(x, v, bt, t):
    sky(x, t); lamp(x, 960, t); booth(x, t); f7 = 0.0
    g = cue(bt, v.get("ghost7"))
    if g is not None and t >= g:  # 7. katın bir anlık görünüp kaybolması
        p = t - g; f7 = max(0.0, min(1.0, p / 0.15)) * (1 - ease((p - 0.9) / 0.4)) * (0.65 + 0.35 * math.sin(p * 40))
    building(x, t, f7=max(f7, v.get("f7", 0)))


def sc_booth(x, v, bt, t):
    sky(x, t); lamp(x, 960, t); building(x, t); booth(x, t)
    w0 = cue(bt, v.get("walk"), 1e9); p = max(0.0, (t - w0) / 3.2)
    ox = 330 + 700 * ease(p) if p > 0 else 330
    person(x, ox, GROUND, 0.62, coat=(0.32, 0.31, 0.3), cap=False, old=True, a=1 - ease((p - 0.6) / 0.4))


def sc_overlay_keys(x, v, bt, t):
    k = cue(bt, v.get("keys"))
    if k is not None and t >= k:
        p = t - k; a = min(1, p / 0.2) * (1 - ease((p - 2.2) / 0.4))
        keys_icon(x, 540, 660, 0.9 + 0.1 * back(p / 0.3), a, -0.3 + 0.12 * math.sin(p * 5) * math.exp(-p))


def sc_elevator(x, v, bt, t):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.08, 0.09, 0.12); g.add_color_stop_rgb(1, 0.04, 0.045, 0.06)
    x.set_source(g); x.paint()
    X0, Y0, w, h = 340, 330, 400, 1080
    g = cairo.LinearGradient(X0, 0, X0 + w, 0)
    for i, c in enumerate((0.55, 0.68, 0.5, 0.62, 0.48)): g.add_color_stop_rgb(i / 4, c, c * 1.02, c * 1.06)
    x.set_source(g); rrect(x, X0, Y0, w, h, 18); x.fill()
    rgba(x, (0.2, 0.21, 0.24)); x.set_line_width(4); rrect(x, X0, Y0, w, h, 18); x.stroke()
    for sx_, sy_ in ((X0 + 26, Y0 + 26), (X0 + w - 26, Y0 + 26), (X0 + 26, Y0 + h - 26), (X0 + w - 26, Y0 + h - 26)):
        rgba(x, (0.3, 0.3, 0.33)); x.arc(sx_, sy_, 8, 0, 2 * math.pi); x.fill()
    rgba(x, (0.05, 0.06, 0.05)); rrect(x, X0 + 110, Y0 + 60, 180, 90, 8); x.fill()
    t7 = cue(bt, v.get("seven"), 1e9); disp = "7" if t >= t7 + 0.4 else "1"
    txt(x, disp, 540, Y0 + 132, 72, RED if disp == "7" else (0.3, 1, 0.5), 0.95, glow=0.6)
    for k in range(1, 8):
        cy = Y0 + h - 110 - (k - 1) * 118
        if k == 7:
            if t < t7: continue
            p = t - t7; a = min(1, p / 0.15); sh = 6 * math.sin(p * 60) * math.exp(-p * 6)
            g = cairo.RadialGradient(540 + sh, cy, 20, 540 + sh, cy, 150); g.add_color_stop_rgba(0, 1, 0.2, 0.15, 0.5 * a); g.add_color_stop_rgba(1, 1, 0.2, 0.15, 0)
            x.set_source(g); x.arc(540 + sh, cy, 150, 0, 2 * math.pi); x.fill()
            rgba(x, (0.25, 0.05, 0.05), a); x.arc(540 + sh, cy, 50, 0, 2 * math.pi); x.fill()
            rgba(x, RED, a); x.set_line_width(5); x.arc(540 + sh, cy, 50, 0, 2 * math.pi); x.stroke()
            txt(x, "7", 540 + sh, cy + 21, 58, RED, a, glow=0.8); continue
        a = min(1, max(0, (t - bt["t0"] - 0.1 - 0.12 * k) / 0.2))
        rgba(x, (0.22, 0.23, 0.26), a); x.arc(540, cy, 50, 0, 2 * math.pi); x.fill()
        rgba(x, (0.75, 0.77, 0.8), a); x.set_line_width(4); x.arc(540, cy, 50, 0, 2 * math.pi); x.stroke()
        txt(x, str(k), 540, cy + 21, 58, (0.92, 0.92, 0.92), a)


def sc_note(x, v, bt, t):
    rgba(x, (0.04, 0.045, 0.07)); x.paint()
    g = cairo.RadialGradient(540, 820, 50, 540, 900, 900); g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.22); g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0)
    x.set_source(g); x.paint()  # masa lambası
    x.save(); x.translate(540, 900); x.rotate(-0.025); x.translate(-540, -900)
    rgba(x, (0, 0, 0), 0.45); x.rectangle(118, 392, 860, 1010); x.fill()
    rgba(x, (0.93, 0.89, 0.78)); x.rectangle(100, 370, 860, 1010); x.fill()
    rgba(x, (0.55, 0.65, 0.8), 0.35); x.set_line_width(2)
    for i in range(14): x.move_to(100, 560 + i * 60); x.line_to(960, 560 + i * 60); x.stroke()
    rgba(x, (0.85, 0.35, 0.35), 0.45); x.move_to(190, 370); x.line_to(190, 1380); x.stroke()
    txt(x, "NÖBET DEFTERİ", 560, 470, 54, (0.15, 0.13, 0.12), 1, fam=TYPE, bold=False)
    txt(x, "Sedef Apt. — gece bekçisi okusun.", 560, 530, 28, (0.35, 0.3, 0.27), 1, fam=TYPE, bold=False)
    y = 610
    for r in v.get("rules", []):
        t0 = cue(bt, r.get("cue"), -1e9); n = sum(len(l) for l in r["lines"]); shown = int(n * min(1, (t - t0) / max(0.4, 0.045 * n))) if t >= t0 else 0
        if t >= t0:
            rgba(x, RED, 0.9); x.set_line_width(4); x.arc(150, y - 12, 26, 0, 2 * math.pi); x.stroke()
            txt(x, r["num"], 150, y + 2, 34, RED, 1, fam=TYPE, bold=False)
        for ln in r["lines"]:
            seg = ln[:max(0, shown)]; shown -= len(ln)
            if seg: txt(x, seg, 215, y, 40, (0.12, 0.1, 0.1), 1, fam=TYPE, bold=False, align="left")
            y += 60
        y += 60
    x.restore()


def sc_count(x, v, bt, t):
    sky(x, t); lamp(x, 960, t); booth(x, t)
    times = {}
    for k, c in v.get("cues", {}).items(): times[int(k)] = cue(bt, c)
    st = bt["t0"] + v.get("start", 0.4)
    for k in range(1, 7): times.setdefault(k, st + v.get("step", 0.18) * (k - 1))
    if v.get("seven"): times[7] = cue(bt, v["seven"])
    marks = {k: max(0.0, min(1.0, (t - tt) / 0.25)) for k, tt in times.items()}
    f7 = marks.get(7, 0.0); building(x, t, f7=ease(f7), marks=marks)


def sc_lift(x, v, bt, t):
    rgba(x, (0.12, 0.12, 0.14)); x.paint()
    for i in range(0, H, 120): rgba(x, (0.15, 0.15, 0.17)); x.rectangle(0, i, W, 60); x.fill()  # fayans
    rgba(x, (0.07, 0.07, 0.08)); x.rectangle(0, 1420, W, 500); x.fill()
    X0, X1, Y0, Y1 = 270, 810, 500, 1420
    rgba(x, (0.35, 0.36, 0.4)); x.rectangle(X0 - 40, Y0 - 40, X1 - X0 + 80, Y1 - Y0 + 40); x.fill()
    rgba(x, (0.0, 0.0, 0.0)); x.rectangle(X0, Y0, X1 - X0, Y1 - Y0); x.fill()
    to = cue(bt, v.get("open"), 1e9); p = ease((t - to) / 1.6) if t >= to else 0
    if p > 0.3:  # içerideki karanlıkta iki soluk göz
        ea = min(1, (p - 0.3) / 0.4) * (0.5 + 0.5 * math.sin(t * 2))
        for ex in (510, 570): rgba(x, (0.95, 0.95, 0.85), 0.55 * ea); x.arc(ex, 830, 7, 0, 2 * math.pi); x.fill()
    half = (X1 - X0) / 2 * (1 - p)
    for sx_, dirn in ((X0, 1), (X1, -1)):
        g = cairo.LinearGradient(X0, 0, X1, 0); g.add_color_stop_rgb(0, 0.5, 0.52, 0.56); g.add_color_stop_rgb(0.5, 0.66, 0.68, 0.72); g.add_color_stop_rgb(1, 0.48, 0.5, 0.54)
        x.set_source(g); x.rectangle(sx_ if dirn > 0 else X1 - half, Y0, half, Y1 - Y0); x.fill()
    rgba(x, (0.05, 0.05, 0.06)); x.rectangle(X0 - 40, Y0 - 150, X1 - X0 + 80, 90); x.fill()
    td = cue(bt, v.get("arrive"), bt["t0"] + 1.2); fl = 3 - min(2, int(max(0, (t - bt["t0"] - 0.2)) / max(0.3, (td - bt["t0"] - 0.2) / 3)))
    if t >= td: fl = 1
    txt(x, f"▼ {fl}" if t < td else "1", 540, Y0 - 82, 56, RED, 0.95, glow=0.6)


def sc_door(x, v, bt, t):
    knocks = []
    for c in v.get("knocks", []):
        t0 = cue(bt, c); knocks += [t0 + i * 0.3 for i in range(c.get("times", 3))]
    sh = sum(9 * math.sin((t - k) * 70) * math.exp(-(t - k) * 14) for k in knocks if t >= k)
    rgba(x, (0.16, 0.11, 0.08)); x.paint()
    for i in range(0, W, 90): rgba(x, (0.13, 0.09, 0.07)); x.rectangle(i, 0, 6, H); x.fill()   # ahşap duvar
    X0, X1, Y0, Y1 = 330, 750, 420, 1460
    rgba(x, (0.07, 0.05, 0.04)); x.rectangle(X0 - 26, Y0 - 26, X1 - X0 + 52, Y1 - Y0 + 26); x.fill()
    g = cairo.LinearGradient(0, Y1 - 8, 0, Y1 + 160); g.add_color_stop_rgba(0, 0.75, 0.85, 1, 0.55); g.add_color_stop_rgba(1, 0.75, 0.85, 1, 0)
    x.set_source(g); x.move_to(X0, Y1); x.line_to(X1, Y1); x.line_to(X1 + 160, Y1 + 160); x.line_to(X0 - 160, Y1 + 160); x.close_path(); x.fill()
    rgba(x, (0, 0, 0), 0.9); x.move_to(500, Y1); x.line_to(530, Y1); x.line_to(510, Y1 + 150); x.line_to(450, Y1 + 150); x.fill()
    x.move_to(560, Y1); x.line_to(590, Y1); x.line_to(640, Y1 + 150); x.line_to(580, Y1 + 150); x.fill()          # kapı altındaki ayak gölgeleri
    x.save(); x.translate(sh, 0)
    rgba(x, (0.42, 0.3, 0.2)); x.rectangle(X0, Y0, X1 - X0, Y1 - Y0); x.fill()
    rgba(x, (0.35, 0.24, 0.16)); x.rectangle(X0 + 40, Y0 + 420, X1 - X0 - 80, 230); x.fill(); x.rectangle(X0 + 40, Y0 + 700, X1 - X0 - 80, 280); x.fill()
    g = cairo.LinearGradient(0, Y0 + 40, 0, Y0 + 360); g.add_color_stop_rgb(0, 0.55, 0.65, 0.8); g.add_color_stop_rgb(1, 0.35, 0.42, 0.55)
    x.set_source(g); x.rectangle(X0 + 60, Y0 + 50, X1 - X0 - 120, 320); x.fill()                              # buzlu cam
    sa = 0.75 if t >= (knocks[0] - 0.6 if knocks else 0) else 0.0
    x.save(); x.rectangle(X0 + 60, Y0 + 50, X1 - X0 - 120, 320); x.clip()
    rgba(x, (0.08, 0.08, 0.12), sa); x.arc(540, Y0 + 210, 70, 0, 2 * math.pi); x.fill(); x.arc(540, Y0 + 420, 150, math.pi, 2 * math.pi); x.fill(); x.restore()
    rgba(x, (0.3, 0.2, 0.14)); x.rectangle(X0, Y0 + 370, X1 - X0, 10); x.fill()
    rgba(x, (0.85, 0.72, 0.4)); x.arc(X1 - 60, Y0 + 610, 18, 0, 2 * math.pi); x.fill(); x.rectangle(X1 - 100, Y0 + 602, 45, 16); x.fill()
    x.restore()


def sc_choice(x, v, bt, t):
    sky(x, t); lamp(x, 960, t); booth(x, t); building(x, t, f7=1.0)
    rgba(x, (0.02, 0.02, 0.04), 0.72); x.paint()
    e = ease((t - bt["t0"]) / 0.5)
    for i, ln in enumerate(v["q"]):
        col = AMBER if i in v.get("q_hl", []) else WHITE; size = 96 if i in v.get("q_hl", []) else 66
        txt(x, ln, 540, 600 + sum(110 if j in v.get("q_hl", []) else 84 for j in range(i)), size, col, e)
    for i, (lab, col, key) in enumerate(((v["a"], AMBER, "A"), (v["b"], RED, "B"))):
        tt = cue(bt, v.get("ab_cue"), bt["t0"] + 0.8) + 0.25 * i
        if t < tt: continue
        p = back((t - tt) / 0.35); y = 1020 + i * 160
        x.save(); x.translate(540, y); x.scale(0.8 + 0.2 * p, 0.8 + 0.2 * p)
        rgba(x, col, 0.95); rrect(x, -330, -60, 660, 120, 60); x.fill()
        rgba(x, (1, 1, 1), 0.95); x.arc(-262, 0, 40, 0, 2 * math.pi); x.fill()
        txt(x, key, -262, 19, 52, col, 1); txt(x, lab, 40, 22, 60, (0.06, 0.06, 0.08), 1)
        x.restore()
    if v.get("vote_line"):
        tt = cue(bt, v.get("vote_cue"), 1e9)
        if t >= tt: txt(x, v["vote_line"], 540, 1400, 40, DIMW, ease((t - tt) / 0.4), track=1.5)


def end_card(x, spec, a):
    rgba(x, (0.015, 0.02, 0.035), a); x.paint()
    txt(x, text_case(spec["series"]), 540, 900, 118, WHITE, a, track=4)
    rgba(x, RED, a); x.rectangle(540 - 60, 940, 120, 6); x.fill()
    txt(x, text_case(spec["episode"]), 540, 1020, 52, AMBER, a, track=6)
    txt(x, text_case(spec.get("next", "")), 540, 1100, 36, DIMW, a, track=2)
    txt(x, spec.get("handle", ""), 540, 1260, 38, WHITE, 0.8 * a)


SCENES = {"exterior": sc_exterior, "booth": sc_booth, "elevator": sc_elevator, "note": sc_note, "count": sc_count,
          "lift": sc_lift, "door": sc_door, "choice": sc_choice}


# ------------------------------------------------------------------ katmanlar: sayaç, altyazı, film
def hud(x, spec, bt, t, a):
    h = bt["spec"].get("hud")
    if not h or a <= 0: return
    g = cairo.LinearGradient(0, 0, 0, 330); g.add_color_stop_rgba(0, 0, 0, 0, 0.75 * a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    x.set_source(g); x.rectangle(0, 0, W, 330); x.fill()
    rgba(x, RED, a * (0.6 + 0.4 * math.sin(t * 4))); x.arc(72, 96, 8, 0, 2 * math.pi); x.fill()
    txt(x, text_case(spec["episode"]), 92, 106, 28, WHITE, a, align="left", track=2)
    txt(x, h["time"], 60, 205, 100, WHITE, a, align="left")
    fl = h["floors"]; ft = cue(bt, h.get("cue"), 1e9) if h.get("floors_to") else 1e9
    if t >= ft: fl = h["floors_to"]
    red = fl != 6; blink = (math.sin((t - ft) * 12) > -0.3) if (h.get("floors_to") and 0 <= t - ft < 2.0) else True
    txt(x, "KAT:", 62, 262, 34, DIMW, a, align="left", track=1)
    if blink: txt(x, str(fl), 140, 262, 34, RED if red else AMBER, a, align="left")
    if red and t >= ft: txt(x, "+1", 178, 262, 26, RED, a * ease((t - ft) / 0.3), align="left")


def subtitles(x, bt, t):
    red = {S.norm(w) for w in bt["spec"].get("red", [])}
    for g in bt["subs"]:
        if not (g["t0"] - 0.05 <= t < g["t1"] + 0.05): continue
        face_size = 76; S.face(x, DISP, face_size, bold=True); sp = x.text_extents(" ").x_advance
        ws = [(text_case(w), hl, S.norm(w) in red, a0) for a0, w, hl in g["words"]]
        ws = [(w, x.text_extents(w).x_advance, hl, rd, a0) for w, hl, rd, a0 in ws]
        tot = sum(w_ for _, w_, _, _, _ in ws) + sp * (len(ws) - 1); k = min(1.0, 960 / max(1, tot))
        y = 1690; sc = (0.9 + 0.1 * back((t - g["t0"]) / 0.18)) * k
        x.save(); x.translate(540, y - 25); x.scale(sc, sc); x.translate(-540, -(y - 25)); sx = 540 - tot / 2
        for w, w_, hl, rd, a0 in ws:
            col = RED if rd else (AMBER if hl else WHITE); al = 1.0 if t >= a0 - 0.02 else 0.45
            x.set_source_rgba(0, 0, 0, 0.6 * al); x.move_to(sx + 3, y + 4); x.show_text(w)
            rgba(x, col, al); x.move_to(sx, y); x.show_text(w); sx += w_ + sp
        x.restore(); x.new_path(); return


def make_vignette():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); x = cairo.Context(s)
    g = cairo.RadialGradient(540, 900, 380, 540, 960, 1250); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.7)
    x.set_source(g); x.paint(); rng = random.Random(3)
    for _ in range(12000):
        rgba(x, (1, 1, 1), rng.uniform(0.008, 0.03)); x.rectangle(rng.uniform(0, W), rng.uniform(0, H), 1.6, 1.6); x.fill()
    return s


def text_case(s):  # Türkçe büyük harf (i -> İ, ı -> I)
    return s.replace("i", "İ").replace("ı", "I").upper()


def frame(x, spec, beats, i, t, vig, total, draft):
    bt = beats[i]; sc = bt["spec"]["scene"]
    cam = sc.get("cam", [540, 960, 1.0, 1.06]); p = (t - bt["t0"]) / max(0.1, bt["t1"] - bt["t0"])
    z = cam[2] + (cam[3] - cam[2]) * ease(p) if len(cam) > 3 else cam[2]
    cx = cam[0] + (cam[4] - cam[0]) * ease(p) if len(cam) > 5 else cam[0]
    cy = cam[1] + (cam[5] - cam[1]) * ease(p) if len(cam) > 5 else cam[1]
    x.save(); x.translate(540, 960); x.scale(z, z); x.translate(-cx, -cy)
    SCENES[sc["type"]](x, sc, bt, t)
    x.restore()
    if sc.get("keys"): sc_overlay_keys(x, sc, bt, t)
    blink = sc.get("eyes_close")  # "bakmıyorsun": göz kapakları kapanır
    if blink:
        tb = cue(bt, blink)
        if t >= tb:
            q = ease((t - tb) / 0.45); rgba(x, (0, 0, 0)); x.rectangle(0, 0, W, H / 2 * q); x.fill(); x.rectangle(0, H - H / 2 * q, W, H / 2 * q); x.fill()
    x.set_source_surface(vig); x.paint()
    end_t = cue(bt, spec.get("end_cue")) if i == len(beats) - 1 and spec.get("end_cue") else None
    ea = ease((t - end_t) / 0.6) if end_t is not None and t >= end_t else 0
    hud(x, spec, bt, t, 1 - ea if sc["type"] != "choice" else 0.0)
    if ea < 1: subtitles(x, bt, t)
    if ea > 0: end_card(x, spec, ea)
    fin = 1 - ease((t - bt["t0"]) / 0.25) if i > 0 else 1 - ease(t / 0.4)  # sahne geçişi: kısa karartma
    if fin > 0: rgba(x, (0, 0, 0), fin); x.paint()
    txt(x, spec.get("brand", ""), W - 50, H - 70, 30, (1, 1, 1), 0.35, align="right", track=3)
    if draft: txt(x, "TASLAK · SES YOK", W - 50, 100, 26, RED, 0.85, align="right", track=2)


def render(spec, beats, total, out, preview=None, draft=False):
    vig = make_vignette(); surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); x = cairo.Context(surf)
    if preview:
        cols = 4; rows = math.ceil(len(beats) / cols); s = 0.3
        sh = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * s * cols), int(H * s * rows)); sx = cairo.Context(sh)
        for i, bt in enumerate(beats):
            tt = bt["t1"] - 0.3 if i + 1 < len(beats) else bt["t1"] - 2.6
            frame(x, spec, beats, i, tt, vig, total, draft)
            sx.save(); sx.translate((i % cols) * W * s, (i // cols) * H * s); sx.scale(s, s); sx.set_source_surface(surf); sx.paint(); sx.restore()
        sh.write_to_png(preview); return
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    for f in range(int(round(total * FPS))):
        t = f / FPS
        while i + 1 < len(beats) and t >= beats[i + 1]["t0"]: i += 1
        frame(x, spec, beats, i, t, vig, total, draft); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close(); ff.wait()
    if ff.returncode: raise SystemExit("ffmpeg hata verdi")


# ------------------------------------------------------------------ ses: ambiyans + efektler (indirme yok, numpy)
def _lp(y, a):  # tek kutuplu alçak geçiren
    out = np.empty_like(y); s = 0.0
    for i, v in enumerate(y): s += a * (v - s); out[i] = s
    return out


def ambience(total):
    n = int(SR * total); t = np.arange(n) / SR; rng = np.random.default_rng(1)
    drone = 0.5 * np.sin(2 * np.pi * 49 * t) + 0.3 * np.sin(2 * np.pi * 73.6 * t + 0.4 * np.sin(2 * np.pi * 0.07 * t)) + 0.15 * np.sin(2 * np.pi * 98.3 * t)
    drone *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t) ** 2
    wind = rng.standard_normal(n // 8); wind = _lp(wind, 0.02); wind = np.repeat(wind, 8)[:n]
    wind = np.pad(wind, (0, n - len(wind))) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.031 * t + 1) ** 2)
    y = 0.22 * drone + 2.2 * wind / (np.abs(wind).max() + 1e-9) * 0.12
    fade = np.minimum(1, t / 1.5) * np.minimum(1, (total - t) / 1.5); return y * fade


def knock():
    n = int(SR * 0.22); t = np.arange(n) / SR; rng = np.random.default_rng(7)
    y = np.sin(2 * np.pi * (95 + 60 * np.exp(-t / 0.01)) * t) * np.exp(-t / 0.045) + 0.5 * _lp(rng.standard_normal(n), 0.15) * np.exp(-t / 0.012)
    return 0.9 * y / np.abs(y).max()


def hit():
    n = int(SR * 2.2); t = np.arange(n) / SR; rng = np.random.default_rng(5)
    f = 42 + 50 * np.exp(-t / 0.08); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.7)
    y += 0.35 * _lp(rng.standard_normal(n), 0.03) * np.exp(-t / 0.4); return 0.95 * y / np.abs(y).max()


def bell():
    n = int(SR * 1.6); t = np.arange(n) / SR; y = np.zeros(n)
    for f, a in ((660, 1), (990, 0.4), (1320, 0.2)): y += a * np.sin(2 * np.pi * f * t)
    return 0.4 * y / 1.6 * np.exp(-t / 0.5)


def whisper():
    n = int(SR * 1.4); t = np.arange(n) / SR; rng = np.random.default_rng(11); w = rng.standard_normal(n)
    w = w - _lp(w, 0.3); env = np.sin(np.pi * t / t[-1]) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * t) ** 2); return 0.35 * w / np.abs(w).max() * env


def type_click():
    n = int(SR * 0.03); t = np.arange(n) / SR; rng = np.random.default_rng(); return 0.25 * rng.standard_normal(n) * np.exp(-t / 0.004)


SFX = {"hit": hit, "knock": knock, "ding": bell, "whisper": whisper}


def sfx_events(spec, beats):
    ev = []
    for bt in beats:
        sp = bt["spec"]
        for e in sp.get("sfx", []):
            t0 = S.cue_time(bt, {"at": e["at"], "n": e.get("n", 1)}) + e.get("dt", 0)
            if e["kind"] == "knock": ev += [(t0 + i * 0.3, "knock") for i in range(e.get("times", 3))]
            else: ev.append((t0, e["kind"]))
        sc = sp["scene"]
        if sc["type"] == "note":  # daktilo tıkırtısı
            for r in sc.get("rules", []):
                if not r.get("cue"): continue
                t0 = S.cue_time(bt, r["cue"]); n = sum(len(l) for l in r["lines"]); d = max(0.4, 0.045 * n)
                ev += [(t0 + d * k / n, "type") for k in range(0, n, 2)]
        if bt is not beats[0]: ev.append((bt["t0"], "cut"))
    return ev


def audio_bed(spec, beats, total, path):
    y = ambience(total); cache = {}
    for t0, kind in sfx_events(spec, beats):
        if kind == "cut": s = 0.25 * hit()[:int(SR * 0.6)] * np.linspace(1, 0, int(SR * 0.6))
        elif kind == "type": s = type_click()
        else: s = cache.setdefault(kind, SFX[kind]()) * (0.7 if kind == "hit" else 0.8)
        a = max(0, int(t0 * SR)); b = min(len(y), a + len(s)); y[a:b] += s[:b - a]
    y = np.clip(y * 0.8, -1, 1); sf.write(path, np.stack([y, y], 1).astype(np.float32), SR); return path


def mix(silent, bed, voice_mp3, total, out):
    if voice_mp3:
        fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,loudnorm=I=-14:TP=-1.5,aresample=48000,apad=whole_dur={total},asplit=2[vo][sc];"
              "[2:a]volume=0.8[bg];[bg][sc]sidechaincompress=threshold=0.04:ratio=4:attack=30:release=500[duck];"
              "[duck][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[aout]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", voice_mp3, "-i", bed, "-filter_complex", fc]
    else:
        fc = "[1:a]loudnorm=I=-16:TP=-1.5,aresample=48000,alimiter=limit=0.89[aout]"; cmd = ["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", bed, "-filter_complex", fc]
    subprocess.run(cmd + ["-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(total), out], check=True)


def est_words(full):
    words = []; t = 0.4
    for w in full.split():
        words.append((w, t, t + 0.34)); t += 0.40 + (0.35 if re.search(r"[.!?]$", w) else (0.15 if w.endswith(",") or w.endswith(":") else 0))
    return words


def main():
    ep = os.path.abspath(sys.argv[1]); out = os.path.join(ep, "out"); os.makedirs(out, exist_ok=True)
    if os.path.exists(os.path.join(ep, "spec.py")): subprocess.run([sys.executable, os.path.join(ep, "spec.py")], check=True)
    spec = json.load(open(os.path.join(ep, "spec.json"))); full = " ".join(b["text"] for b in spec["beats"])
    draft = "--draft" in sys.argv or "--preview" in sys.argv
    if draft:
        words = est_words(full); mp3 = None
    else:
        mp3 = os.path.join(out, "voice_full.mp3"); al = os.path.join(out, "alignment.json")
        if not (os.path.exists(mp3) and os.path.exists(al) and json.load(open(al)).get("text") == full):
            ch, st, en = S.tts_full(full, mp3); json.dump({"text": full, "chars": ch, "start": st, "end": en}, open(al, "w"), ensure_ascii=False)
        A = json.load(open(al)); words = S.words_from_alignment(A["chars"], A["start"], A["end"])
        assert len(words) == len(full.split()), (len(words), len(full.split()))
    beats, total = S.timeline(spec, words)
    render(spec, beats, total, None, preview=os.path.join(out, "preview.png"), draft=draft)
    if "--preview" in sys.argv: print(os.path.join(out, "preview.png"), f"tahmini süre {total:.1f} sn"); return
    silent = os.path.join(out, "silent.mp4"); render(spec, beats, total, silent, draft=draft)
    bed = os.path.join(out, "bed.wav"); audio_bed(spec, beats, total, bed)
    final = os.path.join(out, "draft.mp4" if draft else "final.mp4"); mix(silent, bed, mp3, total, final)
    os.remove(silent); os.remove(bed)
    json.dump({"total": round(total, 2), "draft": draft, "beats": [{"t0": round(b["t0"], 2), "t1": round(b["t1"], 2), "scene": b["spec"]["scene"]["type"]} for b in beats]},
              open(os.path.join(out, "timing.json"), "w"), indent=1)
    print(json.dumps({"final": final, "duration": round(total, 2), "draft": draft}, ensure_ascii=False))


if __name__ == "__main__":
    main()

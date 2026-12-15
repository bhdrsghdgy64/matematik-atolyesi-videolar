"""010 için konuşmasız oynatıcı: engine/story.py'nin teması ve çizim yardımcılarıyla hareketli Pisagor ispatı + müzik."""
import os, sys, json, math, subprocess
EP = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(EP)); sys.path.insert(0, os.path.join(ROOT, "engine"))
import cairo, story as s
subprocess.run([sys.executable, os.path.join(EP, "spec.py")], check=True)
spec = json.load(open(os.path.join(EP, "spec.json"))); s.set_theme("light")
G = spec["geometry"]; a, b = G["a"], G["b"]; S = a + b; OX, OY = 540 - S / 2, 520; TOTAL = spec["total"]; C2T, A2T, B2T = 6.2, 12.8, 13.4
FILL = (0.16, 0.36, 0.55)
smooth = lambda p: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, p)))
fade = lambda t, t0, t1, d=0.3: min(s.ease((t - t0) / d), 1 - s.ease((t - (t1 - 0.2)) / 0.2))
BEATS = [(0, 3.0, "BİR FORMÜL", None), (3.0, 18.4, "GÖRSEL İSPAT", "Aynı kare, aynı 4 üçgen"), (18.4, 21.0, "SONUÇ", "Pisagor teoremi"), (21.0, TOTAL + 9, "KAYDET", None)]


def poly(x, pts, fill, al, stroke=None):
    x.move_to(*pts[0]); [x.line_to(*p) for p in pts[1:]]; x.close_path(); x.set_source_rgba(*fill, al); x.fill_preserve()
    x.set_line_join(cairo.LINE_JOIN_ROUND); x.set_source_rgba(*(stroke or fill), min(1, al * 2)); x.set_line_width(4); x.stroke()


def scene(x, t, al):
    Q = lambda *p: [(OX + u, OY + v) for u, v in p]; e = s.ease((t - 3.1) / 0.7)
    if t >= C2T:
        k = s.ease((t - C2T) / 0.5) * (1 - s.ease((t - 8.75) / 0.3))
        if k > 0:
            poly(x, Q((a, 0), (S, a), (b, S), (0, b)), s.GOLD, 0.38 * k * al); s.text(x, "c²", 540, OY + S / 2 + 38, 120, s.GOLD2, k * al, bold=True)
    for t0, pts, lab, c in ((A2T, ((0, 0), (a, 0), (a, a), (0, a)), "a²", (a / 2, a / 2)), (B2T, ((a, a), (S, a), (S, S), (a, S)), "b²", (a + b / 2, a + b / 2))):
        if t >= t0:
            k = s.ease((t - t0) / 0.5); poly(x, Q(*pts), s.GOLD, 0.38 * k * al)
            s.text(x, lab, OX + c[0], OY + c[1] + 34, 104, s.GOLD2, k * al, bold=True)
    for tr, sh in zip(G["tri"], G["show"]):
        if t < sh: continue
        m0, m1 = tr["mt"]; m = smooth((t - m0) / (m1 - m0)) if m1 else 0; p = min(1, (t - sh) / 0.35); dy = -26 * (1 - s.ease(p))
        poly(x, Q(*[(u + tr["move"][0] * m, v + tr["move"][1] * m + dy) for u, v in tr["pts"]]), FILL, 0.5 * p * al)
    x.set_source_rgba(*s.INK, e * al); x.set_line_width(6); x.rectangle(OX, OY, S, S); x.stroke()
    la = al * s.ease((t - 5.4) / 0.4)  # a, b etiketleri iki dizilişte de doğru: üst ve sağ kenar hep a|b bölünür
    lc = al * s.ease((t - 5.6) / 0.4) * (1 - s.ease((t - 8.75) / 0.25)); n = math.hypot(a, b)  # c: hipotenüs (ortadaki karenin kenarı)
    if lc > 0:
        for mx, my, nx, ny in ((a / 2, b / 2, b / n, a / n), (b / 2, b + a / 2, a / n, -b / n)):
            s.text(x, "c", OX + mx + 38 * nx, OY + my + 38 * ny + 14, 52, s.INK, lc, italic=True)
    for lab, cx, cy in (("a", a / 2, -22), ("b", a + b / 2, -22), ("a", S + 34, a / 2 + 14), ("b", S + 34, a + b / 2 + 14)):
        s.text(x, lab, OX + cx, OY + cy, 52, s.INK, la, italic=True)


def caption(x, t, str_, t0, t1):
    k = fade(t, t0, t1, 0.25); s.face(x, s.SANS, 54, bold=True); sp = x.text_extents(" ").x_advance
    ws = [(w.strip("*"), w.startswith("*"), x.text_extents(w.strip("*")).x_advance) for w in str_.split()]
    X = 540 - (sum(w[2] for w in ws) + sp * (len(ws) - 1)) / 2
    for w, hl, n in ws: x.set_source_rgba(*(s.GOLD if hl else s.INK), k); x.move_to(X, 1340); x.show_text(w); X += n + sp
    x.new_path()


def frame(x, bg, t):
    x.set_source_surface(bg); x.paint(); s.floaters(x, t)
    i = max(j for j, q in enumerate(BEATS) if t >= q[0]); t0, t1, lab, tit = BEATS[i]
    s.header(x, {"t0": t0 if i else -1, "spec": {"label": lab, "title": tit}}, t, None)
    al = fade(t, t0, t1) if i else fade(t, -1, t1); u = t - t0
    x.save(); z = 1 + 0.02 * u / (min(t1, TOTAL) - t0); x.translate(540, 900); x.scale(z, z); x.translate(-540, -900)
    if i == 0:
        s.text(x, "a² + b² = c²", 540, 860, 150, s.GOLD, al, glow=1)
        if t > 0.7: s.text(x, "Peki neden?", 540, 1050, 92, s.INK, al * s.ease((t - 0.7) / 0.3), italic=True)
        if t > 1.5: s.text(x, "Ezberleme, izle.", 540, 1180, 56, s.DIM, al * s.ease((t - 1.5) / 0.4), italic=True)
    elif i == 1: scene(x, t, al)
    elif i == 2:
        s.text(x, "boşluk da aynı!", 540, 680, 72, s.INK, al, italic=True)
        if u > 0.5: s.text(x, "a² + b² = c²", 540, 930, 160, s.GOLD, al * s.ease((u - 0.5) / 0.4), glow=1)
    else:
        s.text(x, "a² + b² = c²", 540, 860, 130, s.GOLD, al, glow=1)
        s.text(x, "Kaydet, arkadaşına gönder", 540, 1030, 62, s.INK, al * s.ease((u - 0.3) / 0.4), italic=True)
        e2 = s.ease((u - 0.8) / 0.4); s.text(x, "TAKİP ET", 540, 1220, 44, s.GOLD, al * e2, fam=s.MONO, track=6)
        x.set_source_rgba(*s.GOLD, 0.6 * al * e2); x.rectangle(540 - 120 * e2, 1242, 240 * e2, 2); x.fill()
    x.restore()
    for c0, c1, str_ in spec["captions"]:
        if c0 <= t < c1: caption(x, t, str_, c0, c1)


bg = s.make_bg(); surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, s.W, s.H); x = cairo.Context(surf); out = os.path.join(EP, "out"); os.makedirs(out, exist_ok=True)
T = [2.6, 5.9, 8.2, 9.6, 10.9, 12.1, 15.2, 18.0, 20.6, 23.7]; k = 0.3
sh = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(s.W * k * 5), int(s.H * k * 2)); sx = cairo.Context(sh)
for i, t in enumerate(T):
    frame(x, bg, t); sx.save(); sx.translate((i % 5) * s.W * k, (i // 5) * s.H * k); sx.scale(k, k); sx.set_source_surface(surf); sx.paint(); sx.restore()
sh.write_to_png(os.path.join(out, "preview.png"))
if "--preview" in sys.argv: sys.exit()
final = os.path.join(out, "final.mp4")
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{s.W}x{s.H}", "-r", str(s.FPS), "-i", "-", "-stream_loop", "-1", "-i", os.path.join(ROOT, "assets/music.m4a"),
    "-filter_complex", f"[1:a]aformat=channel_layouts=stereo,atrim=0:{TOTAL},loudnorm=I=-15:TP=-1.5,aresample=48000,afade=t=in:d=0.3,afade=t=out:st={TOTAL-1.2}:d=1.2[o]",
    "-map", "0:v", "-map", "[o]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(TOTAL), final], stdin=subprocess.PIPE)
for f in range(int(TOTAL * s.FPS)): frame(x, bg, f / s.FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); assert ff.wait() == 0
json.dump({"duration": TOTAL, "engine": "story/silent", "voice": None}, open(os.path.join(out, "report.json"), "w"), indent=1)
json.dump({"total": TOTAL, "beats": [{"t0": q[0], "t1": min(q[1], TOTAL), "label": q[2]} for q in BEATS]}, open(os.path.join(out, "timing.json"), "w"), ensure_ascii=False, indent=1); print(final)

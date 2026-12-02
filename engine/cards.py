"""Bir bölümden Instagram carousel kartları (1080x1350 JPEG) ve kapak görselleri üretir.
  python3 engine/cards.py episodes/001-aciortay
Çıktı: <bölüm>/out/cards/01.jpg ... (kapak + 5 kural + son kart), <bölüm>/out/cover_youtube.jpg (1280x720)
"""
import os, sys, json, subprocess, cairo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import render as R

HANDLE = "@matematik.atolyesi_"
CROP_Y = 165  # 1920'lik kareden 1350'lik bölüm


def frame(spec, sc, t=None, D=6.0):
    R.set_theme(spec.get("theme", "dark")); bg = R.make_background(); s = cairo.ImageSurface(cairo.FORMAT_ARGB32, R.W, R.H); x = cairo.Context(s)
    x.set_source_surface(bg); x.paint()
    sc = dict(sc); sc["_anim_end"] = 1.0; sc["countdown"] = False
    R.draw_scene(x, sc, spec, D - 0.35 if t is None else t, D)
    return s


def save_jpg(surface, path, crop=None, size=None):
    png = path + ".png"; surface.write_to_png(png)
    vf = []
    if crop: vf.append(f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}")
    if size: vf.append(f"scale={size[0]}:{size[1]}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png] + (["-vf", ",".join(vf)] if vf else []) + ["-q:v", "3", path], check=True)
    os.remove(png)


def footer(x, text=HANDLE):
    R.draw_text(x, text, 540, CROP_Y + 42, 28, "gray", 0.85)  # üstte, ilerleme çubuğunun üzerinde


def make(ep):
    spec = json.load(open(os.path.join(ep, "spec.json"))); out = os.path.join(ep, "out", "cards"); os.makedirs(out, exist_ok=True)
    import build; spec["_yks_days"] = build.yks_days(spec) if spec.get("countdown", True) else None
    spec.setdefault("theme", json.load(open(os.path.join(os.path.dirname(HERE), "config.json"))).get("theme", "dark"))
    for f in os.listdir(out): os.remove(os.path.join(out, f))
    n = 1
    intro = next(s for s in spec["scenes"] if s["kind"] == "intro")
    s = frame(spec, intro); x = cairo.Context(s)
    ty = 1390 if spec.get("_yks_days") else 1330  # YKS sayacı hapı (y=1290) ile çakışmasın
    R.draw_text(x, spec["topic"], 540, ty, 44, "white", 0.95)
    R.draw_text(x, "Kaydır →", 540, ty + 70, 36, "yellow", 1.0); footer(x)
    save_jpg(s, f"{out}/{n:02d}.jpg", crop=(0, CROP_Y, 1080, 1350)); n += 1
    for sc in spec["scenes"]:
        if sc["kind"] != "rule" or sc.get("card", True) is False: continue
        s = frame(spec, sc); x = cairo.Context(s); footer(x)
        save_jpg(s, f"{out}/{n:02d}.jpg", crop=(0, CROP_Y, 1080, 1350)); n += 1
    # son kart: soruya yönlendirme
    q = next((s for s in spec["scenes"] if s["kind"] == "question"), None)
    if q:
        q = dict(q); q["note"] = "Cevabını yorumlara yaz, doğru bilenleri tebrik ediyoruz!"; q.pop("formula", None)
        s = frame(spec, q); x = cairo.Context(s); footer(x)
        save_jpg(s, f"{out}/{n:02d}.jpg", crop=(0, CROP_Y, 1080, 1350)); n += 1
    # YouTube/haftalık kapak (yatay 1280x720): başlık solda, ilk kuralın şekli sağda
    cov = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080); x = cairo.Context(cov)
    g = cairo.RadialGradient(1300, 540, 50, 1200, 540, 1300)
    g.add_color_stop_rgb(0, 0.08, 0.13, 0.31); g.add_color_stop_rgb(1, 0.02, 0.03, 0.08); x.set_source(g); x.paint()
    rule1 = next(s for s in spec["scenes"] if s["kind"] == "rule")
    fr = frame(spec, rule1); x.save(); x.translate(980, -260); x.scale(0.78, 0.78)
    m = cairo.RadialGradient(540, 900, 250, 540, 900, 560); m.add_color_stop_rgba(0, 0, 0, 0, 1); m.add_color_stop_rgba(1, 0, 0, 0, 0)
    x.rectangle(0, 470, 1080, 900); x.clip(); x.set_source_surface(fr, 0, 0); x.mask(m); x.restore()
    R.draw_text(x, R.tr_upper(spec["topic"]), 90, 330, 96, "white", align="left")
    R.colored_line(x, [["5 KURAL", "yellow"]], 0, 10)  # font ayarı için
    R.draw_text(x, spec.get("cover_big", "5 KURAL"), 90, 470, 150, "yellow", align="left")
    R.draw_text(x, spec.get("cover_sub", "+ MİNİ SORU"), 90, 590, 80, "white", align="left")
    R.pill(x, spec.get("cover_pill", "TYT • AYT Geometri"), 90, 720, 40, "white", 1.0, align="left")
    save_jpg(cov, os.path.join(ep, "out", "cover_youtube.jpg"), size=(1280, 720))
    print(json.dumps({"cards": sorted(os.listdir(out)), "cover": "out/cover_youtube.jpg"}))


if __name__ == "__main__":
    make(os.path.abspath(sys.argv[1]))

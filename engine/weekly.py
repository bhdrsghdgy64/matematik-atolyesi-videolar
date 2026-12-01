"""Haftanın bölümlerini tek bir tekrar videosunda birleştirir (YouTube için).
  python3 engine/weekly.py 2026-12-07 001-aciortay 002-kenarortay ...
Çıktı: weekly/<tarih>/weekly.mp4 ve weekly/<tarih>/cover_youtube.jpg
"""
import os, sys, json, subprocess, cairo
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import render as R


def ep_video(ep):
    for p in (os.path.join(ROOT, "videos", ep + ".mp4"), os.path.join(ROOT, "episodes", ep, "out", "final.mp4")):
        if os.path.exists(p): return p
    raise SystemExit(f"video yok: {ep}")


def main():
    date, eps = sys.argv[1], sys.argv[2:]
    out = os.path.join(ROOT, "weekly", date); os.makedirs(out, exist_ok=True)
    topics = [json.load(open(os.path.join(ROOT, "episodes", e, "spec.json")))["topic"] for e in eps]
    n = len(eps)
    # giriş kartı (3.5 sn)
    spec = {"topic": "Haftanın Tekrarı", "rule_count": 5,
            "scenes": [{"kind": "intro", "hook": "Bu haftanın tekrarı", "big": f"{5*n} KURAL", "accent": str(5 * n),
                        "button": "KAYDET", "sub": " • ".join(topics) if len(" • ".join(topics)) < 46 else f"{n} konu • TYT • AYT"}]}
    intro_v = os.path.join(out, "intro_silent.mp4")
    R.render(spec, {"scenes": [{"dur": 3.5}]}, out=intro_v)
    intro = os.path.join(out, "intro.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", intro_v, "-i", os.path.join(ROOT, "assets/music.m4a"), "-filter_complex",
                    "[1:a]atrim=0:3.5,afade=t=out:st=3.0:d=0.5,volume=0.7,aresample=48000,aformat=channel_layouts=stereo[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", intro], check=True)
    parts = [intro] + [ep_video(e) for e in eps]
    inp = sum([["-i", p] for p in parts], [])
    fc = "".join(f"[{i}:v]fps=30,scale=1080:1920,setsar=1[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}];" for i in range(len(parts)))
    fc += "".join(f"[v{i}][a{i}]" for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a=1[v][a]"
    final = os.path.join(out, "weekly.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                    "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final], check=True)
    os.remove(intro_v); os.remove(intro)
    # YouTube kapağı
    cov = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080); x = cairo.Context(cov)
    g = cairo.RadialGradient(960, 540, 50, 960, 540, 1200); g.add_color_stop_rgb(0, 0.08, 0.13, 0.31); g.add_color_stop_rgb(1, 0.02, 0.03, 0.08)
    x.set_source(g); x.paint()
    R.draw_text(x, "HAFTANIN TEKRARI", 960, 300, 110, "white")
    R.draw_text(x, f"{5*n} KURAL", 960, 500, 200, "yellow")
    for i, t in enumerate(topics[:6]):
        R.pill(x, t, 960, 640 + i * 70, 40, "white", 1.0)
    png = os.path.join(out, "cover.png"); cov.write_to_png(png)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-vf", "scale=1280:720", "-q:v", "3", os.path.join(out, "cover_youtube.jpg")], check=True)
    os.remove(png)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", final], capture_output=True, text=True).stdout)
    print(json.dumps({"video": final, "duration": round(dur, 1), "topics": topics}, ensure_ascii=False))


if __name__ == "__main__":
    main()

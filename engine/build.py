"""Bir bölümü baştan sona üretir.
  python3 engine/build.py episodes/001-aciortay            # ses + video + miks + kontrol
  python3 engine/build.py episodes/001-aciortay --preview  # yalnızca senaryo önizlemesi (ses üretmeden)
Çıktılar: <bölüm>/out/final.mp4, preview.png, report.json
"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import render

LEAD = 0.35
import re
VOW = re.compile("[aeıioöuüâîûAEIİOÖUÜÂÎÛ]")


def word_timing(text, start, dur):
    """Ekranda gösterilecek metnin kelimelerini konuşma süresine hece sayısına göre dağıtır; noktalama duraklama sayılır.
    Döner: [(t0, t1, kelime, grup_no)]"""
    words = text.split(); wts = []
    for w in words:
        syl = max(1, len(VOW.findall(w))) if VOW.search(w) else max(1, len(re.sub(r"[^\w]", "", w)) // 2 or 1)
        pause = 1.0 if re.search(r"[.!?]$", w) else (0.6 if re.search(r"[,:;]$", w) else 0.0)
        wts.append((syl, pause))
    tot = sum(a + b for a, b in wts) or 1; k = dur / tot; t = start; out = []; grp = 0; n_in = 0; chars = 0
    for w, (syl, pause) in zip(words, wts):
        if n_in >= 3 or chars + len(w) > 20: grp += 1; n_in = 0; chars = 0
        out.append((round(t, 3), round(t + syl * k, 3), w, grp)); t += (syl + pause) * k; n_in += 1; chars += len(w) + 1
        if pause >= 1.0: grp += 1; n_in = 0; chars = 0
    return out


def timing_for(spec, voices):
    out = []; t = 0.0
    for sc, v in zip(spec["scenes"], voices):
        d = v["dur"] if v else (0.0 if sc.get("silent") else 2.5); k = sc["kind"]
        if sc.get("dur"): D = float(sc["dur"])
        elif k == "intro": D = max(3.0, LEAD + d + 0.5)
        elif k == "rule": D = max(3.6, LEAD + d + 0.9)
        elif k == "question": D = LEAD + d + 0.3 + ((sc.get("countdown_secs", 3) + 0.3) if sc.get("countdown", True) else 1.4)
        elif k == "answer": D = max(3.2, LEAD + d + 1.0)
        else: D = max(3.5, LEAD + d + 1.0)
        tm = {"start": round(t, 3), "dur": round(D, 3), "voice_at": round(t + LEAD, 3),
              "anim_end": round(sc.get("anim_end", min(D - 1.8, LEAD + max(1.6, 0.55 * d))), 3)}
        if k == "question": tm["countdown_start"] = round(LEAD + d + 0.3, 3)
        if v and sc.get("subtitles", True):
            tm["subs"] = word_timing(sc.get("sub_text", sc.get("say", "")), LEAD, d)
        out.append(tm); t += D
    return {"scenes": out, "total": round(t, 3)}


def mix(silent, voices, timing, out, sfx=None):
    total = timing["total"]; inp = ["-i", silent, "-stream_loop", "-1", "-i", os.path.join(ROOT, "assets/music.m4a")]
    if sfx: inp += ["-i", sfx]
    k0 = 3 if sfx else 2  # seslendirme girişlerinin başladığı indeks
    fc = []; pairs = [(v, tm) for v, tm in zip(voices, timing["scenes"]) if v]
    if not pairs:  # tamamen konuşmasız video: yalnızca müzik
        fx = "[m];[m][2:a]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[aout]" if sfx else "[aout]"
        subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex",
                        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},afade=t=in:d=0.3,afade=t=out:st={total-1.2}:d=1.2,volume=0.9" + fx,
                        "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(total), out], check=True)
        return
    for i, (v, tm) in enumerate(pairs):
        inp += ["-i", v["path"]]; fc.append(f"[{i+k0}]adelay={int(tm['voice_at']*1000)}:all=1[a{i}]")
    n = len(pairs)
    fc.append("".join(f"[a{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,aresample=48000,highpass=f=70,"
              "equalizer=f=4500:t=q:w=1.2:g=1.5,acompressor=threshold=0.125:ratio=2.5:attack=5:release=100,aformat=channel_layouts=stereo,"
              f"loudnorm=I=-14:TP=-1.5,aresample=48000,apad=whole_dur={total},asplit=2[vo][sc]")
    fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},afade=t=out:st={total-1.0}:d=1.0,volume=0.65[bg]")
    fc.append("[bg][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck]")
    if sfx: fc.append("[duck][vo][2:a]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[aout]")
    else: fc.append("[duck][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[aout]")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", str(total), out], check=True)


def yks_days(spec):
    import datetime
    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    exam = datetime.date.fromisoformat(cfg.get("yks_date", "2027-06-19"))
    pub = datetime.date.fromisoformat(spec.get("publish_date", datetime.date.today().isoformat()))
    d = (exam - pub).days
    return d if d > 0 else None


def main():
    ep = os.path.abspath(sys.argv[1]); out = os.path.join(ep, "out"); os.makedirs(out, exist_ok=True)
    if os.path.exists(os.path.join(ep, "spec.py")): subprocess.run([sys.executable, os.path.join(ep, "spec.py")], check=True)
    spec = json.load(open(os.path.join(ep, "spec.json")))
    if spec.get("countdown", True): spec["_yks_days"] = yks_days(spec)
    cfg = json.load(open(os.path.join(ROOT, "config.json")))
    spec.setdefault("theme", cfg.get("theme", "dark")); spec.setdefault("motion", cfg.get("motion", False))
    if "--preview" in sys.argv:
        tm = timing_for(spec, [None] * len(spec["scenes"]))
        render.render(json.loads(json.dumps(spec)), tm, preview=os.path.join(out, "preview.png")); print(os.path.join(out, "preview.png")); return
    import voice
    engine = os.environ.get("VOICE_ENGINE") or ("elevenlabs" if os.environ.get("ELEVENLABS_API_KEY") else cfg.get("voice_engine", "chatterbox"))
    print("ses motoru:", engine)
    spoken = [i for i, sc in enumerate(spec["scenes"]) if sc.get("say") and not sc.get("silent")]
    got = voice.narrate([spec["scenes"][i] for i in spoken], os.path.join(out, "voice"), takes=int(os.environ.get("TAKES", 2)), engine=engine) if spoken else []
    voices = [None] * len(spec["scenes"])
    for i, v in zip(spoken, got): voices[i] = v
    tm = timing_for(spec, voices); json.dump(tm, open(os.path.join(out, "timing.json"), "w"), indent=1)
    render.render(json.loads(json.dumps(spec)), tm, preview=os.path.join(out, "preview.png"))
    silent = os.path.join(out, "silent.mp4"); render.render(json.loads(json.dumps(spec)), tm, out=silent)
    sfx_path = None
    if spec.get("motion"):
        import sfx; sfx_path = sfx.track(sfx.events(spec, tm), tm["total"], os.path.join(out, "sfx.wav"))
    final = os.path.join(out, "final.mp4"); mix(silent, voices, tm, final, sfx_path)
    # son kontrol: bitmiş videonun sesini sahne sahne yazıya dök
    wav = os.path.join(out, "check.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", final, "-ac", "1", "-ar", "16000", wav], check=True)
    import librosa, difflib
    y, _ = librosa.load(wav, sr=16000); rep = []
    for sc, s, v in zip(spec["scenes"], tm["scenes"], voices):
        if not v: continue
        a, b = s["voice_at"] - 0.1, s["voice_at"] + v["dur"] + 0.3
        seg = y[int(a * 16000):int(b * 16000)]
        r = voice.recognizer(); st = r.create_stream(); st.accept_waveform(16000, seg); r.decode_stream(st)
        sim = difflib.SequenceMatcher(None, voice.norm(sc["say"]), voice.norm(st.result.text)).ratio()
        rep.append({"say": sc["say"], "heard": st.result.text, "clarity": round(sim, 3), "voice_similarity": round(v["spk"], 3)})
    report = {"duration": tm["total"], "min_clarity": min((r["clarity"] for r in rep), default=1.0), "scenes": rep}
    json.dump(report, open(os.path.join(out, "report.json"), "w"), ensure_ascii=False, indent=1)
    os.remove(silent); os.remove(wav)
    if sfx_path and os.path.exists(sfx_path): os.remove(sfx_path)
    print(json.dumps({"final": final, "duration": tm["total"], "min_clarity": report["min_clarity"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()

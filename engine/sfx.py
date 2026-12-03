"""Ses efektleri: whoosh (sahne geçişi), pop (öğe belirmesi), ding (formül/sonuç). Dosya indirmeden numpy ile üretilir.
events(spec, timing) -> [(zaman_sn, tür)];  track(events, total, path) -> 48 kHz stereo wav."""
import numpy as np, soundfile as sf
SR = 48000


def _env(n, a=0.005, r=0.1):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * np.exp(-t / r); return e


def whoosh(d=0.38):
    n = int(SR * d); rng = np.random.default_rng(3); w = rng.standard_normal(n)
    # gürültüyü yükselen-alçalan bant geçirgen gibi şekillendir (basit kayan ortalama farkı)
    out = np.zeros(n); k = np.linspace(40, 6, n).astype(int); cs = np.concatenate([[0], np.cumsum(w)])
    for i in range(n):
        j = max(0, i - k[i]); out[i] = (cs[i + 1] - cs[j]) / (i + 1 - j)
    out -= np.convolve(out, np.ones(60) / 60, "same")
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return 0.9 * out / (np.abs(out).max() + 1e-9) * env


def pop(f=880):
    n = int(SR * 0.09); t = np.arange(n) / SR
    fr = f * (1 + 0.6 * np.exp(-t / 0.01)); ph = 2 * np.pi * np.cumsum(fr) / SR
    return 0.7 * np.sin(ph) * _env(n, 0.002, 0.025)


def ding():
    n = int(SR * 0.9); t = np.arange(n) / SR; y = np.zeros(n)
    for f, a in ((1318.5, 1.0), (1975.5, 0.5), (2637, 0.25)):
        y += a * np.sin(2 * np.pi * f * t)
    return 0.45 * y / 1.75 * _env(n, 0.003, 0.28)


def events(spec, timing):
    import render
    ev = []
    for i, (sc, tm) in enumerate(zip(spec["scenes"], timing["scenes"])):
        st, D = tm["start"], tm["dur"]
        if i > 0: ev.append((st - 0.12, "whoosh"))
        if sc["kind"] == "intro": ev.append((st + 1.0, "ding")); continue
        if sc["kind"] == "outro": continue
        items = sc.get("items", []); steps = render.item_steps(items); ns = max(steps) + 1 if steps else 1
        win0, win1 = 0.35, tm.get("anim_end", max(1.6, D * 0.55)); times = []
        for it, s in zip(items, steps):
            if it.get("type") not in ("text", "piece", "mark", "dot"): continue
            t0 = it["t0"] if "t0" in it else (it["show"] if "show" in it else win0 + (win1 - win0) * (s / ns))
            if 0 <= t0 < D - 0.3: times.append(t0)
        last = -1
        for k, t0 in enumerate(sorted(times)):
            if t0 - last >= 0.15: ev.append((st + t0, "pop", 700 + 90 * (k % 5))); last = t0
        if sc.get("formula"): ev.append((st + win1, "ding"))
    return ev


def track(ev, total, path, gain=0.32):
    y = np.zeros(int(SR * (total + 1)))
    for e in ev:
        t, kind = e[0], e[1]
        s = whoosh() * 0.8 if kind == "whoosh" else (ding() if kind == "ding" else pop(e[2] if len(e) > 2 else 880) * 0.6)
        a = max(0, int(t * SR)); b = min(len(y), a + len(s)); y[a:b] += s[:b - a]
    y = y[:int(SR * total)] * gain; y = np.clip(y, -1, 1)
    sf.write(path, np.stack([y, y], 1).astype(np.float32), SR)
    return path

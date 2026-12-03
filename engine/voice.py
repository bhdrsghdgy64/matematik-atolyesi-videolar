"""Seslendirme: her sahne metni için birkaç çekim üretir, Whisper ile anlaşılırlığı ve
referans sese benzerliği ölçer, en iyisini seçer. Motor: chatterbox (varsayılan) veya elevenlabs."""
import os, sys, re, json, difflib, subprocess, numpy as np, librosa, soundfile as sf
from num2words import num2words

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.environ.get("MODELS", os.path.expanduser("~/models"))
REF = os.path.join(ROOT, "assets/voice_ref.wav")
_rec = _spk = _tts = None


def recognizer():
    global _rec
    if _rec is None:
        import sherpa_onnx
        d = f"{M}/sherpa-onnx-whisper-small"
        _rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{d}/small-encoder.int8.onnx", decoder=f"{d}/small-decoder.int8.onnx",
                                                          tokens=f"{d}/small-tokens.txt", language="tr", task="transcribe")
    return _rec


def speaker():
    global _spk
    if _spk is None:
        import sherpa_onnx
        _spk = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=f"{M}/spk.onnx", num_threads=2))
    return _spk


def norm(t):
    t = re.sub(r"\d+", lambda m: num2words(int(m.group()), lang="tr"), t)
    t = t.replace("İ", "i").replace("I", "ı").lower()
    return re.sub(r"[^a-zçğıöşü]", "", t)


def transcribe(path):
    y, _ = librosa.load(path, sr=16000)
    y = np.concatenate([np.zeros(8000, np.float32), y, np.zeros(16000, np.float32)])
    r = recognizer(); s = r.create_stream(); s.accept_waveform(16000, y); r.decode_stream(s); return s.result.text


def embed(path):
    y, _ = librosa.load(path, sr=16000); ex = speaker(); s = ex.create_stream(); s.accept_waveform(16000, y); s.input_finished()
    e = np.array(ex.compute(s)); return e / np.linalg.norm(e)


TEMPO = float(json.load(open(os.path.join(ROOT, "config.json"))).get("voice_tempo", 1.0))


def trim(src, dst):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", (f"atempo={TEMPO}," if TEMPO != 1.0 else "") +
                    "silenceremove=start_periods=1:start_threshold=-55dB:start_silence=0.03,areverse,"
                    "silenceremove=start_periods=1:start_threshold=-60dB:start_silence=0.2,areverse", dst], check=True)
    return sf.info(dst).duration


def gen_chatterbox(text, out, seed, exaggeration=0.6, cfg=0.5):
    global _tts
    import torch, torchaudio as ta
    if _tts is None:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        torch.set_num_threads(os.cpu_count() or 2)
        _tts = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); _tts.prepare_conditionals(REF, exaggeration=exaggeration)
    torch.manual_seed(seed)
    wav = _tts.generate(text, language_id="tr", exaggeration=exaggeration, cfg_weight=cfg, temperature=0.8)
    ta.save(out, wav, _tts.sr)


def gen_elevenlabs(text, out, seed):
    """ELEVENLABS_API_KEY ve ELEVENLABS_VOICE_ID ortam değişkenleri gerekir."""
    import urllib.request
    vid = os.environ["ELEVENLABS_VOICE_ID"]; model = os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")
    body = {"text": text, "model_id": model, "seed": seed,
            # enerjik öğretmen tonu: biraz düşük kararlılık + stil vurgusu
            "voice_settings": {"stability": 0.42, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True}}
    if "multilingual_v2" not in model: body["language_code"] = "tr"   # v2.5/flash modelleri dil kodunu destekler
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(),
                                 headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
    mp3 = out.replace(".wav", ".mp3"); open(mp3, "wb").write(urllib.request.urlopen(req, timeout=120).read())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", "24000", "-ac", "1", out], check=True)


def narrate(scenes, outdir, takes=2, engine="chatterbox", log=print):
    """scenes: [{'say': ...}] -> [{'path','dur','sim','spk','hyp'}] (sahne sırasıyla). Var olan çekimler yeniden üretilmez."""
    os.makedirs(outdir, exist_ok=True)
    jobs = [[sc["say"], f"{outdir}/s{i}_t{k}_raw.wav", 1000 * k + i] for i, sc in enumerate(scenes) for k in range(takes)]
    if engine == "chatterbox":
        jf = f"{outdir}/jobs.json"; json.dump(jobs, open(jf, "w"), ensure_ascii=False)
        for _ in range(40):  # bellek dolunca işçi çıkar, kaldığı yerden yeniden başlatılır
            if all(os.path.exists(j[1]) for j in jobs): break
            subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_worker.py"), jf])
    else:
        for text, out, seed in jobs:
            if not os.path.exists(out): gen_elevenlabs(text, out, seed)
    ref = embed(REF) if engine == "chatterbox" else None; res = []
    for i, sc in enumerate(scenes):
        text = sc["say"]; cands = []
        for k in range(takes):
            raw = f"{outdir}/s{i}_t{k}_raw.wav"; tr = f"{outdir}/s{i}_t{k}.wav"
            dur = trim(raw, tr); hyp = transcribe(tr)
            sim = difflib.SequenceMatcher(None, norm(text), norm(hyp)).ratio()
            spk = float(ref @ embed(tr)) if ref is not None else 1.0
            cands.append(dict(path=tr, dur=dur, sim=sim, spk=spk, hyp=hyp))
        best = max(cands, key=lambda x: (round(x["sim"], 2), round(x["spk"], 2), -x["dur"]))
        log(f"sahne {i}: anlaşılırlık {best['sim']:.2f} ses-benzerliği {best['spk']:.2f} süre {best['dur']:.2f}s | {best['hyp']}")
        res.append(best)
    return res

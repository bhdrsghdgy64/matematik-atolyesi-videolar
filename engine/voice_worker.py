"""Ayrı süreçte seslendirme üretir; bellek 6.6 GB'ı geçince çıkar (çağıran tekrar başlatır).
  python3 voice_worker.py jobs.json   # jobs: [[text, out_wav, seed], ...]"""
import sys, os, json, resource
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice
jobs = json.load(open(sys.argv[1]))
for text, out, seed in jobs:
    if os.path.exists(out): continue
    voice.gen_chatterbox(text, out + ".part.wav", seed); os.replace(out + ".part.wav", out)
    rss_gb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6
    print(f"üretildi {os.path.basename(out)} (bellek {rss_gb:.1f} GB)", flush=True)
    if rss_gb > 6.6: sys.exit(3)

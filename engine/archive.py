"""Formül arşivi sayfası (GitHub Pages: docs/index.html). Yayınlanan bölümlerden üretilir.
  python3 engine/archive.py"""
import os, json, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = "https://raw.githubusercontent.com/bhdrsghdgy64/matematik-atolyesi-videolar/main"
answers = json.load(open(os.path.join(ROOT, "comments/answers.json")))
cfg = json.load(open(os.path.join(ROOT, "config.json")))
eps = []
for ep, a in answers.items():
    sp = os.path.join(ROOT, "episodes", ep, "spec.json")
    if not os.path.exists(sp) or not a.get("published"): continue
    spec = json.load(open(sp)); cdir = os.path.join(ROOT, "videos", "cards", ep)
    cards = sorted(f for f in os.listdir(cdir) if f.endswith(".jpg")) if os.path.isdir(cdir) else []
    rules = [s.get("title", "") for s in spec["scenes"] if s["kind"] == "rule" and s.get("card", True) is not False]
    eps.append(dict(id=ep, topic=spec["topic"], date=a["published"], rules=rules, cards=cards, posts=a.get("posts", {}),
                    fmt=spec.get("format", "kural")))
eps.sort(key=lambda e: e["date"], reverse=True)
E = html.escape
items = []
for e in eps:
    imgs = "".join(f'<img loading="lazy" src="{RAW}/videos/cards/{e["id"]}/{c}" alt="{E(e["topic"])} kart {i+1}">' for i, c in enumerate(e["cards"]))
    links = "".join(f'<a href="{E(u)}" target="_blank" rel="noopener">{n}</a>' for k, n in (("instagram", "Instagram"), ("youtube", "YouTube"), ("tiktok", "TikTok"))
                    if (u := e["posts"].get(k)))
    rl = "".join(f"<li>{E(r)}</li>" for r in e["rules"])
    tag = {"hata": "Bu hatayı yapma", "zor": "Zor soru"}.get(e["fmt"], "5 kural")
    items.append(f'''<article class="topic" data-q="{E(e["topic"].lower())} {E(" ".join(e["rules"]).lower())}">
  <header><span class="tag">{tag}</span><h2>{E(e["topic"])}</h2><time>{datetime.date.fromisoformat(e["date"]).strftime("%d.%m.%Y")}</time></header>
  <ol>{rl}</ol>
  <div class="cards">{imgs}</div>
  <nav class="links">{links}</nav>
</article>''')
page = f'''<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Matematik Atölyesi — Formül Arşivi</title>
<meta name="description" content="TYT ve AYT geometri: bütün kurallar ve formül kartları tek yerde.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root{{--bg:#070d22;--card:#0f1a3d;--line:#1f2b55;--y:#ffc233;--c:#29c5f6;--m:#ff3d9a;--t:#e9ecf5;--g:#8a93b0}}
*{{box-sizing:border-box}}body{{margin:0;font-family:Poppins,system-ui,sans-serif;background:radial-gradient(1200px 800px at 50% -10%,#14225099,transparent),var(--bg);color:var(--t)}}
.wrap{{max-width:760px;margin:0 auto;padding:28px 18px 60px}}
.hero h1{{font-size:clamp(28px,7vw,44px);line-height:1.1;margin:6px 0 8px;font-weight:800}}.hero h1 b{{color:var(--y)}}
.hero p{{color:var(--g);margin:0 0 16px}}.count{{display:inline-block;border:1.5px solid var(--y);color:var(--y);border-radius:999px;padding:6px 14px;font-weight:600}}
.search{{width:100%;margin:22px 0 8px;padding:14px 16px;border-radius:14px;border:1px solid var(--line);background:var(--card);color:var(--t);font:inherit}}
.topic{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;margin:16px 0}}
.topic header{{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 12px}}.topic h2{{margin:0;font-size:22px}}time{{color:var(--g);font-size:13px;margin-left:auto}}
.tag{{font-size:12px;font-weight:600;color:var(--y);border:1px solid #ffc23388;border-radius:999px;padding:2px 10px}}
ol{{margin:12px 0;padding-left:22px;color:#cfd5e8}}li{{margin:4px 0}}
.cards{{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:6px}}.cards img{{height:260px;border-radius:12px;scroll-snap-align:start;border:1px solid var(--line)}}
.links{{display:flex;gap:8px;margin-top:12px;flex-wrap:wrap}}.links a{{color:var(--t);text-decoration:none;border:1px solid var(--line);border-radius:10px;padding:7px 12px;font-size:14px}}.links a:hover{{border-color:var(--c)}}
footer{{color:var(--g);text-align:center;font-size:13px;margin-top:30px}}footer a{{color:var(--c)}}
</style></head><body><div class="wrap">
<section class="hero"><span class="tag">TYT • AYT Geometri</span>
<h1>Bütün kurallar <b>tek yerde</b></h1><p>Her gün yeni bir konu: 5 kural, formül kartları ve mini soru. Kaydet, sınavdan önce bak.</p>
<span class="count" id="count"></span></section>
<input class="search" id="q" placeholder="Konu veya kural ara… (ör. açıortay, pisagor)" aria-label="Ara">
<main id="list">{"".join(items) or "<p>İlk kartlar yakında burada.</p>"}</main>
<footer>{len(eps)} konu • Son güncelleme {datetime.date.today().strftime("%d.%m.%Y")}<br>
Instagram · TikTok: <a href="https://www.instagram.com/matematik.atolyesi_/">@matematik.atolyesi_</a> · YouTube: Matematik Atölyesi</footer>
</div><script>
var d=Math.ceil((new Date("{cfg.get("yks_date","2027-06-19")}T10:15:00+03:00")-new Date())/864e5);
document.getElementById("count").textContent=d>0?"YKS'ye "+d+" gün":"Sınavın bol şans!";
document.getElementById("q").addEventListener("input",function(){{var v=this.value.toLocaleLowerCase("tr");
document.querySelectorAll(".topic").forEach(function(a){{a.style.display=a.dataset.q.indexOf(v)>-1?"":"none"}})}});
</script></body></html>'''
open(os.path.join(ROOT, "docs", "index.html"), "w").write(page)
open(os.path.join(ROOT, "docs", ".nojekyll"), "w").write("")
print(f"docs/index.html: {len(eps)} konu")

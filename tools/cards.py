#!/usr/bin/env python3
"""Render the council as a deck of cards: council.html at the repo root.

Usage:
  python3 tools/cards.py           # starter council (+ my-council/ if it exists)
  python3 tools/cards.py --open    # also open it in your browser

Reads seat files from council/ and my-council/, portraits from
portraits/manifest.json and my-council/portraits/manifest.json.
Seat order comes from order.txt in the cast folder (optional).
A seat with no portrait gets a generated sigil. A seat whose file says
'**Status:** sidequest' shows as benched (still on the sheet, not in the room).

No dependencies beyond the Python 3 standard library.
"""
import html, json, os, re, sys, webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INKS = ["#00aeef", "#ec008c", "#fff200", "#ff3c00"]


def field(text, label):
    m = re.search(r"^\*\*" + re.escape(label) + r":\*\*\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def load_seats(folder):
    path = os.path.join(ROOT, folder)
    if not os.path.isdir(path):
        return []
    mdir = os.path.join(ROOT, "portraits") if folder == "council" else os.path.join(path, "portraits")
    mpath = os.path.join(mdir, "manifest.json")
    manifest = json.load(open(mpath, encoding="utf-8")) if os.path.exists(mpath) else {}
    seats = []
    files = sorted(f for f in os.listdir(path) if f.endswith(".md"))
    opath = os.path.join(path, "order.txt")  # optional: one slug per line
    if os.path.exists(opath):
        order = [l.strip() for l in open(opath) if l.strip() and not l.startswith("#")]
        files.sort(key=lambda f: order.index(f[:-3]) if f[:-3] in order else len(order))
    for fn in files:
        if not fn.endswith(".md"):
            continue
        slug = fn[:-3]
        text = open(os.path.join(path, fn), encoding="utf-8").read()
        name = re.search(r"^#\s+(.+)$", text, re.M).group(1).strip()
        p = manifest.get(slug)
        seats.append({
            "slug": slug, "name": name,
            "role": field(text, "Role").split(".")[0],
            "archetype": field(text, "Archetype"),
            "question": field(text, "Signature question").strip('"“”'),
            "tensions": field(text, "Tensions"),
            "benched": field(text, "Status").lower().startswith("sidequest"),
            "img": os.path.relpath(os.path.join(mdir, p["img"]), ROOT) if p else None,
            "pos": (p or {}).get("pos", "center"),
            "credit": f'{p["title"]}, {p["artist"]}. {p["license"]}.' if p else "",
            "source": (p or {}).get("page", ""),
        })
    return seats


def fights(seat, everyone):
    """Other seats named in this seat's Tensions line, in order of mention."""
    t = seat["tensions"]
    hits = []
    for o in everyone:
        if o["slug"] == seat["slug"]:
            continue
        short = o["name"].removeprefix("The ").strip()
        i = t.find(short)
        if i >= 0:
            hits.append((i, o["name"]))
    return [n for _, n in sorted(hits)][:3]


def sigil(seat, n):
    letter = html.escape(seat["name"].removeprefix("The ")[0])
    a, b = INKS[n % 4], INKS[(n + 1) % 4]
    return (f'<svg viewBox="0 0 100 100" role="img" aria-label="{html.escape(seat["name"])} sigil" class="sigil">'
            f'<rect width="100" height="100" fill="#141414"/>'
            f'<circle cx="50" cy="50" r="34" fill="none" stroke="{a}" stroke-width="2"/>'
            f'<text x="53" y="66" text-anchor="middle" font-family="Archivo Black,sans-serif" font-size="46" fill="{b}" opacity=".85">{letter}</text>'
            f'<text x="50" y="64" text-anchor="middle" font-family="Archivo Black,sans-serif" font-size="46" fill="#f0f0f0">{letter}</text></svg>')


def card(seat, n, everyone):
    e = html.escape
    rot = [-1.6, 1.2, -0.8, 1.8, -1.2, 0.9][n % 6]
    art = (f'<img src="{e(seat["img"])}" alt="{e(seat["credit"])}" style="object-position:{e(seat["pos"])}" loading="lazy">'
           if seat["img"] else sigil(seat, n))
    chips = "".join(f'<span class="chip">{e(f)}</span>' for f in fights(seat, everyone))
    credit = (f'<a class="credit" href="{e(seat["source"])}">{e(seat["credit"])}</a>' if seat["source"]
              else '<span class="credit">generated sigil</span>')
    verb = "bring back" if seat["benched"] else "bench"
    cmd = f'bring {seat["name"]} back from sidequest' if seat["benched"] else f'send {seat["name"]} on sidequest'
    return f'''
<article class="sticker{' benched' if seat['benched'] else ''}" style="--r:{rot}deg">
  <div class="card">
    <div class="art">{art}<span class="num">{n + 1:02d}</span></div>
    <div class="body">
      <span class="pill">{e(seat["role"])}</span>
      <h2>{e(seat["name"])}</h2>
      <p class="q">“{e(seat["question"])}”</p>
      <p class="arch">{e(seat["archetype"])}</p>
      {f'<div class="fights"><span class="furn">fights with</span>{chips}</div>' if chips else ''}
      <div class="foot">{credit}<button data-cmd="{e(cmd)}">{verb}</button></div>
    </div>
  </div>
</article>'''


def page(sections):
    total = sum(len(s) for _, s in sections)
    bodies = []
    n = 0
    everyone = [x for _, s in sections for x in s]
    for title, seats in sections:
        cards = []
        for s in seats:
            cards.append(card(s, n, everyone)); n += 1
        add = ('<article class="sticker add" style="--r:1.4deg"><div class="card"><div class="body">'
               '<span class="furn">empty chair</span><h2>Add a seat</h2>'
               '<p class="arch">Name a character you respect who would disagree with this room.</p>'
               '<div class="foot"><span></span><button data-cmd="cast a new seat: ">add</button></div></div></div></article>')
        bodies.append(f'<section><h3 class="furn">{html.escape(title)}</h3><div class="sheet">{"".join(cards)}{add}</div></section>')
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Council</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Space+Grotesk:wght@400;500;600&family=Archivo+Black&display=swap" rel="stylesheet">
<style>
:root{{--bg:#0a0a0a;--paper:#f0f0f0;--c:#00aeef;--m:#ec008c;--y:#fff200;--k:#141414;--o:#ff3c00;--mute:#8a8a8a;
--display:'Archivo Black',Impact,sans-serif;--sans:'Space Grotesk',system-ui,sans-serif;--mono:'Space Mono',ui-monospace,monospace}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{background:var(--bg);color:var(--paper);font-family:var(--sans);-webkit-font-smoothing:antialiased;overflow-x:hidden}}
a{{color:inherit}}
.wrap{{max-width:1280px;margin:0 auto;padding:0 max(16px,2rem)}}
header{{padding:2.6rem 0 1.4rem}}
.furn{{font-family:var(--mono);font-size:.62rem;letter-spacing:.15em;text-transform:uppercase;color:var(--mute)}}
h1{{font-family:var(--display);font-size:clamp(2.6rem,8vw,5.2rem);line-height:.9;text-transform:uppercase;letter-spacing:-.02em;margin:.6rem 0 1rem}}
h1 span{{color:var(--c)}}
.lede{{max-width:52ch;font-size:1.05rem;line-height:1.55;color:#bdbdbd}}
.lede code{{font-family:var(--mono);font-size:.9em;color:var(--y)}}
main{{padding:1.5rem 0 4rem;background-image:linear-gradient(rgba(240,240,240,.035) 1px,transparent 1px),linear-gradient(90deg,rgba(240,240,240,.035) 1px,transparent 1px);background-size:32px 32px}}
section{{margin-bottom:3rem}} section h3{{margin-bottom:1.2rem;border-bottom:1px solid #222;padding-bottom:.5rem}}
.sheet{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:2rem 1.5rem}}
.sticker{{background:var(--paper);padding:8px 8px 10px;border-radius:14px;box-shadow:0 10px 22px rgba(0,0,0,.55);transform:rotate(var(--r));transition:transform .45s cubic-bezier(.3,1.5,.6,1)}}
.sticker:hover{{transform:translateY(-8px) rotate(calc(var(--r)*.3))}}
.card{{background:var(--k);border-radius:7px;overflow:hidden;height:100%;display:flex;flex-direction:column}}
.art{{position:relative;aspect-ratio:4/5;background:#000;overflow:hidden}}
.art img,.art .sigil{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}}
.num{{position:absolute;top:8px;left:8px;font-family:var(--mono);font-weight:700;font-size:.7rem;background:var(--bg);color:var(--y);padding:.15em .5em;border-radius:3px}}
.body{{padding:.9rem 1rem 1rem;display:flex;flex-direction:column;gap:.5rem;flex:1}}
.pill{{align-self:flex-start;font-family:var(--mono);font-size:.56rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;background:var(--y);color:var(--bg);border-radius:999px;padding:.3em .8em}}
h2{{font-family:var(--display);font-size:1.55rem;line-height:1;text-transform:uppercase;letter-spacing:-.01em}}
.q{{font-size:1.08rem;line-height:1.3;font-weight:600;color:var(--paper)}}
.arch{{font-size:.84rem;line-height:1.45;color:#9a9a9a}}
.fights{{display:flex;flex-wrap:wrap;gap:.35rem;align-items:center}}
.chip{{font-family:var(--mono);font-size:.6rem;border:1px solid var(--c);color:var(--c);border-radius:999px;padding:.15em .6em}}
.foot{{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;gap:.6rem;padding-top:.4rem}}
.credit{{font-family:var(--mono);font-size:.55rem;line-height:1.4;color:#6f6f6f;text-decoration:none}}
.credit:hover{{color:var(--c)}}
button{{font-family:var(--mono);font-size:.6rem;letter-spacing:.08em;text-transform:uppercase;background:none;color:var(--paper);border:1px solid #444;border-radius:999px;padding:.35em .9em;cursor:pointer;white-space:nowrap}}
button:hover{{border-color:var(--m);color:var(--m)}}
.benched{{background:#2a2a2a;opacity:.6;box-shadow:none}} .benched .art{{filter:grayscale(1)}} .benched .pill{{background:none;border:1px dashed #555;color:var(--mute)}}
.add{{background:#2a2a2a;box-shadow:none}} .add .card{{background:#101010;border:1px dashed #4a4a4a;min-height:200px}}
.toast{{position:fixed;left:50%;bottom:24px;transform:translateX(-50%) translateY(200%);opacity:0;background:var(--paper);color:var(--bg);font-family:var(--mono);font-size:.75rem;padding:.7em 1.1em;border-radius:8px;transition:transform .25s}}
.toast.on{{transform:translateX(-50%) translateY(0);opacity:1}}
footer .ink{{display:flex;height:9px}} footer .ink div{{flex:1}}
@media (max-width:620px){{.sticker{{--r:0deg!important}}}}
@media (prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
</style></head><body>
<header class="wrap">
  <div class="furn">creative-collisions · {total} seats</div>
  <h1>The <span>Council</span></h1>
  <p class="lede">Here's your room. Bench anyone, bring them back, or add a seat: each button copies a line to paste into Claude. When you're ready: <code>convene the council on: …</code></p>
</header>
<main><div class="wrap">{"".join(bodies)}</div></main>
<footer><div style="height:3px;background:var(--paper)"></div><div class="ink"><div style="background:var(--c)"></div><div style="background:var(--m)"></div><div style="background:var(--y)"></div><div style="background:var(--o)"></div><div style="background:var(--paper)"></div><div style="background:var(--k)"></div></div>
<div class="wrap furn" style="padding:1.3rem max(16px,2rem) 2rem">portraits: public domain, credited on each card · see portraits/CREDITS.md</div></footer>
<div class="toast" role="status" aria-live="polite"></div>
<script>
const t=document.querySelector('.toast');let h;
document.querySelectorAll('button[data-cmd]').forEach(b=>b.addEventListener('click',async()=>{{
  const c=b.dataset.cmd;try{{await navigator.clipboard.writeText(c);t.textContent='copied: '+c+(c.endsWith(': ')?'…':'')}}catch(e){{t.textContent='say this to Claude: '+c}}
  t.classList.add('on');clearTimeout(h);h=setTimeout(()=>t.classList.remove('on'),2600);}}));
</script></body></html>'''


def main():
    mine = load_seats("my-council")
    starter = load_seats("council")
    sections = [("your council", mine), ("starter council", starter)] if mine else [("the starter council", starter)]
    out = os.path.join(ROOT, "council.html")
    open(out, "w", encoding="utf-8").write(page(sections))
    print(f"wrote council.html ({sum(len(s) for _, s in sections)} seats)")
    if "--open" in sys.argv:
        webbrowser.open("file://" + out)


if __name__ == "__main__":
    main()

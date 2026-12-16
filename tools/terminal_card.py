"""Neofetch-style terminal card: ASCII-art avatar beside live GitHub stats.

Run:  GH_TOKEN=... python tools/terminal_card.py [out_dir]
Writes terminal-dark.svg and terminal-light.svg. The daily workflow runs this
and publishes the files to the "output" branch.
"""
import io
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USER = os.environ.get("PROFILE_USER", "Ujwal1410")
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
OUT.mkdir(parents=True, exist_ok=True)

ART_W, ART_H = 52, 32          # characters
RAMP = " .'`^,:;Il!i><~+_-?][}{1)(|tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"  # dark to bright


# ------------------------------------------------------------------ data

def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "User-Agent": "profile-card"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if "errors" in out:
        raise RuntimeError(out["errors"])
    return out["data"]


def stats():
    d = gql(
        """query($u:String!){ user(login:$u){
            createdAt
            followers{ totalCount }
            repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100){
              totalCount nodes{ stargazerCount
                languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name } } } } }
            contributionsCollection{ contributionCalendar{ totalContributions }
              totalCommitContributions totalPullRequestContributions }
            repositoriesContributedTo(contributionTypes:[COMMIT,PULL_REQUEST], first:1){ totalCount }
        }}""",
        {"u": USER},
    )["user"]
    langs = {}
    for n in d["repositories"]["nodes"]:
        for e in n["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    for skip in ("PowerShell", "Batchfile", "Dockerfile", "Makefile", "Shell", "CSS", "HTML", "SCSS"):
        langs.pop(skip, None)
    top = [k for k, _ in sorted(langs.items(), key=lambda kv: -kv[1])[:4]]
    return {
        "created": datetime.fromisoformat(d["createdAt"].replace("Z", "+00:00")).date(),
        "followers": d["followers"]["totalCount"],
        "repos": d["repositories"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in d["repositories"]["nodes"]),
        "contrib": d["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "commits": d["contributionsCollection"]["totalCommitContributions"],
        "prs": d["contributionsCollection"]["totalPullRequestContributions"],
        "contributed": d["repositoriesContributedTo"]["totalCount"],
        "langs": top,
    }


def uptime(since):
    today = date.today()
    y = today.year - since.year
    m = today.month - since.month
    d = today.day - since.day
    if d < 0:
        m -= 1
        d += 30
    if m < 0:
        y -= 1
        m += 12
    return f"{y} year{'s' * (y != 1)}, {m} month{'s' * (m != 1)}, {d} day{'s' * (d != 1)}"


def ascii_art(dark):
    """Avatar as ASCII. The background (sampled from the corners) is left blank, and
    dark clothing/hair still get light characters so the silhouette reads."""
    try:
        from PIL import Image, ImageFilter
        with urllib.request.urlopen(
            urllib.request.Request(f"https://github.com/{USER}.png?size=240", headers={"User-Agent": "profile-card"}),
            timeout=30,
        ) as r:
            img = Image.open(io.BytesIO(r.read())).convert("RGB")
    except Exception:
        return []
    w, h = img.size
    cw = int(h * ART_W * 5.8 / (ART_H * 11))        # match the on-screen aspect of the text block
    cw = min(cw, w)
    img = img.crop(((w - cw) // 2, 0, (w + cw) // 2, h)).filter(ImageFilter.SMOOTH)
    # background mask: flood fill from the border across small neighbour-to-neighbour steps,
    # so a vignetted backdrop is removed but the fill stops at real edges (hair, shoulders)
    mw, mh = 120, int(120 * img.size[1] / img.size[0])
    m = img.resize((mw, mh), Image.LANCZOS)
    mp = m.load()
    seen = [[False] * mw for _ in range(mh)]
    stack = [(x, 0) for x in range(mw)] + [(x, y) for y in range(int(mh * .5)) for x in (0, mw - 1)]   # top + upper sides: backdrop only
    for x, y in stack:
        seen[y][x] = True
    while stack:
        x, y = stack.pop()
        c = mp[x, y]
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < mw and 0 <= ny < mh and not seen[ny][nx]:
                d = mp[nx, ny]
                if abs(d[0] - c[0]) + abs(d[1] - c[1]) + abs(d[2] - c[2]) < 14:
                    seen[ny][nx] = True
                    stack.append((nx, ny))
    mask = Image.new("L", (mw, mh))
    mask.putdata([0 if seen[y][x] else 255 for y in range(mh) for x in range(mw)])
    mask = mask.filter(ImageFilter.MinFilter(3)).resize((ART_W, ART_H), Image.BILINEAR)
    small = img.resize((ART_W, ART_H), Image.LANCZOS)
    rgb = list(small.getdata())
    lum = [(.299 * r + .587 * g + .114 * b) / 255 for r, g, b in rgb]
    fg = [v > 110 for v in mask.getdata()]
    vals = [l for l, f in zip(lum, fg) if f] or [0, 1]
    lo, hi = min(vals), max(vals)
    rows = []
    for y in range(ART_H):
        row = ""
        for x in range(ART_W):
            k = y * ART_W + x
            if not fg[k]:
                row += " "
                continue
            v = (lum[k] - lo) / ((hi - lo) or 1)
            if not dark:
                v = 1 - v
            v = .18 + .82 * v                       # keep dark areas visible
            row += RAMP[min(len(RAMP) - 1, int(v * len(RAMP)))]
        rows.append(row)
    return rows


# ------------------------------------------------------------------ render

THEMES = {
    "dark": dict(bg="#0b1122", bar="#121a33", fg="#c9d4e5", dim="#5b6b85", key="#22d3ee",
                 acc="#a78bfa", hl="#f472b6", art="#7dd3fc", border="#1e2a47", ok="#4ade80"),
    "light": dict(bg="#f8fafc", bar="#e2e8f0", fg="#1e293b", dim="#94a3b8", key="#0e7490",
                  acc="#6d28d9", hl="#be185d", art="#0369a1", border="#cbd5e1", ok="#15803d"),
}

FONT = "'Fira Code', 'JetBrains Mono', Consolas, 'Courier New', monospace"


def render(theme, s, art):
    t = THEMES[theme]
    W, LH, CW = 1000, 21, 8.4   # width, line height, approx char width at 14px
    ax, ix, top = 28, 360, 78
    info = [
        ("title", f"ujwal@sarastra"),
        ("rule", ""),
        ("kv", "Role", "AI/ML Engineer"),
        ("kv", "Focus", "Speech AI, Indic NLP, LLM platforms"),
        ("kv", "Building", "Products @ Sarastra Labs"),
        ("kv", "Research", "Explainable AI for IoMT security"),
        ("kv", "Uptime", uptime(s["created"])),
        ("gap",),
        ("kv", "Languages.Code", ", ".join(s["langs"]) or "Python, TypeScript"),
        ("kv", "Languages.Real", "Kannada, English"),
        ("kv", "Hobbies.Code", "voice pipelines, self-hosted LLMs"),
        ("gap",),
        ("head", "GitHub Stats"),
        ("kv2", "Repos", f'{s["repos"]}', "Contributed", f'{s["contributed"]}'),
        ("kv2", "Commits", f'{s["commits"]:,}', "Pull requests", f'{s["prs"]:,}'),
        ("kv", "Contributions", f'{s["contrib"]:,} in the last year'),
        ("gap",),
        ("prompt",),
    ]
    lines, y, i = [], top, 0
    for item in info:
        kind = item[0]
        delay = f"animation-delay:{0.35 + i * 0.09:.2f}s"
        if kind == "title":
            lines.append(f'<text x="{ix}" y="{y}" class="l" style="{delay}"><tspan fill="{t["key"]}" font-weight="700">ujwal</tspan><tspan fill="{t["fg"]}">@</tspan><tspan fill="{t["acc"]}" font-weight="700">sarastra</tspan></text>')
        elif kind == "rule":
            lines.append(f'<text x="{ix}" y="{y}" class="l" fill="{t["dim"]}" style="{delay}">{"─" * 14}</text>')
        elif kind == "gap":
            y += LH * 0.55
            continue
        elif kind == "head":
            lines.append(f'<text x="{ix}" y="{y}" class="l" style="{delay}"><tspan fill="{t["dim"]}">— </tspan><tspan fill="{t["hl"]}" font-weight="700">{escape(item[1])}</tspan><tspan fill="{t["dim"]}"> {"—" * 20}</tspan></text>')
        elif kind == "kv":
            k, v = item[1], item[2]
            dots = "." * max(2, 18 - len(k))
            lines.append(f'<text x="{ix}" y="{y}" class="l" style="{delay}"><tspan fill="{t["key"]}">{escape(k)}</tspan><tspan fill="{t["dim"]}">:{dots} </tspan><tspan fill="{t["fg"]}">{escape(v)}</tspan></text>')
        elif kind == "kv2":
            k1, v1, k2, v2 = item[1:]
            d1 = "." * max(2, 18 - len(k1))
            d2 = "." * max(2, 13 - len(k2))
            lines.append(
                f'<text x="{ix}" y="{y}" class="l" style="{delay}"><tspan fill="{t["key"]}">{escape(k1)}</tspan><tspan fill="{t["dim"]}">:{d1} </tspan>'
                f'<tspan fill="{t["fg"]}">{escape(v1):<8}</tspan></text>'
                f'<text x="{ix + 330}" y="{y}" class="l" style="{delay}"><tspan fill="{t["dim"]}">| </tspan><tspan fill="{t["key"]}">{escape(k2)}</tspan>'
                f'<tspan fill="{t["dim"]}">:{d2} </tspan><tspan fill="{t["fg"]}">{escape(v2)}</tspan></text>'
            )
        elif kind == "prompt":
            lines.append(
                f'<text x="{ix}" y="{y}" class="l" style="{delay}"><tspan fill="{t["ok"]}">➜</tspan><tspan fill="{t["key"]}"> ~ </tspan>'
                f'<tspan fill="{t["fg"]}">open to collaboration</tspan><tspan class="cur" fill="{t["acc"]}"> █</tspan></text>'
            )
        y += LH
        i += 1
    H = int(max(y + 10, top + len(art) * 11) + 18)
    art_svg = "".join(
        f'<text x="{ax}" y="{top - 6 + r * 11}" class="a" style="animation-delay:{r * 0.03:.2f}s">{escape(row)}</text>'
        for r, row in enumerate(art)
    )
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>
  .l {{ font: 14px {FONT}; white-space: pre; opacity: 0; animation: type .35s ease-out forwards; }}
  .a {{ font: 700 9.6px {FONT}; white-space: pre; fill: {t["art"]}; opacity: 0; animation: type .5s ease-out forwards; }}
  .bar {{ font: 600 12.5px {FONT}; fill: {t["dim"]}; }}
  @keyframes type {{ from {{ opacity: 0; transform: translateX(-6px); }} to {{ opacity: 1; transform: none; }} }}
  .cur {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
</style>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>
<path d="M.5 14.5a14 14 0 0 1 14-14h{W-29}a14 14 0 0 1 14 14V40H.5z" fill="{t["bar"]}"/>
<circle cx="24" cy="20" r="6" fill="#ff5f57"/><circle cx="44" cy="20" r="6" fill="#febc2e"/><circle cx="64" cy="20" r="6" fill="#28c840"/>
<text x="{W/2}" y="25" text-anchor="middle" class="bar">ujwal@sarastra: ~ — neofetch</text>
<text x="{W-20}" y="25" text-anchor="end" class="bar">updated {stamp}</text>
{art_svg}
{"".join(lines)}
</svg>'''


if __name__ == "__main__":
    if not TOKEN:
        sys.exit("Set GH_TOKEN (or GITHUB_TOKEN) to read GitHub stats.")
    s = stats()
    for theme in THEMES:
        (OUT / f"terminal-{theme}.svg").write_text(render(theme, s, ascii_art(theme == "dark")), encoding="utf-8")
    print("wrote terminal cards:", s)

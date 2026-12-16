"""Generate the animated SVG header and project cards used by README.md.

Run:  python tools/make_assets.py   (writes into assets/)
"""
import math
import random
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

BG1, BG2 = "#070b18", "#111a35"
CYAN, VIOLET, PINK = "#22d3ee", "#a78bfa", "#f472b6"
FONT = "'Segoe UI', Inter, system-ui, -apple-system, Helvetica, Arial, sans-serif"
MONO = "'Fira Code', 'JetBrains Mono', Consolas, monospace"


def header():
    w, h = 1200, 340
    random.seed(7)
    bars = []
    n, gap = 72, 2
    bw = (w - 160) / n - gap
    for i in range(n):
        x = 80 + i * (bw + gap)
        # envelope: taller in the middle, like a voice clip
        env = 0.35 + 0.65 * math.sin(math.pi * (i + 0.5) / n) ** 1.5
        bh = 14 + env * 70
        dur = 0.9 + random.random() * 0.9
        delay = -random.random() * dur
        bars.append(
            f'<rect class="bar" x="{x:.1f}" y="{300 - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{bw/2:.1f}" '
            f'style="animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s"/>'
        )
    dots = "".join(
        f'<circle cx="{random.randint(0, w)}" cy="{random.randint(0, h)}" r="{random.choice([1, 1, 1.5, 2])}" '
        f'class="star" style="animation-delay:{-random.random()*4:.2f}s"/>'
        for _ in range(55)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
  <linearGradient id="txt" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-0.5 0;0.5 0;-0.5 0" dur="8s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/>
  </linearGradient>
  <radialGradient id="glow1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".35"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
  <radialGradient id="glow2"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".35"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
  <clipPath id="r"><rect width="{w}" height="{h}" rx="22"/></clipPath>
</defs>
<style>
  .bar {{ fill: url(#wave); opacity: .85; transform-box: fill-box; transform-origin: 50% 100%; animation: talk ease-in-out infinite alternate; }}
  @keyframes talk {{ 0% {{ transform: scaleY(.18); }} 100% {{ transform: scaleY(1); }} }}
  .star {{ fill: #fff; opacity: .15; animation: tw 4s ease-in-out infinite; }}
  @keyframes tw {{ 50% {{ opacity: .7; }} }}
  .g1 {{ animation: drift 12s ease-in-out infinite alternate; }}
  .g2 {{ animation: drift 14s ease-in-out infinite alternate-reverse; }}
  @keyframes drift {{ to {{ transform: translate(120px, 30px); }} }}
  .name {{ font: 800 76px {FONT}; letter-spacing: -1px; fill: url(#txt); animation: up 1.1s cubic-bezier(.2,.8,.2,1) both; }}
  .sub {{ font: 500 22px {FONT}; fill: #cbd5e1; letter-spacing: .5px; animation: up 1.1s .25s cubic-bezier(.2,.8,.2,1) both; }}
  .hi {{ font: 600 16px {MONO}; fill: {CYAN}; letter-spacing: 3px; animation: up 1.1s .1s both; }}
  @keyframes up {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: none; }} }}
</style>
<g clip-path="url(#r)">
  <rect width="{w}" height="{h}" fill="url(#bg)"/>
  <circle class="g1" cx="220" cy="80" r="260" fill="url(#glow1)"/>
  <circle class="g2" cx="980" cy="260" r="280" fill="url(#glow2)"/>
  {dots}
  <text class="hi" x="600" y="70" text-anchor="middle">HI, I'M</text>
  <text class="name" x="600" y="150" text-anchor="middle">Ujwal Kulal</text>
  <text class="sub" x="600" y="192" text-anchor="middle">AI / ML Engineer  ·  Speech AI  ·  Indic NLP  ·  Full-stack ML</text>
  {"".join(bars)}
  <rect width="{w}" height="{h}" rx="22" fill="none" stroke="#ffffff" stroke-opacity=".08"/>
</g>
</svg>'''


CHIP = {
    "Python": "#3776ab", "TypeScript": "#3178c6", "Next.js": "#e5e7eb", "FastAPI": "#009688",
    "MongoDB": "#47a248", "Redis": "#dc382d", "PostgreSQL": "#4169e1", "Docker": "#2496ed",
    "Express": "#e5e7eb", "PyTorch": "#ee4c2c", "Hugging Face": "#ffd21e", "React": "#61dafb",
    "Ollama": "#e5e7eb", "Tailwind": "#06b6d4", "Framer Motion": "#bb4bff", "Whisper": "#a78bfa",
    "Row-Level Security": "#4169e1", "Federated Learning": "#f472b6", "SHAP / LIME": "#facc15",
    "Grad-CAM": "#f97316", "IndicTrans2": "#22d3ee", "YOLOv8": "#a78bfa", "ESP32": "#e7352c", "MQTT": "#660066", "LSTM": "#f472b6",
}


def card(slug, emoji, title, tag, desc, chips, accent):
    w, h = 560, 260
    lines = textwrap.wrap(desc, 56)[:3]
    desc_svg = "".join(
        f'<text class="d" x="32" y="{132 + i*24}" style="animation-delay:{.15 + i*.08:.2f}s">{escape(l)}</text>'
        for i, l in enumerate(lines)
    )
    x, chip_svg = 32, []
    for c in chips:
        cw = 26 + len(c) * 7.6
        if x + cw > w - 24:
            break
        col = CHIP.get(c, "#94a3b8")
        chip_svg.append(
            f'<g transform="translate({x:.0f},206)"><rect width="{cw:.0f}" height="28" rx="14" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".45"/>'
            f'<circle cx="14" cy="14" r="4" fill="{col}"/><text class="c" x="24" y="19">{escape(c)}</text></g>'
        )
        x += cw + 8
    a1, a2 = accent
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0c1224"/><stop offset="1" stop-color="#121a33"/></linearGradient>
  <linearGradient id="bd" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{a1}"/><stop offset=".5" stop-color="{a2}" stop-opacity=".15"/><stop offset="1" stop-color="{a1}"/>
    <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="6s" repeatCount="indefinite"/>
  </linearGradient>
  <radialGradient id="gl" cx="1" cy="0" r="1"><stop offset="0" stop-color="{a1}" stop-opacity=".22"/><stop offset=".6" stop-color="{a1}" stop-opacity="0"/></radialGradient>
</defs>
<style>
  .t {{ font: 700 26px {FONT}; fill: #f8fafc; }}
  .tag {{ font: 700 11px {MONO}; fill: {a1}; letter-spacing: 1.6px; }}
  .d {{ font: 400 15.5px {FONT}; fill: #a8b3c7; animation: in .8s both; }}
  .c {{ font: 600 12.5px {FONT}; fill: #e2e8f0; }}
  .e {{ font: 30px {FONT}; }}
  .glow {{ animation: pulse 4s ease-in-out infinite; }}
  @keyframes pulse {{ 50% {{ opacity: .45; }} }}
  @keyframes in {{ from {{ opacity: 0; transform: translateX(-8px); }} to {{ opacity: 1; transform: none; }} }}
</style>
<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="18" fill="url(#bg)"/>
<rect class="glow" x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="18" fill="url(#gl)"/>
<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="18" fill="none" stroke="url(#bd)" stroke-width="2"/>
<text class="e" x="30" y="66">{emoji}</text>
<text class="t" x="78" y="64">{escape(title)}</text>
<text class="tag" x="32" y="98">{escape(tag)}</text>
{desc_svg}
{"".join(chip_svg)}
</svg>'''
    (OUT / f"card-{slug}.svg").write_text(svg, encoding="utf-8")


CARDS = [
    ("restro-os", "🍽️", "Restro OS", "COLLABORATION · SARASTRA LABS",
     "Multi-tenant restaurant platform: POS, kitchen display, waiter screens and QR table ordering, with tenant isolation in Postgres.",
     ["TypeScript", "PostgreSQL", "Row-Level Security", "Docker"], (CYAN, VIOLET)),
    ("gyan", "🧠", "Gyan", "COLLABORATION · SARASTRA LABS",
     "Private, API-first LLM service: a local model behind an OpenAI-compatible gateway with keys, rate limits and web research with sources.",
     ["Python", "Ollama", "FastAPI", "Docker"], (VIOLET, PINK)),
    ("sarastra-learn", "📚", "Sarastra Learn", "COLLABORATION · SARASTRA LABS",
     "Learning platform with DSA and SQL practice, AI-generated quizzes, streaks and XP.",
     ["Next.js", "FastAPI", "MongoDB", "Redis"], (PINK, CYAN)),
    ("school-management", "🏫", "School Management", "COLLABORATION · TAKSHA PRODUCTS",
     "School management system with a Next.js frontend and a hardened, rate-limited Express API. Live in production.",
     ["Next.js", "Express", "MongoDB", "Redis"], (CYAN, PINK)),
    ("omjanahithya", "🌐", "Om Janahithaya School", "COLLABORATION · TAKSHA PRODUCTS",
     "Production website for an English-medium school in Dakshina Kannada, with smooth motion and SEO.",
     ["Next.js", "Tailwind", "Framer Motion"], (VIOLET, CYAN)),
    ("kannada-voice", "🗣️", "Kannada Voice Banking", "AI / SPEECH · SARASTRA LABS",
     "Speak a banking question in Kannada and get a spoken Kannada answer: speech-to-text, translation, intent, text-to-speech.",
     ["Whisper", "IndicTrans2", "PyTorch", "Hugging Face"], (CYAN, VIOLET)),
    ("smart-iot", "🏭", "Smart Industry IoT", "AI + IOT · SARASTRA LABS",
     "Camera PPE and fall detection, ESP32 gas and temperature sensors, and an LSTM that predicts workplace risk live.",
     ["YOLOv8", "ESP32", "MQTT", "LSTM", "Next.js"], ("#facc15", CYAN)),
    ("iomt-xai", "🔐", "IoMT XAI", "RESEARCH · COMING SOON",
     "Explainable intrusion and insider-threat detection for smart healthcare: Transformers on CIC-IoMT2024 with explanations.",
     ["PyTorch", "Federated Learning", "SHAP / LIME", "FastAPI"], (PINK, VIOLET)),
    ("patravaidya", "🌿", "PatraVaidya", "RESEARCH · COMING SOON",
     "Leaf disease detector: crop, disease, infected-area %, Grad-CAM heat map, in English, Hindi and Telugu with voice.",
     ["PyTorch", "Grad-CAM", "FastAPI"], ("#4ade80", CYAN)),
]

# ---------------------------------------------------------------- bento grid

def _tile_defs(uid, a1, a2):
    """Background, animated aura blobs and shimmering border for one tile."""
    return f'''
  <linearGradient id="bg{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1122"/><stop offset="1" stop-color="#121a33"/></linearGradient>
  <radialGradient id="a{uid}"><stop offset="0" stop-color="{a1}" stop-opacity=".45"/><stop offset="1" stop-color="{a1}" stop-opacity="0"/></radialGradient>
  <radialGradient id="b{uid}"><stop offset="0" stop-color="{a2}" stop-opacity=".4"/><stop offset="1" stop-color="{a2}" stop-opacity="0"/></radialGradient>
  <linearGradient id="s{uid}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{a1}" stop-opacity=".9"/><stop offset=".45" stop-color="#ffffff" stop-opacity=".06"/><stop offset="1" stop-color="{a2}" stop-opacity=".9"/>
    <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="9s" repeatCount="indefinite"/>
  </linearGradient>
  <clipPath id="c{uid}"><rect x="{{x}}" y="{{y}}" width="{{w}}" height="{{h}}" rx="22"/></clipPath>'''


def _tile(uid, x, y, w, h, a1, a2, body):
    defs = _tile_defs(uid, a1, a2).replace("{x}", str(x)).replace("{y}", str(y)).replace("{w}", str(w)).replace("{h}", str(h))
    return defs, f'''
<g clip-path="url(#c{uid})">
  <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#bg{uid})"/>
  <ellipse class="blobA" cx="{x + w*0.2}" cy="{y + h*0.25}" rx="{w*0.45}" ry="{h*0.7}" fill="url(#a{uid})"/>
  <ellipse class="blobB" cx="{x + w*0.85}" cy="{y + h*0.85}" rx="{w*0.4}" ry="{h*0.65}" fill="url(#b{uid})"/>
  {body}
</g>
<rect x="{x+.75}" y="{y+.75}" width="{w-1.5}" height="{h-1.5}" rx="22" fill="none" stroke="url(#s{uid})" stroke-width="1.5"/>'''


BENTO_CSS = f'''
  .blobA {{ animation: dA 11s ease-in-out infinite alternate; }}
  .blobB {{ animation: dB 13s ease-in-out infinite alternate; }}
  @keyframes dA {{ to {{ transform: translate(60px, 25px) scale(1.08); }} }}
  @keyframes dB {{ to {{ transform: translate(-70px, -20px) scale(1.12); }} }}
  .lbl {{ font: 700 12px {MONO}; letter-spacing: 3px; fill: #94a3b8; }}
  .h {{ font: 800 34px {FONT}; fill: #f8fafc; letter-spacing: -.5px; }}
  .p {{ font: 400 17px {FONT}; fill: #b6c2d6; }}
  .m {{ font: 500 15px {MONO}; fill: {CYAN}; }}
  .it {{ font: 500 17px {FONT}; fill: #e2e8f0; }}
  .ck {{ font: 600 13px {FONT}; fill: #e2e8f0; }}
  .gl {{ font: 700 12px {MONO}; letter-spacing: 2px; }}
  .cur {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .live {{ animation: ping 1.6s ease-out infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes ping {{ 0% {{ transform: scale(1); opacity: .8; }} 100% {{ transform: scale(3.2); opacity: 0; }} }}
  .fade {{ animation: fin .9s cubic-bezier(.2,.8,.2,1) both; }}
  @keyframes fin {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
  .wv {{ transform-box: fill-box; transform-origin: 50% 50%; animation: wv ease-in-out infinite alternate; }}
  @keyframes wv {{ from {{ transform: scaleY(.25); }} to {{ transform: scaleY(1); }} }}
  .orb {{ animation: spin 18s linear infinite; transform-origin: {{ox}}px {{oy}}px; }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
'''


def bento_about():
    W, H, G = 1200, 300, 16
    lw = 770
    rx, rw = lw + G, W - lw - G
    random.seed(3)
    wave = "".join(
        f'<rect class="wv" x="{560 + i*9}" y="{226 - (h:=8 + 34*math.sin(math.pi*(i+.5)/22)**2)/2:.1f}" width="5" height="{h:.1f}" rx="2.5" '
        f'fill="url(#wavB)" style="animation-duration:{.7+random.random()*.8:.2f}s;animation-delay:{-random.random():.2f}s"/>'
        for i in range(22)
    )
    d1, t1 = _tile("A", 0, 0, lw, H, CYAN, VIOLET, f'''
  <text class="lbl fade" x="36" y="50">ABOUT</text>
  <text class="h fade" x="36" y="104" style="animation-delay:.1s">Building AI that speaks</text>
  <text class="h fade" x="36" y="146" style="animation-delay:.18s">your language.</text>
  <text class="p fade" x="36" y="192" style="animation-delay:.28s">AI/ML engineer working on speech, Indic NLP and LLM platforms,</text>
  <text class="p fade" x="36" y="218" style="animation-delay:.34s">from raw audio to apps used by real businesses.</text>
  <text class="m fade" x="36" y="262" style="animation-delay:.45s">&gt; open to collaboration<tspan class="cur">_</tspan></text>
  {wave}''')
    items = [("🧠", "Self-hosted LLM platforms"), ("🔬", "IoMT XAI research"), ("🗣️", "Kannada voice AI")]
    li = "".join(
        f'<text class="it fade" x="{rx+30}" y="{128 + i*46}" style="animation-delay:{.2+i*.12:.2f}s">{e}  {escape(t)}</text>'
        for i, (e, t) in enumerate(items)
    )
    ox, oy = rx + rw - 40, 40
    d2, t2 = _tile("B", rx, 0, rw, H, VIOLET, PINK, f'''
  <g class="orb"><circle cx="{ox}" cy="{oy}" r="90" fill="none" stroke="{VIOLET}" stroke-opacity=".25" stroke-dasharray="4 10"/>
  <circle cx="{ox+90}" cy="{oy}" r="5" fill="{PINK}"/></g>
  <text class="lbl fade" x="{rx+30}" y="50">NOW</text>
  <circle class="live" cx="{rx+92}" cy="45.5" r="4.5" fill="#4ade80"/><circle cx="{rx+92}" cy="45.5" r="4.5" fill="#4ade80"/>
  <text class="lbl" x="{rx+104}" y="50" style="fill:#4ade80">LIVE</text>
  {li}''')
    css = BENTO_CSS.replace("{ox}", str(ox)).replace("{oy}", str(oy))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>{d1}{d2}
  <linearGradient id="wavB" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
</defs>
<style>{css}</style>{t1}{t2}
</svg>'''


STACK = [
    ("AI / ML", CYAN, ["Python", "PyTorch", "Hugging Face", "scikit-learn", "OpenCV", "Whisper", "SHAP / LIME"]),
    ("BACKEND", VIOLET, ["FastAPI", "Flask", "Node.js", "Express", "Go", "Java"]),
    ("FRONTEND", PINK, ["TypeScript", "React", "Next.js", "Tailwind", "Three.js", "Framer Motion"]),
    ("DATA", "#4ade80", ["MongoDB", "PostgreSQL", "Redis"]),
    ("CLOUD & OPS", "#facc15", ["AWS", "Google Cloud", "Docker", "Nginx", "Prometheus", "GitHub Actions", "Vercel", "Linux"]),
]


def bento_stack():
    W, G = 1200, 16
    rows = len(STACK)
    H = 70 + rows * 46 + 14
    body = ['<text class="lbl fade" x="36" y="50">STACK</text>']
    for r, (name, col, items) in enumerate(STACK):
        y = 78 + r * 46
        body.append(f'<text class="gl fade" x="36" y="{y+19}" fill="{col}" style="animation-delay:{.1+r*.08:.2f}s">{escape(name)}</text>')
        x = 190
        for j, it in enumerate(items):
            cw = 30 + len(it) * 7.7
            body.append(
                f'<g class="fade" style="animation-delay:{.15+r*.08+j*.04:.2f}s"><rect x="{x:.0f}" y="{y}" width="{cw:.0f}" height="30" rx="15" fill="{col}" fill-opacity=".1" stroke="{col}" stroke-opacity=".4"/>'
                f'<circle cx="{x+15:.0f}" cy="{y+15}" r="4" fill="{col}"/><text class="ck" x="{x+26:.0f}" y="{y+20}">{escape(it)}</text></g>'
            )
            x += cw + 10
    d, t = _tile("C", 0, 0, W, H, PINK, CYAN, "".join(body))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>{d}</defs><style>{BENTO_CSS.replace("{ox}", "0").replace("{oy}", "0")}</style>{t}
</svg>'''


def pill(slug, label, glyph, a1, a2):
    w, h = 230, 56
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a1}"/><stop offset="1" stop-color="{a2}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0;-1 0" dur="5s" repeatCount="indefinite"/></linearGradient>
</defs>
<style>.t {{ font: 700 17px {FONT}; fill: #fff; letter-spacing: .3px; }} .gy {{ font: 20px {FONT}; }}</style>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{h/2-1}" fill="#0b1122"/>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{h/2-1}" fill="url(#g)" fill-opacity=".22"/>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{h/2-1}" fill="none" stroke="url(#g)" stroke-width="2"/>
<text class="gy" x="30" y="36">{glyph}</text><text class="t" x="64" y="35">{escape(label)}</text>
<text class="t" x="{w-34}" y="35" style="fill:{a2}">↗</text>
</svg>'''


if __name__ == "__main__":
    (OUT / "header.svg").write_text(header(), encoding="utf-8")
    for c in CARDS:
        card(*c)
    (OUT / "bento-about.svg").write_text(bento_about(), encoding="utf-8")
    (OUT / "bento-stack.svg").write_text(bento_stack(), encoding="utf-8")
    (OUT / "pill-portfolio.svg").write_text(pill("portfolio", "Portfolio", "🌐", CYAN, VIOLET), encoding="utf-8")
    (OUT / "pill-sarastra.svg").write_text(pill("sarastra", "Sarastra Labs", "🚀", VIOLET, PINK), encoding="utf-8")
    print("wrote", len(CARDS) + 5, "files to", OUT)

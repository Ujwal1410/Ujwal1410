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
    "Grad-CAM": "#f97316", "IndicTrans2": "#22d3ee",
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
    ("iomt-xai", "🔐", "IoMT XAI", "RESEARCH · COMING SOON",
     "Explainable intrusion and insider-threat detection for smart healthcare: Transformers on CIC-IoMT2024 with explanations.",
     ["PyTorch", "Federated Learning", "SHAP / LIME", "FastAPI"], (PINK, VIOLET)),
    ("patravaidya", "🌿", "PatraVaidya", "RESEARCH · COMING SOON",
     "Leaf disease detector: crop, disease, infected-area %, Grad-CAM heat map, in English, Hindi and Telugu with voice.",
     ["PyTorch", "Grad-CAM", "FastAPI"], ("#4ade80", CYAN)),
]

if __name__ == "__main__":
    (OUT / "header.svg").write_text(header(), encoding="utf-8")
    for c in CARDS:
        card(*c)
    print("wrote", len(CARDS) + 1, "files to", OUT)

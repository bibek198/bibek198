#!/usr/bin/env python3
"""Generate the retro-terminal SVG panels for the GitHub profile README.

Run:  python3 tools/make_assets.py      (writes assets/*.svg)

Design rules
- Pure black & white (plus greys). One look for both GitHub light and dark mode.
- Every column sits at a fixed x so alignment survives any monospace font
  (GitHub renders SVG text with the viewer's system fonts; webfonts are blocked).
- Animation uses SMIL (works inside <img> on GitHub, no JS). Lines appear like a
  real boot log, then the cycle repeats.
- Facts come from Final_Resume/master_resume.tex (the verified source). Edit DATA
  below, never invent numbers.
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono','DejaVu Sans Mono',monospace"
FG, DIM, MID, BG, EDGE = "#ededed", "#8c8c8c", "#5a5a5a", "#000000", "#3a3a3a"
CH = 8.5          # approx. monospace advance at 14px (used only for box widths)
CYCLE = 18.0      # seconds per boot loop

# ----------------------------------------------------------------------------- data
BOOT = [  # verb, what, project, metric
    ("mounted", "C++20/Metal perf engine", "ComputeEdge", "86–159 µs per GPU round trip"),
    ("probing", "AES cache-timing leak", "AES-Microscope", "TVLA |t| = 18.8"),
    ("loaded", "Graph-RAG company brain", "Vidur", "49/50 vs 15/50 vector RAG"),
    ("serving", "real-time voice-AI", "ARSoft", "Triton · Pipecat · RAG"),
    ("linked", "ECG/PPG sensor gateway", "BioBridge", "ESP32 · BLE · WebAssembly"),
]
PROJECTS = [  # name, stack, one-liner (<= 48 chars)
    ("ComputeEdge", "C++20 · Metal", "GPU round trips · >20× per extra cmd buffer"),
    ("AES-Microscope", "C++ · ARMv8", "cache-timing leak |t|=18.8 · ARMv8 350× faster"),
    ("Vidur", "Python · FalkorDB", "K8s Graph-RAG · 49/50 · Top 50 of 7,500+"),
    ("biobridge-gateway", "TS · C99 · ESP32", "ECG/PPG over BLE · C99 DSP on chip + Wasm"),
    ("SQLMINT", "C++17", "SQL engine from scratch: parse → execute"),
    ("voice-agent", "Python · MPS", "on-device Hindi voice agent · Sarvam LLM"),
]
CAREER = [  # dates, company, line
    ("2025-11 → 2026-07", "ARSoft", "ML intern · real-time voice-AI served on NVIDIA Triton"),
    ("2026-05 → 2026-07", "NatWest", "technical intern · 60+ accessibility fixes, Coutts app"),
    ("2025-05 → 2025-07", "PlanetWise", "agentic AI intern · +200% qualified leads"),
]
NOW = [  # date, verb, text (<= 24 chars)
    ("[2026-12]", "building", "ComputeEdge (C++/Metal)"),
    ("[2026-12]", "applying", "2027 SDE internships"),
    ("[2027-01]", "open to", "6-month internship"),
    ("[2027-05]", "graduating", "B.Tech ECE, NITW"),
]
HONORS = [
    ("IChO 2022", "represented Nepal (China)"),
    ("NePHO 2023", "National Rank 4"),
    ("MG Fellowship", "Embassy of India, 2020"),
    ("Graph Hacks", "Top 50 of 7,500+"),
]
STACK = [
    ("lang", "C++20, C99, Python, TypeScript, SQL, ARMv8 asm"),
    ("systems", "Apple Metal, ESP32, BLE, WebAssembly, Linux"),
    ("ml", "NVIDIA Triton, Pipecat, Faster-Whisper, Graph-RAG, MCP"),
    ("backend", "FastAPI, WebSockets, PostgreSQL, Docker, AWS EC2"),
    ("testing", "GoogleTest, pytest, ASan/UBSan, GitHub Actions"),
]

# 5x7 pixel font for the banner
GLYPHS = {
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
}


# ----------------------------------------------------------------------------- helpers
def t(x, y, s, fill=FG, size=14, weight="normal", anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def appear(at, cycle=CYCLE):
    """SMIL: hidden until `at` seconds, visible until 96% of the cycle, then reset."""
    k = at / cycle
    return (f'<animate attributeName="opacity" values="0;1;0" keyTimes="0;{k:.4f};0.96" '
            f'dur="{cycle}s" repeatCount="indefinite" calcMode="discrete"/>')


def blink():
    return '<animate attributeName="opacity" values="1;0" dur="1.1s" repeatCount="indefinite" calcMode="discrete"/>'


def inverse(x, y, s, size=14):
    w = len(s) * CH + 10
    return (f'<rect x="{x - 5}" y="{y - 14}" width="{w:.0f}" height="19" fill="{FG}"/>'
            + t(x, y, s, fill=BG, size=size, weight="bold"))


def panel(w, h, title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<defs>
  <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#ffffff" opacity="0.045"/></pattern>
  <filter id="glow" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="0.9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="frame"><rect width="{w}" height="{h}" rx="10"/></clipPath>
</defs>
<g clip-path="url(#frame)" font-family="{FONT}">
  <rect width="{w}" height="{h}" fill="{BG}"/>
  <circle cx="20" cy="16" r="5.5" fill="none" stroke="#d9d9d9" stroke-width="1.4"/>
  <circle cx="38" cy="16" r="5.5" fill="none" stroke="#d9d9d9" stroke-width="1.4"/>
  <circle cx="56" cy="16" r="5.5" fill="none" stroke="#d9d9d9" stroke-width="1.4"/>
  {t(w / 2, 20, title, fill="#9a9a9a", size=12, anchor="middle", extra='letter-spacing="1"')}
  <line x1="0" y1="32" x2="{w}" y2="32" stroke="#2a2a2a"/>
  <g filter="url(#glow)">
{body}
  </g>
  <rect width="{w}" height="{h}" fill="url(#scan)"/>
</g>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{EDGE}"/>
</svg>
'''


# ----------------------------------------------------------------------------- panels
def header():
    w, h = 900, 384
    b = [t(28, 58, "BIBEK.OS v2027 (tty1) · ECE @ NIT Warangal · Nepal ⇄ Warangal", fill=DIM)]

    # pixel banner (with offset shadow), appears at 0.4 s
    px, gap, x0, y0 = 8, 2, 28, 74
    shadow, main = [], []
    for li, ch in enumerate("BIBEK"):
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    x = x0 + li * 62 + c * (px + gap)
                    y = y0 + r * (px + gap)
                    shadow.append(f'<rect x="{x + 4}" y="{y + 4}" width="{px}" height="{px}" fill="{MID}"/>')
                    main.append(f'<rect x="{x}" y="{y}" width="{px}" height="{px}" fill="{FG}"/>')
    b.append(f'<g>{appear(0.4)}{"".join(shadow)}{"".join(main)}</g>')
    b.append(f'<g>{appear(0.8)}'
             + t(372, 90, "Bibek Chaudhary", size=20, weight="bold")
             + t(372, 114, "systems · ML inference · backend")
             + t(372, 134, "C++20 · Python · Metal · ESP32")
             + t(372, 154, '"measure first, then optimise"', fill=DIM)
             + "</g>")

    b.append(f'<g>{appear(1.2)}{t(28, 182, "> booting...", fill=DIM)}</g>')
    for i, (verb, what, proj, metric) in enumerate(BOOT):
        y = 206 + i * 22
        b.append(f'<g>{appear(1.8 + i * 0.5)}'
                 f'<rect x="28" y="{y - 14}" width="54" height="19" fill="{FG}"/>'
                 + t(55, y, "OK", fill=BG, weight="bold", anchor="middle")
                 + t(94, y, verb, fill=DIM) + t(174, y, what) + t(470, y, proj, weight="bold")
                 + t(612, y, metric) + "</g>")

    # "> whoami" typed out char by char
    yw = 206 + len(BOOT) * 22 + 6
    start, step, word = 4.6, 0.12, "whoami"
    widths = [0] + [round((i + 1) * CH + 1, 1) for i in range(len(word))]
    times = [0] + [(start + i * step) / CYCLE for i in range(len(word))]
    vals = ";".join(map(str, widths + [0]))
    keys = ";".join(f"{k:.4f}" for k in times + [0.96])
    b.append(f'<clipPath id="type"><rect x="44" y="{yw - 15}" height="20" width="0">'
             f'<animate attributeName="width" values="{vals}" keyTimes="{keys}" dur="{CYCLE}s" '
             f'repeatCount="indefinite" calcMode="discrete"/></rect></clipPath>')
    b.append(f'<g>{appear(4.3)}{t(28, yw, ">", fill=DIM)}</g>')
    b.append(f'<g clip-path="url(#type)">{t(44, yw, word)}</g>')
    b.append(f'<g>{appear(start + len(word) * step + 0.4)}'
             + t(28, yw + 24, "ex-intern @ NatWest · ARSoft · PlanetWise  |  seeking: 2027 SDE / systems internship")
             + "</g>")
    b.append(f'<g>{appear(start + len(word) * step + 0.9)}{t(28, yw + 48, ">", fill=DIM)}'
             f'<rect x="44" y="{yw + 34}" width="9" height="17" fill="{FG}">{blink()}</rect></g>')
    return panel(w, h, "bibek@nitw: ~ — BIBEK.OS v2027", "\n".join(b))


def projects():
    w = 900
    rows = len(PROJECTS)
    h = 84 + rows * 26 + 30
    b = [t(28, 58, "$", fill=DIM) + t(44, 58, "ls -l ~/projects")]
    for i, (name, stack, desc) in enumerate(PROJECTS):
        y = 88 + i * 26
        b.append(t(28, y, "drwxr-xr-x", fill=MID) + inverse(130, y, name) + t(318, y, stack, fill=DIM) + t(480, y, desc))
    b.append(t(28, 88 + rows * 26 + 6, f"total {rows} · all public · github.com/bibek198", fill=MID))
    return panel(w, h, "~/projects — ls -l", "\n".join(b))


def career():
    w = 900
    h = 84 + len(CAREER) * 26 + 6
    b = [t(28, 58, "$", fill=DIM) + t(44, 58, "cat career.log")]
    for i, (dates, co, line) in enumerate(CAREER):
        y = 88 + i * 26
        b.append(t(28, y, dates, fill=DIM) + t(210, y, co, weight="bold") + t(330, y, line))
    return panel(w, h, "career.log", "\n".join(b))


def now():
    w, h = 440, 196
    b = [t(24, 58, "$", fill=DIM) + t(40, 58, "tail -f now.log")]
    for i, (d, v, s) in enumerate(NOW):
        y = 86 + i * 24
        b.append(t(24, y, d, fill=DIM) + t(112, y, v, fill=DIM) + t(212, y, s))
    y = 86 + len(NOW) * 24
    b.append(f'<rect x="24" y="{y - 13}" width="9" height="17" fill="{FG}">{blink()}</rect>')
    return panel(w, h, "now.log", "\n".join(b))


def honors():
    w, h = 440, 196
    b = [t(24, 58, "$", fill=DIM) + t(40, 58, "cat honors.txt")]
    for i, (k, v) in enumerate(HONORS):
        y = 86 + i * 24
        b.append(t(24, y, "★") + t(46, y, k, weight="bold") + t(186, y, v))
    return panel(w, h, "honors.txt", "\n".join(b))


def stack():
    w = 900
    h = 84 + len(STACK) * 24 + 4
    b = [t(28, 58, "$", fill=DIM) + t(44, 58, "cat stack.conf")]
    for i, (k, v) in enumerate(STACK):
        y = 86 + i * 24
        b.append(t(28, y, k, weight="bold") + t(120, y, "=", fill=DIM) + t(140, y, f"[ {v} ]"))
    return panel(w, h, "stack.conf", "\n".join(b))


def footer():
    w, h = 900, 78
    b = [t(28, 60, "$", fill=DIM) + t(44, 60, "logout")
         + t(120, 60, "— thanks for stopping by. Connection to github.com/bibek198 closed.", fill=DIM)]
    return panel(w, h, "logout", "\n".join(b))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, fn in [("header", header), ("projects", projects), ("career", career), ("now", now),
                     ("honors", honors), ("stack", stack), ("footer", footer)]:
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", OUT / f"{name}.svg")

"""Generates the SVG cards for the SamRo28 profile README.
Edit the CONTENT section and run:  python3 build.py
"""
import base64, os, html
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'assets')
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- palette
BLUE = "#2F6BFF"; BLUE2 = "#5B8CFF"; BLUE3 = "#8DB0FF"; BLUE4 = "#C3D4FF"
DEEP = "#1747D1"          # blue on light backgrounds
INK = "#0B0B0C"; INK2 = "#141416"; LINE = "#2A2A2E"
TXT = "#F4F4F5"; TXT2 = "#D4D4D8"; MUTE = "#A1A1AA"
PALE = "#E7ECF4"; PALE2 = "#D3DCEA"; DARKTXT = "#0A0A0A"; DARKMUTE = "#3F4654"
NAVY = "#040B1F"; NAVY2 = "#0C1A3D"; NAVYMUTE = "#9AA8C8"

W = 1200

# ---------------------------------------------------------------- fonts
FONTS = {k: open(os.path.join(HERE, 'fonts', k + '.woff2'), 'rb').read() for k in ['BSD', 'JBM', 'INT', 'INTB']}
_metrics = {}
def _m(k):
    if k not in _metrics:
        import io
        f = TTFont(io.BytesIO(FONTS[k]))
        _metrics[k] = (f.getBestCmap(), f['hmtx'].metrics, f['head'].unitsPerEm)
    return _metrics[k]

def width(s, font, size, ls=0.0):
    cmap, hm, upm = _m(font)
    w = 0
    for ch in s:
        g = cmap.get(ord(ch))
        w += (hm[g][0] if g else upm * 0.5) / upm * size + ls * size
    return w

def wrap(s, font, size, maxw):
    out, cur = [], ''
    for word in s.split(' '):
        t = (cur + ' ' + word).strip()
        if width(t, font, size) <= maxw or not cur:
            cur = t
        else:
            out.append(cur); cur = word
    if cur: out.append(cur)
    return out

FAM = {'BSD': "BSD", 'JBM': "JBM", 'INT': "INT", 'INTB': "INTB"}
def esc(s): return html.escape(s, quote=True)

class SVG:
    def __init__(self, h, bg, title):
        self.h, self.bg, self.title, self.parts, self.used = h, bg, title, [], set()
    def add(self, s): self.parts.append(s)
    def text(self, x, y, s, font='INT', size=18, fill=TXT, anchor='start', ls=0, upper=False, cls='', style=''):
        self.used.add(font)
        if upper: s = s.upper()
        c = f' class="{cls}"' if cls else ''
        st = f' style="{style}"' if style else ''
        lsp = f' letter-spacing="{ls*size:.2f}"' if ls else ''
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FAM[font]}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{lsp}{c}{st}>{esc(s)}</text>')
    def para(self, x, y, s, maxw, font='INT', size=18, lh=1.55, fill=TXT2, **kw):
        lines = wrap(s, font, size, maxw)
        for i, l in enumerate(lines):
            self.text(x, y + i * size * lh, l, font, size, fill, **kw)
        return y + (len(lines) - 1) * size * lh
    def eyebrow(self, x, y, s, fill):
        self.text(x, y, s, 'JBM', 15, fill, ls=0.08, upper=True)
    def chip(self, x, y, s, fill='none', stroke=DARKTXT, color=DARKTXT, size=15, font='INT', h=38):
        w = width(s, font, size) + 28
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
        self.text(x + w / 2, y + h / 2 + size * 0.36, s, font, size, color, anchor='middle')
        return w
    def arrow(self, x, y, color=DARKTXT):
        self.add(f'<g transform="translate({x:.1f},{y:.1f})"><line class="flow" x1="2" y1="12" x2="22" y2="12" stroke="{color}" stroke-width="2"/><path d="M18 6l7 6-7 6" fill="none" stroke="{color}" stroke-width="2"/></g>')
    def save(self, name):
        faces = ''.join(
            f"@font-face{{font-family:{FAM[k]};src:url(data:font/woff2;base64,{base64.b64encode(FONTS[k]).decode()}) format('woff2')}}"
            for k in sorted(self.used))
        css = faces + CSS
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{self.h}" viewBox="0 0 {W} {self.h}" role="img" aria-label="{esc(self.title)}">'
               f'<title>{esc(self.title)}</title><style>{css}</style>'
               f'<rect width="{W}" height="{self.h}" rx="28" fill="{self.bg}"/>' + ''.join(self.parts) + '</svg>')
        open(os.path.join(OUT, name), 'w').write(svg)
        print(name, len(svg) // 1024, 'KB')

CSS = """
.flow{stroke-dasharray:4 10;animation:flow 1.3s linear infinite}@keyframes flow{to{stroke-dashoffset:-28}}
.orbit{transform-box:view-box;animation:orbit linear infinite}@keyframes orbit{to{transform:rotate(360deg)}}
.pulse{animation:pulse 1.6s ease-in-out infinite}@keyframes pulse{50%{opacity:.3}}
.rise{animation:rise 1.1s cubic-bezier(.2,.8,.2,1) both}@keyframes rise{from{transform:translateY(120px)}}
.fade{animation:fade 1s ease both}@keyframes fade{from{opacity:0}}
.grow{transform-box:fill-box;transform-origin:left;animation:grow 1.4s cubic-bezier(.2,.8,.2,1) both}@keyframes grow{from{transform:scaleX(0)}}
.pop{transform-box:fill-box;transform-origin:center;animation:pop .6s cubic-bezier(.2,.8,.2,1) both}@keyframes pop{from{transform:scale(0);opacity:0}}
.sweep{animation:sweep 6s cubic-bezier(.6,0,.4,1) infinite}@keyframes sweep{0%{transform:translateX(0)}60%,100%{transform:translateX(var(--d))}}
.glow{opacity:0;animation:glow 10s linear infinite}@keyframes glow{0%,2%{opacity:0}4%,18%{opacity:1}20%,100%{opacity:0}}
.gate{animation:gate 4s cubic-bezier(.6,0,.4,1) infinite}@keyframes gate{0%{transform:translateX(0)}50%{transform:translateX(var(--d))}100%{transform:translateX(0)}}
.blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

# ================================================================= CONTENT
NAME = "Samuel Rodero Ballesteros"
HANDLE = "SAMRO28"

STATS = [("2 papers", "First author, JISBD and CLEI 2026."),
         ("3 tools", "QSauron, QuTe and QuMu, built and shipped."),
         ("2 years", "Research engineering at UCLM."),
         ("8.2 GPA", "BSc in Computer Engineering.")]

LOOP = [("Design", "Requirements, models and architecture diagrams before any code."),
        ("Build", "Java and Spring Boot backends, Angular or React on top."),
        ("Test", "Unit and integration tests, with SonarQube keeping the bar."),
        ("Ship", "Docker images going out through Azure Pipelines."),
        ("Write", "Docs and reports for the team, and papers for the community.")]

STACK = [("Languages", ["Java", "Python", "JavaScript", "TypeScript"]),
         ("Backend", ["Spring Boot", "MySQL", "REST APIs"]),
         ("Frontend", ["Angular", "React"]),
         ("DevOps", ["Git", "GitHub", "Docker", "Azure DevOps", "Azure Pipelines", "SonarQube"]),
         ("Quantum", ["Qiskit", "Quirk", "Quantum SE"]),
         ("Next up", ["MSc in AI · VIU", "Machine learning", "MLOps"])]
STACK_CORE = 1   # index of the highlighted card

TOOLS = [("QSauron", "Automatic QSE environment to generate, develop and test quantum circuits.", ["Angular", "TypeScript", "Paper · JISBD 2026"]),
         ("QuTe", "Research tool for testing quantum software, built for the UCLM group.", ["Java", "Spring Boot"]),
         ("QuMu", "Client–server research tool for quantum software, with its own backend and web client.", ["Java", "Spring Boot"])]

PAPERS = [("Published · JISBD 2026", "QSauron — Automatic QSE Environment to Generate, Develop and Test Quantum Circuits", "First author · XXX Conference on Software Engineering and Databases"),
          ("Accepted · CLEI 2026", "An Integrated Model for Representing Quantum Software Projects", "First author · III Latin American Workshop on Quantum Software Engineering (TLISC)")]

# timeline: (lane, label, start, end, style)   years as floats
T0, T1 = 2022.0, 2028.0
LANES = ["Study", "Work", "Wins"]
BARS = [(0, "BSc Computer Engineering · UCLM", 2022.7, 2026.5, 'full'),
        (0, "MSc in AI · VIU", 2026.75, 2028.0, 'open'),
        (1, "Research assistant", 2023.0, 2024.0, 'soft'),
        (1, "Technologist · UCLM", 2024.0, 2026.9, 'full'),
        (1, "Graduate role", 2027.0, 2028.0, 'goal')]
MILES = [(2024.4, "Quantum computing · Deusto"),
         (2025.5, "3rd · Santa Tecla Hackathon"),
         (2026.45, "2 papers · JISBD + CLEI")]
NOW = 2026.9

OPEN_TO = ["Poland", "Portugal", "Spain", "UAE", "UK"]

# ================================================================= 1. HEADER
def header():
    s = SVG(800, INK, f"{NAME} — Software engineer, Java and quantum software")
    P = 56
    s.text(P, 66, HANDLE, 'BSD', 30, TXT, ls=0.04)
    s.text(W - P, 64, "Java · Spring Boot · Quantum SE", 'JBM', 14, MUTE, anchor='end', ls=0.08, upper=True)
    s.eyebrow(P, 136, "Hi, I'm Samuel Rodero Ballesteros", BLUE2)
    lines = [("I design,", TXT), ("build & test", TXT), ("quantum tools", BLUE)]
    for i, (l, c) in enumerate(lines):
        y = 266 + i * 96
        s.add(f'<clipPath id="c{i}"><rect x="{P-6}" y="{y-100}" width="720" height="114"/></clipPath>')
        s.add(f'<g clip-path="url(#c{i})">')
        s.text(P, y, l, 'BSD', 112, c, upper=True, cls='rise', style=f'animation-delay:{i*0.12:.2f}s')
        s.add('</g>')
    s.para(P, 530, "Java and Spring Boot engineer. For two years I have built and tested tools for quantum-software research at UCLM, and two of them are now papers.", 600, size=19, cls='fade', style='animation-delay:.5s')

    cx, cy = 935, 340
    radii = [42, 84, 126, 168, 210]
    s.add('<g fill="none" stroke="#24262D" stroke-width="1.5">' + ''.join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}"{" stroke-dasharray=\"3 6\"" if i == 4 else ""}/>' for i, r in enumerate(radii)) + '</g>')
    cols = [BLUE, BLUE2, BLUE3, BLUE4, None]
    durs = [2.4, 7, 16, 34, 70]
    for r, c, d in zip(radii, cols, durs):
        dot = (f'<circle cx="{cx}" cy="{cy-r}" r="8" fill="{c}"/>' if c else
               f'<circle cx="{cx}" cy="{cy-r}" r="8" fill="{INK}" stroke="{MUTE}" stroke-width="1.5"/>')
        s.add(f'<g class="orbit" style="transform-origin:{cx}px {cy}px;animation-duration:{d}s">{dot}</g>')
    for r, l in zip(radii[:4], ["CODE", "TEST", "SHIP", "PAPER"]):
        s.text(cx + r + 6, cy + 4, l, 'JBM', 10, MUTE)
    s.add(f'<circle class="pulse" cx="{cx}" cy="{cy}" r="9" fill="{BLUE}"/>')
    s.text(cx, cy + 238, "RESEARCH", 'JBM', 11, MUTE, anchor='middle')

    y0 = 648
    s.add(f'<line x1="{P}" y1="{y0}" x2="{W-P}" y2="{y0}" stroke="{LINE}"/>')
    cw = (W - 2 * P) / 4
    for i, (big, small) in enumerate(STATS):
        x = P + i * cw + (24 if i else 0)
        if i: s.add(f'<line x1="{P+i*cw}" y1="{y0+26}" x2="{P+i*cw}" y2="{y0+100}" stroke="{LINE}"/>')
        s.text(x, y0 + 64, big, 'BSD', 46, TXT, upper=True)
        s.para(x, y0 + 94, small, cw - 40, size=15, fill=MUTE)
    s.save('header.svg')

# ================================================================= 2. LOOP
def loop():
    s = SVG(480, BLUE, "How I work: design, build, test, ship, write")
    P = 48
    s.eyebrow(P, 64, "01 — How I work", DARKTXT)
    s.text(P, 150, "Own it end to end", 'BSD', 88, DARKTXT, upper=True)
    s.para(800, 104, "I like owning a feature from the first sketch to the last test. This is the loop behind every tool I have shipped.", 350, size=16, fill=DARKTXT)
    n = len(LOOP); gap = 30
    cw = (W - 2 * P - gap * (n - 1)) / n
    y = 200; ch = 240
    for i, (t, d) in enumerate(LOOP):
        x = P + i * (cw + gap)
        s.add(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="20" fill="{INK}"/>')
        s.add(f'<rect class="glow" style="animation-delay:{i*2}s" x="{x+1:.1f}" y="{y+1}" width="{cw-2:.1f}" height="{ch-2}" rx="19" fill="none" stroke="{BLUE4}" stroke-width="2.5"/>')
        s.text(x + 20, y + 38, f"0{i+1}", 'JBM', 13, BLUE3, ls=0.06)
        s.text(x + 20, y + 84, t, 'BSD', 38, TXT, upper=True)
        s.para(x + 20, y + 118, d, cw - 38, size=15, fill=TXT2, lh=1.5)
        s.add(f'<rect class="glow" style="animation-delay:{i*2}s" x="{x+20:.1f}" y="{y+ch-28}" width="34" height="5" rx="2.5" fill="{BLUE}"/>')
        if i < n - 1: s.arrow(x + cw + 2, y + ch / 2 - 12)
    s.save('loop.svg')

# ================================================================= 3. STACK
def stack():
    s = SVG(620, PALE, "Technical stack")
    P = 48
    s.eyebrow(P, 64, "02 — Stack", DARKMUTE)
    s.text(P, 150, "The", 'BSD', 88, DARKTXT, upper=True)
    s.text(P + width("THE ", 'BSD', 88), 150, "toolbox", 'BSD', 88, DEEP, upper=True)
    s.para(800, 104, "What I reach for every day, and what I am learning next.", 350, size=16, fill=DARKMUTE)
    gap = 14; cols = 3
    cw = (W - 2 * P - gap * (cols - 1)) / cols
    def rows(items):
        r, cx = 1, 0
        for it in items:
            w = width(it, 'INT', 14) + 28
            if cx and cx + w > cw - 36: r += 1; cx = 0
            cx += w + 8
        return r
    ch = 98 + 42 * max(rows(it) for _, it in STACK) + 14
    s.h = 196 + 2 * ch + gap + 48
    for i, (cat, items) in enumerate(STACK):
        x = P + (i % cols) * (cw + gap); y = 196 + (i // cols) * (ch + gap)
        core = i == STACK_CORE
        bg = DARKTXT if core else PALE2
        fg = TXT if core else DARKTXT
        s.add(f'<g class="pop" style="animation-delay:{i*0.08:.2f}s"><rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="20" fill="{bg}"/>')
        s.text(x + 20, y + 34, f"0{i+1}", 'JBM', 12, BLUE3 if core else DARKMUTE, ls=0.06)
        if core: s.text(x + cw - 20, y + 34, "CORE", 'JBM', 12, BLUE3, anchor='end', ls=0.06)
        if cat == "Next up": s.text(x + cw - 20, y + 34, "LEARNING", 'JBM', 12, DEEP, anchor='end', ls=0.06)
        s.text(x + 20, y + 76, cat, 'BSD', 34, fg, upper=True)
        cx, cy = x + 20, y + 98
        for it in items:
            w = width(it, 'INT', 14) + 28
            if cx + w > x + cw - 16: cx = x + 20; cy += 42
            if core: s.chip(cx, cy, it, fill=BLUE, stroke=BLUE, color=DARKTXT, size=14, h=34)
            else: s.chip(cx, cy, it, fill='none', stroke=DARKTXT, color=DARKTXT, size=14, h=34)
            cx += w + 8
        s.add('</g>')
    s.save('stack.svg')

# ================================================================= 4. WORK
def circuit(s, x, y, w, seed):
    # three qubit wires with gates sliding back and forth
    for q in range(3):
        yy = y + q * 22
        s.add(f'<line x1="{x}" y1="{yy}" x2="{x+w}" y2="{yy}" stroke="#2D3242" stroke-width="1.5"/>')
    gx = [0.18, 0.46, 0.72][seed % 3]
    for q, (lab, off) in enumerate([("H", 0.0), ("X", 0.22), ("M", 0.48)]):
        px = x + w * ((gx + off) % 0.85)
        d = w * 0.12 * (1 if (q + seed) % 2 else -1)
        s.add(f'<g class="gate" style="--d:{d:.0f}px;animation-delay:{q*0.3+seed*0.4:.1f}s"><rect x="{px:.1f}" y="{y+q*22-10}" width="20" height="20" rx="4" fill="{[BLUE, BLUE3, INK][q]}" stroke="{BLUE}" stroke-width="1.5"/>')
        s.text(px + 10, y + q * 22 + 5, lab, 'JBM', 11, DARKTXT if q < 2 else BLUE3, anchor='middle')
        s.add('</g>')

def work():
    s = SVG(820, INK, "Tools and papers I have shipped")
    P = 48
    s.eyebrow(P, 64, "03 — Shipped", BLUE2)
    s.text(P, 150, "Tools &", 'BSD', 88, TXT, upper=True)
    s.text(P + width("TOOLS & ", 'BSD', 88), 150, "papers", 'BSD', 88, BLUE, upper=True)
    s.para(800, 104, "Three research tools in under two years, starting from zero quantum knowledge.", 350, size=16, fill=MUTE)
    gap = 14; n = 3
    cw = (W - 2 * P - gap * (n - 1)) / n; ch = 300; y = 196
    for i, (name, desc, tags) in enumerate(TOOLS):
        x = P + i * (cw + gap)
        s.add(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="20" fill="{INK2}" stroke="{LINE}"/>')
        s.text(x + 22, y + 36, f"0{i+1}", 'JBM', 12, BLUE3, ls=0.06)
        circuit(s, x + 70, y + 26, cw - 100, i)
        s.text(x + 22, y + 124, name, 'BSD', 46, TXT, upper=True)
        s.para(x + 22, y + 158, desc, cw - 44, size=15, fill=TXT2, lh=1.5)
        tx, ty = x + 22, y + ch - 52
        for t in tags:
            ww = width(t, 'JBM', 12) + 24
            if tx + ww > x + cw - 16: break
            s.add(f'<rect x="{tx:.1f}" y="{ty}" width="{ww:.1f}" height="30" rx="15" fill="none" stroke="{BLUE}" stroke-width="1.2"/>')
            s.text(tx + ww / 2, ty + 19.5, t, 'JBM', 12, BLUE3, anchor='middle')
            tx += ww + 8
    y = 530
    s.text(P, y, "PUBLICATIONS", 'JBM', 13, MUTE, ls=0.08)
    for i, (tag, title, sub) in enumerate(PAPERS):
        yy = y + 22 + i * 128
        s.add(f'<rect x="{P}" y="{yy}" width="{W-2*P}" height="114" rx="20" fill="{BLUE if i == 0 else INK2}" stroke="{BLUE if i == 0 else LINE}"/>')
        fg = DARKTXT if i == 0 else TXT
        s.text(P + 24, yy + 34, tag, 'JBM', 12, DARKTXT if i == 0 else BLUE3, ls=0.08, upper=True)
        lines = wrap(title.upper(), 'BSD', 32, W - 2 * P - 290)
        for j, l in enumerate(lines[:2]):
            s.text(P + 24, yy + 70 + j * 30, l, 'BSD', 32, fg)
        s.para(W - P - 24 - 190, yy + 34, sub, 190, size=13, fill=DARKTXT if i == 0 else MUTE, lh=1.45)
    s.save('work.svg')

# ================================================================= 5. PATH
def path():
    s = SVG(560, NAVY, "Timeline from 2022 to 2027")
    P = 48
    s.eyebrow(P, 64, "04 — The path", BLUE3)
    s.text(P, 150, "2022", 'BSD', 88, TXT)
    s.text(P + width("2022 ", 'BSD', 88), 150, "→ 2027", 'BSD', 88, BLUE)
    s.para(800, 104, "From first year of the degree to a graduate programme, with research running alongside.", 350, size=16, fill=NAVYMUTE)
    x0, x1 = 170, W - P
    X = lambda t: x0 + (t - T0) / (T1 - T0) * (x1 - x0)
    top = 210; lh = 78
    for yr in range(int(T0), int(T1) + 1):
        xx = X(yr)
        s.add(f'<line x1="{xx:.1f}" y1="{top-14}" x2="{xx:.1f}" y2="{top+lh*3}" stroke="#16264D" stroke-dasharray="3 6"/>')
        s.text(xx + 6, top - 20, str(yr), 'JBM', 12, NAVYMUTE)
    for i, l in enumerate(LANES):
        s.text(P, top + i * lh + 42, l, 'BSD', 28, TXT, upper=True)
    for k, (lane, lab, a, b, st) in enumerate(BARS):
        xa, xb = X(a), X(b); yy = top + lane * lh + 14
        fill = {'full': BLUE, 'soft': BLUE3, 'open': BLUE2, 'goal': 'none'}[st]
        stroke = f' stroke="{BLUE3}" stroke-width="2" stroke-dasharray="6 6"' if st == 'goal' else ''
        s.add(f'<rect class="grow" style="animation-delay:{0.15*k:.2f}s" x="{xa+2:.1f}" y="{yy}" width="{xb-xa-4:.1f}" height="44" rx="10" fill="{fill}"{stroke}/>')
        c = BLUE3 if st == 'goal' else DARKTXT
        s.text(xa + 16, yy + 28, lab, 'INTB', 14, c, cls='fade', style=f'animation-delay:{0.15*k+0.6:.2f}s')
    yy = top + 2 * lh + 36
    s.add(f'<line x1="{x0}" y1="{yy}" x2="{x1}" y2="{yy}" stroke="#16264D" stroke-width="2"/>')
    for k, (t, lab) in enumerate(MILES):
        xx = X(t); up = k % 2 == 0
        s.add(f'<circle class="pop" style="animation-delay:{0.8+0.15*k:.2f}s" cx="{xx:.1f}" cy="{yy}" r="9" fill="{BLUE}" stroke="{NAVY}" stroke-width="3"/>')
        ty = yy - 20 if up else yy + 32
        s.text(xx, ty, lab, 'JBM', 12, TXT2, anchor='middle')
    xn = X(NOW)
    s.add(f'<line x1="{xn:.1f}" y1="{top-6}" x2="{xn:.1f}" y2="{top+lh*3}" stroke="{TXT}" stroke-width="1.5"/>')
    s.add(f'<rect x="{xn-26:.1f}" y="{top+lh*3}" width="52" height="24" rx="12" fill="{TXT}"/>')
    s.text(xn, top + lh * 3 + 16.5, "NOW", 'JBM', 11, NAVY, anchor='middle')
    s.add(f'<circle class="blink" cx="{xn-14:.1f}" cy="{top+lh*3+12}" r="3" fill="{BLUE}"/>')
    s.add(f'<line class="sweep" style="--d:{xn-x0:.0f}px" x1="{x0}" y1="{top-6}" x2="{x0}" y2="{top+lh*3}" stroke="{BLUE3}" stroke-opacity=".5" stroke-width="1.5"/>')
    s.save('path.svg')

# ================================================================= 6. NEXT
def nxt():
    s = SVG(360, BLUE, "Open to graduate roles in 2027")
    P = 48
    s.eyebrow(P, 64, "05 — Next", DARKTXT)
    s.text(P, 150, "Open to graduate", 'BSD', 88, DARKTXT, upper=True)
    s.text(P, 236, "roles · 2027", 'BSD', 88, DARKTXT, upper=True)
    s.para(780, 104, "Java software engineering, anywhere in Europe or beyond. The part-time MSc in AI fits around a full-time job.", 370, size=16, fill=DARKTXT)
    x = P; y = 280
    for c in OPEN_TO:
        x += s.chip(x, y, c, fill=INK, stroke=INK, color=TXT, size=15, h=42) + 10
    s.add(f'<circle class="pulse" cx="{W-P-14}" cy="{y+21}" r="10" fill="{INK}"/>')
    s.text(W - P - 36, y + 27, "AVAILABLE", 'JBM', 14, DARKTXT, anchor='end', ls=0.08)
    s.save('next.svg')

# ================================================================= 7. Section divider for the contributions block
def contrib_title():
    s = SVG(170, INK, "Activity on GitHub")
    P = 48
    s.eyebrow(P, 60, "06 — Activity", BLUE2)
    s.text(P, 140, "Commits,", 'BSD', 88, TXT, upper=True)
    s.text(P + width("COMMITS, ", 'BSD', 88), 140, "live", 'BSD', 88, BLUE, upper=True)
    s.para(800, 92, "Pulled from GitHub every day. The snake eats my contribution graph.", 350, size=16, fill=MUTE)
    s.save('activity.svg')

for f in (header, loop, stack, work, path, nxt, contrib_title):
    f()

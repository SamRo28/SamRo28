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
TAGLINE = [("I design, build", TXT), ("& test quantum tools", BLUE)]
INTRO = "Java and Spring Boot engineer at UCLM, building and testing tools for quantum-software research."

# ================================================================= BANNER
def banner():
    """Compact header: keeps the README short so GitHub's own pinned repos
    and contribution calendar stay visible right below it."""
    s = SVG(316, INK, f"{NAME}: Java and Spring Boot engineer building and testing quantum tools")
    P = 56
    s.text(P, 62, HANDLE, 'BSD', 26, TXT, ls=0.04)
    s.text(P + width(HANDLE, 'BSD', 26, 0.04) + 16, 61, "Java · Spring Boot · Quantum SE", 'JBM', 13, MUTE, ls=0.08, upper=True)
    for i, (l, c) in enumerate(TAGLINE):
        y = 146 + i * 66
        s.add(f'<clipPath id="c{i}"><rect x="{P-6}" y="{y-70}" width="800" height="82"/></clipPath>')
        s.add(f'<g clip-path="url(#c{i})">')
        s.text(P, y, l, 'BSD', 76, c, upper=True, cls='rise', style=f'animation-delay:{i*0.12:.2f}s')
        s.add('</g>')
    s.para(P, 258, INTRO, 640, size=17, cls='fade', style='animation-delay:.5s')

    cx, cy = 1000, 158
    radii = [22, 44, 66, 88, 110]
    s.add('<g fill="none" stroke="#24262D" stroke-width="1.5">' + ''.join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}"{" stroke-dasharray=\"3 6\"" if i == 4 else ""}/>' for i, r in enumerate(radii)) + '</g>')
    cols = [BLUE, BLUE2, BLUE3, BLUE4, None]
    durs = [2.4, 7, 16, 34, 70]
    for r, c, d in zip(radii, cols, durs):
        dot = (f'<circle cx="{cx}" cy="{cy-r}" r="6" fill="{c}"/>' if c else
               f'<circle cx="{cx}" cy="{cy-r}" r="6" fill="{INK}" stroke="{MUTE}" stroke-width="1.5"/>')
        s.add(f'<g class="orbit" style="transform-origin:{cx}px {cy}px;animation-duration:{d}s">{dot}</g>')
    for r, l in zip(radii[1:5], ["CODE", "TEST", "SHIP", "PAPER"]):
        s.text(cx, cy + r - 7, l, 'JBM', 9, MUTE, anchor='middle')
    s.add(f'<circle class="pulse" cx="{cx}" cy="{cy}" r="7" fill="{BLUE}"/>')
    s.save('banner.svg')

banner()

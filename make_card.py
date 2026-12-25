"""Builds dark_mode.svg and light_mode.svg: a text portrait next to a terminal-style card.
Usage: python make_card.py photo.jpg   (photo is 512x512; MASK is traced for it)"""
import sys
import numpy as np
from html import escape
from PIL import Image, ImageDraw, ImageFilter, ImageOps

MASK = [(183,165),(181,120),(190,80),(215,58),(250,52),(290,60),(320,85),(328,108),(324,130),(333,158),
        (325,185),(325,205),(318,228),(305,240),(330,268),(390,310),(405,350),(430,440),(445,512),(20,512),
        (35,400),(60,300),(135,258),(130,235),(145,195),(175,182),(197,185)]
CROP = (128, 42, 370, 339)
COLS, ROWS, CW, CH = 88, 54, 4.5, 9
RAMP = " .`:-;=+*cozaXO#%@"
W, H, TW = 985, 530, 62  # card size, characters in a text row

ROWS_TEXT = [
    ("head", "gregory@moustakas"),
    ("OS", "Windows 11"), ("Age", "15"), ("Host", "Nexstone Digital"), ("Role", "Founder, web designer"),
    ("Location", "Athens, Greece"), ("Editor", "Claude Code"), None,
    ("Languages.Programming", "TypeScript, JavaScript"), ("Languages.Computer", "HTML, CSS"),
    ("Languages.Real", "Greek, English"), ("Stack", "Next.js, Vercel"), None,
    ("head", "- Projects"),
    ("Company", "nexstonedigital.com"), ("Personal", "gregorymoustakas.com"),
    ("AI", "Agents that finish the job"), None,
    ("head", "- Contact"),
    ("Website", "gregorymoustakas.com"), ("LinkedIn", "gregory-moustakas-1a2372440"), ("X", "@moustakas_greg"),
]

def portrait(path, dark):
    im = ImageOps.autocontrast(ImageOps.grayscale(Image.open(path)), cutoff=1)
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(MASK, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1))
    im = im.filter(ImageFilter.UnsharpMask(5, 220, 0)).crop(CROP).resize((COLS, ROWS), Image.LANCZOS)
    m = np.asarray(m.crop(CROP).resize((COLS, ROWS), Image.LANCZOS)) / 255
    v = (np.asarray(im) / 255) ** (1.25 if dark else 0.8)
    v = 0.12 + 0.88 * v if dark else 0.08 + 0.92 * (1 - v)
    k = (v * (len(RAMP) - 1)).round().astype(int).clip(1, len(RAMP) - 1)
    return ["".join(RAMP[c] if a > .5 else " " for c, a in zip(r, b)) for r, b in zip(k, m)]

def build(path, dark):
    c = dict(bg="#161b22", fg="#c9d1d9", key="#ffa657", val="#a5d6ff", dim="#616e7f") if dark else \
        dict(bg="#f6f8fa", fg="#24292f", key="#953800", val="#0a3069", dim="#afb8c1")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'font-family="Consolas,Menlo,\'DejaVu Sans Mono\',monospace"><title>Gregory Moustakas</title>'
         f'<style>text{{white-space:pre}}.k{{fill:{c["key"]}}}.v{{fill:{c["val"]}}}.d{{fill:{c["dim"]}}}</style>'
         f'<rect width="{W}" height="{H}" rx="15" fill="{c["bg"]}"/><g fill="{c["fg"]}" font-size="8.2" font-weight="bold">']
    for i, line in enumerate(portrait(path, dark)):
        s = line.rstrip(); lead = len(s) - len(s.lstrip()); s = s.strip()
        if s:
            o.append(f'<text x="{18 + lead * CW:.1f}" y="{30 + i * CH:.1f}" textLength="{len(s) * CW:.1f}">{escape(s)}</text>')
    o.append('</g><g font-size="16">')
    x0, x1 = 432, W - 18
    cw = (x1 - x0) / TW
    for i, row in enumerate(ROWS_TEXT):
        y = 34 + i * 21
        if row is None:
            continue
        a, b = row
        if a == "head":
            n = len(b) + 1
            o.append(f'<text x="{x0}" y="{y}" fill="{c["fg"]}" textLength="{len(b) * cw:.1f}">{escape(b)}</text>'
                     f'<path d="M{x0 + n * cw:.1f} {y - 5}H{x1}" stroke="{c["dim"]}"/>')
        else:
            dots = TW - 2 - len(a) - 1 - len(b) - 2
            t = (f'<tspan class="d">. </tspan><tspan class="k">{escape(a)}</tspan>:'
                 f'<tspan class="d"> {"." * dots} </tspan><tspan class="v">{escape(b)}</tspan>')
            o.append(f'<text x="{x0}" y="{y}" fill="{c["fg"]}" textLength="{x1 - x0}">{t}</text>')
    o.append('</g></svg>')
    return "\n".join(o)

for name, dark in (("dark_mode.svg", True), ("light_mode.svg", False)):
    open(name, "w", encoding="utf-8", newline="\n").write(build(sys.argv[1], dark))

"""Small SVG toolkit for building clean, professional diagrams by hand.

We emit plain SVG (vector), then rsvg-convert renders it to a high resolution
PNG so it looks crisp in the notebooks. Everything here is geometry plus a few
reusable shapes: rounded cards with soft shadows, gradients, simple icons,
drawers, note pills, and arrows.
"""

FONT = "'Inter','Helvetica Neue',Helvetica,Arial,sans-serif"

# palette
INK = "#1f2937"
MUTED = "#6b7280"
WHITE = "#ffffff"


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def doc(w, h, body, bg="#ffffff", defs_extra=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
  <defs>
    <filter id="soft" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="0" dy="4" stdDeviation="7" flood-color="#0f172a" flood-opacity="0.14"/>
    </filter>
    <filter id="tiny" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.16"/>
    </filter>
    {defs_extra}
  </defs>
  <rect x="0" y="0" width="{w}" height="{h}" fill="{bg}"/>
{body}
</svg>
'''


def grad(gid, c1, c2, vertical=True):
    x2, y2 = ("0", "1") if vertical else ("1", "0")
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/>'
            f'</linearGradient>')


def card(x, y, w, h, fill, stroke, rx=18, sw=2, shadow="soft", op=1.0):
    flt = f' filter="url(#{shadow})"' if shadow else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" ry="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"{flt}/>')


def text(x, y, s, size=16, weight=400, fill=INK, anchor="start", spacing=None):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{ls}>{esc(s)}</text>')


def line(x1, y1, x2, y2, stroke, sw=2, dash=None, arrow=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    a = f' marker-end="url(#{arrow})"' if arrow else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{d}{a}/>'


def arrowhead(mid, color):
    return (f'<marker id="{mid}" markerWidth="12" markerHeight="12" refX="9" refY="5" '
            f'orient="auto" markerUnits="userSpaceOnUse">'
            f'<path d="M1,1 L10,5 L1,9 Z" fill="{color}"/></marker>')


def est_width(s, size):
    """Rough text width for sizing pills."""
    return int(len(s) * size * 0.56) + 28


def pill(x, y, s, fill, stroke, txt=INK, size=14, h=34):
    w = est_width(s, size)
    return (card(x, y, w, h, fill, stroke, rx=h // 2, sw=1.5, shadow="tiny")
            + text(x + w / 2, y + h / 2 + size * 0.36, s, size=size, weight=600,
                   fill=txt, anchor="middle")), w


# ---- icons (drawn inside a 0..1 box, scaled and translated) -----------------
def icon_user(cx, cy, r, color, ring="#ffffff"):
    head = r * 0.42
    return (f'<g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
            f'<circle cx="{cx}" cy="{cy - r*0.22}" r="{head}" fill="{ring}"/>'
            f'<path d="M {cx-r*0.62} {cy+r*0.7} '
            f'a {r*0.62} {r*0.55} 0 0 1 {r*1.24} 0 Z" fill="{ring}"/>'
            f'</g>')


def icon_db(cx, cy, w, h, fill, stroke):
    rx = w / 2
    ry = w * 0.18
    top = cy - h / 2
    bot = cy + h / 2
    body = (f'<path d="M {cx-rx} {top} '
            f'L {cx-rx} {bot} '
            f'A {rx} {ry} 0 0 0 {cx+rx} {bot} '
            f'L {cx+rx} {top} Z" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    rings = ""
    for f in (0.0, 0.36, 0.72):
        yy = top + h * f + ry
        rings += (f'<ellipse cx="{cx}" cy="{yy}" rx="{rx}" ry="{ry}" '
                  f'fill="none" stroke="{stroke}" stroke-width="2"/>')
    cap = f'<ellipse cx="{cx}" cy="{top}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
    return f'<g>{body}{rings}{cap}</g>'


def icon_chat(x, y, w, h, fill, stroke):
    return (f'<g>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h*0.32}" ry="{h*0.32}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<path d="M {x+w*0.22} {y+h} l 0 {h*0.42} l {h*0.5} -{h*0.42} Z" fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'</g>')


def icon_drawer_handle(cx, y, color):
    return f'<line x1="{cx-16}" y1="{y}" x2="{cx+16}" y2="{y}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>'

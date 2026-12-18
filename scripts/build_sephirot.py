"""Builds assets/sephirot.svg: the tech stack as white icons on the Sephirot in the
layout Evangelion uses.

Evangelion's diagram is Athanasius Kircher's 1652 engraving (Oedipus Aegyptiacus,
public domain via Wikimedia Commons) with the pictures removed and the Latin
labels in English. So the ten circles, with their Hebrew rings, come straight
from the engraving, and the channels, side boxes and English labels are redrawn
as vectors on top.

The engraving and every icon are embedded inline, because GitHub renders README
SVGs through <img>, which blocks external references.

To add or move a skill, edit SEPHIROT or PATH_NODES and re-run:
    python scripts/build_sephirot.py
"""

import base64
import math
import re
import struct
import zlib
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ENGRAVING = ASSETS / "kircher-tree-of-life.png"
OUT = ASSETS / "sephirot.svg"

# Native size of the engraving; all coordinates below are in its pixels.
WIDTH, HEIGHT = 1128, 1668
PAD = 24

BG = "#0B0613"
INK = "#F2EDFF"  # engraving lines, a touch off white
WHITE = "#FFFFFF"
ORANGE = "#FF8C1A"
SERIF = "'Times New Roman', Times, serif"

# sephirah: (centre x, centre y, outer radius, icon file stem), measured from the engraving
SEPHIROT = {
    "KETER": (569, 275, 96, "python"),
    "CHOKMAH": (839, 484, 93, "claude"),
    "BINAH": (297, 472, 97, "typescript"),
    "CHESED": (838, 793, 94, "react"),
    "GEVURAH": (290, 789, 96, "django"),
    "TIFERET": (571, 1011, 93, "javascript"),
    "NETZACH": (838, 1149, 93, "nodejs"),
    "HOD": (289, 1151, 95, "java"),
    "YESOD": (581, 1298, 94, "docker"),
    "MALKUTH": (584, 1540, 94, "azure"),
}
NODE_R, NODE_ICON = 56, 62

# The 22 channels in Kircher's numbering (Aleph = 1 ... Tau = 22).
PATHS = [
    ("KETER", "CHOKMAH"), ("KETER", "BINAH"), ("KETER", "TIFERET"),
    ("CHOKMAH", "BINAH"), ("CHOKMAH", "TIFERET"), ("CHOKMAH", "CHESED"),
    ("BINAH", "TIFERET"), ("BINAH", "GEVURAH"),
    ("CHESED", "GEVURAH"), ("CHESED", "TIFERET"), ("CHESED", "NETZACH"),
    ("GEVURAH", "TIFERET"), ("GEVURAH", "HOD"),
    ("TIFERET", "NETZACH"), ("TIFERET", "YESOD"), ("TIFERET", "HOD"),
    ("NETZACH", "HOD"), ("NETZACH", "YESOD"), ("NETZACH", "MALKUTH"),
    ("HOD", "YESOD"), ("HOD", "MALKUTH"), ("YESOD", "MALKUTH"),
]
CANAL_OUTER, CANAL_INNER = 26, 21

# Where "Channel N" sits along a channel (0 = first sephirah, 1 = second). Channels
# not listed use the midpoint; None means no label (too short or crossed). Channels
# holding a path node never get a label.
CHANNEL_LABEL_T = {4: 0.7, 5: 0.42, 7: 0.42, 9: 0.7, 15: None, 17: 0.3, 22: None}

# (from, to, icon file stem, position along the channel): small nodes on channels
PATH_NODES = [
    ("CHOKMAH", "CHESED", "ollama", 0.5),
    ("CHESED", "NETZACH", "expo", 0.42),
    ("GEVURAH", "HOD", "css", 0.42),
    ("TIFERET", "HOD", "html", 0.5),
    ("NETZACH", "YESOD", "postman", 0.55),
    ("HOD", "MALKUTH", "azure-ai-foundry", 0.5),
    ("CHESED", "TIFERET", "astro", 0.5),
]
PATH_NODE_R, PATH_NODE_ICON = 34, 40

# (x, y, text, size, anchor); bold labels name the sephirot
LABELS = [
    (515, 104, "Sephiroth", 30, "end", True), (623, 104, "First", 30, "start", True),
    (569, 166, "Highest Crown", 24, "middle", True),
    (250, 338, "Sephiroth III", 26, "middle", True), (250, 364, "Intelligence or Spirit", 22, "middle", True),
    (900, 350, "Sephiroth II", 26, "middle", True), (900, 376, "Highest Wisdom", 22, "middle", True),
    (175, 662, "Sephiroth V", 26, "middle", True), (175, 688, "Fear", 22, "middle", True),
    (960, 664, "Sephiroth IV", 26, "middle", True), (960, 690, "Magnificence", 22, "middle", True),
    (676, 1030, "Sephiroth VI", 24, "start", True),
    (150, 1074, "Sephiroth VIII", 24, "middle", True),
    (978, 1074, "Sephiroth VII", 24, "middle", True),
    (478, 1520, "Sephiroth X", 26, "end", True), (690, 1520, "Kingdom", 26, "start", True),
    (488, 400, "Archetypal", 22, "middle", False), (650, 400, "World", 22, "middle", False),
    (470, 452, "50 Gates of Light", 18, "middle", False), (672, 452, "32 Paths of Wisdom", 18, "middle", False),
    (690, 522, "Daleth", 20, "middle", False),
    (486, 590, "Tables of", 24, "middle", True), (642, 590, "Moses", 24, "middle", True),
    (482, 706, "The Law", 19, "middle", False), (482, 730, "of Moses", 19, "middle", False),
    (650, 706, "Shadow of the", 19, "middle", False), (650, 730, "Eternal Law", 19, "middle", False),
    (470, 768, "Teth", 20, "middle", False),
    (556, 1180, "World of", 18, "end", True), (596, 1180, "Elements", 18, "start", True),
    (556, 1199, "the foundation", 16, "end", False), (596, 1199, "of all things", 16, "start", False),
]

# Planetary signs and the moon, drawn at the outline's stroke weight
SYMBOL_STROKE = 4
SYMBOLS = (
    # Venus beside Sephiroth VIII
    '<circle cx="172" cy="1142" r="11"/><path d="M172 1153V1178M162 1166H182"/>'
    # Mars beside Sephiroth VII
    '<circle cx="950" cy="1160" r="11"/><path d="M958 1152L973 1137M962 1137H973V1148"/>'
    # Moon under the Kingdom
    '<path d="M584 1642A13 13 0 0 1 584 1668A9 13 0 0 0 584 1642Z" fill="{ink}" stroke="none"/>'
)

# Pictures from the engraving that Evangelion keeps: the two stone tablets (x, y, w, h)
TABLETS = [(458, 601, 56, 80), (615, 601, 55, 80)]

# (x, y, w, h, lines, connector end point): text boxes tied to the tree by a short channel
BOXES = [
    (14, 737, 136, 96, ["35 Princes", "deriving their", "origin from", "Severity"], (290, 789)),
    (978, 741, 136, 96, ["35 Princes", "deriving their", "origin from", "Mercy"], (838, 793)),
    (66, 965, 134, 80, ["365 Negative", "Precepts of", "the Law"], (289, 1005)),
    (928, 965, 136, 80, ["248 Affirmative", "Precepts of", "the Law"], (838, 1005)),
]

# Animation. Every CYCLE seconds a flash runs down the tree in FLASH_ORDER, one sephirah
# every STEP seconds, and energy pours down each channel just after its upper sephirah
# flashes. The Hebrew rings turn on their own, and a scan band sweeps the panel.
FLASH_ORDER = ["KETER", "CHOKMAH", "BINAH", "CHESED", "GEVURAH",
               "TIFERET", "NETZACH", "HOD", "YESOD", "MALKUTH"]
CYCLE, STEP = 9, 0.6
POUR_FRACTION = 0.22  # share of the cycle a pulse takes to run the length of a channel
SPIN_SECONDS = 90
SCAN_SECONDS = 7

ROOT_ATTRS_TO_DROP = {"xmlns", "xmlns:xlink", "width", "height", "role", "version", "x", "y"}


def whiten(colour, knockout=True):
    """Brand colours become white; near-white details become background so they read as cut-outs.
    Pass knockout=False for icons that are already white."""
    if colour == "none" or not knockout:
        return colour if colour == "none" else WHITE
        return colour
    m = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", colour)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
        if min(rgb) > 0xB8 and max(rgb) - min(rgb) < 0x30:
            return BG
    return WHITE


def load_icon(stem, x, y, size, knockout=True, keep_colour=False):
    """Returns the icon as a white nested <svg> centred on (x, y) with its ids namespaced.
    keep_colour=True leaves the brand colours alone, under a separate id namespace."""
    raw = (ASSETS / f"{stem}.svg").read_text(encoding="utf-8")
    open_tag = re.search(r"<svg\b([^>]*)>", raw)
    inner = raw[open_tag.end():raw.rindex("</svg>")]
    attrs = dict(re.findall(r'([\w:-]+)="([^"]*)"', open_tag.group(1)))

    prefix = f"{stem}-c-" if keep_colour else f"{stem}-"
    inner = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', inner)
    inner = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', inner)
    inner = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{prefix}{m.group(1)})", inner)
    if not keep_colour:
        inner = re.sub(r'\bfill="([^"]*)"', lambda m: f'fill="{whiten(m.group(1), knockout)}"', inner)

    kept = {k: v for k, v in attrs.items() if k not in ROOT_ATTRS_TO_DROP}
    if "fill" in kept:
        kept["fill"] = kept["fill"] if keep_colour else whiten(kept["fill"], knockout)
    kept.setdefault("preserveAspectRatio", "xMidYMid meet")
    attr_str = " ".join(f'{k}="{v}"' for k, v in kept.items())
    return (f'<svg x="{x - size / 2:g}" y="{y - size / 2:g}" width="{size}" height="{size}" '
            f'{attr_str}>{inner}</svg>')


def node(x, y, r, stem, icon_size, tint_delay=None):
    """A background disc over the engraving's circle, a white ring, and the icon. With
    tint_delay, a brand-coloured copy fades in over the white one at that point in the cycle."""
    out = (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{BG}" stroke="{WHITE}" stroke-width="3"/>'
           + load_icon(stem, x, y, icon_size))
    if tint_delay is not None:
        out += (f'<g class="tint" style="animation-delay:{tint_delay:.2f}s">'
                + load_icon(stem, x, y, icon_size, keep_colour=True) + '</g>')
    return out


def text(x, y, s, size, anchor="middle", bold=False, extra=""):
    weight = ' font-weight="700"' if bold else ""
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" text-anchor="{anchor}"{weight}{extra}>'
            f'{escape(s)}</text>')


def lerp(a, b, t):
    return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t


def channel_label(n, a, b):
    t = CHANNEL_LABEL_T.get(n, 0.5)
    if t is None:
        return ""
    x, y = lerp(a, b, t)
    angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    if angle > 90:
        angle -= 180
    elif angle <= -90:
        angle += 180
    return text(x, y, f"Channel {n}", 13, extra=f' dominant-baseline="central" transform="rotate({angle:.1f} {x:g} {y:g})"')


def png_chunk(kind, body):
    return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))


def inked_png():
    """The engraving with its palette recoloured: paper becomes transparent and ink becomes
    INK, with a steep alpha slope that drops scan noise. Baking this in, instead of using
    an SVG filter, keeps the rotating rings cheap to redraw."""
    data = ENGRAVING.read_bytes()
    ink = bytes(int(INK[i:i + 2], 16) for i in (1, 3, 5))
    out, i = [data[:8]], 8
    while i < len(data):
        n, = struct.unpack(">I", data[i:i + 4])
        kind, body = data[i + 4:i + 8], data[i + 8:i + 8 + n]
        if kind == b"PLTE":
            greys = body[0::3]  # the palette is greyscale
            alpha = bytes(round(255 * min(1, max(0, 1.15 - 1.35 * v / 255))) for v in greys)
            out += [png_chunk(b"PLTE", ink * len(greys)), png_chunk(b"tRNS", alpha)]
        elif kind != b"gAMA":
            out.append(data[i:i + 12 + n])
        i += 12 + n
    return b"".join(out)


def regular_octagon(cx, cy, r):
    pts = []
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def animation_style():
    return f"""<style>
  .flash {{ opacity: 0; animation: flash {CYCLE}s linear infinite both; }}
  @keyframes flash {{ 0% {{ opacity: 0; }} 3% {{ opacity: 1; }} 14%, 100% {{ opacity: 0; }} }}
  .ripple {{ opacity: 0; transform-box: fill-box; transform-origin: center;
            animation: ripple {CYCLE}s ease-out infinite both; }}
  @keyframes ripple {{ 0% {{ opacity: 0; transform: scale(1); }} 1% {{ opacity: .9; }}
                      18%, 100% {{ opacity: 0; transform: scale(2.4); }} }}
  .pour {{ stroke-dasharray: 8 200; stroke-dashoffset: 8; animation: pour {CYCLE}s linear infinite both; }}
  @keyframes pour {{ 0% {{ stroke-dashoffset: 8; opacity: 0; }} 1% {{ opacity: 1; }}
                    {POUR_FRACTION * 100:g}% {{ stroke-dashoffset: -100; opacity: 1; }}
                    {POUR_FRACTION * 100 + 1:g}%, 100% {{ stroke-dashoffset: -100; opacity: 0; }} }}
  .tint {{ opacity: 0; animation: tint {CYCLE}s linear infinite both; }}
  @keyframes tint {{ 0% {{ opacity: 0; }} 2%, 16% {{ opacity: 1; }} 24%, 100% {{ opacity: 0; }} }}
  .scan {{ animation: scan {SCAN_SECONDS}s linear infinite; }}
  @keyframes scan {{ to {{ transform: translateY({HEIGHT + 2 * PAD + 160}px); }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>"""


def build():
    png = base64.b64encode(inked_png()).decode("ascii")
    centre = {k: v[:2] for k, v in SEPHIROT.items()}
    flash_at = {name: i * STEP for i, name in enumerate(FLASH_ORDER)}

    canals = [f"M{centre[a][0]} {centre[a][1]}L{centre[b][0]} {centre[b][1]}" for a, b in PATHS]
    canals += [f"M{x + (w if end[0] > x else 0)} {end[1]}L{end[0]} {end[1]}" for x, _, w, _, _, end in BOXES]
    canal_d = "".join(canals)

    # The tree sits inside the same HUD panel frame as the README's other sections. The
    # outer SVG uses the panels' 880-unit width so the frame matches them line for line,
    # and the tree is a nested SVG scaled into the body below the title strip.
    from build_hud import MONO, WIDTH as PANEL_W, panel_frame  # here, as build_hud imports this module
    tree_w = PANEL_W * 720 / 830  # about the on-screen size the bare tree had at width 720
    tree_h = tree_w * (HEIGHT + 2 * PAD) / (WIDTH + 2 * PAD)
    tree_x, tree_y = (PANEL_W - tree_w) / 2, 56
    panel_h = round(tree_y + tree_h + 14)
    frame = []
    panel_frame(frame, PANEL_W, panel_h, "MAGI SYSTEM // SEPHIROTIC TREE",
                f"{len(SEPHIROT) + len(PATH_NODES)} NODES // {len(PATHS)} CHANNELS")

    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{PANEL_W}" height="{panel_h}" viewBox="0 0 {PANEL_W} {panel_h}">
<title>Tech stack on the Sephirot</title>
<g font-family="{MONO}">{"".join(frame)}</g>
<svg x="{tree_x:.1f}" y="{tree_y}" width="{tree_w:.1f}" height="{tree_h:.1f}" viewBox="{-PAD} {-PAD} {WIDTH + 2 * PAD} {HEIGHT + 2 * PAD}">
{animation_style()}
<defs>
  <image id="engr" width="{WIDTH}" height="{HEIGHT}" href="data:image/png;base64,{png}"/>
  {"".join(f'<clipPath id="ring-{i}"><circle cx="{x}" cy="{y}" r="{rr + 5}"/></clipPath>' for i, (x, y, rr, _) in enumerate(SEPHIROT.values()))}
  <clipPath id="tablets">{"".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}"/>' for x, y, w, h in TABLETS)}</clipPath>
  <clipPath id="panel"><rect x="{-PAD}" y="{-PAD}" width="{WIDTH + 2 * PAD}" height="{HEIGHT + 2 * PAD}" rx="28"/></clipPath>
  <filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <linearGradient id="scanband" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}" stop-opacity="0"/><stop offset=".85" stop-color="{INK}" stop-opacity=".07"/><stop offset=".97" stop-color="{INK}" stop-opacity=".16"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>
</defs>
<path d="{canal_d}" fill="none" stroke="{INK}" stroke-width="{CANAL_OUTER}"/>
<path d="{canal_d}" fill="none" stroke="{BG}" stroke-width="{CANAL_INNER}"/>''']

    # Energy pulses ride inside the channels, under the labels, circles and nodes.
    parts.append(f'<g fill="none" stroke="{ORANGE}" stroke-width="7" stroke-linecap="round">')
    for a, b in PATHS:
        (x1, y1), (x2, y2) = centre[a], centre[b]
        parts.append(f'<path class="pour" style="animation-delay:{flash_at[a] + .15:.2f}s" pathLength="100" '
                     f'd="M{x1} {y1}L{x2} {y2}"/>')
    parts.append("</g>")

    occupied = {(a, b) for a, b, _, _ in PATH_NODES}
    parts.append(f'<g font-family="{SERIF}" fill="{INK}" font-style="italic">')
    for n, (a, b) in enumerate(PATHS, 1):
        if (a, b) not in occupied:
            parts.append(channel_label(n, centre[a], centre[b]))
    parts.append("</g>")

    # Background discs keep the channels out of the circles, then the engraving shows only there.
    for x, y, rr, _ in SEPHIROT.values():
        parts.append(f'<circle cx="{x}" cy="{y}" r="{rr + 3}" fill="{BG}"/>')
    # Each circle's engraving turns slowly, alternating direction.
    for i, (x, y, _, _) in enumerate(SEPHIROT.values()):
        turn = 360 if i % 2 == 0 else -360
        parts.append(f'<g clip-path="url(#ring-{i})"><use href="#engr">'
                     f'<animateTransform attributeName="transform" type="rotate" from="0 {x} {y}" '
                     f'to="{turn} {x} {y}" dur="{SPIN_SECONDS}s" repeatCount="indefinite"/></use></g>')
    parts.append('<use href="#engr" clip-path="url(#tablets)"/>')

    # Half-dark disc above the crown
    kx = centre["KETER"][0]
    parts.append(f'<circle cx="{kx}" cy="94" r="40" fill="{BG}" stroke="{INK}" stroke-width="3"/>'
                 f'<path d="M{kx - 40} 94A40 40 0 0 0 {kx + 40} 94Z" fill="{INK}"/>')

    parts.append(f'<g fill="none" stroke="{INK}" stroke-width="{SYMBOL_STROKE}" stroke-linecap="round" '
                 f'stroke-linejoin="round">{SYMBOLS.format(ink=INK)}</g>')

    parts.append(f'<g font-family="{SERIF}" fill="{INK}">')
    for x, y, s, size, anchor, bold in LABELS:
        parts.append(text(x, y, s, size, anchor, bold))
    for x, y, w, h, lines, _ in BOXES:
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{BG}" stroke="{INK}" stroke-width="2.5"/>')
        top = y + h / 2 - (len(lines) - 1) * 10.5
        for i, line in enumerate(lines):
            parts.append(text(x + w / 2, top + i * 21, line, 17, bold=(i == 0),
                              extra=' dominant-baseline="central"'))
    parts.append("</g>")

    # Lightning flash: a glow and an AT-field ripple at each sephirah in turn.
    for name in FLASH_ORDER:
        x, y = centre[name]
        delay = f'style="animation-delay:{flash_at[name]:.2f}s"'
        parts.append(f'<polygon class="ripple" {delay} points="{regular_octagon(x, y, NODE_R + 10)}" '
                     f'fill="none" stroke="{ORANGE}" stroke-width="3"/>')
        parts.append(f'<circle class="flash" {delay} cx="{x}" cy="{y}" r="{NODE_R + 6}" fill="none" '
                     f'stroke="{ORANGE}" stroke-width="5" filter="url(#soft)"/>')

    for name, (x, y, _, stem) in SEPHIROT.items():
        parts.append(node(x, y, NODE_R, stem, NODE_ICON, tint_delay=flash_at[name]))
    for a, b, stem, t in PATH_NODES:
        x, y = lerp(centre[a], centre[b], t)
        # The pulse's head (8 of 108 dash units ahead) reaches t along the channel at this point.
        arrive = flash_at[a] + .15 + POUR_FRACTION * CYCLE * 100 * t / 108
        parts.append(f'<circle class="flash" style="animation-delay:{arrive:.2f}s" cx="{x:g}" cy="{y:g}" '
                     f'r="{PATH_NODE_R + 5}" fill="none" stroke="{ORANGE}" stroke-width="4" filter="url(#soft)"/>')
        parts.append(node(x, y, PATH_NODE_R, stem, PATH_NODE_ICON, tint_delay=arrive))

    parts.append(f'<g clip-path="url(#panel)"><rect class="scan" x="{-PAD}" y="{-PAD - 160}" '
                 f'width="{WIDTH + 2 * PAD}" height="160" fill="url(#scanband)"/></g>')

    parts.append("</svg>")  # nested tree
    parts.append("</svg>\n")
    OUT.write_text("\n".join(parts), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    build()

"""Builds the Evangelion-style README pieces: NERV HUD section headings, the MAGI
terminal panels for About me and Currently working on, and the AT-field buttons.

GitHub strips CSS from README text, so these are self-contained SVGs like the
rest of assets/. To change any wording, edit the data below and re-run:
    python scripts/build_hud.py
"""

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

from build_sephirot import load_icon

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

BG = "#0B0613"
INK = "#F2EDFF"
ORANGE = "#FF8C1A"
RED = "#E0262B"
PURPLE = "#9B6BFF"
GREEN = "#44B78B"
WHITE = "#FFFFFF"
MONO = "Consolas, Menlo, 'DejaVu Sans Mono', 'Courier New', monospace"
SANS = "Arial, 'Helvetica Neue', Helvetica, sans-serif"
MINCHO = "'Yu Mincho', 'Hiragino Mincho ProN', 'MS Mincho', 'Noto Serif CJK JP', 'Noto Serif JP', serif"
SERIF = "'Times New Roman', Times, serif"
SCREEN_ORANGE = "#FF6B2B"
TEAL = "#4FE3B5"
MINT = "#86F7AE"
MINT_INK = "#03140A"
SIGNAL_GREEN = "#5CFF8A"
CHAR_W = 0.6  # widest common monospace advance, in em; wrapping uses it so text never overflows

WIDTH = 880
# Vertical rhythm. GitHub adds 16px under every <p>; these add to that, inside the SVGs,
# so the space scales with the image and is identical in every section.
HEADING_GAP = 18  # transparent space under each title card, before its content
DIVIDER_PAD = 14  # transparent space above and below the section divider

# file stem: (code, heading, Eva tag on the right)
HEADINGS = {
    "about": ("01", "ABOUT ME", "PERSONNEL FILE"),
    "mission": ("02", "CURRENTLY WORKING ON", "ACTIVE OPERATION"),
    "connect": ("03", "CONNECT", "COMMS CHANNEL"),
    "stack": ("04", "TECH STACK", "ARMAMENT"),
    "streak": ("05", "GITHUB STREAK", "SYNC RATE"),
}

ABOUT_TITLE = ("MAGI SYSTEM // PERSONNEL FILE", "CLEARANCE: OPEN")
ABOUT_ROWS = [
    ("NAME", "Sathindu Perera"),
    ("DESIGNATION", "Co-founder of NovaPods"),
    ("ASSIGNMENT", "Forward deployment: taking products into customer environments and making them work"),
    ("TRAINING", "Software Engineering undergraduate at IIT"),
    ("STATUS", "Open to collaborating on deployment, infrastructure and product engineering"),
]
STATUS_ROW = "STATUS"  # gets a blinking light

MISSION_TITLE = ("OPERATION // MCP RUG-PULL DETECTOR", "FINAL-YEAR THESIS")
MISSION_SUMMARY = (
    "Catches MCP tools that change after you've approved them. When a server rewrites a tool's "
    "description, the detector compares it with the version you approved and flags it only if the "
    "tool now claims it can do more. Ordinary edits go through without interrupting you."
)
# The MAGI status screen, drawn in its own 820 x 540 box and mirrored about its centre
# line, so the two diagonal links leave Balthasar at equal angles. Each unit: name, role,
# description, panel outline, name (x, y, anchor), description (x, y, wrap width).
MAGI_W, MAGI_H = 820, 540
MAGI_CX = MAGI_W // 2
MAGI_NAME_SIZE = 20
MAGI_BODY_SIZE, MAGI_BODY_LINE = 12.5, 16
MAGI_UNITS = [
    ("BALTHASAR·2", "DATASET",
     "Trained on a dataset I'm building, where each harmless revision is paired with a malicious "
     "version of the same tool",
     [(295, 14), (525, 14), (525, 190), (470, 245), (350, 245), (295, 190)],
     (MAGI_CX, 48, "middle"), (313, 92, 194)),
    ("CASPER·3", "BENCHMARK",
     "Benchmarked against hash pinning, single-version classifiers and LLM judges on how many "
     "false alarms it raises",
     [(16, 262), (250, 262), (330, 342), (330, 520), (16, 520)],
     (40, 300, "start"), (40, 348, 272)),
    ("MELCHIOR·1", "MODEL",
     "Reads both versions side by side, using embedding-difference models (MiniLM / MPNet) or "
     "cross-encoding to represent the difference. A classfier fine tunned on the dataset decides if the change is malicious.",
     [(570, 262), (804, 262), (804, 520), (490, 520), (490, 342)],
     (580, 300, "start"), (514, 348, 266)),
]
# Orange bars bridging the gaps (drawn under the units): chamfer to chamfer on each
# side, mirror images of each other, plus the bar under MAGI.
MAGI_LINKS = [((322.5, 217.5), (290, 302)), ((497.5, 217.5), (530, 302)), ((330, 470), (490, 470))]
MAGI_CHECKUP = "定期検診"  # periodic checkup
MAGI_DONE = "終了"  # complete
MAGI_CODE = "CODE:127"
MAGI_READOUT = ["FILE:AKAGI_CHK", "EXTENTION:0256", "EX_MODE:ON", "PRIORITY:A--"]
# Deliberation loop: each unit flickers on in its number order, MAGI_VOTE_STEP apart,
# then the ALL GREEN box answers. Units stay solid for most of the loop so they read.
MAGI_CYCLE = 8
MAGI_VOTE_STEP = 1.1

# file stem: (label, icon stem or None for the drawn envelope, icon is already white)
BUTTONS = {
    "email": ("EMAIL", None, False),
    "linkedin": ("LINKEDIN", "linkedin", False),
    "github": ("GITHUB", "github", True),
}

STYLE = f"""<style>
  text {{ font-family: {MONO}; }}
  .blink {{ animation: blink 1.6s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: .15; }} }}
  .pulse {{ animation: pulse 3s ease-in-out infinite; }}
  @keyframes pulse {{ 0%, 100% {{ opacity: .25; }} 50% {{ opacity: .7; }} }}
  .vote {{ animation: magi-vote {MAGI_CYCLE}s steps(1, end) infinite both; }}
  @keyframes magi-vote {{ 0% {{ opacity: 1; }} 1%, 4%, 7% {{ opacity: .12; }} 2.5%, 5.5%, 9%, 100% {{ opacity: 1; }} }}
  .verdict {{ animation: magi-verdict {MAGI_CYCLE}s steps(1, end) infinite both; }}
  @keyframes magi-verdict {{ 0%, 47%, 51% {{ opacity: .18; }} 45%, 49%, 53%, 100% {{ opacity: 1; }} }}
  .checkup {{ animation: checkup 1.6s steps(1, end) infinite; }}
  @keyframes checkup {{ 50% {{ opacity: .35; }} }}
  .flow {{ stroke-dasharray: 10 90; animation: link-flow 1.4s linear infinite; }}
  @keyframes link-flow {{ from {{ stroke-dashoffset: 10; }} to {{ stroke-dashoffset: -90; }} }}
  .magi-glow {{ animation: magi-glow 2s ease-in-out infinite; }}
  @keyframes magi-glow {{ 50% {{ opacity: .65; }} }}
  .cursor {{ animation: cursor .9s steps(1, end) infinite; }}
  @keyframes cursor {{ 50% {{ fill-opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>"""


def svg_open(w, h, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n<title>{escape(title)}</title>\n{STYLE}')


def octagon_path(x, y, w, h, cut):
    """Rectangle with its corners clipped at 45 degrees."""
    return (f"M{x + cut} {y}H{x + w - cut}L{x + w} {y + cut}V{y + h - cut}L{x + w - cut} {y + h}"
            f"H{x + cut}L{x} {y + h - cut}V{y + cut}Z")


def text(x, y, s, size, fill, anchor="start", bold=False, spacing=0, extra=""):
    weight = ' font-weight="700"' if bold else ""
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"'
            f'{weight}{ls}{extra}>{escape(s)}</text>')


def wrap(s, width_px, size):
    return textwrap.wrap(s, max(1, int(width_px / (size * CHAR_W))))


def write(name, parts):
    path = ASSETS / f"{name}.svg"
    path.write_text("\n".join(parts) + "\n</svg>\n", encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def heading(stem, code, title, tag):
    h = 46
    parts = [svg_open(WIDTH, h + HEADING_GAP, title.title())]
    parts.append(f'<path d="{octagon_path(1, 1, WIDTH - 2, h - 2, 9)}" fill="{BG}" stroke="{ORANGE}" stroke-width="1.5"/>')
    parts.append(f'<path d="{octagon_path(12, 10, 40, 26, 5)}" fill="{RED}"/>')
    parts.append(text(32, 28, code, 15, WHITE, "middle", True))
    parts.append(f'<text x="64" y="29" font-size="16" font-weight="700" letter-spacing="3" fill="{INK}">'
                 f'<tspan fill="{ORANGE}">//</tspan> {escape(title)}</text>')
    tick_x = WIDTH - 50 - 12 * 8
    parts.append(text(tick_x - 12, 27, tag, 10.5, ORANGE, "end", spacing=3))
    for i in range(12):
        parts.append(f'<rect x="{tick_x + i * 8}" y="17" width="3.5" height="12" fill="{ORANGE}" '
                     f'opacity="{1 - i * 0.07:.2f}"/>')
    parts.append(f'<rect class="blink" x="{WIDTH - 32}" y="18" width="10" height="10" fill="{GREEN}"/>')
    write(f"hud-{stem}", parts)


def panel_frame(parts, w, h, title, tag):
    """Dark panel with scan lines, orange corner brackets and a title strip."""
    parts.append(f'<defs><pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
                 f'<rect width="4" height="1" fill="{PURPLE}" opacity=".07"/></pattern></defs>')
    parts.append(f'<rect width="{w}" height="{h}" rx="6" fill="{BG}"/><rect width="{w}" height="{h}" rx="6" fill="url(#scan)"/>')
    parts.append(f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="6" fill="none" stroke="{PURPLE}" stroke-opacity=".45" stroke-width="1.5"/>')
    arm = 22
    for cx, cy, dx, dy in ((8, 8, 1, 1), (w - 8, 8, -1, 1), (8, h - 8, 1, -1), (w - 8, h - 8, -1, -1)):
        parts.append(f'<path d="M{cx} {cy + dy * arm}V{cy}H{cx + dx * arm}" fill="none" stroke="{ORANGE}" stroke-width="3"/>')
    parts.append(f'<rect x="28" y="19" width="4" height="15" fill="{RED}"/>')
    parts.append(text(40, 31, title, 13, ORANGE, bold=True, spacing=3))
    parts.append(text(w - 28, 31, tag, 10.5, PURPLE, "end", spacing=3))
    parts.append(f'<path d="M28 45H{w - 28}" stroke="{ORANGE}" stroke-opacity=".5" stroke-dasharray="2 4"/>')


BODY_TOP = 72  # baseline of the first line under the title strip


def about_panel():
    size, line_h, key_x, val_x = 13, 19, 40, 200
    rows, y = [], BODY_TOP
    for key, value in ABOUT_ROWS:
        lead = 17 if key == STATUS_ROW else 0
        lines = wrap(value, WIDTH - val_x - 40 - lead, size)
        rows.append((key, lines, y, lead))
        y += len(lines) * line_h + 14
    h = y + 6

    parts = [svg_open(WIDTH, h, "About me")]
    panel_frame(parts, WIDTH, h, *ABOUT_TITLE)
    for i, (key, lines, top, lead) in enumerate(rows):
        if i:
            parts.append(f'<path d="M{key_x} {top - 20}H{WIDTH - 40}" stroke="{PURPLE}" stroke-opacity=".2"/>')
        parts.append(text(key_x, top, key, 11, PURPLE, bold=True, spacing=3))
        if lead:
            parts.append(f'<rect class="blink" x="{val_x}" y="{top - 9}" width="9" height="9" fill="{GREEN}"/>')
        for j, line in enumerate(lines):
            parts.append(text(val_x + lead, top + j * line_h, line, size, INK))
    write("panel-about", parts)


def font(family):
    # inline style, because the sheet's `text` rule would beat a font-family attribute
    return f' style="font-family:{family}"'


def teal_rule(parts, x1, x2, y):
    parts.append(f'<path d="M{x1} {y}H{x2}M{x1} {y + 5}H{x2}" stroke="{TEAL}" stroke-width="2"/>')


def magi_screen(ox, oy):
    """The MAGI status screen: three units in a Y around MAGI, with the checkup readouts."""
    p = [f'<g transform="translate({ox} {oy})">']
    p.append(f'<defs><filter id="glow" x="-10%" y="-10%" width="120%" height="120%">'
             f'<feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/>'
             f'<feMergeNode in="SourceGraphic"/></feMerge></filter>'
             f'<pattern id="crt" width="3" height="3" patternUnits="userSpaceOnUse">'
             f'<rect width="3" height="1" fill="#000" opacity=".28"/></pattern></defs>')
    p.append(f'<rect width="{MAGI_W}" height="{MAGI_H}" fill="#050304"/>')
    p.append(f'<rect x="3" y="3" width="{MAGI_W - 6}" height="{MAGI_H - 6}" fill="none" stroke="{SCREEN_ORANGE}" stroke-width="1.5"/>'
             f'<rect x="8" y="8" width="{MAGI_W - 16}" height="{MAGI_H - 16}" fill="none" stroke="{SCREEN_ORANGE}" stroke-opacity=".4"/>')
    p.append('<g filter="url(#glow)">')

    # left: checkup, code and file readout, with a blinking cursor after the last line
    p.append('<g class="checkup">')
    teal_rule(p, 24, 280, 24)
    p.append(text(22, 84, MAGI_CHECKUP, 52, SCREEN_ORANGE, bold=True, extra=font(MINCHO)))
    teal_rule(p, 24, 280, 96)
    p.append('</g>')
    p.append(text(24, 140, MAGI_CODE, 34, SCREEN_ORANGE, bold=True, spacing=4, extra=font(SANS)))
    for i, line in enumerate(MAGI_READOUT):
        last = i == len(MAGI_READOUT) - 1
        cursor = '<tspan class="cursor"> █</tspan>' if last else ""
        p.append(f'<text x="28" y="{166 + i * 18}" font-size="15" fill="{SCREEN_ORANGE}" letter-spacing="2.5"'
                 f'{font(SANS)}>{escape(line)}{cursor}</text>')

    # right, mirroring the left: checkup, then the ALL GREEN / complete box as the verdict
    p.append('<g class="checkup" style="animation-delay:-.8s">')
    teal_rule(p, 540, 796, 24)
    p.append(text(546, 84, MAGI_CHECKUP, 52, SCREEN_ORANGE, bold=True, extra=font(MINCHO)))
    teal_rule(p, 540, 796, 96)
    p.append('</g><g class="verdict">')
    p.append(text(796, 140, "ALL GREEN", 13, SIGNAL_GREEN, "end", True, 1, extra=font(SANS)))
    p.append(f'<rect x="646" y="150" width="150" height="68" fill="none" stroke="{SIGNAL_GREEN}" stroke-width="2"/>'
             f'<rect x="652" y="156" width="138" height="56" fill="none" stroke="{SIGNAL_GREEN}" stroke-width="1.2"/>')
    p.append(text(721, 198, MAGI_DONE, 38, "#D8FFE6", "middle", True, 8, extra=font(MINCHO)))
    p.append('</g>')

    # links first, so the units cover their ends and only the gaps show, with energy running along them
    for i, ((x1, y1), (x2, y2)) in enumerate(MAGI_LINKS):
        d = f"M{x1} {y1}L{x2} {y2}"
        p.append(f'<path d="{d}" stroke="{SCREEN_ORANGE}" stroke-width="9"/>'
                 f'<path class="flow" style="animation-delay:{i * .45:.2f}s" d="{d}" pathLength="100" '
                 f'stroke="#FFD1B0" stroke-width="2.5" stroke-linecap="round"/>')
    p.append(f'<g class="magi-glow">{text(MAGI_CX, 395, "MAGI", 34, SCREEN_ORANGE, "middle", True, 2, extra=font(SERIF))}</g>')

    labels = []
    for name, role, body, poly, (nx, ny, anchor), (bx, by, bw) in MAGI_UNITS:
        # vote in number order (MELCHIOR·1 first); panel and text share the delay so they blink together
        vote = f'class="vote" style="animation-delay:{(int(name[-1]) - 1) * MAGI_VOTE_STEP:.2f}s"'
        pts = " ".join(f"{x},{y}" for x, y in poly)
        p.append(f'<g {vote}><polygon points="{pts}" fill="{MINT}" stroke="{SCREEN_ORANGE}" stroke-width="2"/></g>')
        labels.append(f'<g {vote}>')
        labels.append(text(nx, ny, name, MAGI_NAME_SIZE, "#050304", anchor, True, 1.5, extra=font(SANS)))
        labels.append(text(nx, ny + 20, role, 11, MINT_INK, anchor, True, 3))
        for j, line in enumerate(wrap(body, bw, MAGI_BODY_SIZE)):
            labels.append(text(bx, by + j * MAGI_BODY_LINE, line, MAGI_BODY_SIZE, MINT_INK, bold=True))
        labels.append('</g>')
    p.append('</g>')
    p.append(f'<rect width="{MAGI_W}" height="{MAGI_H}" fill="url(#crt)"/>')
    # labels sit above the glow and scan lines so they stay crisp
    p.extend(labels)
    p.append('</g>')
    return "".join(p)


def mission_panel():
    size, line_h, pad = 13, 19, 40
    summary = wrap(MISSION_SUMMARY, WIDTH - 2 * pad, size)
    screen_top = BODY_TOP + len(summary) * line_h + 4
    h = screen_top + MAGI_H + 24

    parts = [svg_open(WIDTH, h, "Currently working on")]
    panel_frame(parts, WIDTH, h, *MISSION_TITLE)
    for j, line in enumerate(summary):
        parts.append(text(pad, BODY_TOP + j * line_h, line, size, INK))
    parts.append(magi_screen((WIDTH - MAGI_W) / 2, screen_top))
    write("panel-mission", parts)


def envelope(x, y):
    return (f'<g fill="none" stroke="{WHITE}" stroke-width="2" stroke-linejoin="round">'
            f'<rect x="{x - 11}" y="{y - 8}" width="22" height="16" rx="2"/>'
            f'<path d="M{x - 10} {y - 6}L{x} {y + 1}L{x + 10} {y - 6}"/></g>')


def button(stem, label, icon, already_white):
    w, h = 190, 52
    parts = [svg_open(w, h, label.title())]
    parts.append(f'<path d="{octagon_path(1, 1, w - 2, h - 2, 12)}" fill="{BG}" stroke="{ORANGE}" stroke-width="2"/>')
    parts.append(f'<path class="pulse" d="{octagon_path(6, 6, w - 12, h - 12, 9)}" fill="none" stroke="{ORANGE}" stroke-width="1"/>')
    parts.append(envelope(36, 26) if icon is None else load_icon(icon, 36, 26, 24, knockout=not already_white))
    parts.append(text(60, 32, label, 16, INK, bold=True, spacing=3))
    write(f"btn-{stem}", parts)



def divider():
    """Section ruler: tick-marked rails either side of a small AT-field octagon."""
    rail_h, cy = 20, DIVIDER_PAD + 10
    cx, gap = WIDTH / 2, 26
    parts = [svg_open(WIDTH, rail_h + 2 * DIVIDER_PAD, "Section divider")]
    for x1, x2 in ((24, cx - gap), (cx + gap, WIDTH - 24)):
        parts.append(f'<path d="M{x1:g} {cy}H{x2:g}" stroke="{ORANGE}" stroke-width="1.5"/>')
        parts.append(f'<path d="M{x1 + 30:g} {cy + 5}H{x2 - 30:g}" stroke="{PURPLE}" stroke-opacity=".45" '
                     f'stroke-dasharray="2 4"/>')
    # ruler ticks, every fifth one long, fading towards the edges
    step, n = 12, int((cx - gap - 40) // 12)
    for i in range(n + 1):
        tall = 8 if i % 5 == 0 else 4
        fade = 0.25 + 0.75 * i / n
        for x in (cx - gap - 6 - (n - i) * step, cx + gap + 6 + (n - i) * step):
            parts.append(f'<path d="M{x:g} {cy}V{cy - tall}" stroke="{ORANGE}" stroke-opacity="{1.25 - fade:.2f}"/>')
    for x in (20, WIDTH - 24):
        parts.append(f'<rect x="{x}" y="{cy - 6}" width="4" height="12" fill="{RED}"/>')
    side = 2 * 11 / (1 + 2 ** 0.5)
    parts.append(f'<path d="{octagon_path(cx - 11, cy - 11, 22, 22, side / 2 ** 0.5)}" fill="{BG}" '
                 f'stroke="{ORANGE}" stroke-width="2"/>')
    parts.append(f'<path class="pulse" d="{octagon_path(cx - 5, cy - 5, 10, 10, side / 2 ** 0.5 * 5 / 11)}" '
                 f'fill="{ORANGE}"/>')
    write("hud-divider", parts)


def build():
    divider()
    for stem, spec in HEADINGS.items():
        heading(stem, *spec)
    about_panel()
    mission_panel()
    for stem, spec in BUTTONS.items():
        button(stem, *spec)


if __name__ == "__main__":
    build()

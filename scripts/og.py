#!/usr/bin/env python3
"""Open Graph share cards (1200 x 630 PNG) for the U.S. Bank Charter Applications site.

Same card system as the sibling failures and earnings sites: Inter, pure black, and an
empty bottom band, because X lays the site domain over the bottom of the image.
Needs cairosvg (python3 -m pip install cairosvg) and the Inter font.

    python3 scripts/og.py                     # every card
    python3 scripts/og.py 2026/dave-bank-na   # one report's card

Inputs:
  data/applications.json   every filing: the home card's counts
  data/changes.json        the changes log: the changes card's count and latest date
  reports.json             published reports (slug, year, institution, ...)
  <year>/<slug>/og.json    a report card's figures (kicker, name, parent, facts)
Outputs: og.png (home), charter-types/og.png (guide), changes/og.png (changes log), <year>/<slug>/og.png (each report).
"""
import json
import os
import re
import sys
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, PAD = 1200, 630, 64
# X lays the site domain over the bottom of a summary_large_image card,
# so the bottom SAFE_BOTTOM px stay plain background: no text, no shapes.
SAFE_BOTTOM = 96
CONTENT_BOTTOM = H - SAFE_BOTTOM
# Bump when the card layout changes, and bump CARD_VERSION in build_site.py to match,
# so the ?v= on og:image changes and X fetches the new card.
CARD_VERSION = "1"

BG, FG, MUTED, RULE, PANEL = "#000000", "#F0EDEA", "#A39F99", "#25292E", "#111418"
ACCENT = "#5B9BD5"   # brand blue: site name, links
BIRTH = "#4CC38A"    # new-charter signal (the failures sites use red)
FONT = "Inter"
SITE = "dmgerbino.github.io/us-bank-charter-applications"


def text(x, y, s, size, fill=FG, weight=400, anchor="start", ls=0):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size:g}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
            f'letter-spacing="{ls}">{escape(s)}</text>')


def check_safe_band(body):
    """Refuse any text baseline or shape edge inside the bottom band X covers."""
    limit = CONTENT_BOTTOM - 12
    ys = [float(y) for y in re.findall(r'<text[^>]* y="([\d.]+)"', body)]
    ys += [float(y) for y in re.findall(r'\by[12]?="([\d.]+)"', body)]
    ys += [float(y) + float(h) for y, h in re.findall(r'<rect[^>]* y="([\d.]+)"[^>]* height="([\d.]+)"', body)]
    bad = [y for y in ys if y > limit]
    if bad:
        raise ValueError(f"Card content at y={max(bad):.0f} enters the bottom {SAFE_BOTTOM}px kept clear for X.")


def svg_doc(body):
    check_safe_band(body)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="{BG}"/>{body}</svg>')


_FONTS = {}


def text_width(s, size, weight=400):
    """Rendered width of s in Inter at this size, measured from the font file."""
    import subprocess
    from PIL import ImageFont
    style = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold"}[weight]
    if style not in _FONTS:
        path = subprocess.run(["fc-match", "-f", "%{file}", f"Inter:style={style}"],
                              capture_output=True, text=True).stdout.strip()
        if "Inter" not in os.path.basename(path):
            sys.exit("Share cards need the Inter font (fc-match found none).")
        _FONTS[style] = path
    return ImageFont.truetype(_FONTS[style], 100).getlength(s) * size / 100


def fit(s, size, weight, room):
    return round(min(size, size * room / max(text_width(s, size, weight), 1)), 1)


def footer():
    return (f'<line x1="{PAD}" y1="464" x2="{W-PAD}" y2="464" stroke="{RULE}" stroke-width="2"/>'
            + text(PAD, 510, "By @dmgerbino", 30, FG, 600)
            + text(W - PAD, 510, SITE, 30, ACCENT, 500, "end"))


def render(svg, png_path):
    try:
        import cairosvg
    except ImportError:
        sys.exit("Rendering share cards needs cairosvg: python3 -m pip install cairosvg")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=png_path, output_width=W, output_height=H)
    print("wrote", os.path.relpath(png_path, ROOT))


def home_card(apps):
    n = len(apps)
    st = lambda *ks: sum(1 for a in apps if a["status"] in ks)
    b = [f'<rect x="{PAD}" y="52" width="8" height="140" rx="4" fill="{BIRTH}"/>']
    b.append(text(PAD + 40, 126, "U.S. Bank Charter Applications", fit("U.S. Bank Charter Applications", 72, 700, W - 2 * PAD - 40), weight=700, ls=-2))
    b.append(text(PAD + 40, 180, "Who wants to become a bank, and how far they got.", 32, MUTED))
    num = str(n)
    b.append(text(PAD + 32, 380, num, 176, BIRTH, 700, ls=-6))
    nx = PAD + 32 + text_width(num, 176, 700) - 6 * len(num) + 28
    b.append(text(nx, 296, "charter filings in 2025 and 2026", 44, FG, 700, ls=-0.5))
    b.append(text(nx, 342, f"{st('Pending')} pending, {st('Approved', 'Opened')} approved or opened, "
                           f"{st('Denied', 'Withdrawn', 'Deleted')} denied or withdrawn", 28, MUTED))
    b.append(text(nx, 380, "Banks, trust banks, ILCs and credit unions", 28, MUTED))
    b.append(footer())
    return svg_doc("".join(b))


def guide_card():
    b = [f'<rect x="{PAD}" y="52" width="8" height="140" rx="4" fill="{ACCENT}"/>']
    b.append(text(PAD + 40, 120, "Bank charter guide", 72, weight=700, ls=-2))
    b.append(text(PAD + 40, 176, "Eight ways to become a bank, and what each one allows.", 32, MUTED))
    chips = ["National bank", "State bank", "Federal CU", "State CU", "ILC", "Trust bank", "Wyoming SPDI", "Stablecoin issuer"]
    x, y = PAD, 236
    for c in chips:
        w = text_width(c, 28, 600) + 40
        if x + w > W - PAD:
            x, y = PAD, y + 72
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="52" rx="26" fill="{PANEL}" stroke="{RULE}" stroke-width="2"/>')
        b.append(text(x + 20, y + 35, c, 28, FG, 600))
        x += w + 14
    b.append(footer())
    return svg_doc("".join(b))


def changes_card(changes):
    import datetime as dt
    b = [f'<rect x="{PAD}" y="52" width="8" height="140" rx="4" fill="{ACCENT}"/>']
    b.append(text(PAD + 40, 120, "Changes to this site", 72, weight=700, ls=-2))
    b.append(text(PAD + 40, 180, "Every update, from new reports to typography.", 38, MUTED))
    last = dt.date.fromisoformat(changes[0]["date"]).strftime("%b %-d, %Y")
    b.append(text(PAD, 300, f"{len(changes)} changes logged", 56, FG, 700, ls=-1))
    b.append(text(PAD, 362, f"Latest on {last}", 38, MUTED))
    b.append(footer())
    return svg_doc("".join(b))


def report_card(c):
    room = W - 2 * PAD
    b = [text(PAD, 78, c["kicker"].upper(), 24, BIRTH, 700, ls=2)]
    b.append(text(PAD, 150, c["name"], fit(c["name"], 68, 700, room), weight=700, ls=-1.5))
    b.append(text(PAD, 198, c["parent"], fit(c["parent"], 32, 400, room), MUTED))
    facts = c["facts"][:4]
    gap = 16
    bw = (room - gap * (len(facts) - 1)) / len(facts)
    for i, (label, value) in enumerate(facts):
        x = PAD + i * (bw + gap)
        b.append(f'<rect x="{x:.1f}" y="244" width="{bw:.1f}" height="176" rx="16" fill="{PANEL}" stroke="{RULE}" stroke-width="2"/>')
        b.append(text(x + 24, 292, label, fit(label, 24, 500, bw - 48), MUTED, 500))
        b.append(text(x + 24, 368, value, fit(value, 44, 700, bw - 48), FG, 700, ls=-1))
    b.append(footer())
    return svg_doc("".join(b))


def main(args):
    apps = json.load(open(os.path.join(ROOT, "data", "applications.json")))["applications"]
    reports = json.load(open(os.path.join(ROOT, "reports.json")))
    want = [a.strip("/") for a in args]
    if not want:
        render(home_card(apps), os.path.join(ROOT, "og.png"))
        render(guide_card(), os.path.join(ROOT, "charter-types", "og.png"))
        changes = json.load(open(os.path.join(ROOT, "data", "changes.json")))["changes"]
        render(changes_card(changes), os.path.join(ROOT, "changes", "og.png"))
    for r in reports:
        rel = f'{r["year"]}/{r["slug"]}'
        if want and rel not in want:
            continue
        c = json.load(open(os.path.join(ROOT, rel, "og.json")))
        render(report_card(c), os.path.join(ROOT, rel, "og.png"))


if __name__ == "__main__":
    main(sys.argv[1:])

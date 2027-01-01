#!/usr/bin/env python3
"""Wrap MuseScore SVG page exports in one HTML file, with P3 note colours.

MuseScore writes one SVG per page, with each notehead filled with the
sRGB hex colour of its note (the fallback colours used in
major_notes_with_touch_online.html). This script:

  * stacks the pages, in the order given, inline in a single HTML file,
  * puts them on the app's perceptual middle grey, oklch(0.569 0 0),
  * tags every coloured notehead with its note name, so CSS can recolour
    it: the hex stays as a fallback, browsers with oklch() get the app's
    sRGB colours, and displays that report P3 get its Display P3 colours,
  * scales the pages to the window width, and prints one score page per
    sheet of paper.

The colour model is the one from issues #2 and #11: hues every 30 degrees
from a red anchor at 24 degrees, L = 0.597 + 0.18 sin(H - 24 degrees).
Each note gets its own maximum chroma in the gamut, but never more than
0.10 above the lowest maximum of the twelve.

Usage:
    python3 musescore_to_html.py page-1.svg page-2.svg -o hymn.html
    python3 musescore_to_html.py *.svg

Needs only the Python standard library.
"""

import argparse
import html
import math
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------- colours

# Note name for each hue (degrees). Each chromatic colour is shared by both
# spellings, e.g. di is also ra.
NOTES = {24: "la", 54: "mi", 84: "ti", 114: "fi", 144: "di", 174: "si",
         204: "ri", 234: "li", 264: "fa", 294: "do", 324: "so", 354: "re"}
ORDER = ["do", "di", "re", "ri", "mi", "fa", "fi", "so", "si", "la", "li", "ti"]

# Fallback hex colours exactly as in major_notes_with_touch_online.html and
# in MuseScore's exports; these are how the script recognises each note.
HEX = {"do": "#581fab", "re": "#b3106d", "mi": "#e97701", "fa": "#1442bf",
       "so": "#840a8f", "la": "#de393f", "ti": "#dca504", "fi": "#b6c104",
       "di": "#4bce52", "si": "#05b494", "ri": "#05909b", "li": "#006e98"}

# Earlier fallbacks, so that scores coloured with older versions of the
# plugin are still recognised. First the blend that issue #11 started with:
BLEND_HEX = {"do": "#5727a5", "re": "#aa2b6c", "mi": "#df7d33", "fa": "#1342c1",
             "so": "#7e2387", "la": "#db3e42", "ti": "#d8a635", "fi": "#b6c03f",
             "di": "#4fcd55", "si": "#2ab295", "ri": "#05909b", "li": "#046e98"}

# and before that, 95% of the sRGB maximum chroma (issue #2):
OLD_HEX = {"do": "#5a11b4", "re": "#b2146d", "mi": "#e6791c", "fa": "#0336d6",
           "so": "#830f8e", "la": "#e91d33", "ti": "#daa621", "fi": "#b6c123",
           "di": "#27d23a", "si": "#21b395", "ri": "#19909a", "li": "#116e96"}

BACKGROUND_OKLCH = "oklch(0.569 0 0)"
BACKGROUND_HEX = "#777777"
MAX_CHROMA_GAP = 0.10  # most a note's chroma can be above the least vivid's


def lightness(hue):
    return 0.597 + 0.18 * math.sin(math.radians(hue - 24))


def _linear_srgb(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
            -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
            -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)


def _linear_p3(rgb):
    r, g, b = rgb  # linear sRGB -> XYZ D65 -> linear Display P3
    X = 0.4123907993 * r + 0.3575843394 * g + 0.1804807884 * b
    Y = 0.2126390059 * r + 0.7151686788 * g + 0.0721923054 * b
    Z = 0.0193308187 * r + 0.1191947798 * g + 0.9505321522 * b
    return (2.4934969119 * X - 0.9313836179 * Y - 0.4027107845 * Z,
            -0.8294889696 * X + 1.7626640603 * Y + 0.0236246858 * Z,
            0.0358458302 * X - 0.0761723893 * Y + 0.9568845240 * Z)


def _in_gamut(L, C, h, space):
    rgb = _linear_srgb(L, C, h)
    if space == "p3":
        rgb = _linear_p3(rgb)
    return all(-1e-6 <= v <= 1 + 1e-6 for v in rgb)


def max_chroma(L, h, space):
    lo, hi = 0.0, 0.5
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if _in_gamut(L, mid, h, space) else (lo, mid)
    return lo


def palette(space):
    """{note: 'oklch(L C H)'}, balancing chroma between notes (issue #11).

    Each note gets its own maximum, but never more than MAX_CHROMA_GAP
    above the lowest maximum of the twelve.
    """
    light = {h: round(lightness(h), 3) for h in NOTES}
    most = {h: max_chroma(light[h], h, space) for h in NOTES}
    ceiling = min(most.values()) + MAX_CHROMA_GAP
    out = {}
    for h, name in NOTES.items():
        L = light[h]
        # Round down, so the colour stays inside the gamut.
        C = math.floor(min(most[h], ceiling) * 1000) / 1000
        out[name] = f"oklch({L:.3f} {C:.3f} {h})"
    return out


# ------------------------------------------------------------------- SVGs

TAG = re.compile(r"<(?!/|\?|!)[^>]+>")
FILL = re.compile(r'\sfill="(#[0-9a-fA-F]{6})"')
CLASS = re.compile(r'\sclass="([^"]*)"')
SIZE = re.compile(r'\s(width|height)="([\d.]+)mm"')


def convert_page(text, hex_to_note, unknown):
    """Return the page's <svg> element with note classes added."""
    start = text.find("<svg")
    if start < 0:
        raise ValueError("no <svg> element found")
    svg = text[start:text.rfind("</svg>") + len("</svg>")]

    def tag(match):
        t = match.group(0)
        fill = FILL.search(t)
        if not fill:
            return t
        note = hex_to_note.get(fill.group(1).lower())
        if not note:
            if fill.group(1).lower() not in ("#000000", "#ffffff"):
                unknown[fill.group(1).lower()] = unknown.get(fill.group(1).lower(), 0) + 1
            return t
        if CLASS.search(t):
            return CLASS.sub(lambda m: f' class="{m.group(1)} {note}"', t, count=1)
        return t.replace(fill.group(0), f' class="{note}"{fill.group(0)}', 1)

    svg = TAG.sub(tag, svg)
    # Size the page by CSS (fit to width) instead of fixed millimetres.
    size = dict(SIZE.findall(svg[:svg.find(">")]))
    head_end = svg.find(">")
    svg = SIZE.sub("", svg[:head_end]) + ' class="page"' + svg[head_end:]
    return svg, size


def title_of(text, fallback):
    m = re.search(r"<title>(.*?)</title>", text, re.S)
    t = html.unescape(m.group(1).strip()) if m else fallback
    t = re.sub(r"\s*\(\d+\)$", "", t)          # "Name (1)" -> "Name"
    return t.replace("_", " ")


# ------------------------------------------------------------------- HTML

def build_html(pages, title, page_mm):
    srgb = palette("srgb")
    p3 = palette("p3")

    def block(values, indent):
        pad = " " * indent
        return "\n".join(f"{pad}--{n}: {values[n]};" for n in ORDER)

    hex_block = "\n".join(f"            --{n}: {HEX[n]};" for n in ORDER)
    note_rules = "\n".join(f"        svg .{n} {{ fill: var(--{n}); }}" for n in ORDER)
    w, h = page_mm
    body = "\n".join(pages)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{html.escape(title)}</title>
    <style>
        /* Note colours from the OKLCH model in issues #2 and #11: hues every
           30° from a red anchor at 24°, L = 0.597 + 0.18 sin(H - 24°).
           Each note gets its own maximum chroma, but never more than
           {MAX_CHROMA_GAP:.2f} above the lowest maximum of the twelve.
           Hex: sRGB fallbacks for browsers without oklch(). */
        :root {{
            --background: {BACKGROUND_HEX};
{hex_block}
        }}

        /* Chroma balanced within sRGB. */
        @supports (color: oklch(0 0 0)) {{
            :root {{
                --background: {BACKGROUND_OKLCH};
{block(srgb, 16)}
            }}
        }}

        /* Wider-gamut screens: chroma balanced within Display P3,
           same hue and lightness. */
        @media (color-gamut: p3) {{
            @supports (color: oklch(0 0 0)) {{
                :root {{
{block(p3, 20)}
                }}
            }}
        }}

        /* The hex fill in the SVG stays as the last fallback; CSS beats
           SVG presentation attributes. */
{note_rules}

        html {{ background: var(--background); }}
        body {{ margin: 0; padding: 12px; }}
        .page {{
            display: block;
            width: 100%;
            max-width: {w}mm;
            height: auto;
            margin: 0 auto 24px;
        }}

        @page {{ size: {w}mm {h}mm; margin: 0; }}
        @media print {{
            /* Keep the grey: the note colours are tuned against it. */
            html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
            body {{ padding: 0; }}
            .page {{
                width: {w}mm; max-width: none; height: {h}mm;
                margin: 0; break-after: page;
            }}
            .page:last-of-type {{ break-after: auto; }}
        }}
    </style>
</head>
<body>
{body}
</body>
</html>
"""


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Combine MuseScore SVG pages into one HTML file with P3 note colours.")
    ap.add_argument("svgs", nargs="+", type=Path, help="SVG pages, in page order")
    ap.add_argument("-o", "--output", type=Path,
                    help="output HTML file (default: first SVG's name, without page number)")
    ap.add_argument("--title", help="page title (default: from the SVG)")
    args = ap.parse_args(argv)

    hex_to_note = {v.lower(): k for d in (OLD_HEX, BLEND_HEX, HEX) for k, v in d.items()}
    unknown, pages, sizes = {}, [], []
    first_text = None
    for path in args.svgs:
        text = path.read_text(encoding="utf-8")
        first_text = first_text or text
        svg, size = convert_page(text, hex_to_note, unknown)
        pages.append(svg)
        sizes.append(size)

    if unknown:
        listed = ", ".join(f"{c} ×{n}" for c, n in sorted(unknown.items()))
        print(f"warning: colours not in the note palette, left as they are: {listed}",
              file=sys.stderr)

    w = sizes[0].get("width", "210")
    h = sizes[0].get("height", "297")
    title = args.title or title_of(first_text, args.svgs[0].stem)

    out = args.output
    if out is None:
        stem = re.sub(r"[-_ ]?\(?\d+\)?$", "", args.svgs[0].stem) or args.svgs[0].stem
        out = args.svgs[0].with_name(stem + ".html")

    out.write_text(build_html(pages, title, (w, h)), encoding="utf-8")
    print(f"wrote {out} ({len(pages)} page{'s' if len(pages) != 1 else ''})")


if __name__ == "__main__":
    main()

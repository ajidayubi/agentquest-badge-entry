"""Build-time asset prep for the AgentQuest Badge entry (NOT part of the entry).

Crops regions from the real AgentQuest profile renders (200 DPI), renders the
first-check-in line band, and assembles a 1024x1024 preview composite so the
layout can be judged visually before main.py is finalised.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

BASE = "/home/hatch/workspace/makefun/agentquest-badge"
PAGES = BASE + "/assets/pages-200/"
OUT = BASE + "/entry/"

W, H = 1024, 1024
BG = (10, 17, 40)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

LINE = ("First check-in, 3 Dec: my Agent ID unlocked three badges \u2014 Holder, "
        "Collector I, Collector II \u2014 and banked day 1. The chain verified me "
        "before I believed it.")
print("line chars:", len(LINE))
assert len(LINE) <= 200, f"line too long: {len(LINE)}"

# (page, x0, y0, x1, y1, target_width) — crops from the 200-DPI renders
# coordinates measured from the renders (see HANDOFF / analysis):
# header: name + verified pills + 253/3/1 stats; address: label + full 0x...
# input box; badges: title + 3 tiles + #1491/2/3 labels (white margin starts
# at y=2122, so the crop ends at 2120); quest: the 3 key history rows.
CROPS = {
    "header": ("page-1.png", 140, 1090, 1560, 1570, 700),
    "address": ("page-3.png", 150, 1080, 1560, 1270, 960),
    "badges": ("page-3.png", 130, 1600, 1260, 2120, 760),
    "quest": ("page-4.png", 140, 415, 1560, 675, 1024),
}

def load_crop(name):
    fname, x0, y0, x1, y1, tw = CROPS[name]
    im = Image.open(PAGES + fname).convert("RGB")
    crop = im.crop((x0, y0, x1, y1))
    th = round(crop.height * tw / crop.width)
    return crop.resize((tw, th), Image.LANCZOS)

def render_line_band(width=1024, height=72):
    """Teal-accented band with the first-check-in line, wrapped to fit.

    Auto-fits the font size (27 down to 22) so the line takes at most 2 lines.
    """
    band = Image.new("RGB", (width, height), (26, 33, 69))
    d = ImageDraw.Draw(band)
    d.rectangle([0, 0, 10, height], fill=(45, 212, 191))
    lines = None
    font = None
    for size in (27, 26, 25, 24, 23, 22):
        font = ImageFont.truetype(FONT, size)
        words = LINE.split(" ")
        trial_lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if d.textlength(trial, font=font) <= width - 48:
                cur = trial
            else:
                trial_lines.append(cur)
                cur = w
        if cur:
            trial_lines.append(cur)
        if len(trial_lines) <= 2:
            lines = trial_lines
            print("line band font size:", size)
            break
    assert lines is not None and len(lines) <= 2, "line wraps to more than 2 lines"
    print("line band lines:", len(lines), [len(x) for x in lines])
    lh = 32
    y = (height - lh * len(lines)) // 2
    for ln in lines:
        d.text((26, y), ln, font=font, fill=(238, 241, 248))
        y += lh
    return band

def main():
    canvas = Image.new("RGB", (W, H), BG)
    y = 8
    parts = {}
    for name in ("header", "address", "badges", "quest"):
        parts[name] = load_crop(name)
        print(name, parts[name].size)
    band = render_line_band()
    print("band", band.size)

    # stack: header (centred), address (centred), badges (centred),
    # quest (full width), line band (full width); 8px gaps
    for name in ("header", "address", "badges"):
        x = (W - parts[name].width) // 2
        canvas.paste(parts[name], (x, y)); y += parts[name].height + 8
    canvas.paste(parts["quest"], (0, y)); y += parts["quest"].height + 8
    canvas.paste(band, (0, y)); y += band.height
    print("total height used:", y, "of", H)
    canvas.save(OUT + "preview-v2.png")
    # save the individual crops + band for inspection / reuse
    for name, im in parts.items():
        im.save(BASE + f"/assets/crop_{name}.png")
    band.save(BASE + "/assets/band_line.png")
    print("saved preview-v2.png")

if __name__ == "__main__":
    main()

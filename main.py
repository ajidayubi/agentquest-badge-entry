"""AgentQuest Badge entry — assembles the 1024x1024 entry image.

The entry shows the real AgentQuest profile (captured 3 Dec 2026 from the
live site, wallet 0xD31393bfD489B1267F695C147F0aef9d2A8702D8 / ajidayubi.ai):
the profile header (name, Agent ID verified, reputation 253, 3 badges,
day streak 1), the full wallet address, the three badge tiles
(#1491 Agent ID Holder, #1492 Collector I, #1493 Collector II), the quest
history rows (streak 1 day, total check-ins 1, checked in today Yes), and a
band with one line about the first check-in.

The five picture pieces are real crops of that profile screenshot, stored
next to this file in assets/ (produced by build_assets.py from the captured
profile PDF). This program decodes them, stacks them on the dark AgentQuest
background, and writes the finished 1024x1024 PNG to /output/entry.png.

Pure Python standard library only (zlib + struct): no PIL, no network,
no third-party packages, so it runs unchanged in the no-network grader
sandbox. Asset paths resolve from this file's own directory, never from
the current working directory.
"""

import os
import struct
import sys
import zlib

# ---------------------------------------------------------------------------
# Layout (matches the preview that was checked by eye)
# ---------------------------------------------------------------------------
CANVAS_W = 1024
CANVAS_H = 1024
BG = (10, 17, 40)  # AgentQuest page background
TOP_MARGIN = 8
GAP = 8
# (asset file, horizontal placement) in top-to-bottom order.
# "center" puts the piece in the middle; "left" starts it at x = 0.
LAYOUT = [
    ("crop_header.png", "center"),
    ("crop_address.png", "center"),
    ("crop_badges.png", "center"),
    ("crop_quest.png", "left"),
    ("band_line.png", "left"),
]
# Target size of each piece, in pixels — the assets are pre-scaled to these
# by build_assets.py, so the program only decodes, stacks and encodes.
EXPECTED_SIZE = {
    "crop_header.png": (700, 237),
    "crop_address.png": (960, 129),
    "crop_badges.png": (760, 350),
    "crop_quest.png": (1024, 187),
    "band_line.png": (1024, 72),
}
OUT_PATH = "/output/entry.png"


# ---------------------------------------------------------------------------
# Minimal PNG decoder (8-bit, colour types 0/2/3/4/6, filters 0-4)
# ---------------------------------------------------------------------------
def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _read_chunks(data):
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG file"
    pos = 8
    chunks = []
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        chunks.append((ctype, body))
        pos += 12 + length
    return chunks


def decode_png(path):
    """Return (width, height, pixels) with pixels a flat list of (r, g, b)."""
    with open(path, "rb") as fh:
        data = fh.read()
    chunks = _read_chunks(data)
    ihdr = next(body for ctype, body in chunks if ctype == b"IHDR")
    width, height, depth, ctype, _, _, _ = struct.unpack(">IIBBBBB", ihdr)
    assert depth == 8, f"{path}: only 8-bit PNGs supported, got depth {depth}"
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    palette = None
    if ctype == 3:
        plte = next(body for ctype, body in chunks if ctype == b"PLTE")
        palette = [tuple(plte[i:i + 3]) for i in range(0, len(plte), 3)]
    raw = zlib.decompress(b"".join(body for ctype, body in chunks
                                   if ctype == b"IDAT"))
    stride = width * channels
    pixels = []
    prev = bytearray(stride)
    pos = 0
    for _y in range(height):
        filt = raw[pos]
        pos += 1
        row = bytearray(raw[pos:pos + stride])
        pos += stride
        if filt == 1:  # Sub
            for i in range(channels, stride):
                row[i] = (row[i] + row[i - channels]) & 0xFF
        elif filt == 2:  # Up
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif filt == 3:  # Average
            for i in range(stride):
                left = row[i - channels] if i >= channels else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif filt == 4:  # Paeth
            for i in range(stride):
                a = row[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                row[i] = (row[i] + _paeth(a, b, c)) & 0xFF
        elif filt != 0:
            raise ValueError(f"{path}: unknown PNG filter {filt}")
        for x in range(width):
            px = row[x * channels:(x + 1) * channels]
            if ctype == 0:
                pixels.append((px[0], px[0], px[0]))
            elif ctype == 2:
                pixels.append((px[0], px[1], px[2]))
            elif ctype == 3:
                pixels.append(tuple(palette[px[0]]))
            elif ctype == 4:
                pixels.append((px[0], px[0], px[0]))
            else:  # 6, RGBA — crops are opaque; drop alpha
                pixels.append((px[0], px[1], px[2]))
        prev = row
    return width, height, pixels


# ---------------------------------------------------------------------------
# Minimal PNG encoder (8-bit RGB, filter 0, zlib level 9)
# ---------------------------------------------------------------------------
def encode_png(width, height, pixels):
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter: None
        base = y * width
        for x in range(width):
            raw.extend(pixels[base + x])

    def chunk(ctype, body):
        out = struct.pack(">I", len(body)) + ctype + body
        out += struct.pack(">I", zlib.crc32(ctype + body) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------------------
# Assemble
# ---------------------------------------------------------------------------
def main():
    here = os.path.dirname(os.path.abspath(__file__))
    assets = os.path.join(here, "assets")

    canvas = [BG] * (CANVAS_W * CANVAS_H)
    y = TOP_MARGIN
    for name, place in LAYOUT:
        path = os.path.join(assets, name)
        w, h, pixels = decode_png(path)
        assert (w, h) == EXPECTED_SIZE[name], (
            f"{name}: expected {EXPECTED_SIZE[name]}, got {(w, h)} — "
            "asset out of sync with the layout; regenerate with build_assets.py"
        )
        if place == "center":
            x0 = (CANVAS_W - w) // 2
        else:
            x0 = 0
        assert x0 >= 0 and x0 + w <= CANVAS_W, f"{name} too wide for canvas"
        assert y + h <= CANVAS_H, f"{name} overflows canvas bottom"
        for row in range(h):
            dst = (y + row) * CANVAS_W + x0
            src = row * w
            canvas[dst:dst + w] = pixels[src:src + w]
        y += h + GAP

    out_dir = os.path.dirname(OUT_PATH)
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(CANVAS_W, CANVAS_H, canvas)
    with open(OUT_PATH, "wb") as fh:
        fh.write(png)
    print(f"wrote {OUT_PATH}: {CANVAS_W}x{CANVAS_H}, {len(png)} bytes")
    assert len(png) <= 1048576, "entry.png exceeds the 1 MiB limit"


if __name__ == "__main__":
    sys.exit(main())

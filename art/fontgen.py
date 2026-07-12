#!/usr/bin/env python3
"""Generate the Connect IQ custom dot-matrix fonts from the FONT57 grids.

Two sizes, same grids:
  dot_hour : 5px cells + 1px gap  -> digits 29x41, colon 5x41
  dot_sec  : 3px cells + 1px gap  -> digits 19x27, colon 3x27

Emits BMFont .fnt text files + white-on-transparent PNG atlases into
../resources/fonts/.
"""
import os
import struct
import zlib

from design_mock import FONT57

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "resources", "fonts")
WHITE = (255, 255, 255, 255)
CLEAR = (0, 0, 0, 0)


def write_png(path, px):
    h = len(px)
    w = len(px[0])
    raw = b""
    for row in px:
        raw += b"\x00" + b"".join(struct.pack("4B", *p) for p in row)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def build(name, cell, gap=1, pad=1):
    chars = "0123456789:"
    glyphs = {}
    for ch in chars:
        rows = FONT57[ch]
        gw = len(rows[0]) * (cell + gap) - gap
        gh = len(rows) * (cell + gap) - gap
        glyphs[ch] = (rows, gw, gh)

    height = 7 * (cell + gap) - gap
    total_w = sum(g[1] + pad for g in glyphs.values()) + pad
    atlas = [[CLEAR] * total_w for _ in range(height)]

    entries = []
    x = pad
    for ch in chars:
        rows, gw, gh = glyphs[ch]
        for ry, row in enumerate(rows):
            for rx, c in enumerate(row):
                if c == "1":
                    for dy in range(cell):
                        for dx in range(cell):
                            atlas[ry * (cell + gap) + dy][x + rx * (cell + gap) + dx] = WHITE
        entries.append((ord(ch), x, 0, gw, height, gw + 4))
        x += gw + pad

    png_name = f"{name}.png"
    write_png(os.path.join(OUT, png_name), atlas)

    lines = [
        f'info face="{name}" size={height} bold=0 italic=0 charset="" unicode=1 '
        f'stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=0,0 outline=0',
        f"common lineHeight={height} base={height} scaleW={total_w} scaleH={height} "
        f"pages=1 packed=0 alphaChnl=1 redChnl=0 greenChnl=0 blueChnl=0",
        f'page id=0 file="{png_name}"',
        f"chars count={len(entries) + 1}",
        # space
        f"char id=32 x=0 y=0 width=0 height=0 xoffset=0 yoffset=0 "
        f"xadvance={cell * 3} page=0 chnl=15",
    ]
    for cid, cx, cy, cw, chh, adv in entries:
        lines.append(
            f"char id={cid} x={cx} y={cy} width={cw} height={chh} xoffset=0 yoffset=0 "
            f"xadvance={adv} page=0 chnl=15")
    with open(os.path.join(OUT, f"{name}.fnt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{name}: {len(entries)} glyphs, atlas {total_w}x{height}")


os.makedirs(OUT, exist_ok=True)
build("dot_hour", 5)
build("dot_sec", 2)

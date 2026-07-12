#!/usr/bin/env python3
"""PixelPup sprite pipeline.

Sprites are authored as ASCII grids in sprites.py:
  '.' transparent   '#' white   'o' black (detail carved into white)

Outputs:
  ../resources/drawables/pup_<name>_{r,l}.png   1:1 PNGs for the CIQ resource compiler
  preview/sheet.png                             upscaled contact sheet for eyeballing
"""
import struct
import sys
import zlib

WHITE = (242, 242, 242, 255)
BLACK = (10, 10, 10, 255)
CLEAR = (0, 0, 0, 0)


def parse(grid_str):
    rows = [r for r in grid_str.strip("\n").split("\n")]
    w = max(len(r) for r in rows)
    return [list(r.ljust(w, ".")) for r in rows]


def flip(grid):
    return [list(reversed(r)) for r in grid]


def to_rgba(grid):
    px = []
    for row in grid:
        prow = []
        for ch in row:
            prow.append(WHITE if ch == "#" else BLACK if ch == "o" else CLEAR)
        px.append(prow)
    return px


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


def upscale(px, n):
    out = []
    for row in px:
        big = []
        for p in row:
            big.extend([p] * n)
        for _ in range(n):
            out.append(big)
    return out


def contact_sheet(sprites, scale=8, gap=2, bg=(24, 24, 24, 255)):
    """sprites: list of (name, grid). One row, dark bg."""
    cells = [(n, to_rgba(g)) for n, g in sprites]
    ch = max(len(p) for _, p in cells)
    cw = max(len(p[0]) for _, p in cells)
    W = (cw + gap) * len(cells) + gap
    H = ch + 2 * gap
    sheet = [[bg] * W for _ in range(H)]
    x = gap
    for _, p in cells:
        for y, row in enumerate(p):
            for i, v in enumerate(row):
                if v[3]:
                    sheet[gap + y][x + i] = v
        x += cw + gap
    return upscale(sheet, scale)


if __name__ == "__main__":
    from sprites import SPRITES
    import os

    outdir = os.path.join(os.path.dirname(__file__), "..", "resources", "drawables")
    prevdir = os.path.join(os.path.dirname(__file__), "preview")
    os.makedirs(prevdir, exist_ok=True)

    names = []
    for name, grid_str in SPRITES.items():
        g = parse(grid_str)
        write_png(os.path.join(outdir, f"pup_{name}_r.png"), to_rgba(g))
        write_png(os.path.join(outdir, f"pup_{name}_l.png"), to_rgba(flip(g)))
        names.append(name)
        print(f"{name}: {len(g[0])}x{len(g)}")

    sheet = contact_sheet([(n, parse(SPRITES[n])) for n in names])
    write_png(os.path.join(prevdir, "sheet.png"), sheet)
    print("sheet ->", os.path.join(prevdir, "sheet.png"))

#!/usr/bin/env python3
"""Layout v3 DESIGN MOCKS — proposal renders, not wired to the app.

Structure:
  top-left stack   r1 stickman+BB, r2 gauge+batt%, r3 date
  bubble top-right seconds / occasional pup transit
  TIME             dot-matrix pixel digits (the custom font design), rail x=24,
                   ALWAYS zero-padded (08:03)
  mascot zone      y114+ — pup + comic bubble live BELOW the hour, never touch it
"""
import base64
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
DRAW = os.path.join(HERE, "..", "resources", "drawables")
OUT = os.path.join(HERE, "preview")
W = "#f2f2f2"
S = 4

FONT57 = {
    "0": ["01110","10001","10011","10101","11001","10001","01110"],
    "1": ["00100","01100","00100","00100","00100","00100","01110"],
    "2": ["01110","10001","00001","00010","00100","01000","11111"],
    "3": ["11111","00010","00100","00010","00001","10001","01110"],
    "4": ["00010","00110","01010","10010","11111","00010","00010"],
    "5": ["11111","10000","11110","00001","00001","10001","01110"],
    "6": ["00110","01000","10000","11110","10001","10001","01110"],
    "7": ["11111","00001","00010","00100","01000","01000","01000"],
    "8": ["01110","10001","10001","01110","10001","10001","01110"],
    "9": ["01110","10001","10001","01111","00001","00010","01100"],
    ":": ["0","0","1","0","1","0","0"],
}


def sprite_uri(name):
    with open(os.path.join(DRAW, f"pup_{name}.png"), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def el(s):
    return s + "\n"


def rect(x, y, w, h, fill=W, rx=0):
    return el(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rx}"/>')


def small(x, y, size, s, anchor="start", ls=0):
    return el(f'<text x="{x}" y="{y}" font-family="Menlo,monospace" font-size="{size}" '
              f'font-weight="700" fill="{W}" text-anchor="{anchor}" letter-spacing="{ls}">{s}</text>')


def dotstr_width(s, cell, gap=1):
    return sum(len(FONT57[ch][0]) * (cell + gap) for ch in s) + 4 * (len(s) - 1)


def dottime(x, y, s, cell=5, gap=1):
    """Dot-matrix pixel digits: 5x7 grid, 5px blocks, 1px gaps (the font spec)."""
    out = ""
    cx = x
    for ch in s:
        rows = FONT57[ch]
        w = len(rows[0])
        for ry, row in enumerate(rows):
            for rx, c in enumerate(row):
                if c == "1":
                    out += rect(cx + rx * (cell + gap), y + ry * (cell + gap), cell, cell)
        cx += w * (cell + gap) + 4
    return out


EMOJI = {"emo_barbell": (30, 16), "emo_dumbbell": (20, 12), "emo_thumb2": (15, 14), "emo_thumb": (14, 13), "emo_smile": (15, 15),
         "emo_sad": (15, 15), "emo_lift_a": (18, 18), "emo_lift_b": (18, 18),
         "emo_heart": (13, 11), "emo_zzz": (16, 14)}


def bubble(bx, by, glyphs=None, word=None):
    out = el(f'<image href="{sprite_uri("bubble_tall_r")}" x="{bx}" y="{by}" width="54" height="46" '
             f'style="image-rendering:pixelated"/>')
    if word:
        out += el(f'<text x="{bx+27}" y="{by+22}" font-family="Menlo,monospace" font-size="14" '
                  f'font-weight="700" fill="{W}" text-anchor="middle">{word}</text>')
    if glyphs:
        total = sum(EMOJI[g][0] for g in glyphs) + 5 * (len(glyphs) - 1)
        x = bx + 27 - total // 2
        for gl in glyphs:
            w0, h0 = EMOJI[gl]
            out += el(f'<image href="{sprite_uri(gl + "_w_r")}" x="{x}" y="{by + 17 - h0//2}" '
                      f'width="{w0}" height="{h0}" style="image-rendering:pixelated"/>')
            x += w0 + 5
    return out


def pup(name, x, y, w=36, h=32, clip=None):
    img = (f'<image href="{sprite_uri(name)}" x="{x}" y="{y}" width="{w}" height="{h}" '
           f'style="image-rendering:pixelated"/>')
    if clip:
        return el(f'<g clip-path="{clip}">' + img + '</g>')
    return el(img)


def scene(name, time_str, ampm, sec, bb, batt, date, extras=""):
    b = el(f'<svg xmlns="http://www.w3.org/2000/svg" width="{176*S}" height="{176*S}" viewBox="0 0 176 176">')
    b += rect(0, 0, 176, 176, "#0a0a0a")
    b += el(f'<path d="M0,0 L34,0 L0,34 Z M142,0 L176,0 L176,34 Z M176,142 L176,176 L142,176 Z M34,176 L0,176 L0,142 Z" fill="#2a1515"/>')
    b += el(f'<circle cx="144" cy="31" r="40" fill="none" stroke="#2a1515" stroke-width="2"/>')
    b += el(f'<circle cx="144" cy="30" r="25" fill="none" stroke="{W}" stroke-width="2"/>')
    if sec is not None:
        w = dotstr_width(sec, 2)
        b += dottime(144 - w // 2, 20, sec, cell=2)
    b += el(f'<image href="{sprite_uri("icon_man2_r")}" x="24" y="10" width="10" height="10" style="image-rendering:pixelated"/>')
    b += small(48, 20, 15, bb)
    b += rect(24, 28, 19, 11, rx=2)
    b += rect(25, 29, 17, 9, "#0a0a0a", rx=2)
    b += rect(26, 30, int(15 * batt / 100), 7)
    b += rect(43, 31, 2, 5)
    b += small(48, 39, 15, f"{batt}%")
    b += small(24, 58, 14, date, ls=1)
    b += dottime(24, 73, time_str)
    if ampm:
        b += small(152, 128, 14, ampm)
    b += extras
    b += el("</svg>")
    with open(os.path.join(OUT, f"v3_{name}.svg"), "w") as f:
        f.write(b)
    return f"v3_{name}"


os.makedirs(OUT, exist_ok=True)
defs_clips = el('<defs><clipPath id="above"><rect x="0" y="0" width="176" height="64"/></clipPath>'
                '<clipPath id="bub"><circle cx="144" cy="30" r="24"/></clipPath></defs>')
scenes = [
    scene("main", "12:33", "", "24", "88", 50, "SAT 11",
          extras=pup("chunk_side_a_r", 96, 124)),
    scene("peek_time", "12:33", "", "07", "88", 50, "SAT 11",
          extras=defs_clips + pup("chunk_side_a_r", 60, 40, clip="url(#above)")),
    scene("bubble_walk", "12:33", "", None, "88", 50, "SAT 11",
          extras=defs_clips + pup("chunk_side_b_r", 124, 12, clip="url(#bub)")),
    scene("play", "08:03", "PM", "41", "74", 68, "SAT 11",
          extras=pup("chunk_happy_b_r", 96, 122, w=36, h=32)),
    scene("now_a", "04:02", "PM", "12", "74", 68, "SAT 11",
          extras=pup("chunk_front_r", 36, 134, w=32, h=34) + bubble(70, 114, glyphs=["emo_dumbbell"])),
    scene("now_b", "04:02", "PM", "13", "74", 68, "SAT 11",
          extras=pup("chunk_front_r", 36, 134, w=32, h=34) + bubble(70, 114, word="NOW!")),
    scene("trained_1", "06:40", "PM", "04", "88", 68, "SAT 11",
          extras=pup("chunk_dance_r", 34, 132, w=36, h=34) + bubble(72, 112, glyphs=["emo_barbell"])),
    scene("trained_2", "06:40", "PM", "05", "88", 68, "SAT 11",
          extras=pup("chunk_dance_l", 34, 132, w=36, h=34) + bubble(72, 112, glyphs=["emo_thumb2"])),
    scene("missed", "07:15", "PM", "44", "61", 68, "SAT 11",
          extras=pup("chunk_angry_a_r", 36, 134, w=32, h=34) + bubble(70, 114, glyphs=["emo_dumbbell", "emo_sad"])),
    scene("dnd", "11:20", "", None, "30", 68, "SAT 11",
          extras=pup("chunk_sleep_a_r", 40, 140, w=36, h=32) + bubble(76, 118, glyphs=["emo_zzz"])),
]
chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for s in scenes:
    subprocess.run([chrome, "--headless", f"--screenshot={OUT}/{s}.png",
                    f"--window-size={176*S},{176*S}", "--default-background-color=00000000",
                    f"{OUT}/{s}.svg"], capture_output=True)
    print(s, "done")

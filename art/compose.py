#!/usr/bin/env python3
"""Full-face layout compositor. Mirrors PixelPupView draw calls 1:1 so the
preview PNGs are trustworthy evidence of what the watch renders.

Emits one SVG per scene, then screenshots them with headless Chrome at 4x.
"""
import base64
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
DRAW = os.path.join(HERE, "..", "resources", "drawables")
OUT = os.path.join(HERE, "preview")
W = "#f2f2f2"
S = 4  # scale


def sprite_uri(name):
    with open(os.path.join(DRAW, f"pup_{name}.png"), "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()


def el(s):
    return s + "\n"


def rect(x, y, w, h, fill=W, rx=0):
    return el(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" rx="{rx}"/>')


def line(x1, y1, x2, y2, w=1, color=W):
    return el(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}" stroke-linecap="square"/>')


def circle(cx, cy, r, fill=W):
    return el(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>')


def ring(cx, cy, r, w=2, color=W):
    return el(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="{w}"/>')


def text(x, y, size, s, anchor="middle", weight=700, ls=0, scalex=1.0):
    t = (f'<text x="0" y="0" font-family="Menlo,monospace" font-size="{size}" '
         f'font-weight="{weight}" fill="{W}" text-anchor="{anchor}" letter-spacing="{ls}" '
         f'transform="translate({x},{y}) scale({scalex},1)">{s}</text>')
    return el(t)


# ---- glyphs (identical geometry to PetRenderer.mc) --------------------------

def g_heart(x, y, r):
    s = circle(x - r, y, r) + circle(x + r, y, r)
    half = 2 * r - 1
    yy = y + 1
    while half >= 0:
        s += line(x - half, yy, x + half + 1, yy)
        half -= 1
        yy += 1
    return s


def g_z(x, y, sz, pen):
    return (line(x, y, x + sz, y, pen) + line(x + sz, y, x, y + sz, pen)
            + line(x, y + sz, x + sz, y + sz, pen))


def g_zzz(x, y):
    return g_z(x - 11, y - 2, 9, 2) + g_z(x + 1, y - 9, 6, 2) + g_z(x + 9, y - 14, 4, 1)


def g_paw(x, y):
    return (rect(x - 6, y, 12, 8, rx=3) + circle(x - 6, y - 4, 2)
            + circle(x, y - 6, 2) + circle(x + 6, y - 4, 2))


def g_paw_small(x, y):
    return (rect(x - 5, y, 10, 6, rx=2) + circle(x - 5, y - 3, 1.5)
            + circle(x, y - 5, 1.5) + circle(x + 5, y - 3, 1.5))


def g_anger(x, y):
    return (line(x + 4, y - 9, x - 3, y, 3) + line(x - 3, y, x + 3, y, 3)
            + line(x + 3, y, x - 4, y + 9, 3))


def g_dumbbell(x, y):
    return (rect(x - 7, y - 1, 14, 3) + rect(x - 11, y - 5, 4, 11, rx=1)
            + rect(x + 7, y - 5, 4, 11, rx=1) + rect(x - 14, y - 3, 3, 7, rx=1)
            + rect(x + 11, y - 3, 3, 7, rx=1))


def g_bolt(x, y):
    return (line(x + 4, y - 7, x, y, 2) + line(x, y, x + 4, y, 2)
            + line(x + 4, y, x, y + 7, 2))


# ---- scene -------------------------------------------------------------------

def scene(name, time_str, ampm, date, steps, bb, ratio, mood, pet, petx, air=0, extras="", batt=68, sec=None):
    b = el(f'<svg xmlns="http://www.w3.org/2000/svg" width="{176*S}" height="{176*S}" viewBox="0 0 176 176">')
    b += rect(0, 0, 176, 176, "#0a0a0a")
    # semi-octagon dead corners + subscreen, faint, so clipping is visible
    b += el(f'<path d="M0,0 L34,0 L0,34 Z M142,0 L176,0 L176,34 Z M176,142 L176,176 L142,176 Z M34,176 L0,176 L0,142 Z" fill="#2a1515"/>')
    b += el(f'<circle cx="144" cy="31" r="31" fill="none" stroke="#2a1515" stroke-width="2"/>')

    # bubble ring: live seconds when awake, mood glyph when asleep
    b += ring(144, 30, 25)
    if sec is not None:
        b += text(144, 42, 33, sec, scalex=0.72)
    elif mood == "sleepy":
        b += g_zzz(144, 36)
    elif mood == "angry":
        b += g_dumbbell(144, 30)
    elif mood == "excited":
        b += g_heart(144, 27, 5)
    elif mood == "content":
        b += g_paw(144, 29)

    # date top-center / time dead-center below the bubble / ampm
    b += text(39, 13, 13, date, anchor="start", ls=1)
    b += text(39, 100, 46, time_str, anchor="start", scalex=0.60)
    if ampm:
        tw = round(14.4 * len(time_str))
        b += text(39 + tw + 4, 101, 13, ampm, anchor="start")

    # top-left block: bolt + BodyBattery number, gauge + device %
    b += el(f'<image href="{sprite_uri("icon_man_r")}" x="17" y="25" width="10" height="10" style="image-rendering:pixelated"/>')
    b += text(39, 38, 24, bb, anchor="start")
    b += rect(14, 48, 19, 11, rx=2)
    b += rect(15, 49, 17, 9, "#0a0a0a", rx=2)
    b += rect(16, 50, int(15 * batt / 100), 7)
    b += rect(33, 51, 2, 5)
    b += text(39, 61, 24, f"{batt}%", anchor="start")

    # ground + progress + tufts
    b += line(10, 142, 166, 142, 1)
    if ratio > 0:
        b += rect(10, 141, int(156 * ratio), 3)
    for tx in (26, 64, 98, 136, 158):
        b += line(tx, 141, tx, 137, 1) + line(tx + 3, 141, tx + 4, 138, 1)

    # pup sprite: feet row (26) lands on the ground line; peek is a 56x36
    # front face rising from the bottom edge at fixed x=60
    if pet.startswith("peek"):
        b += el(f'<image href="{sprite_uri(pet)}" x="60" y="{140+air}" width="56" height="36" '
                f'style="image-rendering:pixelated"/>')
    else:
        b += el(f'<image href="{sprite_uri(pet)}" x="{petx-18}" y="{116-air}" width="36" height="27" '
                f'style="image-rendering:pixelated"/>')
    b += extras
    b += el("</svg>")
    with open(os.path.join(OUT, f"face_{name}.svg"), "w") as f:
        f.write(b)
    return f"face_{name}"


os.makedirs(OUT, exist_ok=True)
scenes = [
    scene("content", "10:08", "", "WED 9", "3540", "62", 0.60, "content", "walk_a_r", 90, sec="07"),
    scene("excited", "9:41", "AM", "WED 9", "8120", "74", 1.00, "excited", "buff_a_r", 88,
          extras=g_heart(88, 109, 3), sec="41"),
    scene("angry", "15:27", "", "WED 9", "410", "88", 0.08, "angry", "angry_a_r", 70, sec="23"),
    scene("sleepy", "23:12", "", "WED 9", "6890", "14", 0.90, "sleepy", "sleep_a_r", 80,
          extras=g_z(80 + 15, 117, 4, 1.5), batt=31),
    scene("peek", "10:09", "", "WED 9", "3560", "62%", 0.60, "content", "peek_open_r", 88, sec="12"),
    scene("peekmad", "15:28", "", "WED 9", "410", "88", 0.08, "angry", "peek_mad_r", 88, sec="45"),
]
chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
for s in scenes:
    subprocess.run([chrome, "--headless", f"--screenshot={OUT}/{s}.png",
                    f"--window-size={176*S},{176*S}", "--default-background-color=00000000",
                    f"{OUT}/{s}.svg"], capture_output=True)
    print(s, "done")

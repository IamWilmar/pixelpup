"""PixelPup sprite set v3 — bubbly Tamagotchi-style chibi pup.

Small poses face RIGHT on a 36x27 canvas (feet on last row); spritegen emits
mirrored '_l' variants. Peek poses are big front-view faces on a 56x36 canvas
(no mirroring — referenced once in drawables.xml).
'.' = transparent, '#' = white, 'o' = black detail on white.
"""
import math

W, H = 36, 27


def blank(w=W, h=H):
    return [["."] * w for _ in range(h)]


def rect(g, x, y, w, h, ch="#"):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if 0 <= xx < len(g[0]) and 0 <= yy < len(g):
                g[yy][xx] = ch


def dot(g, x, y, ch="o"):
    if 0 <= x < len(g[0]) and 0 <= y < len(g):
        g[y][x] = ch


def round2(g, x, y, w, h):
    """2px stair cut on all 4 corners -> bubbly silhouette."""
    for cx, cy in [(x, y), (x + 1, y), (x, y + 1),
                   (x + w - 1, y), (x + w - 2, y), (x + w - 1, y + 1),
                   (x, y + h - 1), (x + 1, y + h - 1), (x, y + h - 2),
                   (x + w - 1, y + h - 1), (x + w - 2, y + h - 1), (x + w - 1, y + h - 2)]:
        if 0 <= cx < len(g[0]) and 0 <= cy < len(g) and g[cy][cx] == "#":
            g[cy][cx] = "."


def blob(g, cx, cy, rx, ry, ch="#"):
    """Filled ellipse — the bubbly primitive."""
    for yy in range(cy - ry, cy + ry + 1):
        dy = (yy - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)) + 0.5)
        for xx in range(cx - dx, cx + dx + 1):
            if 0 <= xx < len(g[0]) and 0 <= yy < len(g):
                g[yy][xx] = ch


def round2o(g, x, y, w, h):
    """round2 for black ('o') rects sitting on white: corners revert to '#'."""
    for cx, cy in [(x, y), (x + 1, y), (x, y + 1),
                   (x + w - 1, y), (x + w - 2, y), (x + w - 1, y + 1),
                   (x, y + h - 1), (x + 1, y + h - 1), (x, y + h - 2),
                   (x + w - 1, y + h - 1), (x + w - 2, y + h - 1), (x + w - 1, y + h - 2)]:
        if 0 <= cx < len(g[0]) and 0 <= cy < len(g) and g[cy][cx] == "o":
            g[cy][cx] = "#"


def emit(g):
    return "\n".join("".join(r) for r in g)


# ---- chibi anatomy (side view, facing right) ---------------------------------

def chibi(g, bob=0, ear="down", eye="open", mouth="smile", tail="up",
          legs="stand", brow=False):
    # tail puff (overlaps the rump so it never floats)
    ty = {"up": 10, "mid": 12, "down": 20}[tail]
    blob(g, 2, ty + bob, 2, 2)
    # chubby body
    rect(g, 2, 12 + bob, 26, 10)
    round2(g, 2, 12 + bob, 26, 10)
    # stubby legs (ground row 26)
    if legs == "stand":
        for lx in (5, 11, 17, 23):
            rect(g, lx, 22, 3, 5)
    elif legs == "stride":
        rect(g, 3, 22, 3, 5)
        rect(g, 12, 22, 3, 4)
        rect(g, 16, 22, 3, 4)
        rect(g, 25, 22, 3, 5)
    elif legs == "tuck":
        for lx in (5, 11, 17, 23):
            rect(g, lx, 22, 3, 3)
    # big round head, front
    rect(g, 16, 2 + bob, 15, 13)
    round2(g, 16, 2 + bob, 15, 13)
    # ear lobe
    if ear == "down":
        rect(g, 14, 0 + bob, 6, 9)
        round2(g, 14, 0 + bob, 6, 9)
        for yy in range(3 + bob, 7 + bob):
            dot(g, 19, yy)
    elif ear == "up":
        rect(g, 15, 0 + bob, 5, 7)
        round2(g, 15, 0 + bob, 5, 7)
    elif ear == "back":
        rect(g, 12, 2 + bob, 6, 7)
        round2(g, 12, 2 + bob, 6, 7)
    # eye with sparkle
    if eye == "open":
        rect(g, 23, 7 + bob, 3, 3, "o")
        dot(g, 25, 7 + bob, "#")
    else:
        rect(g, 23, 8 + bob, 3, 1, "o")
    if brow:
        dot(g, 22, 5 + bob)
        dot(g, 23, 5 + bob)
        dot(g, 24, 6 + bob)
    # snub nose on the face edge
    rect(g, 29, 9 + bob, 2, 2, "o")
    # mouth
    if mouth == "smile":
        dot(g, 26, 12 + bob)
        dot(g, 27, 13 + bob)
        dot(g, 28, 13 + bob)
        dot(g, 29, 12 + bob)
    elif mouth == "open":
        rect(g, 26, 12 + bob, 4, 2, "o")
    elif mouth == "grit":
        rect(g, 26, 13 + bob, 4, 1, "o")


SPRITES = {}

g = blank(); chibi(g, legs="stand", tail="up"); SPRITES["walk_a"] = emit(g)
g = blank(); chibi(g, bob=1, legs="stride", tail="mid"); SPRITES["walk_b"] = emit(g)
g = blank(); chibi(g, legs="stand", tail="up"); SPRITES["idle_a"] = emit(g)
g = blank(); chibi(g, legs="stand", tail="mid", eye="blink"); SPRITES["idle_b"] = emit(g)
g = blank(); chibi(g, ear="up", mouth="open", legs="stand", tail="up"); SPRITES["hop_a"] = emit(g)
g = blank(); chibi(g, ear="up", mouth="open", legs="tuck", tail="mid"); SPRITES["hop_b"] = emit(g)

# ---- front-view face shared by buff / skinny ----------------------------------

def front_face(g, cx, hy, mood="happy"):
    """Cute front face, 15 wide, top at hy, centered on cx."""
    rect(g, cx - 7, hy, 15, 12)
    round2(g, cx - 7, hy, 15, 12)
    # floppy side ears poking above
    rect(g, cx - 9, hy - 1, 4, 7)
    round2(g, cx - 9, hy - 1, 4, 7)
    rect(g, cx + 6, hy - 1, 4, 7)
    round2(g, cx + 6, hy - 1, 4, 7)
    # eyes with sparkle
    rect(g, cx - 5, hy + 4, 2, 3, "o")
    rect(g, cx + 4, hy + 4, 2, 3, "o")
    dot(g, cx - 5, hy + 4, "#")
    dot(g, cx + 4, hy + 4, "#")
    # nose
    rect(g, cx - 1, hy + 7, 2, 2, "o")
    if mood == "happy":
        rect(g, cx - 2, hy + 10, 4, 1, "o")     # open grin
    elif mood == "sad":
        dot(g, cx - 6, hy + 3)                  # droopy brows
        dot(g, cx + 5, hy + 3)
        rect(g, cx - 1, hy + 10, 2, 1, "o")     # small flat mouth
    return g


# ---- EXCITED: swole pup, double-biceps flex ------------------------------------
def buff(pump):
    g = blank()
    # fists + forearms up
    rect(g, 3, 2 + pump, 4, 5)
    round2(g, 3, 2 + pump, 4, 5)
    rect(g, 29, 2 + pump, 4, 5)
    round2(g, 29, 2 + pump, 4, 5)
    # bicep balls
    rect(g, 1, 6 + pump, 7, 6)
    round2(g, 1, 6 + pump, 7, 6)
    rect(g, 28, 6 + pump, 7, 6)
    round2(g, 28, 6 + pump, 7, 6)
    # shoulders + pec slab
    rect(g, 5, 10, 26, 8)
    round2(g, 5, 10, 26, 8)
    # waist
    rect(g, 11, 17, 14, 6)
    round2(g, 11, 17, 14, 6)
    # pec split + nipples
    for yy in range(12, 15):
        dot(g, 18, yy)
    dot(g, 11, 14)
    dot(g, 25, 14)
    # abs
    dot(g, 18, 18)
    dot(g, 18, 20)
    dot(g, 14, 19)
    dot(g, 22, 19)
    # sturdy legs
    rect(g, 12, 23, 4, 4)
    rect(g, 20, 23, 4, 4)
    # head ON TOP (overlaps pec top)
    front_face(g, 18, 0, "happy")
    return g


SPRITES["buff_a"] = emit(buff(0))
SPRITES["buff_b"] = emit(buff(1))

# ---- ANGRY: skinny slacker pup ---------------------------------------------------
def skinny(slouch):
    g = blank()
    # droopy tail puff hanging off the hip
    blob(g, 10, 20 + slouch, 2, 2)
    # narrow bony torso
    rect(g, 13, 13 + slouch, 10, 8)
    round2(g, 13, 13 + slouch, 10, 8)
    # ribs
    rect(g, 15, 15 + slouch, 6, 1, "o")
    rect(g, 15, 17 + slouch, 6, 1, "o")
    # stick arms hanging
    rect(g, 11, 14 + slouch, 2, 7)
    rect(g, 23, 14 + slouch, 2, 7)
    # stick legs
    rect(g, 15, 21, 2, 6)
    rect(g, 19, 21, 2, 6)
    # droopy head
    front_face(g, 18, 1 + slouch, "sad")
    return g


SPRITES["angry_a"] = emit(skinny(0))
SPRITES["angry_b"] = emit(skinny(1))


def sleeper(settle):
    g = blank()
    rect(g, 3, 19 + settle, 26, 8 - settle)
    round2(g, 3, 19 + settle, 26, 8 - settle)
    rect(g, 16, 15, 14, 12)          # head resting
    round2(g, 16, 15, 14, 12)
    rect(g, 15, 14, 6, 6)            # ear lobe
    round2(g, 15, 14, 6, 6)
    rect(g, 24, 21, 3, 1, "o")       # closed eye
    rect(g, 28, 22, 2, 2, "o")       # nose
    blob(g, 2, 18, 2, 2)             # tail puff
    return g


SPRITES["sleep_a"] = emit(sleeper(0))
SPRITES["sleep_b"] = emit(sleeper(1))

# ---- peek: big front-view face rising from the bottom edge --------------------
PW, PH = 56, 36


def peek(expr):
    g = blank(PW, PH)
    # perked puppy ears poking clearly ABOVE the head
    rect(g, 8, 0, 9, 12)
    round2(g, 8, 0, 9, 12)
    rect(g, 39, 0, 9, 12)
    round2(g, 39, 0, 9, 12)
    # big smooth head, pressed against the bottom of the glass
    blob(g, 28, 22, 25, 16)
    # paws gripping the bottom edge
    rect(g, 7, 32, 9, 4)
    round2(g, 7, 32, 9, 4)
    rect(g, 40, 32, 9, 4)
    round2(g, 40, 32, 9, 4)
    if expr == "open" or expr == "blink":
        if expr == "open":
            # big symmetric eyes with clean sparkles
            rect(g, 15, 13, 6, 7, "o")
            round2o(g, 15, 13, 6, 7)
            rect(g, 35, 13, 6, 7, "o")
            round2o(g, 35, 13, 6, 7)
            rect(g, 16, 14, 2, 2, "#")
            rect(g, 36, 14, 2, 2, "#")
        else:
            # happy closed arcs
            rect(g, 15, 16, 6, 2, "o")
            rect(g, 35, 16, 6, 2, "o")
        rect(g, 26, 21, 4, 3, "o")       # nose
        round2o(g, 26, 21, 4, 3)
        rect(g, 22, 26, 12, 6, "o")      # big open happy mouth
        round2o(g, 22, 26, 12, 6)
        rect(g, 26, 29, 4, 3, "#")       # tongue
    elif expr == "mad":
        rect(g, 14, 9, 6, 2, "o")        # brows slanting inward
        rect(g, 18, 11, 4, 2, "o")
        rect(g, 36, 9, 6, 2, "o")
        rect(g, 34, 11, 4, 2, "o")
        rect(g, 15, 14, 6, 4, "o")       # narrowed eyes
        rect(g, 35, 14, 6, 4, "o")
        rect(g, 26, 22, 4, 3, "o")       # nose
        round2o(g, 26, 22, 4, 3)
        rect(g, 23, 28, 10, 2, "o")      # flat unimpressed mouth
    return g


SPRITES["peek_open"] = emit(peek("open"))
SPRITES["peek_blink"] = emit(peek("blink"))
SPRITES["peek_mad"] = emit(peek("mad"))


# ---- stat icons: crisp native-style, pixel-authored ---------------------------

SPRITES["icon_paw"] = """
.....##.....
.##..##..##.
.##......##.
...######...
..########..
..########..
..########..
...######...
""".strip("\n")

SPRITES["icon_bolt"] = """
.....##.
....###.
...###..
..###...
.#######
....###.
...###..
..###...
.###....
.##.....
""".strip("\n")


SPRITES["icon_man"] = """
...####...
...####...
##########
##########
...####...
...####...
...####...
..##..##..
..##..##..
.##....##.
""".strip("\n")


# ---- DESIGN DRAFT v2: reference-style sitting hero pose ------------------------
SIT_W, SIT_H = 34, 36


def sit_pet(species):
    g = blank(SIT_W, SIT_H)
    cx = 16
    if species == "cat":
        # triangular ears with inner notch
        for i in range(5):
            rect(g, 6 + i, 4 - i, 6 - i, 1)
            rect(g, 22, 4 - i, 6 - i, 1)
        dot(g, 8, 2)
        dot(g, 24, 2)
    # head
    rect(g, 4, 3, 26, 15)
    round2(g, 4, 3, 26, 15)
    if species == "pup":
        # floppy ears hanging over the head's top corners
        rect(g, 1, 2, 6, 11)
        round2(g, 1, 2, 6, 11)
        rect(g, 27, 2, 6, 11)
        round2(g, 27, 2, 6, 11)
        for yy in range(4, 11):
            dot(g, 7, yy)
            dot(g, 26, yy)
    # eyes with shine (inset so they never touch the ear lines)
    rect(g, 9, 8, 3, 4, "o")
    rect(g, 22, 8, 3, 4, "o")
    dot(g, 10, 9, "#")
    dot(g, 23, 9, "#")
    if species == "cat":
        rect(g, 15, 12, 3, 2, "o")       # triangle nose
        dot(g, 16, 14)                   # philtrum
        dot(g, 13, 15)                   # w mouth
        dot(g, 14, 16)
        dot(g, 15, 16)
        dot(g, 17, 16)
        dot(g, 18, 16)
        dot(g, 19, 15)
    else:
        rect(g, 14, 12, 5, 3, "o")       # big dog nose
        round2o(g, 14, 12, 5, 3)
        dot(g, 13, 15)                   # open smile
        dot(g, 14, 16)
        dot(g, 15, 16)
        dot(g, 16, 16)
        dot(g, 17, 16)
        dot(g, 18, 16)
        dot(g, 19, 15)
    # sitting body: shoulders narrow, hips flare
    rect(g, 8, 18, 18, 17)
    round2(g, 8, 18, 18, 17)
    rect(g, 5, 26, 24, 9)
    round2(g, 5, 26, 24, 9)
    # haunch hints
    for yy in range(28, 33):
        dot(g, 8, yy)
        dot(g, 25, yy)
    # front paw split + toes
    for yy in range(27, 35):
        dot(g, 16, yy)
    dot(g, 12, 34)
    dot(g, 20, 34)
    # tail curled along the ground, tip up
    rect(g, 27, 31, 5, 3)
    rect(g, 29, 26, 3, 6)
    round2(g, 29, 26, 3, 6)
    for yy in range(31, 34):
        dot(g, 26, yy)
    return g


SPRITES["sit_pup"] = emit(sit_pet("pup"))
SPRITES["sit_cat"] = emit(sit_pet("cat"))


# ---- DESIGN DRAFT v3: side-view patched spaniel (Will's reference) --------------
# White outline silhouette + black patch fills (ear, saddle) + white face/legs.
SIDE_W, SIDE_H = 40, 31


def spaniel(stride):
    g = blank(SIDE_W, SIDE_H)
    # tail: thick, upswept, white with black upper patch
    rect(g, 2, 3, 4, 5)
    round2(g, 2, 3, 4, 5)
    rect(g, 3, 6, 4, 5)
    rect(g, 4, 9, 4, 4)
    rect(g, 3, 4, 2, 2, "o")
    # body
    rect(g, 5, 11, 25, 12)
    round2(g, 5, 11, 25, 12)
    # legs (white), stride swaps stance
    if stride:
        rect(g, 7, 22, 3, 8)
        rect(g, 13, 22, 3, 7)
        rect(g, 21, 22, 3, 7)
        rect(g, 27, 22, 3, 8)
    else:
        rect(g, 8, 22, 3, 8)
        rect(g, 12, 22, 3, 8)
        rect(g, 23, 22, 3, 8)
        rect(g, 27, 22, 3, 8)
    # saddle patch: black, inset so a white rim survives on the back
    rect(g, 10, 12, 14, 7, "o")
    round2o(g, 10, 12, 14, 7)
    # head, high at the front
    rect(g, 24, 1, 13, 12)
    round2(g, 24, 1, 13, 12)
    # snout with nose on the tip and a smile under it
    rect(g, 33, 6, 7, 5)
    round2(g, 33, 6, 7, 5)
    rect(g, 37, 6, 3, 3, "o")
    round2o(g, 37, 6, 3, 3)
    dot(g, 34, 10)
    dot(g, 35, 10)
    dot(g, 36, 9)
    # eye with shine, forward of the ear
    rect(g, 31, 4, 2, 3, "o")
    dot(g, 31, 4, "#")
    # floppy BLACK ear draped over the head side, white rim survives
    rect(g, 24, 2, 6, 10, "o")
    round2o(g, 24, 2, 6, 10)
    dot(g, 24, 2)
    return g


SPRITES["span_a"] = emit(spaniel(False))
SPRITES["span_b"] = emit(spaniel(True))


# ---- DESIGN DRAFT v4: chunky snub-faced puppy (Will's front reference) ----------
# Huge head, ears hanging at the sides, dot eyes, snub nose+mouth, tiny body.
CHK_W, CHK_H = 32, 34


def chunky_front():
    g = blank(CHK_W, CHK_H)
    # ears: white lobes hanging at the head sides
    rect(g, 0, 7, 6, 14)
    round2(g, 0, 7, 6, 14)
    rect(g, 26, 7, 6, 14)
    round2(g, 26, 7, 6, 14)
    # huge head
    rect(g, 4, 1, 24, 20)
    round2(g, 4, 1, 24, 20)
    # ear separation
    for yy in range(8, 20):
        dot(g, 5, yy)
        dot(g, 26, yy)
    # dot eyes (small vertical bars, wide apart)
    rect(g, 10, 9, 2, 4, "o")
    rect(g, 20, 9, 2, 4, "o")
    # snub nose + mouth/tongue
    rect(g, 14, 13, 4, 2, "o")
    rect(g, 15, 17, 2, 2, "o")
    # tiny body
    rect(g, 8, 21, 16, 9)
    round2(g, 8, 21, 16, 9)
    # arm lines at the very sides of the body
    for yy in range(22, 28):
        dot(g, 9, yy)
        dot(g, 22, yy)
    # tail nub fused to the body's right edge
    rect(g, 22, 23, 5, 3)
    # stubby feet with a gap
    rect(g, 9, 30, 6, 4)
    round2(g, 9, 30, 6, 4)
    rect(g, 17, 30, 6, 4)
    round2(g, 17, 30, 6, 4)
    return g


# side view derived from the same character: huge head, short snout, tiny body
def chunky_side(stride):
    g = blank(36, 32)
    # tail nub
    rect(g, 0, 14, 4, 4)
    round2(g, 0, 14, 4, 4)
    # body runs under the head so every leg attaches
    rect(g, 2, 15, 26, 10)
    round2(g, 2, 15, 26, 10)
    # stubby legs
    if stride:
        rect(g, 2, 25, 5, 6)
        rect(g, 10, 25, 5, 5)
        rect(g, 19, 25, 5, 5)
        rect(g, 26, 25, 5, 6)
    else:
        rect(g, 3, 25, 5, 6)
        rect(g, 10, 25, 5, 6)
        rect(g, 20, 25, 5, 6)
        rect(g, 26, 25, 5, 6)
    # huge head over the front of the body
    rect(g, 14, 1, 19, 18)
    round2(g, 14, 1, 19, 18)
    # short snub muzzle bump
    rect(g, 30, 7, 6, 9)
    round2(g, 30, 7, 6, 9)
    rect(g, 33, 8, 3, 3, "o")     # nose
    dot(g, 32, 13)                # small mouth
    # floppy ear: silhouette lobe hanging off the head's back edge
    rect(g, 10, 2, 7, 14)
    round2(g, 10, 2, 7, 14)
    for yy in range(3, 15):
        dot(g, 16, yy)
    # eye, above and left of the nose like the front view
    rect(g, 24, 7, 2, 4, "o")
    return g


SPRITES["chunk_front"] = emit(chunky_front())
SPRITES["chunk_side_a"] = emit(chunky_side(False))
SPRITES["chunk_side_b"] = emit(chunky_side(True))


# ---- v4 POSE SET: chunky puppy adapted to every interaction ---------------------

def chunky_idle(blink):
    g = blank(36, 32)
    rect(g, 0, 14 - (1 if blink else 0), 4, 4)   # tail nub wags
    round2(g, 0, 14 - (1 if blink else 0), 4, 4)
    rect(g, 2, 15, 26, 10)
    round2(g, 2, 15, 26, 10)
    rect(g, 3, 25, 5, 6)
    rect(g, 10, 25, 5, 6)
    rect(g, 20, 25, 5, 6)
    rect(g, 26, 25, 5, 6)
    rect(g, 14, 1, 19, 18)
    round2(g, 14, 1, 19, 18)
    rect(g, 30, 7, 6, 9)
    round2(g, 30, 7, 6, 9)
    rect(g, 33, 8, 3, 3, "o")
    dot(g, 32, 13)
    rect(g, 10, 2, 7, 14)
    round2(g, 10, 2, 7, 14)
    for yy in range(3, 15):
        dot(g, 16, yy)
    if blink:
        rect(g, 24, 9, 2, 1, "o")
    else:
        rect(g, 24, 7, 2, 4, "o")
    return g


def chunky_hop(up):
    g = blank(36, 32)
    ty = 12 if up else 14
    rect(g, 0, ty, 4, 4)
    round2(g, 0, ty, 4, 4)
    if up:
        rect(g, 1, 15, 3, 2)         # keep the wagging tail fused to the rump
    rect(g, 2, 15, 26, 10)
    round2(g, 2, 15, 26, 10)
    if up:
        rect(g, 4, 25, 5, 3)
        rect(g, 11, 25, 5, 3)
        rect(g, 20, 25, 5, 3)
        rect(g, 26, 25, 5, 3)
    else:
        rect(g, 3, 25, 5, 6)
        rect(g, 10, 25, 5, 6)
        rect(g, 20, 25, 5, 6)
        rect(g, 26, 25, 5, 6)
    rect(g, 14, 1, 19, 18)
    round2(g, 14, 1, 19, 18)
    rect(g, 30, 7, 6, 9)
    round2(g, 30, 7, 6, 9)
    rect(g, 33, 8, 3, 3, "o")
    rect(g, 31, 12, 3, 2, "o")       # open happy mouth
    ey = 0 if up else 2
    rect(g, 10, ey, 7, 14)           # ear swings with the hop
    round2(g, 10, ey, 7, 14)
    for yy in range(ey + 1, ey + 13):
        dot(g, 16, yy)
    rect(g, 24, 7, 2, 4, "o")
    return g


def chunky_sleep(settle):
    g = blank(36, 32)
    # body lump behind
    rect(g, 1, 20 + settle, 15, 11 - settle)
    round2(g, 1, 20 + settle, 15, 11 - settle)
    rect(g, 0, 24, 4, 4)             # tail nub tucked
    round2(g, 0, 24, 4, 4)
    # huge head resting on the ground
    rect(g, 12, 12, 20, 19)
    round2(g, 12, 12, 20, 19)
    # ear flopped flat over the head side
    rect(g, 9, 14, 7, 13)
    round2(g, 9, 14, 7, 13)
    for yy in range(15, 26):
        dot(g, 15, yy)
    # snub muzzle drooped to the ground
    rect(g, 29, 20, 7, 11)
    round2(g, 29, 20, 7, 11)
    rect(g, 33, 22, 3, 3, "o")
    # closed eye
    rect(g, 24, 19, 3, 1, "o")
    return g


def chunky_thumb(pump):
    g = blank(36, 34)
    # front pose, shifted left so the raised paw has air
    rect(g, 0, 7, 5, 14)
    round2(g, 0, 7, 5, 14)
    rect(g, 22, 7, 5, 14)
    round2(g, 22, 7, 5, 14)
    rect(g, 2, 1, 22, 20)
    round2(g, 2, 1, 22, 20)
    for yy in range(8, 20):
        dot(g, 4, yy)
        dot(g, 22, yy)
    rect(g, 8, 9, 2, 4, "o")
    rect(g, 17, 9, 2, 4, "o")
    rect(g, 11, 13, 4, 2, "o")
    rect(g, 12, 17, 2, 2, "o")
    rect(g, 6, 21, 15, 9)
    round2(g, 6, 21, 15, 9)
    for yy in range(22, 28):
        dot(g, 8, yy)
    rect(g, 19, 23, 5, 3)            # tail nub
    rect(g, 7, 30, 6, 4)
    round2(g, 7, 30, 6, 4)
    rect(g, 14, 30, 6, 4)
    round2(g, 14, 30, 6, 4)
    # raised paw: big blocky mitten + thumb in the clear sky beside the head,
    # arm sinking behind the ear
    rect(g, 26, 6 - pump, 4, 4)          # arm stub behind the ear
    rect(g, 23, 1 - pump, 7, 6)          # fist mitten
    dot(g, 23, 1 - pump, ".")
    dot(g, 23, 6 - pump, ".")
    for yy in range(2 - pump, 6 - pump):
        dot(g, 23, yy)                   # keep the fist separate from the head
    rect(g, 30, 0 - pump, 3, 4)          # thumb up
    return g


def chunky_angry(slouch):
    g = blank(32, 34)
    rect(g, 0, 7 + slouch, 6, 14)
    round2(g, 0, 7 + slouch, 6, 14)
    rect(g, 26, 7 + slouch, 6, 14)
    round2(g, 26, 7 + slouch, 6, 14)
    rect(g, 4, 1 + slouch, 24, 20)
    round2(g, 4, 1 + slouch, 24, 20)
    for yy in range(8 + slouch, 20 + slouch):
        dot(g, 5, yy)
        dot(g, 26, yy)
    # slanted angry brows over the dot eyes
    dot(g, 9, 7 + slouch)
    dot(g, 10, 8 + slouch)
    dot(g, 11, 8 + slouch)
    dot(g, 22, 7 + slouch)
    dot(g, 21, 8 + slouch)
    dot(g, 20, 8 + slouch)
    rect(g, 10, 10 + slouch, 2, 3, "o")
    rect(g, 20, 10 + slouch, 2, 3, "o")
    rect(g, 14, 14 + slouch, 4, 2, "o")
    rect(g, 13, 18 + slouch, 6, 1, "o")   # flat unimpressed mouth
    rect(g, 8, 21, 16, 9)
    round2(g, 8, 21, 16, 9)
    for yy in range(22, 28):
        dot(g, 9, yy)
        dot(g, 22, yy)
    rect(g, 9, 30, 6, 4)
    round2(g, 9, 30, 6, 4)
    rect(g, 17, 30, 6, 4)
    round2(g, 17, 30, 6, 4)
    return g


def chunky_peek(expr):
    g = blank(56, 36)
    # ears hanging at the sides of the huge face
    rect(g, 0, 10, 9, 20)
    round2(g, 0, 10, 9, 20)
    rect(g, 47, 10, 9, 20)
    round2(g, 47, 10, 9, 20)
    # huge head pressed against the glass
    rect(g, 6, 2, 44, 34)
    round2(g, 6, 2, 44, 34)
    for yy in range(12, 30):
        dot(g, 8, yy)
        dot(g, 47, yy)
    # paws gripping the bottom edge
    rect(g, 12, 32, 9, 4)
    round2(g, 12, 32, 9, 4)
    rect(g, 35, 32, 9, 4)
    round2(g, 35, 32, 9, 4)
    if expr == "mad":
        rect(g, 16, 10, 6, 2, "o")
        rect(g, 20, 12, 3, 2, "o")
        rect(g, 34, 10, 6, 2, "o")
        rect(g, 33, 12, 3, 2, "o")
        rect(g, 18, 15, 3, 5, "o")
        rect(g, 35, 15, 3, 5, "o")
        rect(g, 25, 22, 6, 3, "o")
        round2o(g, 25, 22, 6, 3)
        rect(g, 23, 28, 10, 2, "o")
    else:
        if expr == "open":
            rect(g, 18, 12, 3, 7, "o")
            rect(g, 35, 12, 3, 7, "o")
        else:
            rect(g, 17, 16, 5, 2, "o")
            rect(g, 34, 16, 5, 2, "o")
        rect(g, 25, 21, 6, 3, "o")
        round2o(g, 25, 21, 6, 3)
        rect(g, 26, 27, 4, 3, "o")   # small open mouth
    return g


SPRITES["chunk_idle_a"] = emit(chunky_idle(False))
SPRITES["chunk_idle_b"] = emit(chunky_idle(True))
SPRITES["chunk_hop_a"] = emit(chunky_hop(False))
SPRITES["chunk_hop_b"] = emit(chunky_hop(True))
SPRITES["chunk_sleep_a"] = emit(chunky_sleep(0))
SPRITES["chunk_sleep_b"] = emit(chunky_sleep(1))
SPRITES["chunk_thumb_a"] = emit(chunky_thumb(0))
SPRITES["chunk_thumb_b"] = emit(chunky_thumb(1))
SPRITES["chunk_angry_a"] = emit(chunky_angry(0))
SPRITES["chunk_angry_b"] = emit(chunky_angry(1))
SPRITES["chunk_peek_open"] = emit(chunky_peek("open"))
SPRITES["chunk_peek_blink"] = emit(chunky_peek("blink"))
SPRITES["chunk_peek_mad"] = emit(chunky_peek("mad"))


# ---- v4 COMMUNICATION: comic thought bubble + emoji vocabulary ------------------
# Bubble: white-filled comic bubble with black pixel border and stepped tail
# (from Will's reference, taller). Emojis are BLACK glyphs drawn on the bubble.

def bubble_tall():
    # TRANSPARENT-style comic bubble: white outline + stepped tail, interior
    # opaque black (reads as transparent on the dark face, and knocks out the
    # hour digits where it floats over them). 1px black rim outside the white
    # border keeps the outline visible when crossing white digits.
    g = blank(54, 46)
    # black knockout slab (whole bubble body incl. rim)
    rect(g, 0, 0, 54, 34, "o")
    for cx, cy in ((0,0),(1,0),(0,1),(53,0),(52,0),(53,1),(0,33),(1,33),(0,32),(53,33),(52,33),(53,32)):
        dot(g, cx, cy, ".")
    # white border ring (2px), rounded
    rect(g, 3, 1, 48, 2)
    rect(g, 3, 31, 48, 2)
    rect(g, 1, 3, 2, 28)
    rect(g, 51, 3, 2, 28)
    dot(g, 2, 2, "#"); dot(g, 51, 2, "#"); dot(g, 2, 31, "#"); dot(g, 51, 31, "#")
    # tail: opening in the bottom border + stepped white tube walls
    rect(g, 12, 31, 10, 2, "o")            # open the border
    rect(g, 10, 33, 2, 5)                  # left wall steps
    rect(g, 8, 38, 2, 5)
    rect(g, 6, 43, 4, 2)
    rect(g, 22, 33, 2, 3)                  # right wall steps
    rect(g, 18, 36, 2, 4)
    rect(g, 14, 40, 2, 4)
    # black inside the tail tube
    rect(g, 12, 33, 10, 3, "o")
    rect(g, 10, 36, 8, 4, "o")
    rect(g, 10, 40, 4, 4, "o")
    return g


def _ring(g, cx, cy, r, ch="o"):
    import math as _m
    for a in range(0, 360, 4):
        x = int(cx + r * _m.cos(_m.radians(a)) + 0.5)
        y = int(cy + r * _m.sin(_m.radians(a)) + 0.5)
        dot(g, x, y, ch)


def emo_face(sad):
    g = blank(15, 15)
    _ring(g, 7, 7, 6)
    rect(g, 4, 4, 2, 3, "o")
    rect(g, 9, 4, 2, 3, "o")
    if sad:
        dot(g, 4, 11); dot(g, 5, 10); dot(g, 6, 10)
        dot(g, 7, 10); dot(g, 8, 10); dot(g, 9, 10); dot(g, 10, 11)
        dot(g, 4, 12, "."); dot(g, 10, 12, ".")
    else:
        dot(g, 4, 9); dot(g, 5, 10); dot(g, 6, 11)
        dot(g, 7, 11); dot(g, 8, 11); dot(g, 9, 10); dot(g, 10, 9)
    return g


def emo_dumbbell():
    g = blank(20, 12)
    rect(g, 2, 0, 3, 12, "o")     # big plates
    rect(g, 15, 0, 3, 12, "o")
    rect(g, 0, 3, 2, 6, "o")      # outer small plates
    rect(g, 18, 3, 2, 6, "o")
    rect(g, 5, 5, 10, 2, "o")     # bar
    return g


def emo_thumb():
    g = blank(14, 13)
    rect(g, 0, 6, 10, 7, "o")     # wide fist
    dot(g, 0, 6, "."); dot(g, 0, 12, "."); dot(g, 9, 12, ".")
    rect(g, 9, 1, 3, 7, "o")      # thumb straight up
    rect(g, 11, 0, 2, 3, "o")     # thumb tip flick
    return g


def emo_heart():
    g = blank(13, 11)
    blob(g, 3, 3, 3, 3, "o")
    blob(g, 9, 3, 3, 3, "o")
    for i in range(6):
        rect(g, 1 + i, 5 + i, 11 - 2 * i, 1, "o")
    return g


def emo_flex():
    # blocky flexing figure from Will's reference: bent arm raised with fist,
    # a clear gap between fist and head
    g = blank(18, 17)
    rect(g, 9, 0, 5, 5, "o")        # head
    rect(g, 10, 5, 3, 7, "o")       # torso
    rect(g, 4, 6, 6, 2, "o")        # upper arm out to the side
    rect(g, 4, 1, 2, 6, "o")        # forearm bent straight up
    rect(g, 3, 0, 4, 3, "o")        # bicep fist, clear of the head
    rect(g, 13, 6, 3, 2, "o")       # other arm out-down
    rect(g, 15, 8, 2, 3, "o")
    rect(g, 9, 12, 2, 5, "o")       # legs
    rect(g, 12, 12, 2, 5, "o")
    return g


def emo_zzz():
    g = blank(16, 14)
    for x0, y0, s in ((0, 6, 6), (7, 3, 5), (12, 0, 3)):
        rect(g, x0, y0, s, 1, "o")
        for i in range(s - 1):
            dot(g, x0 + s - 2 - i, y0 + 1 + i, "o")
        rect(g, x0, y0 + s - 1, s, 1, "o")
    return g


# enhanced Body Battery stick man (icon, WHITE, blocky like the reference)
SPRITES["icon_man2"] = """
...####...
...####...
...####...
.########.
.########.
...####...
...####...
..##..##..
..##..##..
..##..##..
""".strip("\n")

SPRITES["bubble_tall"] = emit(bubble_tall())
SPRITES["emo_smile"] = emit(emo_face(False))
SPRITES["emo_sad"] = emit(emo_face(True))
SPRITES["emo_dumbbell"] = emit(emo_dumbbell())
SPRITES["emo_thumb"] = emit(emo_thumb())
SPRITES["emo_heart"] = emit(emo_heart())
SPRITES["emo_flex"] = emit(emo_flex())
SPRITES["emo_zzz"] = emit(emo_zzz())


def emo_lift_a():
    # overhead press: barbell locked out above the head
    g = blank(18, 18)
    rect(g, 0, 0, 2, 6, "o")       # plates
    rect(g, 16, 0, 2, 6, "o")
    rect(g, 2, 2, 14, 2, "o")      # bar
    rect(g, 4, 4, 2, 4, "o")       # arms up to the bar
    rect(g, 12, 4, 2, 4, "o")
    rect(g, 7, 4, 4, 4, "o")       # head
    rect(g, 7, 8, 4, 5, "o")       # torso
    rect(g, 6, 13, 2, 5, "o")      # legs
    rect(g, 10, 13, 2, 5, "o")
    return g


def emo_lift_b():
    # squat: barbell racked on the shoulders, knees bent out
    g = blank(18, 18)
    rect(g, 0, 3, 2, 6, "o")       # plates
    rect(g, 16, 3, 2, 6, "o")
    rect(g, 2, 5, 14, 2, "o")      # bar
    rect(g, 7, 0, 4, 4, "o")       # head above the bar
    rect(g, 7, 7, 4, 4, "o")       # torso
    rect(g, 3, 11, 4, 2, "o")      # thighs out
    rect(g, 11, 11, 4, 2, "o")
    rect(g, 3, 13, 2, 4, "o")      # shins down
    rect(g, 13, 13, 2, 4, "o")
    return g


SPRITES["emo_lift_a"] = emit(emo_lift_a())
SPRITES["emo_lift_b"] = emit(emo_lift_b())

for _k in ["emo_smile","emo_sad","emo_dumbbell","emo_thumb","emo_heart","emo_flex","emo_zzz","emo_lift_a","emo_lift_b"]:
    SPRITES[_k + "_w"] = SPRITES[_k].replace("o", "#")


# ---- v4: dance + happy animations (thumbs-up POSE removed) ----------------------

def chunky_dance():
    """One lean-left dance frame; the mirrored _l variant is the other frame."""
    g = blank(36, 34)
    # planted left foot + lifted right foot
    rect(g, 9, 29, 6, 4)
    round2(g, 9, 29, 6, 4)
    rect(g, 21, 26, 6, 4)
    round2(g, 21, 26, 6, 4)
    # body, slightly left
    rect(g, 9, 20, 16, 9)
    round2(g, 9, 20, 16, 9)
    # arms thrown out-up as stubs
    rect(g, 4, 17, 5, 3)
    rect(g, 3, 15, 3, 3)
    rect(g, 26, 15, 5, 3)
    rect(g, 29, 13, 3, 3)
    # head leaning left, ears swinging (left low, right flying)
    rect(g, 5, 1, 24, 19)
    round2(g, 5, 1, 24, 19)
    rect(g, 1, 9, 6, 13)
    round2(g, 1, 9, 6, 13)
    for yy in range(10, 20):
        dot(g, 6, yy)
    rect(g, 27, 4, 6, 12)
    round2(g, 27, 4, 6, 12)
    for yy in range(6, 15):
        dot(g, 27, yy)
    # happy closed eyes (little arches)
    dot(g, 11, 9); dot(g, 12, 8); dot(g, 13, 9)
    dot(g, 20, 9); dot(g, 21, 8); dot(g, 22, 9)
    # snub nose + open singing mouth
    rect(g, 15, 11, 4, 2, "o")
    rect(g, 14, 15, 5, 3, "o")
    round2o(g, 14, 15, 5, 3)
    return g


def chunky_happy_hop(up):
    """Hop frames with the happy face — shake-play and excited hops."""
    g = blank(36, 32)
    ty = 12 if up else 14
    rect(g, 0, ty, 4, 4)
    round2(g, 0, ty, 4, 4)
    if up:
        rect(g, 1, 15, 3, 2)
    rect(g, 2, 15, 26, 10)
    round2(g, 2, 15, 26, 10)
    if up:
        rect(g, 4, 25, 5, 3); rect(g, 11, 25, 5, 3)
        rect(g, 20, 25, 5, 3); rect(g, 26, 25, 5, 3)
    else:
        rect(g, 3, 25, 5, 6); rect(g, 10, 25, 5, 6)
        rect(g, 20, 25, 5, 6); rect(g, 26, 25, 5, 6)
    rect(g, 14, 1, 19, 18)
    round2(g, 14, 1, 19, 18)
    rect(g, 30, 7, 6, 9)
    round2(g, 30, 7, 6, 9)
    rect(g, 33, 8, 3, 3, "o")
    rect(g, 31, 12, 3, 2, "o")
    ey = 0 if up else 2
    rect(g, 10, ey, 7, 14)
    round2(g, 10, ey, 7, 14)
    for yy in range(ey + 1, ey + 13):
        dot(g, 16, yy)
    # happy closed eye arch
    dot(g, 24, 9); dot(g, 25, 8); dot(g, 26, 9)
    return g


def emo_barbell():
    """BIG barbell for the celebration bubble."""
    g = blank(30, 16)
    rect(g, 0, 2, 3, 12, "o")
    rect(g, 27, 2, 3, 12, "o")
    rect(g, 3, 0, 3, 16, "o")
    rect(g, 24, 0, 3, 16, "o")
    rect(g, 6, 6, 18, 3, "o")
    return g


SPRITES["chunk_dance"] = emit(chunky_dance())
SPRITES["chunk_happy_a"] = emit(chunky_happy_hop(False))
SPRITES["chunk_happy_b"] = emit(chunky_happy_hop(True))
SPRITES["emo_barbell"] = emit(emo_barbell())
SPRITES["emo_barbell_w"] = SPRITES["emo_barbell"].replace("o", "#")


# ---- thumbs-up emoji v2: faithful copy of the classic pixel thumb ---------------
# White hand on the dark bubble; finger lines + cuff gap read as dark strokes.
SPRITES["emo_thumb2"] = """
........##.....
.......#..#....
......#...#....
.....#...#.....
.##..#...#.....
#..#.....######
#..#...........
#..#......#####
#..#...........
#..#......#####
#..#...........
#..#......####.
#..##..........
.##..#########.
""".strip("\n")

SPRITES["emo_thumb2_w"] = SPRITES["emo_thumb2"]

# PixelPup v3 — a talking pixel pet watch face for Instinct 2

Your training becomes a dog. He roams the whole face, talks in emoji through
a comic thought bubble, learns WHEN you usually train, and judges you in dot-
matrix style. Walking counts for nothing — everyone walks.

## Layout (art/design_mock.py is the pixel-exact spec)

- top-left stack: stick man + Body Battery, gauge + watch battery %, date
- dot-matrix hour (custom bitmap font from FONT57 grids), ALWAYS zero-padded
- physical subscreen: dot-matrix seconds (awake only; empty in DND/transit)
- the pup + his bubble live below the hour; no floor, no steps anywhere

## Behavior contract (priority order)

1. DND: sleeps; zzz bubble 5 s per wrist-raise; NO seconds.
2. CELEBRATION (intensity minutes +8 detected): 45 viewed seconds of dancing;
   bubble cycles big barbell / thumbs-up each second.
3. TRAIN NOW (usual hour −10..+45 min, not trained): faces you; dumbbell (2 s)
   → "NOW!" (2 s); max 16 s per wrist-raise.
4. MISSED (window over, until 21:59): grumpy pose; dumbbell + sad face 6 s
   per raise; refuses to play.
5. NIGHT (22:00–07:00 or Body Battery < 20): sleeps with a drifting z.
6. CONTENT: restless machine — walk 40% / idle 20% / hop 15% / peek 15%
   (70% big face from the bottom, 30% head over the digits) / bubble transit
   10% (walks through the seconds dial).

Wrist-raise: 70% instant peek. Shake (2 raises <3 s): 6 s happy-hop play.
Usual hour = median of the last 5 workout start hours (Storage; silent until
3 workouts recorded). High power = 1 Hz life; at rest = frozen, 1 redraw/min,
no partial updates at all.

## Pipelines

- Sprites: edit art/sprites.py → python3 art/spritegen.py → PNGs + previews.
- Fonts: art/fontgen.py builds BMFont .fnt + PNG from FONT57 (5px + 3px cells).
- Layout evidence: python3 art/design_mock.py → preview/v3_*.png (sim windows
  cannot be screenshotted — kCGWindowSharingState=0 — these renders are the
  ground truth).

## Build

```bash
monkeyc -d instinct2 -f monkey.jungle -o bin/PixelPup.prg \
  -y ~/Documents/development/garmin-dev/developer_key -r
# sideload: copy bin/PixelPup.prg to the watch's GARMIN/Apps/
```

Verified 2026-07-12: clean compile; 55 s simulator run cycling all 6 states,
every pose, fonts, and bubbles — zero errors. Pending on-device: gesture feel,
learned-hour behavior over real days.

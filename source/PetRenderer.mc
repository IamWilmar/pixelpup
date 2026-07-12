import Toybox.Lang;
import Toybox.Graphics;
import Toybox.WatchUi;

// Sprite blitter + comic bubble. All art is hand-authored in art/sprites.py
// and shipped as bitmap resources — nothing here invents pixels.
module Pet {

    // behaviors (the restless machine)
    const BEH_WALK = 0;
    const BEH_IDLE = 1;
    const BEH_HOP = 2;
    const BEH_PEEK = 3;
    const BEH_TRANSIT = 4;

    var _cache as Dictionary<ResourceId, WatchUi.BitmapResource> = {};

    function bmp(id as ResourceId) as WatchUi.BitmapResource {
        var b = _cache[id];
        if (b == null) {
            b = WatchUi.loadResource(id) as WatchUi.BitmapResource;
            _cache[id] = b;
        }
        return b as WatchUi.BitmapResource;
    }

    // side-view poses, direction-aware
    function side(dc as Dc, x as Number, y as Number, dir as Number,
                  strideB as Boolean) as Void {
        var id;
        if (dir > 0) {
            id = strideB ? Rez.Drawables.side_b_r : Rez.Drawables.side_a_r;
        } else {
            id = strideB ? Rez.Drawables.side_b_l : Rez.Drawables.side_a_l;
        }
        dc.drawBitmap(x, y, bmp(id));
    }

    function idle(dc as Dc, x as Number, y as Number, dir as Number,
                  blinkB as Boolean) as Void {
        var id;
        if (dir > 0) {
            id = blinkB ? Rez.Drawables.idle_b_r : Rez.Drawables.idle_a_r;
        } else {
            id = blinkB ? Rez.Drawables.idle_b_l : Rez.Drawables.idle_a_l;
        }
        dc.drawBitmap(x, y, bmp(id));
    }

    function happy(dc as Dc, x as Number, y as Number, dir as Number,
                   up as Boolean) as Void {
        var id;
        if (dir > 0) {
            id = up ? Rez.Drawables.happy_b_r : Rez.Drawables.happy_a_r;
        } else {
            id = up ? Rez.Drawables.happy_b_l : Rez.Drawables.happy_a_l;
        }
        dc.drawBitmap(x, y - (up ? 5 : 0), bmp(id));
    }

    function dance(dc as Dc, x as Number, y as Number, frameB as Boolean) as Void {
        dc.drawBitmap(x, y, bmp(frameB ? Rez.Drawables.dance_b : Rez.Drawables.dance_a));
    }

    function front(dc as Dc, x as Number, y as Number) as Void {
        dc.drawBitmap(x, y, bmp(Rez.Drawables.front));
    }

    function angry(dc as Dc, x as Number, y as Number, slouchB as Boolean) as Void {
        dc.drawBitmap(x, y, bmp(slouchB ? Rez.Drawables.angry_b : Rez.Drawables.angry_a));
    }

    function sleep(dc as Dc, x as Number, y as Number, settleB as Boolean) as Void {
        dc.drawBitmap(x, y, bmp(settleB ? Rez.Drawables.sleep_b : Rez.Drawables.sleep_a));
    }

    function peekFace(dc as Dc, x as Number, y as Number, expr as Number) as Void {
        var id = Rez.Drawables.peek_open;
        if (expr == 1) { id = Rez.Drawables.peek_blink; }
        if (expr == 2) { id = Rez.Drawables.peek_mad; }
        dc.drawBitmap(x, y, bmp(id));
    }

    // drifting z accent for the sleeping pup
    function drawZ(dc as Dc, x as Number, y as Number, s as Number) as Void {
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        dc.drawLine(x, y, x + s, y);
        dc.drawLine(x + s, y, x, y + s);
        dc.drawLine(x, y + s, x + s, y + s);
    }

    // ---- comic bubble ------------------------------------------------------
    // bubble sprite is 54x46; interior center is at (+27, +17)

    function bubbleWord(dc as Dc, bx as Number, by as Number, word as String) as Void {
        dc.drawBitmap(bx, by, bmp(Rez.Drawables.bubble));
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        dc.drawText(bx + 27, by + 16, Graphics.FONT_XTINY, word,
            Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
    }

    function emoSize(id as ResourceId) as Array<Number> {
        if (id == Rez.Drawables.emo_barbell) { return [30, 16] as Array<Number>; }
        if (id == Rez.Drawables.emo_dumbbell) { return [20, 12] as Array<Number>; }
        if (id == Rez.Drawables.emo_thumb) { return [15, 14] as Array<Number>; }
        if (id == Rez.Drawables.emo_heart) { return [13, 11] as Array<Number>; }
        if (id == Rez.Drawables.emo_zzz) { return [16, 14] as Array<Number>; }
        if (id == Rez.Drawables.emo_lift_a || id == Rez.Drawables.emo_lift_b) {
            return [18, 17] as Array<Number>;
        }
        return [15, 15] as Array<Number>;   // smile / sad
    }

    function bubbleEmoji(dc as Dc, bx as Number, by as Number,
                         glyphs as Array<ResourceId>) as Void {
        dc.drawBitmap(bx, by, bmp(Rez.Drawables.bubble));
        var total = 0;
        for (var i = 0; i < glyphs.size(); i++) {
            total = total + emoSize(glyphs[i])[0];
        }
        total = total + 5 * (glyphs.size() - 1);
        var x = bx + 27 - total / 2;
        for (var i = 0; i < glyphs.size(); i++) {
            var sz = emoSize(glyphs[i]);
            dc.drawBitmap(x, by + 17 - sz[1] / 2, bmp(glyphs[i]));
            x = x + sz[0] + 5;
        }
    }
}

import Toybox.Lang;
import Toybox.Graphics;
import Toybox.Math;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.WatchUi;

// PixelPup v3 — layout per art/design_mock.py (the approved spec):
//   top-left stack: stickman+BodyBattery, gauge+battery%, date  (rail x=24)
//   dot-matrix hour at (24,64), ALWAYS zero-padded; AM/PM below its right end
//   physical bubble (144,30 r25): dot-matrix seconds (hidden in DND/transit)
//   pup + comic bubble live BELOW the hour (bubble y>=112) — no floor, no steps
// High power only: 1 Hz. Low power: 1/min redraw, frozen, no bubble/seconds.
class PixelPupView extends WatchUi.WatchFace {

    private var _fHour as WatchUi.FontResource?;
    private var _fSec as WatchUi.FontResource?;

    private var _frame as Number = 0;
    private var _isAwake as Boolean = true;
    private var _lastExitMs as Number = 0;
    private var _playStartMs as Number = 0;
    private var _playActive as Boolean = false;
    private var _stateMinute as Number = -1;

    // restless machine
    private var _beh as Number = Pet.BEH_WALK;
    private var _behTicks as Number = 6;
    private var _petX as Number = 70;
    private var _dir as Number = 1;
    private var _peekOverHour as Boolean = false;
    private var _transitX as Number = 112;

    // scenario timers (viewed seconds)
    private var _celebLeft as Number = 0;
    private var _nowShown as Number = 0;
    private var _missShown as Number = 0;
    private var _dndShown as Number = 0;

    function initialize() {
        WatchFace.initialize();
    }

    function onLayout(dc as Dc) as Void {
        _fHour = WatchUi.loadResource(Rez.Fonts.dot_hour) as WatchUi.FontResource;
        _fSec = WatchUi.loadResource(Rez.Fonts.dot_sec) as WatchUi.FontResource;
    }

    // ---- lifecycle ----------------------------------------------------------

    function onExitSleep() as Void {
        _isAwake = true;
        var now = System.getTimer();
        if (now - _lastExitMs < 3000) {
            _playStartMs = now;          // shake -> 6 s of play
            _playActive = true;
        } else if (Math.rand() % 100 < 70) {
            _beh = Pet.BEH_PEEK;         // he notices you looking
            _behTicks = 7;
            _peekOverHour = Math.rand() % 100 < 30;
        }
        _lastExitMs = now;
        _nowShown = 0;                   // per-raise bubble budgets reset
        _missShown = 0;
        _dndShown = 0;
        WatchUi.requestUpdate();
    }

    function onEnterSleep() as Void {
        _isAwake = false;
        WatchUi.requestUpdate();
    }

    // ---- update -------------------------------------------------------------

    function onUpdate(dc as Dc) as Void {
        var clock = System.getClockTime();
        if (_stateMinute != clock.min) {
            _stateMinute = clock.min;
            Beh.refresh();
            if (Beh.celebPending) {
                Beh.celebPending = false;
                _celebLeft = 45;
            }
        }
        var st = Beh.state(clock, _celebLeft > 0);

        _frame = _frame + 1;
        if (_isAwake) {
            tick(st);
        }

        if (dc has :clearClip) { dc.clearClip(); }
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_BLACK);
        dc.clear();

        var inTransit = _isAwake && st == Beh.S_CONTENT
            && _beh == Pet.BEH_TRANSIT && !_playActive;
        drawStack(dc);
        drawClock(dc, clock);
        drawSecondsBubble(dc, clock, st, inTransit);
        drawPupWorld(dc, st, inTransit);
    }
    // Deliberately NO onPartialUpdate: at rest the face redraws once per
    // minute with everything frozen — zero per-second battery cost.

    // ---- per-second world tick (awake only) ----------------------------------

    private function tick(st as Number) as Void {
        if (st == Beh.S_CELEB) {
            _celebLeft = _celebLeft - 1;
            return;
        }
        if (st != Beh.S_CONTENT) { return; }
        if (_playActive) {
            if (System.getTimer() - _playStartMs >= 6000) { _playActive = false; }
            return;
        }
        // NOW-state after its bubble budget behaves like content too
        _behTicks = _behTicks - 1;
        if (_behTicks <= 0) { pickBehavior(); }
        if (_beh == Pet.BEH_WALK) {
            _petX = _petX + 6 * _dir;
            if (_petX > 134) { _petX = 134; _dir = -1; }
            if (_petX < 36) { _petX = 36; _dir = 1; }
        } else if (_beh == Pet.BEH_TRANSIT) {
            _transitX = _transitX + 9;
        }
    }

    private function pickBehavior() as Void {
        var r = Math.rand() % 100;
        if (r < 40) {
            _beh = Pet.BEH_WALK;
            _behTicks = 5 + Math.rand() % 5;
        } else if (r < 60) {
            _beh = Pet.BEH_IDLE;
            _behTicks = 3 + Math.rand() % 3;
        } else if (r < 75) {
            _beh = Pet.BEH_HOP;
            _behTicks = 3 + Math.rand() % 2;
        } else if (r < 90) {
            _beh = Pet.BEH_PEEK;
            _behTicks = 7;
            _peekOverHour = Math.rand() % 100 < 30;
        } else {
            _beh = Pet.BEH_TRANSIT;
            _behTicks = 6;
            _transitX = 112;
        }
    }

    // ---- drawing --------------------------------------------------------------

    private function drawStack(dc as Dc) as Void {
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        // Body Battery: stick man + bare number
        dc.drawBitmap(24, 10, Pet.bmp(Rez.Drawables.icon_man));
        var bb = (Beh.bodyBattery >= 0) ? Beh.bodyBattery.toString() : "--";
        dc.drawText(48, 14, Graphics.FONT_MEDIUM, bb,
            Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER);
        // device battery: gauge with live fill + percent
        dc.fillRoundedRectangle(24, 28, 19, 11, 2);
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillRoundedRectangle(25, 29, 17, 9, 2);
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        var fill = 15 * Beh.battery / 100;
        if (fill > 0) { dc.fillRectangle(26, 30, fill, 7); }
        dc.fillRectangle(43, 31, 2, 5);
        dc.drawText(48, 33, Graphics.FONT_MEDIUM, Beh.battery.toString() + "%",
            Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER);
        // date
        var today = Gregorian.info(Time.now(), Time.FORMAT_MEDIUM);
        var dateStr = Lang.format("$1$ $2$",
            [(today.day_of_week as String).toUpper(), today.day]);
        dc.drawText(24, 52, Graphics.FONT_XTINY, dateStr,
            Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER);
    }

    private function drawClock(dc as Dc, clock as System.ClockTime) as Void {
        var is24 = System.getDeviceSettings().is24Hour;
        var hour = clock.hour;
        var ampm = "";
        if (!is24) {
            ampm = (hour >= 12) ? "PM" : "AM";
            hour = hour % 12;
            if (hour == 0) { hour = 12; }
        }
        // ALWAYS zero-padded
        var timeStr = Lang.format("$1$:$2$",
            [hour.format("%02d"), clock.min.format("%02d")]);
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        dc.drawText(24, 73, _fHour, timeStr, Graphics.TEXT_JUSTIFY_LEFT);
        if (!is24) {
            dc.drawText(152, 122, Graphics.FONT_XTINY, ampm,
                Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER);
        }
    }

    private function drawSecondsBubble(dc as Dc, clock as System.ClockTime,
                                       st as Number, inTransit as Boolean) as Void {
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(2);
        dc.drawCircle(144, 30, 25);
        dc.setPenWidth(1);
        if (_isAwake && st != Beh.S_DND && !inTransit) {
            dc.drawText(144, 30, _fSec, clock.sec.format("%02d"),
                Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER);
        }
    }

    // The pup + his comic bubble, by state.
    private function drawPupWorld(dc as Dc, st as Number, inTransit as Boolean) as Void {
        dc.setColor(Graphics.COLOR_WHITE, Graphics.COLOR_TRANSPARENT);
        var fb = _frame % 2 == 1;

        if (st == Beh.S_DND) {
            Pet.sleep(dc, 40, 140, fb);
            if (_isAwake && _dndShown < 5) {
                _dndShown = _dndShown + 1;
                Pet.bubbleEmoji(dc, 76, 118, [Rez.Drawables.emo_zzz] as Array<ResourceId>);
            }
            return;
        }
        if (st == Beh.S_NIGHT) {
            Pet.sleep(dc, 40, 140, fb);
            Pet.drawZ(dc, 60, fb ? 128 : 133, 4);
            return;
        }
        if (st == Beh.S_CELEB) {
            Pet.dance(dc, 34, 132, fb);
            if (fb) {
                Pet.bubbleEmoji(dc, 72, 112, [Rez.Drawables.emo_thumb] as Array<ResourceId>);
            } else {
                Pet.bubbleEmoji(dc, 72, 112, [Rez.Drawables.emo_barbell] as Array<ResourceId>);
            }
            return;
        }
        if (st == Beh.S_MISSED) {
            Pet.angry(dc, 36, 134, fb);
            if (_isAwake && _missShown < 6) {
                _missShown = _missShown + 1;
                Pet.bubbleEmoji(dc, 70, 114,
                    [Rez.Drawables.emo_dumbbell, Rez.Drawables.emo_sad] as Array<ResourceId>);
            }
            return;
        }
        if (st == Beh.S_NOW && _nowShown < 16) {
            _nowShown = _nowShown + 1;
            Pet.front(dc, 36, 134);
            if (_frame % 4 < 2) {
                Pet.bubbleEmoji(dc, 70, 114, [Rez.Drawables.emo_dumbbell] as Array<ResourceId>);
            } else {
                Pet.bubbleWord(dc, 70, 114, "NOW!");
            }
            return;
        }

        // CONTENT (and NOW past its nag budget)
        if (_playActive) {
            Pet.happy(dc, _petX - 18, 124, _dir, fb);
            return;
        }
        if (!_isAwake) {
            Pet.idle(dc, _petX - 18, 124, _dir, false);
            return;
        }
        if (_beh == Pet.BEH_WALK) {
            Pet.side(dc, _petX - 18, 124, _dir, fb);
        } else if (_beh == Pet.BEH_IDLE) {
            Pet.idle(dc, _petX - 18, 124, _dir, _frame % 3 == 0);
        } else if (_beh == Pet.BEH_HOP) {
            Pet.happy(dc, _petX - 18, 124, _dir, fb);
        } else if (_beh == Pet.BEH_TRANSIT) {
            dc.setClip(120, 6, 48, 48);
            Pet.side(dc, _transitX, 12, 1, fb);
            dc.clearClip();
        } else {
            drawPeek(dc);
        }
    }

    private function drawPeek(dc as Dc) as Void {
        var expr = (Beh.usualHour >= 0 && !Beh.trainedToday
            && System.getClockTime().hour >= 12) ? 2 : (_frame % 4 == 3 ? 1 : 0);
        if (_peekOverHour) {
            // head pops up over the hour digits
            dc.setClip(0, 0, 176, 64);
            Pet.side(dc, 60, 40, 1, false);
            dc.clearClip();
            return;
        }
        var y = 162;                       // rising / dropping frames
        if (_behTicks >= 2 && _behTicks <= 6) { y = 140; }
        Pet.peekFace(dc, 60, y, expr);
    }
}

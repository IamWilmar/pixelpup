import Toybox.Lang;
import Toybox.System;
import Toybox.ActivityMonitor;
import Toybox.Application;

// The pup's brain: data reads, workout detection, the learned training hour,
// and the priority state machine. Walking/steps count for NOTHING — training
// is intensity minutes only.
module Beh {

    // states, priority order (lower wins)
    const S_DND = 0;
    const S_CELEB = 1;
    const S_NOW = 2;
    const S_MISSED = 3;
    const S_NIGHT = 4;
    const S_CONTENT = 5;

    // workout = day intensity minutes rising by at least this much between
    // per-minute refreshes
    const WORKOUT_DELTA = 8;
    const HIST_MAX = 5;
    const HIST_MIN_FOR_SCHEDULE = 3;

    var intensity as Number = 0;
    var bodyBattery as Number = -1;
    var battery as Number = 0;
    var dnd as Boolean = false;
    var trainedToday as Boolean = false;
    var usualHour as Number = -1;          // -1 = not learned yet
    var celebPending as Boolean = false;   // consumed by the view

    var _lastIntensity as Number = -1;     // in-memory between refreshes
    var _dayKey as Number = -1;

    // Refresh all data. Call once per minute.
    function refresh() as Void {
        var clock = System.getClockTime();
        var info = ActivityMonitor.getInfo();
        intensity = 0;
        if ((info has :activeMinutesDay) && info.activeMinutesDay != null) {
            var am = info.activeMinutesDay;
            if (am != null && am.total != null) { intensity = am.total; }
        }

        var today = dayKey();
        if (today != _dayKey) {
            _dayKey = today;
            var storedDay = Application.Storage.getValue("day");
            if (storedDay != null && (storedDay as Number) == today) {
                var t = Application.Storage.getValue("trained");
                trainedToday = (t != null) && (t as Boolean);
            } else {
                trainedToday = false;
                Application.Storage.setValue("day", today);
                Application.Storage.setValue("trained", false);
            }
            _lastIntensity = intensity;
        }

        if (_lastIntensity >= 0 && intensity - _lastIntensity >= WORKOUT_DELTA) {
            onWorkoutDetected(clock.hour);
        }
        _lastIntensity = intensity;

        bodyBattery = readBodyBattery();
        battery = System.getSystemStats().battery.toNumber();
        var ds = System.getDeviceSettings();
        dnd = (ds has :doNotDisturb) && ds.doNotDisturb;

        usualHour = computeUsualHour();
    }

    function onWorkoutDetected(hour as Number) as Void {
        celebPending = true;
        trainedToday = true;
        Application.Storage.setValue("day", _dayKey);
        Application.Storage.setValue("trained", true);
        var hist = Application.Storage.getValue("hist");
        var arr = [] as Array<Number>;
        if (hist != null) {
            var h = hist as Array<Number>;
            for (var i = 0; i < h.size(); i++) { arr.add(h[i]); }
        }
        arr.add(hour);
        while (arr.size() > HIST_MAX) {
            var trimmed = [] as Array<Number>;
            for (var i = 1; i < arr.size(); i++) { trimmed.add(arr[i]); }
            arr = trimmed;
        }
        Application.Storage.setValue("hist", arr);
    }

    // Median of the recorded workout start hours; silent until 3 workouts.
    function computeUsualHour() as Number {
        var hist = Application.Storage.getValue("hist");
        if (hist == null) { return -1; }
        var arr = hist as Array<Number>;
        if (arr.size() < HIST_MIN_FOR_SCHEDULE) { return -1; }
        var s = [] as Array<Number>;
        for (var i = 0; i < arr.size(); i++) { s.add(arr[i]); }
        for (var i = 0; i < s.size(); i++) {          // tiny insertion sort
            var j = i;
            while (j > 0 && s[j - 1] > s[j]) {
                var tmp = s[j]; s[j] = s[j - 1]; s[j - 1] = tmp;
                j = j - 1;
            }
        }
        return s[s.size() / 2];
    }

    // Priority state. celebActive is owned by the view (viewed-seconds timer).
    function state(clock as System.ClockTime, celebActive as Boolean) as Number {
        if (dnd) { return S_DND; }
        if (celebActive) { return S_CELEB; }
        var mins = clock.hour * 60 + clock.min;
        if (usualHour >= 0 && !trainedToday) {
            var u = usualHour * 60;
            if (mins >= u - 10 && mins <= u + 45) { return S_NOW; }
            if (mins > u + 45 && clock.hour < 22) { return S_MISSED; }
        }
        if (clock.hour >= 22 || clock.hour < 7
            || (bodyBattery >= 0 && bodyBattery < 20)) {
            return S_NIGHT;
        }
        return S_CONTENT;
    }

    function dayKey() as Number {
        var now = Toybox.Time.Gregorian.info(Toybox.Time.now(), Toybox.Time.FORMAT_SHORT);
        return now.year * 1000 + now.month * 40 + now.day;
    }

    function readBodyBattery() as Number {
        if (!(Toybox has :SensorHistory)) { return -1; }
        if (!(Toybox.SensorHistory has :getBodyBatteryHistory)) { return -1; }
        var it = Toybox.SensorHistory.getBodyBatteryHistory({ :period => 1 });
        if (it == null) { return -1; }
        var sample = it.next();
        if (sample == null || sample.data == null) { return -1; }
        return (sample.data as Float).toNumber();
    }
}

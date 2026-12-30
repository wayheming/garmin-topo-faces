import Toybox.ActivityMonitor;
import Toybox.Graphics;
import Toybox.System;
import Toybox.Time;
import Toybox.WatchUi;
import Toybox.Weather;

class FaceView extends WatchUi.WatchFace {
    private const CREAM = Theme.CREAM;
    private const ACCENT = Theme.ACCENT;
    private const RUST = Theme.RUST;
    private const GAP = 7;
    private const AOD_SCALE = 1.2;
    private const WEEKS_EN = [Rez.Drawables.week_en0, Rez.Drawables.week_en1, Rez.Drawables.week_en2,
                              Rez.Drawables.week_en3, Rez.Drawables.week_en4, Rez.Drawables.week_en5, Rez.Drawables.week_en6];
    private const WEEKS_UK = [Rez.Drawables.week_uk0, Rez.Drawables.week_uk1, Rez.Drawables.week_uk2,
                              Rez.Drawables.week_uk3, Rez.Drawables.week_uk4, Rez.Drawables.week_uk5, Rez.Drawables.week_uk6];
    private const CENTER = Graphics.TEXT_JUSTIFY_CENTER | Graphics.TEXT_JUSTIFY_VCENTER;
    private const LEFT = Graphics.TEXT_JUSTIFY_LEFT | Graphics.TEXT_JUSTIFY_VCENTER;

    private var _asleep = false;
    private var _images = {};
    private var _fonts = {};
    private var _weekDay = -1;
    private var _week = null;
    private var _ukrainian = false;

    function initialize() {
        WatchFace.initialize();
        _ukrainian = System.getDeviceSettings().systemLanguage == System.LANGUAGE_UKR;
    }

    function onEnterSleep() {
        _asleep = true;
        WatchUi.requestUpdate();
    }

    function onExitSleep() {
        _asleep = false;
        WatchUi.requestUpdate();
    }

    function onUpdate(dc) {
        var clock = System.getClockTime();
        var today = Time.Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        if (_asleep && System.getDeviceSettings().requiresBurnInProtection) {
            drawAlwaysOn(dc, clock, today);
            return;
        }
        if (dc has :setAntiAlias) {
            dc.setAntiAlias(true);
        }
        var conditions = Weather.getCurrentConditions();
        // Layers: map with numerals, hands, then gauges and data, so no hand ever covers them.
        dc.drawBitmap(0, 0, image(Rez.Drawables.bg));
        drawHands(dc, clock);
        dc.drawBitmap(0, 0, image(Rez.Drawables.overlay));
        drawArcs(dc);
        drawWeek(dc, today);
        text(dc, 208, 124, font(Rez.Fonts.date), today.day.toString(), CREAM, CENTER);
        text(dc, 208, 150, font(Rez.Fonts.date), months()[today.month - 1], ACCENT, CENTER);
        drawTime(dc, clock);
        drawCircles(dc, conditions);
    }

    private function months() {
        return _ukrainian ? Labels.MONTHS_UK : Labels.MONTHS_EN;
    }

    private function image(id) {
        if (!_images.hasKey(id)) {
            _images[id] = WatchUi.loadResource(id);
        }
        return _images[id];
    }

    private function font(id) {
        if (!_fonts.hasKey(id)) {
            _fonts[id] = WatchUi.loadResource(id);
        }
        return _fonts[id];
    }

    private function text(dc, x, y, typeface, value, color, justify) {
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x, y, typeface, value, justify);
    }

    private function drawWeek(dc, today) {
        // day_of_week: 1 is Sunday; the strip starts on Monday.
        var day = (today.day_of_week + 5) % 7;
        if (day != _weekDay) {
            _weekDay = day;
            _week = WatchUi.loadResource(_ukrainian ? WEEKS_UK[day] : WEEKS_EN[day]);
        }
        dc.drawBitmap(78, 61, _week);
    }

    // Cream hours, orange minutes, centred as one string.
    private function drawTime(dc, clock) {
        var typeface = font(Rez.Fonts.time);
        var hours = hourText(clock.hour);
        var minutes = ":" + clock.min.format("%02d");
        var width = dc.getTextWidthInPixels(hours, typeface);
        var x = 208 - (width + dc.getTextWidthInPixels(minutes, typeface)) / 2;
        text(dc, x, 320, typeface, hours, CREAM, LEFT);
        text(dc, x + width, 320, typeface, minutes, ACCENT, LEFT);
    }

    private function drawArcs(dc) {
        var battery = System.getSystemStats().battery;
        var body = Readings.bodyBattery();

        // Both gauges fill from the bottom up.
        Arcs.draw(dc, 50, 102, RUST, ACCENT, battery / 100, true);
        Arcs.draw(dc, 258, 310, RUST, ACCENT, body != null ? body / 100.0 : 0, false);

        // Values sit level under the lower ends of the gauges.
        outlined(dc, 362, 262, font(Rez.Fonts.arc), battery.format("%d") + "%", CREAM, CENTER);
        outlined(dc, 54, 262, font(Rez.Fonts.arc), body != null ? body.format("%d") : "--", CREAM, CENTER);
    }

    private function drawCircles(dc, conditions) {
        var temperature = temperatureText(conditions);
        var sky = conditions != null ? weatherIcon(conditions.condition) : Rez.Drawables.w_cloud;
        circle(dc, 118, 160, sky, temperature);

        var activity = ActivityMonitor.getInfo();
        var calories = activity.calories;
        circle(dc, 298, 160, Rez.Drawables.flame, calories != null ? calories.toString() : "--");

        var steps = activity.steps;
        circle(dc, 298, 258, Rez.Drawables.run, steps != null ? steps.toString() : "--");

        var event = Sun.next(conditions, Time.now());
        var label = "--:--";
        if (event != null) {
            var at = Time.Gregorian.info(event[1], Time.FORMAT_SHORT);
            label = hourText(at.hour) + ":" + at.min.format("%02d");
        }
        circle(dc, 118, 258, event != null && event[0] ? Rez.Drawables.sunrise : Rez.Drawables.sunset,
               label);
    }

    private function temperatureText(conditions) {
        if (conditions == null || conditions.temperature == null) {
            return "--";
        }
        var degrees = conditions.temperature;
        if (System.getDeviceSettings().temperatureUnits == System.UNIT_STATUTE) {
            degrees = degrees * 9 / 5 + 32;
        }
        return degrees.format("%d") + "°";
    }

    // Icon above, value below, on a disc baked into the overlay.
    private function circle(dc, x, y, id, value) {
        var picture = image(id);
        if (picture has :get) {
            picture = picture.get();
        }
        dc.drawBitmap(x - picture.getWidth() / 2, y - 14 - picture.getHeight() / 2, picture);
        text(dc, x, y + 13, font(Rez.Fonts.ring), value, CREAM, CENTER);
    }

    private function weatherIcon(condition) {
        switch (condition) {
            case Weather.CONDITION_CLEAR:
            case Weather.CONDITION_MOSTLY_CLEAR:
            case Weather.CONDITION_FAIR:
                return Rez.Drawables.w_clear;
            case Weather.CONDITION_PARTLY_CLOUDY:
            case Weather.CONDITION_PARTLY_CLEAR:
                return Rez.Drawables.w_partly;
            case Weather.CONDITION_RAIN:
            case Weather.CONDITION_LIGHT_RAIN:
            case Weather.CONDITION_HEAVY_RAIN:
            case Weather.CONDITION_SHOWERS:
            case Weather.CONDITION_LIGHT_SHOWERS:
            case Weather.CONDITION_HEAVY_SHOWERS:
            case Weather.CONDITION_DRIZZLE:
                return Rez.Drawables.w_rain;
            case Weather.CONDITION_SNOW:
            case Weather.CONDITION_LIGHT_SNOW:
            case Weather.CONDITION_HEAVY_SNOW:
                return Rez.Drawables.w_snow;
            case Weather.CONDITION_THUNDERSTORMS:
            case Weather.CONDITION_SCATTERED_THUNDERSTORMS:
                return Rez.Drawables.w_storm;
        }
        return Rez.Drawables.w_cloud;
    }

    private function hourText(hour) {
        if (!System.getDeviceSettings().is24Hour) {
            hour = (hour + 11) % 12 + 1;
        }
        return hour.format("%02d");
    }

    private function drawHands(dc, clock) {
        Hands.hand(dc, (clock.hour % 12) * 30 + clock.min * 0.5, 170, 22);
        Hands.hand(dc, clock.min * 6, 204, 14);
        if (!_asleep) {
            Hands.second(dc, clock.sec * 6);
        }
        Hands.hub(dc);
    }

    // Text with a black rim, so it stands out over the hands.
    private function outlined(dc, x, y, typeface, value, color, justify) {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        for (var dx = -3; dx <= 3; dx += 3) {
            for (var dy = -3; dy <= 3; dy += 3) {
                dc.drawText(x + dx, y + dy, typeface, value, justify);
            }
        }
        text(dc, x, y, typeface, value, color, justify);
    }

    private function drawDimWeather(dc, x, y) {
        var conditions = Weather.getCurrentConditions();
        var picture = image(conditions != null ? weatherIcon(conditions.condition) : Rez.Drawables.w_cloud);
        if (picture has :get) {
            picture = picture.get();
        }
        var value = temperatureText(conditions);
        var typeface = font(Rez.Fonts.aod_small);
        var width = picture.getWidth() * AOD_SCALE;
        var left = x - (width + GAP + dc.getTextWidthInPixels(value, typeface)) / 2;
        var transform = new Graphics.AffineTransform();
        transform.scale(AOD_SCALE, AOD_SCALE);
        // the tint halves the icon's brightness to match the dim digits
        dc.drawBitmap2(left, y - picture.getHeight() * AOD_SCALE / 2, picture,
                       {:transform => transform, :tintColor => 0x808080, :filterMode => Graphics.FILTER_MODE_BILINEAR});
        text(dc, left + width + GAP, y, typeface, value, Theme.AOD_TIME, LEFT);
    }

    // AMOLED always-on: thin dim digits that drift every minute against burn-in.
    private function drawAlwaysOn(dc, clock, today) {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        var dx = (clock.min % 5 - 2) * 8;
        var dy = (clock.min / 5 % 5 - 2) * 8;
        text(dc, 208 + dx, 208 + dy, font(Rez.Fonts.aod),
             hourText(clock.hour) + ":" + clock.min.format("%02d"), Theme.AOD_TIME, CENTER);
        text(dc, 208 + dx, 280 + dy, font(Rez.Fonts.aod_small),
             (_ukrainian ? Labels.DAYS_UK : Labels.DAYS_EN)[today.day_of_week - 1] + " " + today.day + " " + months()[today.month - 1], Theme.AOD_DATE, CENTER);
        drawDimWeather(dc, 208 + dx, 136 + dy);
    }
}

import Toybox.Activity;
import Toybox.Application;
import Toybox.Lang;
import Toybox.Position;
import Toybox.Time;
import Toybox.Weather;

// Next sun event: sunset during the day, sunrise after it.
module Sun {
    // The last known position is stored, so the field survives losing weather or GPS.
    function location(conditions) {
        var position = conditions != null ? conditions.observationLocationPosition : null;
        if (position == null) {
            var activity = Activity.getActivityInfo();
            position = activity != null ? activity.currentLocation : null;
        }
        if (position != null) {
            Application.Storage.setValue("position", position.toDegrees());
            return position;
        }
        var saved = Application.Storage.getValue("position") as Array?;
        return saved == null ? null : new Position.Location(
            {:latitude => saved[0], :longitude => saved[1], :format => :degrees});
    }

    // Returns [isSunrise, moment], or null when the position is unknown.
    function next(conditions, now) {
        var here = location(conditions);
        if (here == null) {
            return null;
        }
        var rise = Weather.getSunrise(here, now);
        if (rise != null && now.lessThan(rise)) {
            return [true, rise];
        }
        var set = Weather.getSunset(here, now);
        if (set != null && now.lessThan(set)) {
            return [false, set];
        }
        rise = Weather.getSunrise(here, now.add(new Time.Duration(Time.Gregorian.SECONDS_PER_DAY)));
        return rise == null ? null : [true, rise];
    }
}

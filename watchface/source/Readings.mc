import Toybox.SensorHistory;

module Readings {
    function bodyBattery() {
        if (!(Toybox has :SensorHistory) || !(SensorHistory has :getBodyBatteryHistory)) {
            return null;
        }
        return newest(SensorHistory.getBodyBatteryHistory({:period => 1}));
    }

    // History iterators return the newest sample first by default.
    function newest(history) {
        var sample = history.next();
        return sample == null ? null : sample.data;
    }
}

#!/bin/sh
# Screenshot with realistic sample data: patches a throwaway copy of the project, writes bin/demo-<theme>.png.
here=$(cd "$(dirname "$0")/.." && pwd)
copy=$(mktemp -d)/wf
cp -R "$here" "$copy"
python3 - "$copy/source/FaceView.mc" <<'PY'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
s = p.read_text()
for old, new in (
    ("var clock = System.getClockTime();", "var clock = System.getClockTime(); clock.hour = 10; clock.min = 9; clock.sec = 36;"),
    ("var battery = System.getSystemStats().battery;", "var battery = 48.0;"),
    ("var body = Readings.bodyBattery();", "var body = 62;"),
    ("var calories = activity.calories;", "var calories = 1356;"),
    ("var steps = activity.steps;", "var steps = 2897;"),
    ("sky, temperature);", 'Rez.Drawables.w_cloud, "6°");'),
    ("event != null && event[0] ? Rez.Drawables.sunrise : Rez.Drawables.sunset,\n               label);", 'Rez.Drawables.sunset, "15:45");'),
):
    assert old in s, old
    s = s.replace(old, new)
p.write_text(s)
PY
"$copy/tools/shot.sh" && cp "$copy/bin/sim.png" "$here/bin/demo-${THEME:-gold}.png"

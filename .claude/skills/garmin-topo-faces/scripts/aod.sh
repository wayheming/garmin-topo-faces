#!/bin/sh
# Screenshot of the always-on screen. Usage: THEME=gold aod.sh <path to watchface/>
# Patches a throwaway copy (forces the sleep branch) and writes <watchface>/bin/aod-<theme>.png.
here=$(cd "${1:?path to watchface/}" && pwd)
copy=$(mktemp -d)/wf
cp -R "$here" "$copy"
python3 - "$copy/source/FaceView.mc" <<'PY'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
s = p.read_text()
for old, new in (
    ("if (_asleep && System.getDeviceSettings().requiresBurnInProtection) {", "if (clock has :hour) {"),
    # minute 12 is the middle of the anti burn-in drift, so the picture shows the true centre
    ("var clock = System.getClockTime();", "var clock = System.getClockTime(); clock.hour = 10; clock.min = 12;"),
    ("var value = temperatureText(conditions);", 'var value = "6°";'),
):
    assert old in s, old
    s = s.replace(old, new)
p.write_text(s)
PY
rm -f "$copy/bin/sim.png"
"$copy/tools/shot.sh" && cp "$copy/bin/sim.png" "$here/bin/aod-${THEME:-gold}.png" || { echo "capture failed: run again" >&2; exit 1; }

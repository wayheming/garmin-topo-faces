#!/bin/sh
# Build, restart the simulator (it hangs on a dialog when reloading) and capture its window to bin/sim.png.
cd "$(dirname "$0")/.." && ./build.sh || exit 1
for jdk in /opt/homebrew/opt/openjdk@17 /usr/local/opt/openjdk@17; do
    [ -x "$jdk/bin/java" ] && PATH="$jdk/bin:$PATH"
done
export PATH
pkill -f MonkeyDoDeux; pkill -f "ConnectIQ.app/Contents/MacOS/simulator"; sleep 3
open -a ConnectIQ; sleep 7
nohup monkeydo bin/face.prg "${DEVICE:-epix2}" > bin/sim.log 2>&1 &
sleep 16
id=$(swift tools/window.swift | awk '/Simulator/ && $(NF-1) > 560 {print $1; exit}')
screencapture -x -o -l "$id" bin/sim.png && cat bin/sim.log

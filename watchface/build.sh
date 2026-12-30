#!/bin/sh
# ./build.sh       build bin/gold.prg for the watch (THEME=red for the red one)
# ./build.sh sim   build and run in the simulator
set -e
cd "$(dirname "$0")"
export PATH="/opt/homebrew/opt/openjdk@17/bin:$PATH"
theme="${THEME:-gold}"
jungle=monkey.jungle
[ "$theme" = red ] && jungle=red.jungle
monkeyc -f "$jungle" -d "${DEVICE:-epix2}" -o bin/face.prg -y "$HOME/.garmin/developer_key.der" -w
cp bin/face.prg "bin/$theme.prg"
if [ "$1" = sim ]; then
    open -a ConnectIQ
    sleep 5
    monkeydo bin/face.prg "${DEVICE:-epix2}"
fi

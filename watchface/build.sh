#!/bin/sh
# ./build.sh       build bin/gold.prg for the watch (THEME=<name> for another theme, DEVICE=<id> for another watch)
# ./build.sh sim   build and run in the simulator
set -e
cd "$(dirname "$0")"
for jdk in /opt/homebrew/opt/openjdk@17 /usr/local/opt/openjdk@17; do
    [ -x "$jdk/bin/java" ] && PATH="$jdk/bin:$PATH"
done
export PATH
theme="${THEME:-gold}"
jungle="$theme.jungle"
[ "$theme" = gold ] && jungle=monkey.jungle   # the name the VS Code extension expects
[ -f "$jungle" ] || { echo "no theme '$theme': add it to tools/assets.py and run it" >&2; exit 1; }
monkeyc -f "$jungle" -d "${DEVICE:-epix2}" -o bin/face.prg -y "$HOME/.garmin/developer_key.der" -w
cp bin/face.prg "bin/$theme.prg"
if [ "$1" = sim ]; then
    open -a ConnectIQ
    sleep 5
    monkeydo bin/face.prg "${DEVICE:-epix2}"
fi

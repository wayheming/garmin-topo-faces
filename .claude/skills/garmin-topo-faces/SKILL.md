---
name: garmin-topo-faces
description: Create, change, build and sideload custom Garmin watch faces (Connect IQ, Monkey C), in particular the Ultra Gold / Ultra Red topo-map faces in the garmin-topo-faces repo. Use it for anything about a watch face, dial, watch hands, always-on mode, a new color theme, the Connect IQ simulator, .prg files, or how to put something on a Garmin watch, even if the repo is not named.
---

# Garmin topo faces

Verified on macOS (arm64), Connect IQ SDK 9.3.1, epix Gen 2. Paths are relative to the repo root (`github.com/wayheming/garmin-topo-faces`, public). Commit and push only when asked.

Answer the user in their own language; keep everything written to the repo in English.

## Tools (fresh Mac)

```sh
brew install openjdk@17
brew install --cask connectiq connectiq-sdk-manager openmtp visual-studio-code
pip install -r requirements.txt        # only for regenerating bitmaps; also needs Google Chrome
mkdir -p ~/.garmin && openssl genrsa 4096 | openssl pkcs8 -topk8 -inform PEM -outform DER -nocrypt -out ~/.garmin/developer_key.der
```

- Device profiles download only through **SdkManager** after a Garmin account sign-in, which the user does. Without a profile the compiler says `Invalid device id`.
- Never regenerate an existing developer key (installed faces are signed with it) and never commit it.
- Default device `epix2`; other round 416×416 watches are listed in the README and manifests (`DEVICE=<id>`).

## Layout

| Path | Contents |
|---|---|
| `watchface/tools/assets.py` | **single source** of colors (`THEMES`), labels (`LABELS`), terrain, background, icons, BMFont fonts |
| `watchface/tools/drawing.py` | SVG helpers used by `assets.py` |
| `watchface/source/` | `FaceView.mc` (layout), `Hands.mc`, `Arcs.mc`, `Sun.mc`, `Readings.mc`, generated `Labels.mc` |
| `watchface/themes/<theme>/` | generated, do not edit (`Theme.mc`, drawables, app name) |
| `monkey.jungle` / `red.jungle` | gold / red; separate `manifest*.xml` with different app ids |

A new theme is just a `THEMES` entry: `assets.py` creates `<theme>.jungle` and `manifest-<theme>.xml`, then `THEME=<theme> ./build.sh`.

## Work loop

```sh
cd watchface
python3 tools/assets.py                 # after changing colors, map, fonts, labels or circle positions
./build.sh                              # bin/gold.prg
THEME=red ./build.sh                    # bin/red.prg
THEME=gold tools/demo.sh                # bin/demo-gold.png with sample data
THEME=gold ../.claude/skills/garmin-topo-faces/scripts/aod.sh .     # bin/aod-gold.png, always-on
```

- After **every** change show the simulator screenshot and look at it yourself: overlaps, clipping and unreadable glyphs only show there.
- Check the screenshot's timestamp: a failed capture leaves the old file. Just rerun.
- `demo.sh` and `aod.sh` patch a copy of the project by matching exact lines of `FaceView.mc`. Update them after a refactor.
- The simulator hangs on a `version.txt` dialog when reloading, so `shot.sh` restarts it. Capture only the simulator window (`screencapture -l <id>`), never the whole screen.
- Do not edit files while `pgrep -f tools/shot.sh` finds something: the project is being copied.
- Before a big change copy `source/ tools/ resources/` aside: people often want an earlier version back.

## Design preferences of the original author

Use these as defaults; the user's own wishes win.

- Show references and a few mockups first, then change one thing at a time. "Same data, new colors" is not enough: rich detail, but clean.
- Samsung Ultra / fēnix feel: topo map, numerals 1–12, side gauges, data in circles.
- Digital time is required next to the analog hands.
- Layers: map and numerals, hands, then side gauges and data.
- All icons and gauges in the theme's one accent color.
- No round caps on gauges or hands, no borders around circles.
- Gauge values horizontal, same font.
- No minute tick ring of its own: the watch glass already has one.
- Sparse terrain lines, map over the full screen.
- Do not copy other brands' dials, logos or names: style only.

## Pitfalls

- Nothing persists between frames: `onUpdate` redraws everything. Bake static art into PNGs (`bg`, `overlay`) with `packingFormat="png"`.
- Circle positions exist twice: `CIRCLES` in `assets.py` and the `circle()` calls in `FaceView.mc`.
- BMFonts are built so `VCENTER` centres the capitals. The glyph set is explicit: new text needs its letters in `fonts()`, or they vanish.
- Michroma has no Cyrillic. Tektur's `%` reads like "/.", so that glyph comes from Roboto Condensed.
- A black rim around black text turns it into a blob (the today pill).
- Body Battery only from `SensorHistory.getBodyBatteryHistory`. `Weather.getSunrise/getSunset(location, moment)`; without a location show `--:--`.
- `drawArc` with equal integer start and end draws a full circle: keep segments ≥ 3°.
- Always-on (AMOLED): at most 10% of pixels (now about 6%), dim colors, a per-minute drift against burn-in.
- Known waste: `Sun.next` runs and the position is written to `Storage` every second in active mode.

## Sideloading

**Where:** the `.prg` goes to `GARMIN/APPS` on the watch (not `DATA` or another subfolder). These are watch faces even though the folder is called APPS.

1. Connect the watch by cable and open **OpenMTP**.
2. Right pane: `GARMIN` → `APPS`. Left pane: the folder with the `.prg` files.
3. Drag them onto an empty spot of the right pane. The same app id replaces the old version.
4. Unplug. On the watch face hold **UP/MENU** → **Watch Face** → pick it → **Apply**.

After installing, the `.prg` disappears from `APPS` and data files remain in `APPS/DATA` (`gold.DAT`, `red.IDX`…). That is normal.

If the watch is not seen: replug and press refresh; close apps that read USB. `libmtp` (`mtp-*`) could not open a session on macOS here (the system `ptpcamerad` gets in the way), so do not spend time on it. Do not stop other processes without permission.

If asked to copy the files yourself: OpenMTP can be driven with `orca computer` (app `io.ganeshrvel.openmtp`). Copy one file at a time (click → `Cmd+C` → click the `Apps` breadcrumb on the right → `Cmd+V`) and verify with a screenshot each time that the right pane is active and shows `Apps`: a paste easily lands in the other pane or a subfolder. Background drag does not work in Electron, so use the clipboard.

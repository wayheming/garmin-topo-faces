# garmin-topo-faces

A Garmin watch face with a topographic map, analog hands and digital time. Take it, change the colors and build your own.

| Ultra Gold | Ultra Red |
|---|---|
| ![Ultra Gold](docs/gold.png) | ![Ultra Red](docs/red.png) |
| ![Always-on](docs/gold-aod.png) | ![Always-on](docs/red-aod.png) |

The screenshots show sample data.

**Shows:** time (hands and digits), weekday and date, weather, calories, steps, sunset (then sunrise after dark), battery, Body Battery. Has an always-on mode.

Labels are English, and switch to Ukrainian on watches set to Ukrainian.

## Will it fit my watch

Any round 416×416 AMOLED:

| Watch | `DEVICE` |
|---|---|
| epix (Gen 2), quatix 7 Sapphire | `epix2` |
| epix Pro (Gen 2) 47 mm, quatix 7 Pro | `epix2pro47mm` |
| fēnix 8 43 mm | `fenix843mm` |
| fēnix 9 43 mm | `fenix943mm` |
| fēnix 9 Pro 43 mm | `fenix9pro43mm` |
| fēnix E | `fenixe` |
| Forerunner 265 | `fr265` |
| Venu 2, Venu 2 Plus | `venu2`, `venu2plus` |
| Instinct 3 AMOLED 50 mm | `instinct3amoled50mm` |
| Approach S72 43 mm | `approachs7243mm` |
| D2 Air X10, D2 Mach 1 | `d2airx10`, `d2mach1` |

The project compiles for all of them. The look has been checked in the simulator on `epix2`. Other resolutions need a new layout: coordinates are written for 416×416.

## Build it in five steps (macOS)

1. Tools:

   ```sh
   brew install openjdk@17
   brew install --cask connectiq connectiq-sdk-manager openmtp
   ```

2. Open **SdkManager**, sign in with a free Garmin account and download your watch on the **Devices** tab.

3. Create your own developer key (once; keep it safe):

   ```sh
   mkdir -p ~/.garmin
   openssl genrsa 4096 | openssl pkcs8 -topk8 -inform PEM -outform DER -nocrypt -out ~/.garmin/developer_key.der
   ```

4. Build (the default device is `epix2`):

   ```sh
   git clone https://github.com/wayheming/garmin-topo-faces.git
   cd garmin-topo-faces/watchface
   DEVICE=fr265 ./build.sh             # bin/gold.prg
   DEVICE=fr265 THEME=red ./build.sh   # bin/red.prg
   ```

   `./build.sh sim` runs it in the simulator.

5. Install: connect the watch over USB, copy the `.prg` to `GARMIN/APPS` with **OpenMTP**, unplug. On the watch pick it under **Watch Face** (on epix: hold **UP/MENU**).

On Linux and Windows: install Java 17 and the Connect IQ SDK, put `monkeyc` on your `PATH` and run `build.sh` or `monkeyc` directly. Not tested. The screenshot scripts (`tools/shot.sh`, `demo.sh`) are macOS only.

## Make your own theme

Needs Google Chrome and Pillow (`pip install -r requirements.txt`). If Chrome lives somewhere unusual, set `CHROME=/path/to/chrome`.

1. In `watchface/tools/assets.py` copy an entry in `THEMES`, name it, say `blue`, and change the colors:

   | Key | Colors |
   |---|---|
   | `name` | name shown on the watch |
   | `accent` | icons, gauges, hands, minutes |
   | `ivory` | data digits |
   | `bright` | numerals 1–12 |
   | `map`, `base` | contour lines and background |
   | `track`, `rust` | empty part of the gauges, start of the gradient |
   | `second`, `slot` | second hand, slot in the hands |
   | `aod_time`, `aod_date` | always-on |

2. Generate and build:

   ```sh
   python3 tools/assets.py
   THEME=blue ./build.sh
   ```

   `blue.jungle` and `manifest-blue.xml` with a new app id are created for you.

## Change more

- **Terrain:** `terrain()` in `tools/assets.py`.
- **Layout:** `source/FaceView.mc`. Circle positions are also in `CIRCLES` in `tools/assets.py`; change both.
- **Another language:** `LABELS` in `tools/assets.py`, then the language check in `FaceView.mc`.

## Good to know

- Sunrise and sunset appear once the watch has a location; until then you see `--:--`.
- Before publishing to the Connect IQ Store, replace the `id` in `manifest*.xml` with your own.
- `.claude/skills/garmin-topo-faces/` is a Claude Code skill with notes on how the project works. [PROMPT.md](PROMPT.md) is a ready prompt to start with.

## License

Code and graphics: [MIT](LICENSE). The Tektur, Michroma and Roboto Condensed fonts are under the SIL Open Font License; see `watchface/tools/fonts/`.

Not affiliated with Garmin. Garmin, epix, fēnix and Connect IQ are trademarks of Garmin.

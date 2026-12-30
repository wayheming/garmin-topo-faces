# garmin-topo-faces

Вочфейс для Garmin із топографічною картою, аналоговими стрілками та цифровим часом. Бери, міняй кольори під себе й збирай свій.

| Ultra Gold | Ultra Red |
|---|---|
| ![Ultra Gold](docs/gold.png) | ![Ultra Red](docs/red.png) |
| ![Always-on](docs/gold-aod.png) | ![Always-on](docs/red-aod.png) |

На скриншотах приклади даних.

**Показує:** час (стрілки й цифри), день тижня й дату, погоду, калорії, кроки, захід сонця (після заходу схід), батарею, Body Battery. Є режим always-on.

## Чи підійде мій годинник

Круглий AMOLED 416×416:

| Годинник | `DEVICE` |
|---|---|
| epix (Gen 2), quatix 7 Sapphire | `epix2` |
| epix Pro (Gen 2) 47 мм, quatix 7 Pro | `epix2pro47mm` |
| fēnix 8 43 мм | `fenix843mm` |
| fēnix 9 43 мм | `fenix943mm` |
| fēnix 9 Pro 43 мм | `fenix9pro43mm` |
| fēnix E | `fenixe` |
| Forerunner 265 | `fr265` |
| Venu 2, Venu 2 Plus | `venu2`, `venu2plus` |
| Instinct 3 AMOLED 50 мм | `instinct3amoled50mm` |
| Approach S72 43 мм | `approachs7243mm` |
| D2 Air X10, D2 Mach 1 | `d2airx10`, `d2mach1` |

Під усі ці пристрої проєкт компілюється. Вигляд перевірено в симуляторі на `epix2`. Інші роздільності потребують переверстки: координати задані під 416×416.

## Зібрати за 5 кроків (macOS)

1. Інструменти:

   ```sh
   brew install openjdk@17
   brew install --cask connectiq connectiq-sdk-manager openmtp
   ```

2. Відкрий **SdkManager**, увійди у свій безкоштовний акаунт Garmin і на вкладці **Devices** завантаж свій годинник.

3. Створи власний ключ розробника (один раз, зберігай його):

   ```sh
   mkdir -p ~/.garmin
   openssl genrsa 4096 | openssl pkcs8 -topk8 -inform PEM -outform DER -nocrypt -out ~/.garmin/developer_key.der
   ```

4. Збери:

   ```sh
   git clone https://github.com/wayheming/garmin-topo-faces.git
   cd garmin-topo-faces/watchface
   DEVICE=fr265 ./build.sh             # bin/gold.prg
   DEVICE=fr265 THEME=red ./build.sh   # bin/red.prg
   ```

   `./build.sh sim` запускає в симуляторі.

5. Залий: підключи годинник по USB, в **OpenMTP** скопіюй `.prg` у `GARMIN/APPS`, відключи кабель. На годиннику вибери вочфейс через **Watch Face** (на epix: затисни **UP/MENU**).

На Linux і Windows: постав Java 17 та Connect IQ SDK, додай `monkeyc` у `PATH` і запускай `monkeyc` або `build.sh`. Не перевірено. Скрипти скриншотів (`tools/shot.sh`, `demo.sh`) працюють лише на macOS.

## Зроби свою тему

Потрібні Google Chrome і Pillow (`pip install -r requirements.txt`). Якщо Chrome в нестандартному місці, задай `CHROME=/шлях/до/chrome`.

1. У `watchface/tools/assets.py` скопіюй запис у `THEMES`, назви його, наприклад, `blue` і зміни кольори:

   | Ключ | Що фарбує |
   |---|---|
   | `name` | назва на годиннику |
   | `accent` | значки, дуги, стрілки, хвилини |
   | `ivory` | цифри даних |
   | `bright` | цифри 1–12 |
   | `map`, `base` | лінії карти та фон |
   | `track`, `rust` | порожня частина дуг і початок градієнта |
   | `second`, `slot` | секундна стрілка та прорізка стрілок |
   | `aod_time`, `aod_date` | always-on |

2. Згенеруй і збери:

   ```sh
   python3 tools/assets.py
   THEME=blue ./build.sh
   ```

   `blue.jungle` і `manifest-blue.xml` з новим app id створяться самі.

Рельєф задає функція `terrain()` там само. Компонування: `watchface/source/FaceView.mc`; позиції кіл треба міняти і там, і в `CIRCLES` у `assets.py`.

## Варто знати

- Підписи днів і місяців **українські**. Для іншої мови зміни `DAYS` і `MONTHS` у `FaceView.mc`, `DAYS` в `assets.py`, набір літер у `fonts()` та написи в `week()` (`design/hybrid.py`).
- Схід і захід сонця з'являться, коли годинник отримає геопозицію; до того `--:--`.
- Якщо публікуєш у Connect IQ Store, заміни `id` у `manifest*.xml` на свої.
- У `.claude/skills/garmin-topo-faces/` є скіл для Claude Code з нотатками, як проєкт зроблений.

## Ліцензія

Код і графіка: [MIT](LICENSE). Шрифти Tektur, Michroma та Roboto Condensed поширюються за SIL Open Font License, тексти в `design/licenses/`.

Проєкт не пов'язаний із Garmin. Garmin, epix, fēnix та Connect IQ є торговими марками Garmin.

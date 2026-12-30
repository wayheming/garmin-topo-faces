# garmin-topo-faces

Вочфейси для Garmin epix (Gen 2) і epix Pro 47 мм: топографічна карта, аналогові стрілки та цифровий час.

| Ultra Gold | Ultra Red |
|---|---|
| ![Ultra Gold](docs/gold.png) | ![Ultra Red](docs/red.png) |
| ![Always-on](docs/gold-aod.png) | ![Always-on](docs/red-aod.png) |

На скриншотах приклади даних.

## Що показує

- аналогові стрілки та цифровий час;
- день тижня й дата;
- погода, калорії, кроки;
- захід сонця, а після заходу схід;
- батарея та Body Battery бічними дугами;
- always-on: час, дата й погода.

## Збірка

Потрібні Java 17, Garmin Connect IQ SDK і профіль пристрою (завантажується в SDK Manager).

Створи власний ключ розробника один раз:

```sh
mkdir -p ~/.garmin
openssl genrsa 4096 | openssl pkcs8 -topk8 -inform PEM -outform DER -nocrypt -out ~/.garmin/developer_key.der
```

```sh
cd watchface
./build.sh              # bin/gold.prg
THEME=red ./build.sh    # bin/red.prg
./build.sh sim          # збірка й запуск у симуляторі
```

`build.sh` очікує `openjdk@17` з Homebrew.

## Встановлення

Скопіюй `.prg` у `GARMIN/APPS` на годиннику по USB (на macOS через [OpenMTP](https://openmtp.ganeshrvel.com)). Далі на годиннику: **UP/MENU** → **Watch Face**.

## Зміна дизайну

Кольори тем і рельєф карти задані у `watchface/tools/assets.py`. Після змін перегенеруй картинки та шрифти (потрібні Google Chrome і Pillow):

```sh
python3 watchface/tools/assets.py
```

## Скіл для Claude Code

У `.claude/skills/garmin-topo-faces/` описано, як цей проєкт зібраний, як його міняти й заливати на годинник.

## Подяки

Шрифти Tektur, Michroma та Roboto Condensed поширюються за SIL Open Font License, тексти ліцензій у `design/licenses/`.

Проєкт не пов'язаний із Garmin. Garmin, epix і Connect IQ є торговими марками Garmin.

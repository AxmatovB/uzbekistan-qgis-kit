# Uzbekistan QGIS Kit — актуальные границы, улицы, водные объекты, деревья и население Узбекистана для QGIS

![QGIS](https://img.shields.io/badge/QGIS-3.28%2B-589632?logo=qgis&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Код](https://img.shields.io/badge/код-MIT-blue)
![Данные](https://img.shields.io/badge/данные-разные%20лицензии-orange)

**211 актуальных границ районов и городов** Узбекистана (собраны с Яндекс Карт), поверх них —
**свежие дороги, улицы, реки, каналы, озёра, деревья, леса и парки из OpenStreetMap**
и **плотность населения Kontur** — всё в одном проекте QGIS с готовыми стилями.

Откройте `uzbekistan.qgz` в QGIS — карта сразу отображается в оформленном виде.

![Общий вид](docs/rasmlar/umumiy-korinish.png)

---

## Содержание

1. [Зачем нужен этот проект](#1-зачем-нужен-этот-проект)
2. [Что внутри](#2-что-внутри)
3. [Быстрый старт](#3-быстрый-старт)
4. [Общая схема](#4-общая-схема)
5. [Как границы были загружены с Яндекса (расширение Chrome)](#5-как-границы-были-загружены-с-яндекса-расширение-chrome)
6. [Как очищены данные](#6-как-очищены-данные)
7. [Слои из открытых источников](#7-слои-из-открытых-источников)
8. [Слои и поля](#8-слои-и-поля)
9. [Как работают стили QGIS](#9-как-работают-стили-qgis)
10. [Правовая информация и лицензии](#10-правовая-информация-и-лицензии)
11. [Публикация на GitHub](#11-публикация-на-github)
12. [Частые вопросы](#12-частые-вопросы)
13. [English summary](#13-english-summary)

---

## 1. Зачем нужен этот проект

В последние годы административное деление Узбекистана несколько раз менялось: появились новые
районы, сдвинулись некоторые границы (например, **Янгихаётский** и **Янги-Ташкентский** районы
Ташкента). Автор проекта не нашёл в открытых источниках полного и актуального набора границ
районов, поэтому границы были собраны с **Яндекс Карт** с помощью специального расширения Chrome.

Цель — облегчить работу студентов, разработчиков и специалистов, работающих с ГИС:

- не нужно рисовать границы вручную или исправлять устаревшие файлы;
- улицы, водные объекты, деревья и население добавляются одной командой в самом свежем виде;
- в QGIS всё открывается с готовыми цветами, подписями и настройками масштаба;
- для каждого слоя указаны источник, дата и лицензия.

> Для сравнения проект добавляет и официальные административные границы из OSM отдельным слоем
> (`osm_chegaralar`, по умолчанию выключен) — разницу можно увидеть самостоятельно.

> Названия слоёв, полей и команд в коде оставлены на узбекском языке (латиница); в этом документе
> рядом дан их перевод.

---

## 2. Что внутри

```
uzb-qgis-repo/
├── uzbekistan.qgz                 ← проект QGIS (открывать его)
├── data/
│   ├── uzbekistan_yandex.gpkg     ← очищенные границы и улицы Яндекса (стили внутри)
│   ├── geojson/                   ← копии в GeoJSON для просмотра на GitHub
│   └── yandex_eksport/            ← исходные файлы, выданные расширением
├── build/                         ← создают скрипты: OSM и население (не попадает в Git)
├── extension/yandex-kochalar-v2/  ← расширение Chrome, которым собраны данные
├── qgis/styles/*.qml              ← стиль каждого слоя
├── scripts/
│   ├── uzqgis.py                  ← основная программа (команды yandex, osm, aholi, qgis)
│   ├── qgis_loyiha.py             ← создаёт стили и проект .qgz
│   └── osmconf.ini                ← настройка выбора тегов OSM
├── docs/rasmlar/                  ← изображения для README
├── requirements.txt
├── requirements-optional.txt
├── LICENSE                        ← MIT (только для кода)
└── DATA-LICENSE.md                ← лицензия каждого источника данных
```

### Слои, готовые в репозитории (`data/uzbekistan_yandex.gpkg`)

| Слой | Объектов | Источник | Пояснение |
|---|---:|---|---|
| `tumanlar` (районы) | 210 | Яндекс Карты | 179 районов + 31 город областного подчинения |
| `viloyatlar` (области) | 14 | Производный | Объединение районов; для Ташкента — собственный полигон Яндекса |
| `respublika` (республика) | 1 | Производный | Объединение всех границ, внутренние щели закрыты |
| `kochalar_yandex` (улицы Яндекса) | 62 | Яндекс Карты | **Частично**: только улицы, найденные поиском |

### Слои, которые создают скрипты (`build/`)

| Файл / слой | Источник | Лицензия |
|---|---|---|
| `uzbekistan_osm.gpkg` → `osm_yollar` (дороги) | OpenStreetMap (Geofabrik) | ODbL 1.0 |
| `osm_suv_chiziqlar` (реки, каналы, ручьи, коллекторы, арыки) | OpenStreetMap | ODbL 1.0 |
| `osm_suv_havzalar` (озёра, водохранилища, пруды, болота) | OpenStreetMap | ODbL 1.0 |
| `osm_daraxtlar` (деревья), `osm_daraxt_qatorlari` (ряды деревьев) | OpenStreetMap | ODbL 1.0 |
| `osm_yashil_hududlar` (леса, парки, сады, виноградники, кустарники) | OpenStreetMap | ODbL 1.0 |
| `osm_aholi_punktlari` (города, посёлки, сёла, аулы) | OpenStreetMap | ODbL 1.0 |
| `osm_chegaralar` (admin_level 2, 4, 6 — для сравнения) | OpenStreetMap | ODbL 1.0 |
| `uzbekistan_aholi.gpkg` → `aholi_kontur_h3` (население в шестиугольниках) | Kontur Population (HDX) | CC BY 4.0 |
| `tumanlar_aholi`, `viloyatlar_aholi` (население по районам и областям) | Kontur + границы Яндекса | CC BY 4.0 + условия Яндекса |

Почему данных OSM нет в самом репозитории: дороги и водные объекты всей страны могут занимать
несколько сотен мегабайт, а GitHub не принимает файлы больше 100 МБ. Кроме того, скрипт каждый раз
берёт **самые свежие** данные. Если хотите поделиться готовым файлом, загрузите его в GitHub Releases
(с соблюдением условий ODbL из раздела 10).

---

## 3. Быстрый старт

### A. Только просмотр (ничего не устанавливая)

1. Скачайте репозиторий: **Code → Download ZIP** или `git clone`. Если скачали ZIP — полностью распакуйте его.
2. В QGIS 3.28 или новее выберите **Project → Open** (Ctrl+O) и откройте `uzbekistan.qgz`.
3. Сразу отобразятся границы, улицы и фоновая карта OpenStreetMap.

Если нужны только границы, просто перетащите `data/uzbekistan_yandex.gpkg` в окно QGIS —
стили применятся автоматически.

### B. Полный набор: с OSM и населением

```bash
# 1) Окружение Python
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt

# 2) Все этапы одной командой
python scripts/uzqgis.py hammasi
```

Команда `hammasi` («всё») по очереди выполняет:

| Этап | Команда | Результат |
|---|---|---|
| 1 | `python scripts/uzqgis.py yandex` | заново создаётся `data/uzbekistan_yandex.gpkg` |
| 2 | `python scripts/uzqgis.py osm-yuklash` | `build/uzbekistan-latest.osm.pbf` (с проверкой MD5) |
| 3 | `python scripts/uzqgis.py osm` | `build/uzbekistan_osm.gpkg` |
| 4 | `python scripts/uzqgis.py aholi` | `build/uzbekistan_aholi.gpkg` |
| 5 | `python scripts/uzqgis.py qgis` | `uzbekistan.qgz` обновляется со всеми слоями |

Когда и откуда взят каждый источник, записывается в `build/manbalar.json`.

**Полезные параметры:**

```bash
python scripts/uzqgis.py yandex --kirish Yandex_Kochalar_QISMAN_2026-12-14.zip  # из нового экспорта
python scripts/uzqgis.py osm-yuklash --url https://download.geofabrik.de/asia/uzbekistan-latest.osm.pbf
python scripts/uzqgis.py aholi --kontur-fayl kontur_population_UZ_20231101.gpkg.gz  # без интернета
python scripts/uzqgis.py aholi --worldpop-tif uzb_pop_2025_CN_100m_R2025A_v1.tif  # необязательно
python scripts/uzqgis.py hammasi --qayta-yuklash   # скачать файл OSM заново
```

> Для WorldPop сначала выполните `pip install -r requirements-optional.txt` (нужен rasterio).

---

## 4. Общая схема

### Поток данных

```mermaid
flowchart LR
    subgraph Y["Яндекс Карты"]
        Y1["Расширение Chrome<br/>yandex-kochalar-v2"]
    end
    subgraph O["Открытые источники"]
        G["Geofabrik<br/>uzbekistan-latest.osm.pbf"]
        K["HDX: Kontur Population<br/>шестиугольники H3, 400 м"]
        W["WorldPop R2025A<br/>(необязательно)"]
    end
    Y1 -->|ZIP-экспорт| E["data/yandex_eksport"]
    E -->|uzqgis.py yandex| YG[("data/uzbekistan_yandex.gpkg<br/>районы, области,<br/>республика, улицы")]
    G -->|uzqgis.py osm-yuklash| P["build/*.osm.pbf"]
    P -->|uzqgis.py osm| OG[("build/uzbekistan_osm.gpkg<br/>дороги, вода, деревья,<br/>зелёные зоны, нас. пункты")]
    YG -->|обрезка по границе и<br/>привязка к району| OG
    K -->|uzqgis.py aholi| AG[("build/uzbekistan_aholi.gpkg")]
    W -.-> AG
    YG -->|суммирование по районам| AG
    YG & OG & AG -->|uzqgis.py qgis| Q["uzbekistan.qgz<br/>+ qgis/styles/*.qml<br/>+ стили внутри GPKG"]
```

### Порядок работы

```mermaid
sequenceDiagram
    actor U as Пользователь
    participant K as Расширение Chrome
    participant Y as yandex.uz/maps
    participant S as uzqgis.py
    participant Q as QGIS
    U->>K: «Yangi yig'ish» (новый сбор, 211 границ)
    loop запрос на каждый район (пауза 1,6 с)
        K->>Y: /maps/.../search/"улицы <район> ..."
        Y-->>K: HTML (JSON внутри state-view)
        K->>K: выделение линий, проверка названия,<br/>пересечение с границами, удаление дублей
    end
    K-->>U: Yandex_Kochalar_QISMAN_<дата>.zip
    U->>S: python scripts/uzqgis.py hammasi
    S->>S: очистка → OSM → население → стили
    S-->>U: uzbekistan.qgz
    U->>Q: открыть проект
```

### Группы слоёв в QGIS

```mermaid
flowchart TB
    A["Границы и улицы Яндекса<br/>улицы · районы · области · Узбекистан"] --> B
    B["OpenStreetMap (ODbL)<br/>нас. пункты · деревья · дороги · реки/каналы ·<br/>озёра · леса/парки · границы OSM"] --> C
    C["Население (Kontur, CC BY 4.0)<br/>плотность по районам · по областям · шестиугольники 400 м"] --> D
    D["Фоновая карта OpenStreetMap"]
```

---

## 5. Как границы были загружены с Яндекса (расширение Chrome)

Файлы расширения: [`extension/yandex-kochalar-v2/`](extension/yandex-kochalar-v2/)
(версия 2.0.0, Manifest V3). Инструкция к расширению: [`README.txt`](extension/yandex-kochalar-v2/README.txt),
отчёт о тестах: [`TEST-REPORT.txt`](extension/yandex-kochalar-v2/TEST-REPORT.txt).
Интерфейс самого расширения на узбекском языке, ниже даны переводы кнопок.

### 5.1. Файлы и их назначение

| Файл | Назначение |
|---|---|
| `manifest.json` | Описание расширения. Только разрешения `storage` и `unlimitedStorage`; работает только на страницах `yandex.uz/.ru/.com/maps/*` |
| `chegaralar-211.geojson` | 211 полигонов районов и городов (WGS84). Сбор идёт по этим границам |
| `popup.html`, `popup.js` | Окно: «Yangi yig'ish» (новый сбор), «Davom ettirish» (продолжить), «Pauza» (пауза), «Natijani ZIPga yuklash» (скачать ZIP), статус и прогресс |
| `content.js` | Основной цикл на странице Яндекса: отправка запросов, проверка результата, сохранение контрольной точки, сборка ZIP |
| `core.js` | Геометрия: точка в полигоне, пересечение, bbox, ключ дубликата, разбор данных из HTML |
| `zip.js` | Простой создатель ZIP без библиотек (без сжатия, с CRC32) |

### 5.2. Установка

1. Скопируйте папку `extension/yandex-kochalar-v2` на компьютер.
2. В Chrome откройте `chrome://extensions` → справа вверху включите **Developer mode**.
3. **Load unpacked** → выберите папку, где лежит `manifest.json`.
4. Откройте или обновите страницу `https://yandex.uz/maps/`.
5. Нажмите на значок расширения, поставьте галочку подтверждения и нажмите **Yangi yig'ish**.

### 5.3. Как это работает

```mermaid
flowchart TD
    A["Окно: Yangi yig'ish (новый сбор)"] --> B["Читается chegaralar-211.geojson<br/>(ровно 211 Polygon/MultiPolygon)"]
    B --> C["Запрос по каждой границе:<br/>улицы &lt;name_ru&gt; &lt;область&gt; Узбекистан"]
    C --> D["fetch /maps/10335/tashkent/search/&lt;запрос&gt;/<br/>(обычный запрос страницы в сессии этого домена)"]
    D --> E{"CAPTCHA или<br/>ошибка HTTP?"}
    E -- да --> P["Остановка, состояние сохранено.<br/>CAPTCHA проходит сам пользователь"]
    E -- нет --> F["Читается JSON из script.state-view<br/>берутся объекты с displayGeometry + title"]
    F --> G{"Это линия?<br/>LineString/MultiLineString"}
    G -- нет --> R1["отклонено: not_line_or_invalid"]
    G -- да --> H{"Название похоже на улицу?<br/>улица, проспект, проезд, ko'cha, yo'l…"}
    H -- нет --> R2["отклонено: not_street_title"]
    H -- да --> I{"Пересекает одну из 211<br/>границ или лежит внутри?"}
    I -- нет --> R3["отклонено: outside_supplied_boundaries"]
    I -- да --> J{"Дубликат?<br/>тот же ID Яндекса или<br/>то же название + геометрия"}
    J -- да --> K["запрос добавляется в found_by_queries"]
    J -- нет --> L["Новая улица сохраняется"]
    K & L --> M["контрольная точка в chrome.storage.local,<br/>пауза 1,6 секунды"]
    M --> C
    M --> N["В конце: экспорт ZIP"]
```

Важно:

- **Геометрия не меняется**: линии не обрезаются, координаты не округляются. Число вершин за
  пределами границы записывается в поле `outside_vertex_count`.
- **Привязка к району только по геометрии**: линия должна пересекать полигон или касаться его;
  район не назначается по словам из описания.
- **Контрольная точка**: после каждого запроса состояние пишется в локальное хранилище браузера. Если
  страница закрылась или пропала сеть, **Davom ettirish** продолжит с последнего успешного запроса.
- **Безопасность**: пароли, cookie, токены и HTML страниц не сохраняются; внешнего сервера нет; CAPTCHA
  не обходится — расширение останавливается.
- **Что не собирается**: здания, номера домов, водные объекты, деревья, организации.

### 5.4. Структура ZIP-экспорта

```
Yandex_Kochalar_QISMAN_2026-12-14.zip
├── 00 Umumiy - chegaralar va topilgan kochalar.geojson   (01 + 02 вместе)
├── 01 Chegaralar - asl 211.geojson                       (исходные границы без изменений)
├── 02 Kochalar - qisman.geojson                          (найденные улицы)
├── 03 Qamrov va cheklovlar.txt                           (охват и ограничения)
├── Hududlar/<область>/<район>/Chegara.geojson
├── Hududlar/<область>/<район>/Kochalar - qisman.geojson
├── Hududlar/<область>/00 Mavjud chegaralar.geojson
└── Hisobot/sorovlar.json, Hisobot/bajarilmagan-sorovlar.txt
```

### 5.5. Результат сбора 2026-12-14

| Показатель | Значение |
|---|---:|
| Выполнено запросов | 211 / 211 |
| Кандидатов от Яндекса | 378 |
| Принято уникальных улиц | **62** |
| Отсеяно дубликатов | 98 |
| Отклонено: не линия | 187 |
| Отклонено: название не похоже на улицу | 31 |
| Запросов, давших новые улицы | 8 |

Вывод: **границы полные, улицы — очень частично.** Поиск Яндекса возвращает несколько результатов
на запрос без постраничной выдачи, поэтому так собрать улицы всей страны нельзя. Именно поэтому
основным источником улиц добавлен OpenStreetMap.

---

## 6. Как очищены данные

Команда `python scripts/uzqgis.py yandex` делает из экспорта расширения следующее.

### 6.1. Что сохранено, что удалено

| Файл экспорта | Решение | Причина |
|---|---|---|
| `01 Chegaralar - asl 211.geojson` | ✅ сохранён | Главная ценность: 211 актуальных границ |
| `02 Kochalar - qisman.geojson` | ✅ сохранён | 62 улицы |
| `03 Qamrov va cheklovlar.txt` | ✅ сохранён | Документ об источнике и ограничениях (исходный, на узбекском) |
| `Hisobot/sorovlar.json` | ✅ сохранён | Результат каждого запроса (для перепроверки) |
| `00 Umumiy - …geojson` | ❌ удалён | Точная копия 01 + 02 |
| `Hududlar/…/Kochalar - qisman.geojson` | ❌ удалены | **189 из 211 пустые** (222 байта) |
| `Hududlar/…/Chegara.geojson`, `00 Mavjud chegaralar.geojson` | ❌ удалены | Полностью воспроизводятся из 01; в QGIS — фильтром |
| `Hisobot/bajarilmagan-sorovlar.txt` | ❌ удалён | Пустой: все запросы выполнены |

Вместо 442 файлов осталось **4 исходных файла** и один GeoPackage.

### 6.2. Исправления геометрии

| Проблема | Найдено | Как решено |
|---|---:|---|
| Незамкнутое кольцо полигона (первая и последняя точки не совпадают) | 255 из 256 колец | В конец кольца добавлена его первая точка. Другие координаты не менялись. Количество — в поле `halqa_yopildi` |
| Невалидные полигоны | 0 | — (при необходимости `make_valid`) |
| Щели между соседними районами | 3 646 мелких дыр, всего ≈ 218 км² | Закрыты только в производных слоях `viloyatlar` и `respublika`; `tumanlar` не изменён |
| Наложения соседних районов | всего ≈ 267 км² | Не изменялись (оставлены как в исходнике) |

Для сравнения: объединение всех границ ≈ **448 481 км²**, официальная площадь ≈ 448 900 км².
Щели и наложения составляют ~0,05% общей площади — для карты достаточно, но не для точных
кадастровых расчётов.

### 6.3. Производные слои

- **`viloyatlar`** — районы и города каждой области объединены (`dissolve`). Для города Ташкента
  использован собственный полигон Яндекса. Внутренняя дыра сохраняется, только если её покрывает
  другая территория (например, Ташкент внутри Ташкентской области).
- **`respublika`** — объединение всех границ. Все внутренние дыры закрыты, поэтому анклавы соседних
  государств внутри Узбекистана (например, Барак, Сарван) в этом слое отдельно не вырезаны.
  Эксклавы (Сох, Шахимардан и др.) присутствуют как отдельные части.

---

## 7. Слои из открытых источников

### 7.1. OpenStreetMap (команда `osm`)

Источник: [выгрузка Geofabrik по Узбекистану](https://download.geofabrik.de/asia/uzbekistan.html) — обновляется ежедневно.
Файл `.pbf` читается драйвером GDAL OSM ([`scripts/osmconf.ini`](scripts/osmconf.ini) берёт только нужные теги).
Каждый объект проверяется по границе Узбекистана, к нему добавляются названия **района** и **области**.

| Слой | Теги OSM | Значения поля `tur` (тип) |
|---|---|---|
| `osm_yollar` | `highway=*` (кроме proposed, abandoned, platform и т. п.) | magistral (магистраль), asosiy (основная), ikkinchi_darajali (второстепенная), uchinchi_darajali (третьестепенная), kocha (улица), xizmat (служебная), dala_yoli (полевая), piyoda (пешеходная), boshqa (прочее) |
| `osm_suv_chiziqlar` | `waterway=river/canal/stream/drain/ditch` | daryo (река), kanal (канал), soy (ручей), zovur (коллектор), ariq (арык) |
| `osm_suv_havzalar` | `natural=water`, `water=*`, `landuse=reservoir/basin`, `natural=wetland` | ko'l (озеро), suv ombori (водохранилище), hovuz (пруд), botqoqlik (болото)… |
| `osm_daraxtlar` | `natural=tree` (точки) | — (поля `species`, `leaf_type`) |
| `osm_daraxt_qatorlari` | `natural=tree_row` (линии) | — |
| `osm_yashil_hududlar` | `natural=wood`, `landuse=forest/orchard/vineyard`, `leisure=park`, `natural=scrub` | o'rmon (лес), park (парк), bog' (сад), uzumzor (виноградник), butazor (кустарник) |
| `osm_aholi_punktlari` | `place=city/town/village/hamlet` | shahar (город), shaharcha (посёлок), qishloq (село), ovul (аул) |
| `osm_chegaralar` | `boundary=administrative`, `admin_level=2/4/6` | — |

Поле `nomi` (название) берётся из `name:uz`, а если его нет — из `name`.

### 7.2. Население (команда `aholi`)

```mermaid
flowchart LR
    H["HDX API<br/>kontur-population-uzbekistan"] -->|самый свежий .gpkg| K["шестиугольники H3<br/>(EPSG:3857)"]
    K --> C["центр внутри<br/>Узбекистана?"]
    C --> X["aholi_kontur_h3<br/>aholi, zichlik_km2"]
    C -->|в каком районе центр| T["tumanlar_aholi<br/>aholi_kontur, zichlik_km2"]
    T -->|сумма по области| V["viloyatlar_aholi"]
```

- **Kontur Population** — число жителей в шестиугольниках H3 размером 400 м, модель на основе GHSL,
  Facebook HRSL, зданий Microsoft и OSM. Лицензия: CC BY 4.0. Скрипт сам находит последний файл на HDX
  (на момент разработки последний выпуск — 2023-11-01).
- Это **модельная оценка**, а не официальная статистика. Официальное население районов —
  на [stat.uz](https://stat.uz).
- Если скачать необязательный растр **WorldPop Global2 R2025A** (100 м, 2015–2030) с
  [hub.worldpop.org](https://hub.worldpop.org/geodata/listing?id=135) и передать через `--worldpop-tif`,
  в `tumanlar_aholi` добавится поле `aholi_worldpop`.

---

## 8. Слои и поля

### `tumanlar` (районы)

| Поле | Значение |
|---|---|
| `yandex_id` | ID объекта в Яндексе |
| `nomi`, `nomi_ru` | Название на узбекском и русском |
| `daraja` | `tuman` (район) или `shahar` (город) |
| `viloyat`, `davlat` | Область (включая Республику Каракалпакстан и город Ташкент) и страна |
| `moslik_izohi` | Как название найдено в Яндексе: `alias:` (под другим названием), `fuzzy:` (приблизительное совпадение), `nodesc` (без описания). Есть у 27 районов — рекомендуется проверить |
| `halqa_yopildi` | Сколько незамкнутых колец исправлено |
| `maydon_km2` | Площадь, км² (в равновеликой проекции EPSG:6933) |
| `manba` | Источник и дата |

### `kochalar_yandex` (улицы Яндекса)

| Поле | Значение |
|---|---|
| `nomi`, `tavsif` | Название и описание адреса в Яндексе |
| `hududlar`, `hudud_idlari`, `viloyat` | Границы, которые пересекает линия |
| `tashqi_nuqtalar` | Число вершин за пределами границы |
| `geometriya_ziddiyati` | Пришли ли две разные геометрии с одним ID |
| `sorovlar_soni` | В скольких запросах найдена |
| `olingan_vaqt`, `uzunlik_km`, `manba` | Время получения, длина, источник |

### Слои OSM и населения

Во всех слоях OSM: `osm_id`, `nomi`, `name`, `name_ru`, `tur`, `tuman` (район), `viloyat` (область)
и поля конкретного слоя (`highway`, `surface`, `lanes`, `maxspeed`, `waterway`, `intermittent`,
`species`, `maydon_km2`…). В слоях населения: `aholi`/`aholi_kontur` (население),
`zichlik_km2` (плотность на км²), `aholi_manba` (источник).

---

## 9. Как работают стили QGIS

Стили описаны кодом в `scripts/qgis_loyiha.py` и сохраняются в трёх местах:

1. **`uzbekistan.qgz`** — группы, порядок, фоновая карта, начальный экстент (EPSG:3857).
2. **Таблица `layer_styles` внутри GeoPackage** — стиль применяется автоматически, даже если просто
   перетащить `.gpkg` в QGIS.
3. **`qgis/styles/*.qml`** — вручную: *Layer Properties → Symbology → Style → Load Style*.

Видимость в зависимости от масштаба (чтобы карта не тормозила):

| Слой / тип | Видно |
|---|---|
| Магистрали, реки, города | всегда |
| Основные дороги | крупнее 1:5 000 000 |
| Каналы | крупнее 1:3 000 000 |
| Улицы | крупнее 1:150 000 |
| Подписи улиц | крупнее 1:30 000 |
| Отдельные деревья | крупнее 1:25 000 |
| Леса, парки, сады | крупнее 1:1 500 000 |

Чтобы изменить стиль, отредактируйте функцию `qatlamlar()` в `qgis_loyiha.py` и снова запустите
`python scripts/uzqgis.py qgis`.

Проверка: проект и стили открыты в QGIS 3.34.4 (Linux), проверено, что каждый слой валиден и
отрисовывается. Слои OSM и населения проверены на небольших тестовых данных.

![Ташкент](docs/rasmlar/toshkent.png)

---

## 10. Правовая информация и лицензии

**Коротко: лицензия MIT относится только к коду. У каждого источника данных своя лицензия.**
Полный список: [`DATA-LICENSE.md`](DATA-LICENSE.md).

| Часть | Лицензия / условия |
|---|---|
| Код в `scripts/`, `extension/`, стили `qgis/styles/` | MIT — [`LICENSE`](LICENSE) |
| Данные OpenStreetMap | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Обязательна подпись «© OpenStreetMap contributors». Если распространяете базу данных на основе OSM, она тоже должна быть под ODbL |
| Kontur Population | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — обязательно указать «Kontur Population» |
| WorldPop (необязательно) | Условия из заявления о выпуске WorldPop |
| **Границы и улицы с Яндекс Карт** | **Условия использования Яндекс Карт** — ниже |

### ⚠️ О данных Яндекса

Согласно [Условиям использования сервиса Яндекс Карты](https://yandex.ru/legal/maps_termsofuse/)
(редакция от 23.09.2026, п. 4.6), информация сервиса предназначена только для **личного некоммерческого
использования**, а любое её **копирование, воспроизведение, переработка и распространение** без
предварительного письменного разрешения правообладателя запрещены.

Это означает:

- распространение файлов `data/uzbekistan_yandex.gpkg`, `data/geojson/`, `data/yandex_eksport/` и
  `extension/yandex-kochalar-v2/chegaralar-211.geojson` **в публичном репозитории может нарушать
  условия Яндекса**;
- на эти файлы лицензия MIT не распространяется, и автор проекта не может передать на них права;
- безопасные варианты: (1) сделать репозиторий **private** и пользоваться самому; (2) выложить
  публично только код, расширение и скрипты (каждый собирает границы сам); (3) получить письменное
  разрешение Яндекса;
- открытая альтернатива, которой можно свободно делиться, — слой `osm_chegaralar` (ODbL).

Этот раздел не является юридической консультацией; при сомнениях обратитесь к юристу.

---

## 11. Публикация на GitHub

```bash
cd uzb-qgis-repo
git init
git add .
git commit -m "Uzbekistan QGIS kit: границы, скрипты OSM и населения"
git branch -M main
git remote add origin https://github.com/<пользователь>/<репозиторий>.git
git push -u origin main
```

- `build/`, `.venv/` и `*.pbf` не попадают в Git благодаря `.gitignore`.
- С данными Яндекса создавайте репозиторий как **private** (раздел 10).
- Чтобы поделиться готовыми `build/*.gpkg`, загрузите их в GitHub **Releases** и укажите в описании
  выпуска атрибуцию OSM и Kontur.

---

## 12. Частые вопросы

**QGIS спрашивает про «unavailable layers».**
Проект добавляет слои из `build/` только если они существуют, а пути в нём относительные. Убедитесь,
что ZIP полностью распакован и `uzbekistan.qgz` лежит рядом с папкой `data/`. Если вы удалили `build/`,
снова запустите `python scripts/uzqgis.py qgis`.

**Не видна фоновая карта.**
Тайлам OpenStreetMap нужен интернет. Без интернета выключите этот слой.

**Команда `osm` работает медленно.**
Файл `.pbf` читается трижды (линии, точки, полигоны). В зависимости от компьютера это от нескольких
минут до десяти. Оставьте около 2 ГБ свободного места на диске для временных файлов.

**`pip install` выдаёт ошибку в Windows.**
Используйте Python 3.10+ и свежий `pip`. `pyogrio` и `shapely` для Windows идут в готовых пакетах,
отдельно GDAL ставить не нужно.

**Можно ли собрать улицы с Яндекса полностью?**
Этим расширением — нет: результаты поиска ограничены и не разбиты на страницы. Кроме того, учитывайте
условия Яндекса из раздела 10. Для полных улиц используйте слой `osm_yollar`.

---

## 13. English summary

**Uzbekistan QGIS Kit** — 211 current district/city boundaries of Uzbekistan (collected from Yandex Maps
with the included Chrome extension), plus scripts that pull the latest **OpenStreetMap** roads, rivers,
canals, lakes, trees, forests/parks and settlements (Geofabrik extract, ODbL) and **Kontur Population**
(CC BY 4.0) density, and build a fully styled QGIS project (`uzbekistan.qgz`).

```bash
pip install -r requirements.txt
python scripts/uzqgis.py hammasi   # clean Yandex data → OSM → population → QGIS project
```

Licensing: the MIT license covers the **code only**. OSM data is ODbL (attribution + share-alike),
Kontur is CC BY 4.0. The Yandex-derived geometry is subject to the Yandex Maps Terms of Use, which
restrict data to personal non-commercial use and prohibit copying/redistribution without written
permission — keep the repository private or publish it without the Yandex data.

---

Автор: Axmatov Boburjon · Данные: © OpenStreetMap contributors, Kontur, Яндекс Карты

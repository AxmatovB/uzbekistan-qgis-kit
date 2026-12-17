# Лицензии на данные

**Код** репозитория распространяется по лицензии MIT ([`LICENSE`](LICENSE)). **Данные** подчиняются
условиям своих источников. Лицензия MIT на них не распространяется.

## 1. Данные с Яндекс Карт

**Файлы:** `data/uzbekistan_yandex.gpkg`, `data/geojson/`, `data/yandex_eksport/`,
`extension/yandex-kochalar-v2/chegaralar-211.geojson`, `docs/rasmlar/*.png`
(изображения построены по этим данным).

**Условия:** [Условия использования сервиса Яндекс Карты](https://yandex.ru/legal/maps_termsofuse/)
(редакция, действующая с 23.09.2026). Суть п. 4.6: информация сервиса предоставляется только для
личного некоммерческого использования; её копирование, воспроизведение, переработка и
распространение без предварительного письменного разрешения правообладателя запрещены.
П. 4.7: данные не предназначены для использования как точные координаты или официальное доказательство.

**На практике:**
- перед распространением этих файлов в публичном репозитории или где-либо ещё получите письменное
  разрешение Яндекса;
- без разрешения сделайте репозиторий private или публикуйте без этих файлов (код и расширение
  можно выложить, каждый пользователь собирает данные сам);
- эти файлы не являются официальным документом о границах.

## 2. OpenStreetMap

**Файлы (создаются скриптом):** `build/uzbekistan_osm.gpkg` (все слои `osm_*`).
**Фоновая карта:** тайлы OpenStreetMap в `uzbekistan.qgz`.

**Лицензия:** [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

- Атрибуция: **«© OpenStreetMap contributors»** и ссылка <https://www.openstreetmap.org/copyright>.
- Share-alike: если распространяете базу данных на основе OSM, она тоже должна быть под ODbL.
- Использование тайл-сервера OSM подчиняется [Tile Usage Policy](https://operations.osmfoundation.org/policies/tiles/)
  (массовая загрузка тайлов запрещена).

## 3. Kontur Population

**Файлы (создаются скриптом):** `build/uzbekistan_aholi.gpkg` (`aholi_kontur_h3`, `tumanlar_aholi`, `viloyatlar_aholi`).

**Лицензия:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

- Атрибуция: **«Kontur Population: Global Population Density for 400m H3 Hexagons»**,
  источник — [HDX](https://data.humdata.org/organization/kontur).
- `tumanlar_aholi` и `viloyatlar_aholi` посчитаны по границам Яндекса, поэтому к ним относятся
  и условия раздела 1.

## 4. WorldPop (необязательно)

Используется только при параметре `--worldpop-tif`. Условия — лицензия, указанная в
[заявлении о выпуске](https://hub.worldpop.org/geodata/listing?id=135) скачанного набора
(обычно CC BY 4.0), и атрибуция «WorldPop».

## Пример текста атрибуции

> Границы: Яндекс Карты (личное использование). Дороги, водные объекты, деревья: © OpenStreetMap contributors (ODbL).
> Население: Kontur Population (CC BY 4.0).

*Этот документ не является юридической консультацией.*

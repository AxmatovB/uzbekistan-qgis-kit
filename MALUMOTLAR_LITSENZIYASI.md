# Ma'lumotlar litsenziyasi

Repo'dagi **kod** MIT litsenziyasi ostida ([`LICENSE`](LICENSE)). **Ma'lumotlar** esa har biri o'z
manbasining shartlariga bo'ysunadi. MIT litsenziyasi ularga tatbiq etilmaydi.

## 1. Yandex Maps'dan olingan ma'lumotlar

**Fayllar:** `data/uzbekistan_yandex.gpkg`, `data/geojson/`, `data/yandex_eksport/`,
`extension/yandex-kochalar-v2/chegaralar-211.geojson`, `docs/rasmlar/*.png`
(rasmlar shu ma'lumotdan chizilgan).

**Shartlar:** [Yandex Xaritalar xizmatidan foydalanish shartlari](https://yandex.ru/legal/maps_termsofuse/)
(23.09.2026 dan amaldagi tahrir). 4.6-band mazmuni: xizmatdagi ma'lumotlar faqat shaxsiy, notijorat
foydalanish uchun beriladi; ularni nusxalash, qayta ishlash va tarqatish huquq egasining oldindan yozma
ruxsatisiz taqiqlanadi. 4.7-band: ma'lumotlar aniq koordinata yoki rasmiy dalil sifatida mo'ljallanmagan.

**Amalda:**
- Bu fayllarni ommaviy repo'da yoki boshqa joyda tarqatishdan oldin Yandex'dan yozma ruxsat oling.
- Ruxsat bo'lmasa, repo'ni private qiling yoki bu fayllarsiz e'lon qiling (kod va kengaytma ulashiladi,
  har bir foydalanuvchi ma'lumotni o'zi yig'adi).
- Bu fayllar rasmiy chegara hujjati emas.

## 2. OpenStreetMap

**Fayllar (skript yaratadi):** `build/uzbekistan_osm.gpkg` (barcha `osm_*` qatlamlar).
**Fon xaritasi:** `uzbekistan.qgz` dagi OpenStreetMap plitkalari.

**Litsenziya:** [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

- Atributsiya: **"© OpenStreetMap contributors"** va <https://www.openstreetmap.org/copyright> havolasi.
- Share-alike: OSM asosida yaratilgan ma'lumotlar bazasini ulashsangiz, u ham ODbL ostida bo'lishi kerak.
- OSM plitka serveridan foydalanish [Tile Usage Policy](https://operations.osmfoundation.org/policies/tiles/)
  ga bo'ysunadi (ommaviy yuklab olish taqiqlangan).

## 3. Kontur Population

**Fayllar (skript yaratadi):** `build/uzbekistan_aholi.gpkg` (`aholi_kontur_h3`, `tumanlar_aholi`, `viloyatlar_aholi`).

**Litsenziya:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

- Atributsiya: **"Kontur Population: Global Population Density for 400m H3 Hexagons"**,
  manba — [HDX](https://data.humdata.org/organization/kontur).
- `tumanlar_aholi` va `viloyatlar_aholi` Yandex chegaralari bilan yig'ilgani uchun 1-bo'lim shartlari
  ham ularga tegishli.

## 4. WorldPop (ixtiyoriy)

Faqat `--worldpop-tif` berilsa ishlatiladi. Shartlar: yuklab olingan nashrning
[release statement](https://hub.worldpop.org/geodata/listing?id=135) ida ko'rsatilgan litsenziya
(odatda CC BY 4.0) va "WorldPop" atributsiyasi.

## Namunaviy atributsiya matni

> Chegaralar: Yandex Maps (shaxsiy foydalanish). Yo'llar, suvlar, daraxtlar: © OpenStreetMap contributors (ODbL).
> Aholi: Kontur Population (CC BY 4.0).

*Bu hujjat yuridik maslahat emas.*

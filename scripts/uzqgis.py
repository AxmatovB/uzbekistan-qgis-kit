#!/usr/bin/env python3
"""
uzqgis — O'zbekiston chegaralari, ko'chalari, suvlari, daraxtlari va aholisini
QGIS uchun bitta joyga yig'uvchi yordamchi dastur.

Buyruqlar (repo ildizidan ishga tushiring):

    python scripts/uzqgis.py yandex        # Yandex eksportini tozalab GeoPackage qiladi
    python scripts/uzqgis.py osm-yuklash   # Geofabrik'dan eng yangi OSM .pbf faylini yuklaydi
    python scripts/uzqgis.py osm           # .pbf dan yo'llar, suvlar, daraxtlar va boshqalarni ajratadi
    python scripts/uzqgis.py aholi         # Kontur aholi ma'lumotini yuklab, tumanlarga yig'adi
    python scripts/uzqgis.py qgis          # uslublar va uzbekistan.qgz loyihasini yaratadi
    python scripts/uzqgis.py hammasi       # yuqoridagilarning hammasi ketma-ket

Har bir buyruq --help bilan batafsil yordam beradi.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import hashlib
import json
import os
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BUILD = ROOT / "build"
YANDEX_EKSPORT = DATA / "yandex_eksport"
YANDEX_GPKG = DATA / "uzbekistan_yandex.gpkg"
OSM_PBF = BUILD / "uzbekistan-latest.osm.pbf"
OSM_GPKG = BUILD / "uzbekistan_osm.gpkg"
AHOLI_GPKG = BUILD / "uzbekistan_aholi.gpkg"
MANBALAR_JSON = BUILD / "manbalar.json"

GEOFABRIK_URL = "https://download.geofabrik.de/asia/uzbekistan-latest.osm.pbf"
HDX_API = "https://data.humdata.org/api/3/action/package_show?id=kontur-population-uzbekistan"
USER_AGENT = "uzqgis/1.0 (+https://github.com/)"


def log(*a):
    print("[uzqgis]", *a, flush=True)


def _geo():
    """Og'ir kutubxonalarni faqat kerak bo'lganda yuklaymiz."""
    try:
        import geopandas as gpd  # noqa
        import pyogrio  # noqa
        import shapely  # noqa
    except ImportError as e:  # pragma: no cover
        sys.exit(f"Kutubxona topilmadi: {e}. Avval: pip install -r requirements.txt")
    import geopandas as gpd
    import pyogrio
    import shapely
    return gpd, pyogrio, shapely


def manba_yoz(kalit: str, qiymat: dict):
    """build/manbalar.json ga har bir ma'lumot manbasi, sana va litsenziyani yozadi."""
    BUILD.mkdir(exist_ok=True)
    d = {}
    if MANBALAR_JSON.exists():
        d = json.loads(MANBALAR_JSON.read_text(encoding="utf-8"))
    d[kalit] = qiymat
    MANBALAR_JSON.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")


def yuklab_ol(url: str, manzil: Path) -> dict:
    """Faylni yuklaydi (.part orqali), HTTP sarlavhalarini qaytaradi."""
    manzil.parent.mkdir(parents=True, exist_ok=True)
    tmp = manzil.with_suffix(manzil.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    log("Yuklanmoqda:", url)
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        jami = int(r.headers.get("Content-Length") or 0)
        sarlavha = {"last_modified": r.headers.get("Last-Modified"), "hajm_bayt": jami}
        olindi = 0
        while True:
            bo = r.read(1 << 20)
            if not bo:
                break
            f.write(bo)
            olindi += len(bo)
            if jami:
                print(f"\r  {olindi/1e6:7.1f} / {jami/1e6:.1f} MB", end="", flush=True)
    print()
    tmp.replace(manzil)
    return sarlavha


# ---------------------------------------------------------------------------
# 1. YANDEX eksportini tozalash
# ---------------------------------------------------------------------------

def _halqalarni_yop(geom: dict) -> int:
    """GeoJSON poligon halqalari yopilmagan bo'lsa yopadi. Nechta tuzatilganini qaytaradi."""
    tuzatildi = 0

    def yop(halqalar):
        nonlocal tuzatildi
        out = []
        for h in halqalar:
            if h and h[0] != h[-1]:
                h = h + [h[0]]
                tuzatildi += 1
            if len(h) >= 4:
                out.append(h)
        return out

    if geom["type"] == "Polygon":
        geom["coordinates"] = yop(geom["coordinates"])
    elif geom["type"] == "MultiPolygon":
        geom["coordinates"] = [yop(p) for p in geom["coordinates"]]
    return tuzatildi


def _bo_shliqlarni_yop(geoms, shapely):
    """Har bir poligondagi teshikni, agar uni boshqa poligon qoplamasa, yopadi.

    Masalan, Toshkent viloyati ichidagi Toshkent shahri teshigi saqlanadi (uni
    Toshkent shahri poligoni qoplaydi), tumanlar orasidagi bo'sh tirqishlar esa yopiladi.
    """
    geoms = list(geoms)
    out, soni = [], 0
    for i, g in enumerate(geoms):
        boshqalar = shapely.union_all([x for j, x in enumerate(geoms) if j != i]) if len(geoms) > 1 else None
        qismlar = []
        for p in getattr(g, "geoms", [g]):
            qoladi = []
            for h in p.interiors:
                hp = shapely.Polygon(h)
                if boshqalar is not None and hp.area > 0 and shapely.intersection(hp, boshqalar).area / hp.area > 0.5:
                    qoladi.append(h)
                else:
                    soni += 1
            qismlar.append(shapely.Polygon(p.exterior, qoladi))
        out.append(shapely.MultiPolygon(qismlar))
    return out, soni


def _eksportni_och(kirish: Path) -> Path:
    """Kengaytma bergan ZIP yoki papkani qabul qiladi, papka yo'lini qaytaradi."""
    if kirish.is_dir():
        return kirish
    if zipfile.is_zipfile(kirish):
        t = Path(tempfile.mkdtemp(prefix="yandex_eksport_"))
        with zipfile.ZipFile(kirish) as z:
            for i in z.infolist():
                p = Path(i.filename)
                if p.is_absolute() or ".." in p.parts:
                    continue  # xavfli yo'llar o'tkazib yuboriladi
                z.extract(i, t)
        return t
    sys.exit(f"Kirish topilmadi yoki ZIP emas: {kirish}")


def cmd_yandex(args):
    gpd, pyogrio, shapely = _geo()
    papka = _eksportni_och(Path(args.kirish))
    chegaralar_f = papka / "01 Chegaralar - asl 211.geojson"
    kochalar_f = papka / "02 Kochalar - qisman.geojson"
    for f in (chegaralar_f, kochalar_f):
        if not f.exists():
            sys.exit(f"Eksportda fayl yo'q: {f.name}")

    # --- chegaralar
    b = json.loads(chegaralar_f.read_text(encoding="utf-8"))
    yopilgan = 0
    rows = []
    for f in b["features"]:
        n = _halqalarni_yop(f["geometry"])
        yopilgan += n
        p = f["properties"]
        rows.append({
            "yandex_id": str(p.get("yandex_id", "")),
            "nomi": p.get("name"),
            "nomi_ru": p.get("name_ru"),
            "daraja": p.get("level"),
            "viloyat": p.get("region"),
            "davlat": p.get("country"),
            "moslik_izohi": p.get("note"),
            "halqa_yopildi": n,
            "manba": "Yandex Maps (kengaytma eksporti 2026-12-14)",
            "geometry": shapely.geometry.shape(f["geometry"]),
        })
    g = gpd.GeoDataFrame(rows, geometry="geometry", crs="EPSG:4326")
    yaroqsiz = int((~g.is_valid).sum())
    if yaroqsiz:
        log(f"{yaroqsiz} ta yaroqsiz poligon make_valid bilan tuzatildi")
        g.loc[~g.is_valid, "geometry"] = shapely.make_valid(g.loc[~g.is_valid, "geometry"])
    g["geometry"] = [shapely.geometry.MultiPolygon([x]) if x.geom_type == "Polygon" else x for x in g.geometry]
    g["maydon_km2"] = (g.to_crs("EPSG:6933").area / 1e6).round(2)
    log(f"Chegaralar: {len(g)} ta, yopilmagan halqa tuzatildi: {yopilgan}")

    tumanlar = g[g.daraja != "viloyat-shahar"].copy().sort_values(["viloyat", "daraja", "nomi"])
    toshkent = g[g.daraja == "viloyat-shahar"].copy()

    # viloyatlar: Toshkent shahri uchun Yandex'ning o'z poligoni, qolganlari tumanlar birlashmasi
    vil = tumanlar.dissolve(by="viloyat", as_index=False)[["viloyat", "geometry"]]
    vil["manba"] = "Hosila: shu viloyat tuman va shaharlari birlashmasi (Yandex chegaralaridan)"
    for _, r in toshkent.iterrows():
        vil.loc[vil.viloyat == r.viloyat, "geometry"] = r.geometry
        vil.loc[vil.viloyat == r.viloyat, "manba"] = "Yandex Maps (asl poligon)"
    vil = vil.rename(columns={"viloyat": "nomi"})
    vil["tumanlar_soni"] = vil.nomi.map(tumanlar.groupby("viloyat").size()).astype(int)
    vil["maydon_km2"] = (vil.to_crs("EPSG:6933").area / 1e6).round(1)
    vil = vil.set_geometry("geometry")

    # Yandex poligonlari bir-biriga aniq tutashmaydi: orada ingichka bo'shliqlar qoladi.
    # Birlashmada ular "teshik" bo'lib chiqadi; boshqa hudud qoplamaydigan teshiklarni yopamiz.
    vil["geometry"], yopilgan_v = _bo_shliqlarni_yop(vil.geometry.values, shapely)
    jami_geom = shapely.union_all(g.geometry.values)
    (res_geom,), yopilgan_r = _bo_shliqlarni_yop([jami_geom], shapely)
    log(f"Birlashmadagi bo'shliqlar yopildi: viloyatlarda {yopilgan_v}, respublikada {yopilgan_r}")
    vil["maydon_km2"] = (vil.to_crs("EPSG:6933").area / 1e6).round(1)
    res = gpd.GeoDataFrame({
        "nomi": ["O'zbekiston Respublikasi"],
        "manba": ["Hosila: 211 ta Yandex chegarasining birlashmasi"],
    }, geometry=[res_geom], crs="EPSG:4326")
    res["maydon_km2"] = (res.to_crs("EPSG:6933").area / 1e6).round(0)

    # --- ko'chalar
    s = json.loads(kochalar_f.read_text(encoding="utf-8"))
    krows = []
    for f in s["features"]:
        p = f["properties"]
        am = p.get("area_matches") or []
        krows.append({
            "nomi": p.get("name"),
            "tavsif": p.get("description"),
            "yandex_id": p.get("yandex_id"),
            "hududlar": "; ".join(a.get("name", "") for a in am),
            "hudud_idlari": "; ".join(str(a.get("boundary_id", "")) for a in am),
            "viloyat": "; ".join(sorted({a.get("region", "") for a in am})),
            "tashqi_nuqtalar": p.get("outside_vertex_count"),
            "geometriya_ziddiyati": bool(p.get("geometry_conflict", False)),
            "sorovlar_soni": len(p.get("found_by_queries") or []),
            "olingan_vaqt": p.get("retrieved_at"),
            "manba": "Yandex Maps qidiruvi (qisman)",
            "geometry": shapely.geometry.shape(f["geometry"]),
        })
    k = gpd.GeoDataFrame(krows, geometry="geometry", crs="EPSG:4326")
    k["uzunlik_km"] = (k.to_crs("EPSG:32642").length / 1000).round(3)
    log(f"Yandex ko'chalari: {len(k)} ta (qisman qamrov)")

    chiqish = Path(args.chiqish)
    chiqish.mkdir(parents=True, exist_ok=True)
    gpkg = chiqish / "uzbekistan_yandex.gpkg"
    if gpkg.exists():
        gpkg.unlink()
    pyogrio.write_dataframe(tumanlar, gpkg, layer="tumanlar", driver="GPKG")
    pyogrio.write_dataframe(vil, gpkg, layer="viloyatlar", driver="GPKG")
    pyogrio.write_dataframe(res, gpkg, layer="respublika", driver="GPKG")
    pyogrio.write_dataframe(k, gpkg, layer="kochalar_yandex", driver="GPKG", promote_to_multi=True)
    log("Yozildi:", gpkg)

    gj = chiqish / "geojson"
    gj.mkdir(exist_ok=True)
    for nom, df in (("tumanlar", tumanlar), ("viloyatlar", vil), ("kochalar_yandex", k)):
        out = gj / f"{nom}.geojson"
        if out.exists():
            out.unlink()
        pyogrio.write_dataframe(df, out, driver="GeoJSON", layer_options={"RFC7946": "YES", "WRITE_NAME": "NO"})
    log("GitHub'da ko'rish uchun GeoJSON nusxalari:", gj)


# ---------------------------------------------------------------------------
# 2. OSM ma'lumotlari
# ---------------------------------------------------------------------------

def cmd_osm_yuklash(args):
    sarlavha = yuklab_ol(args.url, OSM_PBF)
    md5_tekshiruv = "o'tkazilmadi"
    try:
        req = urllib.request.Request(args.url + ".md5", headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=60) as r:
            kutilgan = r.read().decode().split()[0]
        h = hashlib.md5()
        with open(OSM_PBF, "rb") as f:
            for bo in iter(lambda: f.read(1 << 20), b""):
                h.update(bo)
        if h.hexdigest() != kutilgan:
            sys.exit("MD5 mos kelmadi: fayl buzilgan bo'lishi mumkin, qayta yuklang.")
        md5_tekshiruv = "mos keldi"
    except Exception as e:  # .md5 bo'lmasa ham ishlayveramiz
        log("MD5 tekshirib bo'lmadi:", e)
    log("MD5:", md5_tekshiruv)
    manba_yoz("osm", {
        "nomi": "OpenStreetMap (Geofabrik Uzbekistan extract)",
        "url": args.url,
        "server_sanasi": sarlavha.get("last_modified"),
        "yuklangan_vaqt": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "md5": md5_tekshiruv,
        "litsenziya": "ODbL 1.0 — © OpenStreetMap contributors",
    })


YOL_TURLARI = {
    "magistral": ["motorway", "motorway_link", "trunk", "trunk_link"],
    "asosiy": ["primary", "primary_link"],
    "ikkinchi_darajali": ["secondary", "secondary_link"],
    "uchinchi_darajali": ["tertiary", "tertiary_link"],
    "kocha": ["residential", "living_street", "unclassified", "road"],
    "xizmat": ["service"],
    "piyoda": ["pedestrian", "footway", "path", "steps", "cycleway", "bridleway", "corridor"],
    "dala_yoli": ["track"],
}
YOL_TASHLANADI = {"proposed", "abandoned", "razed", "disused", "platform", "elevator", "emergency_bay"}
SUV_CHIZIQ = {"river": "daryo", "canal": "kanal", "stream": "soy", "drain": "zovur", "ditch": "ariq"}
SUV_HAVZA = {"lake": "ko'l", "reservoir": "suv ombori", "pond": "hovuz", "river": "daryo",
             "canal": "kanal", "oxbow": "ko'l", "basin": "havza", "lagoon": "ko'l",
             "wastewater": "oqova suv", "fishpond": "baliq hovuzi"}
YASHIL = {("natural", "wood"): "o'rmon", ("landuse", "forest"): "o'rmon",
          ("leisure", "park"): "park", ("landuse", "orchard"): "bog'",
          ("landuse", "vineyard"): "uzumzor", ("natural", "scrub"): "butazor"}
AHOLI_PUNKTI = {"city": "shahar", "town": "shaharcha", "village": "qishloq", "hamlet": "ovul"}


def _yol_turi(h):
    for tur, qiymatlar in YOL_TURLARI.items():
        if h in qiymatlar:
            return tur
    return "boshqa"


def _hudud_qosh(gdf, tum, shapely, gpd):
    """Har bir obyektga tuman va viloyat nomini qo'shadi.

    Chiziqlar uchun chiziq o'rtasidagi nuqta, poligonlar uchun ichki nuqta olinadi.
    """
    gdf = gdf.copy()
    if gdf.empty:
        gdf["tuman"] = []
        gdf["viloyat"] = []
        return gdf
    g = gdf.geometry.values
    chiziq = shapely.get_type_id(g) == 1  # LineString
    kopchiziq = shapely.get_type_id(g) == 5  # MultiLineString
    nuqta = shapely.point_on_surface(g)
    if chiziq.any() or kopchiziq.any():
        mask = chiziq | kopchiziq
        nuqta[mask] = shapely.line_interpolate_point(g[mask], 0.5, normalized=True)
    p = gpd.GeoDataFrame({"_i": range(len(gdf))}, geometry=nuqta, crs=gdf.crs)
    j = gpd.sjoin(p, tum[["nomi", "viloyat", "geometry"]], how="left", predicate="within")
    j = j.drop_duplicates("_i").set_index("_i").sort_index()
    gdf["tuman"] = j["nomi"].values
    gdf["viloyat"] = j["viloyat"].values
    return gdf


def cmd_osm(args):
    gpd, pyogrio, shapely = _geo()
    import pandas as pd
    pbf = Path(args.pbf)
    if not pbf.exists():
        sys.exit(f"{pbf} topilmadi. Avval: python scripts/uzqgis.py osm-yuklash")
    if not YANDEX_GPKG.exists():
        sys.exit(f"{YANDEX_GPKG} topilmadi. Avval: python scripts/uzqgis.py yandex")
    pyogrio.set_gdal_config_options({
        "OSM_CONFIG_FILE": str(Path(__file__).with_name("osmconf.ini")),
        "OSM_MAX_TMPFILE_SIZE": "2048",
    })
    tum = pyogrio.read_dataframe(YANDEX_GPKG, layer="tumanlar")
    chegara = pyogrio.read_dataframe(YANDEX_GPKG, layer="respublika").geometry.iloc[0]
    shapely.prepare(chegara)

    def ichida(df):
        if df.empty:
            return df
        return df[shapely.intersects(chegara, df.geometry.values)]

    out = Path(args.chiqish)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()

    def yoz(df, nom):
        df = df.reset_index(drop=True)
        if df.empty:
            log(f"  {nom}: obyekt topilmadi, qatlam yozilmadi")
            return
        nuqtami = len(df) > 0 and df.geom_type.iloc[0] == "Point"
        pyogrio.write_dataframe(df, out, layer=nom, driver="GPKG", promote_to_multi=not nuqtami)
        log(f"  {nom}: {len(df)} ta obyekt")

    # --- chiziqlar: yo'llar, suv chiziqlari, daraxt qatorlari
    log("OSM chiziqlari o'qilmoqda (bir necha daqiqa olishi mumkin)…")
    lines = pyogrio.read_dataframe(pbf, layer="lines",
                                   where="highway IS NOT NULL OR waterway IS NOT NULL OR natural = 'tree_row'")
    lines = ichida(lines)

    yol = lines[lines.highway.notna() & ~lines.highway.isin(YOL_TASHLANADI)].copy()
    yol["tur"] = yol.highway.map(_yol_turi)
    yol["nomi"] = yol["name_uz"].fillna(yol["name"]) if "name_uz" in yol else yol["name"]
    yol = _hudud_qosh(yol, tum, shapely, gpd)
    yol["uzunlik_km"] = (yol.to_crs("EPSG:32642").length / 1000).round(3) if len(yol) else []
    yoz(yol[["osm_id", "nomi", "name", "name_ru", "tur", "highway", "ref", "surface", "lanes",
             "maxspeed", "oneway", "bridge", "tunnel", "tuman", "viloyat", "uzunlik_km", "geometry"]], "osm_yollar")

    suv = lines[lines.waterway.isin(SUV_CHIZIQ.keys())].copy()
    suv["tur"] = suv.waterway.map(SUV_CHIZIQ)
    suv["nomi"] = suv["name_uz"].fillna(suv["name"])
    suv = _hudud_qosh(suv, tum, shapely, gpd)
    yoz(suv[["osm_id", "nomi", "name", "name_ru", "tur", "waterway", "intermittent", "width",
             "tuman", "viloyat", "geometry"]], "osm_suv_chiziqlar")

    qator = lines[lines["natural"] == "tree_row"].copy()
    qator = _hudud_qosh(qator, tum, shapely, gpd)
    yoz(qator[["osm_id", "name", "tuman", "viloyat", "geometry"]], "osm_daraxt_qatorlari")
    del lines

    # --- nuqtalar: daraxtlar va aholi punktlari
    log("OSM nuqtalari o'qilmoqda…")
    pts = pyogrio.read_dataframe(pbf, layer="points", where="natural = 'tree' OR place IS NOT NULL")
    pts = ichida(pts)
    dar = pts[pts["natural"] == "tree"].copy()
    dar = _hudud_qosh(dar, tum, shapely, gpd)
    yoz(dar[["osm_id", "species", "leaf_type", "denotation", "tuman", "viloyat", "geometry"]], "osm_daraxtlar")
    ap = pts[pts.place.isin(AHOLI_PUNKTI.keys())].copy()
    ap["tur"] = ap.place.map(AHOLI_PUNKTI)
    ap["nomi"] = ap["name_uz"].fillna(ap["name"])
    ap["aholi_osm"] = pd.to_numeric(ap["population"], errors="coerce")
    ap = _hudud_qosh(ap, tum, shapely, gpd)
    yoz(ap[["osm_id", "nomi", "name", "name_ru", "tur", "aholi_osm", "tuman", "viloyat", "geometry"]], "osm_aholi_punktlari")
    del pts

    # --- poligonlar: suv havzalari, yashil hududlar, OSM chegaralari
    log("OSM poligonlari o'qilmoqda…")
    mp = pyogrio.read_dataframe(pbf, layer="multipolygons", where=(
        "natural IN ('water','wood','scrub','wetland') OR water IS NOT NULL OR "
        "landuse IN ('reservoir','basin','forest','orchard','vineyard') OR leisure = 'park' OR "
        "(boundary = 'administrative' AND admin_level IN ('2','4','6'))"))
    mp = ichida(mp)
    mp["nomi"] = mp["name_uz"].fillna(mp["name"])

    is_suv = (mp["natural"].isin(["water", "wetland"]) | mp["water"].notna() | mp["landuse"].isin(["reservoir", "basin"]))
    havza = mp[is_suv].copy()
    havza["tur"] = havza["water"].map(SUV_HAVZA)
    havza.loc[havza["landuse"] == "reservoir", "tur"] = havza["tur"].fillna("suv ombori")
    havza.loc[havza["landuse"] == "basin", "tur"] = havza["tur"].fillna("havza")
    havza.loc[havza["natural"] == "wetland", "tur"] = "botqoqlik"
    havza["tur"] = havza["tur"].fillna("suv")
    havza["maydon_km2"] = (havza.to_crs("EPSG:6933").area / 1e6).round(4) if len(havza) else []
    havza = _hudud_qosh(havza, tum, shapely, gpd)
    yoz(havza[["osm_id", "osm_way_id", "nomi", "name", "name_ru", "tur", "intermittent", "maydon_km2",
               "tuman", "viloyat", "geometry"]], "osm_suv_havzalar")

    yashil_tur = [None] * len(mp)
    for i, (n, l, le) in enumerate(zip(mp["natural"], mp["landuse"], mp["leisure"])):
        yashil_tur[i] = YASHIL.get(("natural", n)) or YASHIL.get(("landuse", l)) or YASHIL.get(("leisure", le))
    mp["tur"] = yashil_tur
    yashil = mp[mp.tur.notna() & ~is_suv].copy()
    yashil["maydon_km2"] = (yashil.to_crs("EPSG:6933").area / 1e6).round(4) if len(yashil) else []
    yashil = _hudud_qosh(yashil, tum, shapely, gpd)
    yoz(yashil[["osm_id", "osm_way_id", "nomi", "name", "tur", "leaf_type", "maydon_km2",
                "tuman", "viloyat", "geometry"]], "osm_yashil_hududlar")

    osm_ch = mp[(mp["boundary"] == "administrative") & mp["admin_level"].isin(["2", "4", "6"])].copy()
    yoz(osm_ch[["osm_id", "nomi", "name", "name_ru", "admin_level", "geometry"]], "osm_chegaralar")
    log("Yozildi:", out)


# ---------------------------------------------------------------------------
# 3. Aholi
# ---------------------------------------------------------------------------

def _kontur_topish(api: str) -> tuple[str, dict]:
    req = urllib.request.Request(api, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)["result"]
    fayllar = [x for x in res.get("resources", []) if ".gpkg" in (x.get("name", "") + x.get("url", "")).lower()]
    if not fayllar:
        sys.exit("HDX sahifasida .gpkg resursi topilmadi.")
    fayllar.sort(key=lambda x: x.get("name", ""))  # nomida sana bor: kontur_population_UZ_YYYYMMDD
    eng_yangi = fayllar[-1]
    return eng_yangi["url"], {
        "nomi": res.get("title"),
        "hdx_sahifa": "https://data.humdata.org/dataset/" + res.get("name", ""),
        "fayl": eng_yangi.get("name"),
        "url": eng_yangi["url"],
        "litsenziya": res.get("license_title"),
        "oxirgi_ozgarish": eng_yangi.get("last_modified") or res.get("metadata_modified"),
    }


def cmd_aholi(args):
    gpd, pyogrio, shapely = _geo()
    import pandas as pd
    if not YANDEX_GPKG.exists():
        sys.exit(f"{YANDEX_GPKG} topilmadi. Avval: python scripts/uzqgis.py yandex")
    tum = pyogrio.read_dataframe(YANDEX_GPKG, layer="tumanlar")
    vil = pyogrio.read_dataframe(YANDEX_GPKG, layer="viloyatlar")
    chegara = pyogrio.read_dataframe(YANDEX_GPKG, layer="respublika").geometry.iloc[0]
    out = Path(args.chiqish)
    out.parent.mkdir(parents=True, exist_ok=True)

    if args.kontur_fayl:
        kfayl = Path(args.kontur_fayl)
        meta = {"nomi": "Kontur Population (mahalliy fayl)", "fayl": kfayl.name,
                "litsenziya": "CC BY 4.0 (Kontur)"}
    else:
        url, meta = _kontur_topish(args.hdx_api)
        kfayl = BUILD / Path(url.split("?")[0]).name
        if not kfayl.exists():
            yuklab_ol(url, kfayl)
    if kfayl.suffix == ".gz":
        ochiq = kfayl.with_suffix("")
        if not ochiq.exists():
            with gzip.open(kfayl, "rb") as a, open(ochiq, "wb") as b:
                shutil.copyfileobj(a, b)
        kfayl = ochiq

    log("Kontur aholi gekssagonlari o'qilmoqda:", kfayl)
    hx = pyogrio.read_dataframe(kfayl)
    ustun = "population" if "population" in hx.columns else next(
        c for c in hx.columns if c != "geometry" and pd.api.types.is_numeric_dtype(hx[c]))
    hx = hx.rename(columns={ustun: "aholi"})
    hx = hx.to_crs("EPSG:4326")
    markaz = gpd.GeoSeries(shapely.centroid(hx.geometry.values), crs=hx.crs)
    shapely.prepare(chegara)
    ichida = shapely.within(markaz.values, chegara)
    hx = hx[ichida].copy()
    markaz = markaz[ichida]
    hx["zichlik_km2"] = (hx["aholi"] / (hx.to_crs("EPSG:6933").area / 1e6)).round(1)
    keep = [c for c in ("h3", "aholi", "zichlik_km2") if c in hx.columns] + ["geometry"]
    if out.exists():
        out.unlink()
    pyogrio.write_dataframe(hx[keep], out, layer="aholi_kontur_h3", driver="GPKG", promote_to_multi=True)
    log(f"  aholi_kontur_h3: {len(hx)} ta gekssagon, jami {hx['aholi'].sum():,.0f} kishi")

    p = gpd.GeoDataFrame({"aholi": hx["aholi"].values}, geometry=markaz.values, crs="EPSG:4326")
    j = gpd.sjoin(p, tum[["yandex_id", "geometry"]], predicate="within", how="inner")
    yig = j.groupby("yandex_id")["aholi"].sum()
    t = tum.copy()
    t["aholi_kontur"] = t.yandex_id.map(yig).fillna(0).round(0).astype("int64")
    t["zichlik_km2"] = (t["aholi_kontur"] / t["maydon_km2"]).round(1)
    t["aholi_manba"] = f"Kontur Population ({meta.get('fayl', '')}), H3 markazi tuman ichida"
    pyogrio.write_dataframe(t, out, layer="tumanlar_aholi", driver="GPKG")
    v = vil.copy()
    v["aholi_kontur"] = v.nomi.map(t.groupby("viloyat")["aholi_kontur"].sum()).fillna(0).astype("int64")
    v["zichlik_km2"] = (v["aholi_kontur"] / v["maydon_km2"]).round(1)
    pyogrio.write_dataframe(v, out, layer="viloyatlar_aholi", driver="GPKG")
    log(f"  tumanlar_aholi: {len(t)} ta tuman; viloyatlar_aholi: {len(v)} ta")

    if args.worldpop_tif:
        try:
            import rasterio
            from rasterio.mask import mask
        except ImportError:
            sys.exit("WorldPop uchun: pip install -r requirements-optional.txt")
        log("WorldPop rastri bo'yicha zonal yig'indilar:", args.worldpop_tif)
        qiymat = []
        with rasterio.open(args.worldpop_tif) as src:
            tt = t.to_crs(src.crs)
            for g in tt.geometry:
                arr, _ = mask(src, [g.__geo_interface__], crop=True, filled=False)
                qiymat.append(float(arr.sum()) if arr.count() else 0.0)
        t["aholi_worldpop"] = [round(x) for x in qiymat]
        pyogrio.write_dataframe(t, out, layer="tumanlar_aholi", driver="GPKG")
        manba_yoz("worldpop", {"fayl": Path(args.worldpop_tif).name,
                               "nomi": "WorldPop Global2 R2025A (100 m)",
                               "litsenziya": "WorldPop shartlariga qarang (release statement)"})
    meta["yuklangan_vaqt"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    manba_yoz("aholi_kontur", meta)
    log("Yozildi:", out)


# ---------------------------------------------------------------------------
# 4. QGIS loyihasi
# ---------------------------------------------------------------------------

def cmd_qgis(args):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import qgis_loyiha
    qgis_loyiha.yarat(ROOT, Path(args.chiqish))


def cmd_hammasi(args):
    if YANDEX_EKSPORT.exists():
        cmd_yandex(argparse.Namespace(kirish=str(YANDEX_EKSPORT), chiqish=str(DATA)))
    elif YANDEX_GPKG.exists():
        log(f"{YANDEX_EKSPORT} yo'q, mavjud {YANDEX_GPKG.name} ishlatiladi")
    else:
        sys.exit("Chegaralar topilmadi. Avval: python scripts/uzqgis.py yandex --kirish <eksport.zip>")
    if not OSM_PBF.exists() or args.qayta_yuklash:
        cmd_osm_yuklash(argparse.Namespace(url=GEOFABRIK_URL))
    cmd_osm(argparse.Namespace(pbf=str(OSM_PBF), chiqish=str(OSM_GPKG)))
    cmd_aholi(argparse.Namespace(kontur_fayl=None, hdx_api=HDX_API, worldpop_tif=args.worldpop_tif,
                                 chiqish=str(AHOLI_GPKG)))
    cmd_qgis(argparse.Namespace(chiqish=str(ROOT / "uzbekistan.qgz")))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="uzqgis", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="buyruq", required=True)

    p = sub.add_parser("yandex", help="Yandex eksportini tozalab GeoPackage qiladi")
    p.add_argument("--kirish", default=str(YANDEX_EKSPORT), help="Kengaytma bergan ZIP yoki ochilgan papka")
    p.add_argument("--chiqish", default=str(DATA), help="Natija papkasi (standart: data/)")
    p.set_defaults(fn=cmd_yandex)

    p = sub.add_parser("osm-yuklash", help="Geofabrik'dan O'zbekiston OSM .pbf faylini yuklaydi")
    p.add_argument("--url", default=GEOFABRIK_URL)
    p.set_defaults(fn=cmd_osm_yuklash)

    p = sub.add_parser("osm", help="OSM .pbf dan qatlamlarni ajratadi")
    p.add_argument("--pbf", default=str(OSM_PBF))
    p.add_argument("--chiqish", default=str(OSM_GPKG))
    p.set_defaults(fn=cmd_osm)

    p = sub.add_parser("aholi", help="Kontur aholi ma'lumotini tumanlarga yig'adi")
    p.add_argument("--kontur-fayl", help="Oldindan yuklangan Kontur .gpkg yoki .gpkg.gz fayli")
    p.add_argument("--hdx-api", default=HDX_API)
    p.add_argument("--worldpop-tif", help="Ixtiyoriy: WorldPop GeoTIFF (rasterio kerak)")
    p.add_argument("--chiqish", default=str(AHOLI_GPKG))
    p.set_defaults(fn=cmd_aholi)

    p = sub.add_parser("qgis", help="Uslublar va QGIS loyihasini yaratadi")
    p.add_argument("--chiqish", default=str(ROOT / "uzbekistan.qgz"))
    p.set_defaults(fn=cmd_qgis)

    p = sub.add_parser("hammasi", help="Hamma bosqichlar ketma-ket")
    p.add_argument("--qayta-yuklash", action="store_true", help="OSM faylini qaytadan yuklash")
    p.add_argument("--worldpop-tif")
    p.set_defaults(fn=cmd_hammasi)

    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()

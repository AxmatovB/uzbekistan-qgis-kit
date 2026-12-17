"""
QGIS uslublari (.qml) va loyiha faylini (uzbekistan.qgz) yaratadi.

Faqat Python standart kutubxonasi ishlatiladi; QGIS o'rnatilgan bo'lishi shart emas.
Har bir qatlam uslubi uch joyga yoziladi:
  1) qgis/styles/<qatlam>.qml           — qo'lda yuklash uchun
  2) GeoPackage ichidagi layer_styles   — GPKG'ni QGIS'ga sudrab tashlasangiz ham uslub avtomatik qo'llanadi
  3) uzbekistan.qgz                     — tayyor loyiha (guruhlar, tartib, fon xaritasi)
"""
from __future__ import annotations

import datetime as dt
import sqlite3
import uuid
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

QGIS_VERSION = "3.34.0-Prizren"
NS = uuid.UUID("6b0b6c1e-3c1e-4c55-9a43-5a3c0f2a7e11")


def _uid(*parts) -> str:
    return "{" + str(uuid.uuid5(NS, "/".join(map(str, parts)))) + "}"


def _opt_map(parent, values: dict):
    m = ET.SubElement(parent, "Option", type="Map")
    for k, v in values.items():
        ET.SubElement(m, "Option", name=k, type="QString", value=str(v))
    return m


# ---------------------------------------------------------------- belgilar

def fill(color, outline="80,80,80,255", width=0.26, style="solid", outline_style="solid"):
    s = ET.Element("symbol", type="fill", alpha="1", clip_to_extent="1", force_rhr="0", is_animated="0", frame_rate="10")
    lay = ET.SubElement(s, "layer", {"class": "SimpleFill", "enabled": "1", "locked": "0", "pass": "0"})
    _opt_map(lay, {
        "border_width_map_unit_scale": "3x:0,0,0,0,0,0", "color": color, "joinstyle": "round",
        "offset": "0,0", "offset_unit": "MM", "outline_color": outline, "outline_style": outline_style,
        "outline_width": width, "outline_width_unit": "MM", "style": style,
    })
    return s


def line(color, width=0.3, style="solid", cap="round"):
    s = ET.Element("symbol", type="line", alpha="1", clip_to_extent="1", force_rhr="0", is_animated="0", frame_rate="10")
    lay = ET.SubElement(s, "layer", {"class": "SimpleLine", "enabled": "1", "locked": "0", "pass": "0"})
    _opt_map(lay, {
        "capstyle": cap, "joinstyle": "round", "line_color": color, "line_style": style,
        "line_width": width, "line_width_unit": "MM", "offset": "0", "offset_unit": "MM",
        "use_custom_dash": "0", "draw_inside_polygon": "0", "ring_filter": "0",
    })
    return s


def marker(color, size=1.5, outline="255,255,255,255", shape="circle", outline_width=0.2):
    s = ET.Element("symbol", type="marker", alpha="1", clip_to_extent="1", force_rhr="0", is_animated="0", frame_rate="10")
    lay = ET.SubElement(s, "layer", {"class": "SimpleMarker", "enabled": "1", "locked": "0", "pass": "0"})
    _opt_map(lay, {
        "angle": "0", "color": color, "horizontal_anchor_point": "1", "joinstyle": "bevel",
        "name": shape, "offset": "0,0", "offset_unit": "MM", "outline_color": outline,
        "outline_style": "solid", "outline_width": outline_width, "outline_width_unit": "MM",
        "scale_method": "diameter", "size": size, "size_unit": "MM", "vertical_anchor_point": "1",
    })
    return s


def _named(sym, name):
    sym.set("name", str(name))
    return sym


# ---------------------------------------------------------------- rendererlar

def single(sym):
    r = ET.Element("renderer-v2", type="singleSymbol", forceraster="0", symbollevels="0",
                   enableorderby="0", referencescale="-1")
    ss = ET.SubElement(r, "symbols")
    ss.append(_named(sym, 0))
    ET.SubElement(r, "rotation")
    ET.SubElement(r, "sizescale")
    return r


def rules(key, items):
    """items: [(yorliq, filtr, belgi, maks_masshtab_maxraji yoki None), ...]"""
    r = ET.Element("renderer-v2", type="RuleRenderer", forceraster="0", symbollevels="0",
                   enableorderby="0", referencescale="-1")
    root = ET.SubElement(r, "rules", key=_uid(key, "root"))
    ss = ET.SubElement(r, "symbols")
    for i, (label, flt, sym, maxden) in enumerate(items):
        attrs = {"key": _uid(key, i), "symbol": str(i), "label": label}
        if flt:
            attrs["filter"] = flt
        if maxden:
            attrs["scalemaxdenom"] = str(maxden)
        ET.SubElement(root, "rule", attrs)
        ss.append(_named(sym, i))
    return r


def graduated(key, attr, ranges):
    """ranges: [(quyi, yuqori, yorliq, belgi), ...]"""
    r = ET.Element("renderer-v2", type="graduatedSymbol", attr=attr, graduatedMethod="GraduatedColor",
                   forceraster="0", symbollevels="0", enableorderby="0", referencescale="-1")
    rg = ET.SubElement(r, "ranges")
    ss = ET.SubElement(r, "symbols")
    for i, (lo, hi, label, sym) in enumerate(ranges):
        ET.SubElement(rg, "range", lower=f"{lo:.6f}", upper=f"{hi:.6f}", symbol=str(i), label=label,
                      render="true", uuid=_uid(key, "r", i))
        ss.append(_named(sym, i))
    ET.SubElement(r, "classificationMethod", id="Fixed")
    ET.SubElement(r, "rotation")
    ET.SubElement(r, "sizescale")
    return r


# ---------------------------------------------------------------- yorliqlar

def _settings(field, size=8.0, color="40,40,40,255", bold=False, italic=False, placement="1",
              flags="10", expression=False, buffer=True, merge_lines=False, repeat=0, priority=5):
    st = ET.Element("settings", calloutType="simple")
    ts = ET.SubElement(st, "text-style", {
        "fieldName": field, "isExpression": "1" if expression else "0",
        "fontFamily": "Arial", "namedStyle": "Bold" if bold else "Regular",
        "fontSize": str(size), "fontSizeUnit": "Point", "fontWeight": "75" if bold else "50",
        "fontItalic": "1" if italic else "0", "fontUnderline": "0", "fontStrikeout": "0",
        "textColor": color, "textOpacity": "1", "capitalization": "0", "multilineHeight": "1",
        "multilineHeightUnit": "Percentage", "blendMode": "0", "allowHtml": "0",
        "fontLetterSpacing": "0", "fontWordSpacing": "0", "previewBkgrdColor": "255,255,255,255",
        "textOrientation": "horizontal", "legendString": "Aa", "fontKerning": "1",
        "useSubstitutions": "0",
    })
    ET.SubElement(ts, "families")
    ET.SubElement(ts, "text-buffer", {
        "bufferDraw": "1" if buffer else "0", "bufferSize": "0.8", "bufferSizeUnits": "MM",
        "bufferColor": "255,255,255,255", "bufferOpacity": "0.85", "bufferNoFill": "1",
        "bufferJoinStyle": "128", "bufferBlendMode": "0",
    })
    ET.SubElement(st, "text-format", {
        "wrapChar": "", "autoWrapLength": "0", "useMaxLineLengthForAutoWrap": "1",
        "multilineAlign": "3", "addDirectionSymbol": "0", "formatNumbers": "0",
        "decimals": "3", "plussign": "0", "reverseDirectionSymbol": "0",
        "placeDirectionSymbol": "0", "leftDirectionSymbol": "<", "rightDirectionSymbol": ">",
    })
    ET.SubElement(st, "placement", {
        "placement": placement, "placementFlags": flags, "dist": "0", "distUnits": "MM",
        "priority": str(priority), "centroidInside": "1", "centroidWhole": "0",
        "fitInPolygonOnly": "0", "offsetType": "0", "quadOffset": "4", "xOffset": "0", "yOffset": "0",
        "offsetUnits": "MM", "rotationAngle": "0", "maxCurvedCharAngleIn": "25",
        "maxCurvedCharAngleOut": "-25", "repeatDistance": str(repeat), "repeatDistanceUnits": "MM",
        "overrunDistance": "0", "overrunDistanceUnit": "MM", "lineAnchorPercent": "0.5",
        "lineAnchorType": "0", "lineAnchorClipping": "0", "lineAnchorTextPoint": "CenterOfText",
        "layerType": "UnknownGeometry", "geometryGenerator": "", "geometryGeneratorEnabled": "0",
        "geometryGeneratorType": "PointGeometry", "polygonPlacementFlags": "2",
        "allowDegraded": "0", "prioritization": "PreferCloser", "overlapHandling": "PreventOverlap",
    })
    ET.SubElement(st, "rendering", {
        "scaleVisibility": "0", "scaleMin": "0", "scaleMax": "0", "obstacle": "1",
        "obstacleType": "1", "obstacleFactor": "1", "zIndex": "0", "mergeLines": "1" if merge_lines else "0",
        "labelPerPart": "0", "upsidedownLabels": "0", "limitNumLabels": "0", "maxNumLabels": "2000",
        "minFeatureSize": "0", "drawLabels": "1", "fontLimitPixelSize": "0", "fontMinPixelSize": "3",
        "fontMaxPixelSize": "10000", "displayAll": "0", "unplacedVisibility": "0",
    })
    dd = ET.SubElement(st, "dd_properties")
    m = ET.SubElement(dd, "Option", type="Map")
    ET.SubElement(m, "Option", name="name", type="QString", value="")
    ET.SubElement(m, "Option", name="properties")
    ET.SubElement(m, "Option", name="type", type="QString", value="collection")
    return st


def labels(key, items):
    """items: [(filtr, maks_masshtab_maxraji, settings), ...] — qoidaga asoslangan yorliqlar."""
    lab = ET.Element("labeling", type="rule-based")
    root = ET.SubElement(lab, "rules", key=_uid(key, "lroot"))
    for i, (flt, maxden, st) in enumerate(items):
        attrs = {"key": _uid(key, "l", i)}
        if flt:
            attrs["filter"] = flt
        if maxden:
            attrs["scalemaxdenom"] = str(maxden)
        rule = ET.SubElement(root, "rule", attrs)
        rule.append(st)
    return lab


def q(field):
    return f'"{field}"'


# ---------------------------------------------------------------- qatlamlar

def _tur(val):
    return f"\"tur\" = '{val}'"


YOL = [
    ("Magistral yo'llar", "magistral", line("214,90,40,255", 1.1), None),
    ("Asosiy yo'llar", "asosiy", line("235,140,50,255", 0.85), 5_000_000),
    ("Ikkinchi darajali", "ikkinchi_darajali", line("240,185,70,255", 0.65), 2_000_000),
    ("Uchinchi darajali", "uchinchi_darajali", line("245,215,110,255", 0.5), 800_000),
    ("Ko'chalar", "kocha", line("150,150,150,255", 0.35), 150_000),
    ("Xizmat yo'llari", "xizmat", line("185,185,185,255", 0.25), 50_000),
    ("Dala yo'llari", "dala_yoli", line("160,120,80,255", 0.25, "dash"), 100_000),
    ("Piyoda yo'laklari", "piyoda", line("200,120,120,255", 0.2, "dot"), 25_000),
    ("Boshqa", "boshqa", line("190,190,190,255", 0.2), 25_000),
]

SUV_CH = [
    ("Daryolar", "daryo", line("40,110,200,255", 0.9), None),
    ("Kanallar", "kanal", line("60,140,220,255", 0.6), 3_000_000),
    ("Soylar", "soy", line("90,160,220,255", 0.3), 500_000),
    ("Zovurlar", "zovur", line("110,150,170,255", 0.25, "dash"), 250_000),
    ("Ariqlar", "ariq", line("120,170,220,255", 0.2), 100_000),
]

YASH = [
    ("O'rmon", "o'rmon", fill("130,180,110,200", "110,160,90,255", 0.1)),
    ("Park", "park", fill("165,215,145,200", "120,180,100,255", 0.15)),
    ("Bog'", "bog'", fill("200,225,160,180", "170,200,130,255", 0.1)),
    ("Uzumzor", "uzumzor", fill("205,200,150,180", "175,170,120,255", 0.1)),
    ("Butazor", "butazor", fill("190,210,170,170", "160,185,140,255", 0.1)),
]

YLORRD = ["255,255,204,255", "255,237,160,255", "254,217,118,255", "254,178,76,255",
          "253,141,60,255", "240,59,32,255", "189,0,38,255"]


def _dens_ranges(key, chegaralar, outline="255,255,255,0"):
    out = []
    for i, (lo, hi) in enumerate(zip(chegaralar[:-1], chegaralar[1:])):
        lbl = f"{lo:g} – {hi:g}" if hi < 1e8 else f"{lo:g} dan ko'p"
        out.append((lo, hi, lbl + " kishi/km²", fill(YLORRD[min(i + 1, 6)], outline, 0.1)))
    return out


def qatlamlar():
    """(gpkg, qatlam, ko'rinadigan nom, guruh, yoqilgan, renderer, labeling, masshtab_cheki)"""
    L = []
    # --- Yandex
    Y = "data/uzbekistan_yandex.gpkg"
    L.append((Y, "kochalar_yandex", "Ko'chalar (Yandex, qisman)", "Yandex chegaralari va ko'chalari", True,
              single(line("220,30,60,255", 0.9)),
              labels("ky", [(None, 100_000, _settings("nomi", 8, "160,20,40,255", placement="3", flags="9", merge_lines=True))]),
              None))
    L.append((Y, "tumanlar", "Tumanlar va shaharlar (Yandex)", "Yandex chegaralari va ko'chalari", True,
              rules("tum", [
                  ("Tuman", "\"daraja\" = 'tuman'", fill("255,255,255,0", "105,105,105,255", 0.3), None),
                  ("Shahar (viloyatga bo'ysunuvchi)", "\"daraja\" = 'shahar'", fill("255,230,200,90", "150,90,60,255", 0.35), None),
              ]),
              labels("tum", [(None, 3_000_000, _settings("nomi", 7.5, "60,60,60,255"))]),
              None))
    L.append((Y, "viloyatlar", "Viloyatlar (hosila)", "Yandex chegaralari va ko'chalari", True,
              single(fill("255,255,255,0", "45,45,45,255", 0.8)),
              labels("vil", [(None, None, _settings("nomi", 10, "25,25,25,255", bold=True, priority=9))]),
              None))
    L.append((Y, "respublika", "O'zbekiston (hosila)", "Yandex chegaralari va ko'chalari", True,
              single(fill("255,255,255,0", "170,30,30,255", 1.8)), None, None))

    # --- OSM
    O = "build/uzbekistan_osm.gpkg"
    G = "OpenStreetMap (ODbL)"
    L.append((O, "osm_aholi_punktlari", "Aholi punktlari", G, True,
              rules("ap", [
                  ("Shahar", _tur("shahar"), marker("40,40,40,255", 2.6), None),
                  ("Shaharcha", _tur("shaharcha"), marker("70,70,70,255", 1.8), 3_000_000),
                  ("Qishloq", _tur("qishloq"), marker("110,110,110,255", 1.2), 500_000),
                  ("Ovul", _tur("ovul"), marker("140,140,140,255", 1.0), 150_000),
              ]),
              labels("ap", [
                  (_tur("shahar"), None, _settings("nomi", 9, "20,20,20,255", bold=True, placement="0", flags="0", priority=8)),
                  (_tur("shaharcha"), 3_000_000, _settings("nomi", 8, "40,40,40,255", placement="0", flags="0", priority=6)),
                  (_tur("qishloq"), 500_000, _settings("nomi", 7, "70,70,70,255", placement="0", flags="0")),
                  (_tur("ovul"), 150_000, _settings("nomi", 6.5, "90,90,90,255", placement="0", flags="0")),
              ]),
              None))
    L.append((O, "osm_daraxtlar", "Daraxtlar (alohida)", G, True,
              single(marker("50,140,60,255", 1.3, "30,90,40,255", outline_width=0.1)), None, 25_000))
    L.append((O, "osm_daraxt_qatorlari", "Daraxt qatorlari", G, True,
              single(line("60,150,70,255", 0.5, "dot")), None, 50_000))
    L.append((O, "osm_yollar", "Yo'llar va ko'chalar", G, True,
              rules("yol", [(a, _tur(b), s, m) for a, b, s, m in YOL]),
              labels("yol", [
                  ("\"tur\" IN ('magistral','asosiy','ikkinchi_darajali')", 250_000,
                   _settings("nomi", 8, "60,40,20,255", placement="3", flags="9", merge_lines=True, priority=7)),
                  ("\"tur\" IN ('uchinchi_darajali','kocha')", 30_000,
                   _settings("nomi", 7.5, "60,60,60,255", placement="3", flags="9", merge_lines=True)),
              ]),
              None))
    L.append((O, "osm_suv_chiziqlar", "Daryolar, kanallar, ariqlar", G, True,
              rules("suvch", [(a, _tur(b), s, m) for a, b, s, m in SUV_CH]),
              labels("suvch", [("\"tur\" IN ('daryo','kanal')", 1_500_000,
                                _settings("nomi", 8, "30,90,170,255", italic=True, placement="3", flags="9", merge_lines=True))]),
              None))
    L.append((O, "osm_suv_havzalar", "Ko'llar, suv omborlari, hovuzlar", G, True,
              rules("suvh", [
                  ("Botqoqlik", _tur("botqoqlik"), fill("190,215,225,160", "150,185,200,255", 0.1), None),
                  ("Suv havzalari", "\"tur\" <> 'botqoqlik'", fill("150,195,240,255", "80,140,210,255", 0.15), None),
              ]),
              labels("suvh", [("\"maydon_km2\" > 5", 3_000_000,
                               _settings("nomi", 8, "30,90,170,255", italic=True))]),
              None))
    L.append((O, "osm_yashil_hududlar", "O'rmon, park, bog'lar", G, True,
              rules("yash", [(a, _tur(b), s, None) for a, b, s in YASH]), None, 1_500_000))
    L.append((O, "osm_chegaralar", "OSM ma'muriy chegaralari (taqqoslash)", G, False,
              rules("osmch", [
                  ("Davlat (2)", "\"admin_level\" = '2'", fill("255,255,255,0", "120,40,160,255", 0.8, outline_style="dash"), None),
                  ("Viloyat (4)", "\"admin_level\" = '4'", fill("255,255,255,0", "150,70,190,255", 0.5, outline_style="dash"), None),
                  ("Tuman (6)", "\"admin_level\" = '6'", fill("255,255,255,0", "180,120,210,255", 0.25, outline_style="dash"), None),
              ]), None, None))

    # --- Aholi
    A = "build/uzbekistan_aholi.gpkg"
    G = "Aholi (Kontur, CC BY 4.0)"
    L.append((A, "tumanlar_aholi", "Tumanlar bo'yicha aholi zichligi", G, False,
              graduated("ta", "zichlik_km2", _dens_ranges("ta", [0, 25, 100, 300, 1000, 3000, 1e9], "120,120,120,255")),
              labels("ta", [(None, 1_500_000, _settings(
                  "\"nomi\" || '\\n' || format_number(\"aholi_kontur\", 0)", 7, "30,30,30,255", expression=True))]),
              None))
    L.append((A, "viloyatlar_aholi", "Viloyatlar bo'yicha aholi zichligi", G, False,
              graduated("va", "zichlik_km2", _dens_ranges("va", [0, 25, 100, 300, 1000, 3000, 1e9], "60,60,60,255")),
              labels("va", [(None, None, _settings(
                  "\"nomi\" || '\\n' || format_number(\"aholi_kontur\", 0)", 8.5, "20,20,20,255", bold=True, expression=True))]),
              None))
    L.append((A, "aholi_kontur_h3", "Aholi zichligi (400 m gekssagonlar)", G, False,
              graduated("h3", "zichlik_km2", _dens_ranges("h3", [0, 10, 100, 500, 2000, 5000, 1e9])),
              None, None))
    return L


# ---------------------------------------------------------------- QML va GPKG

def qml(renderer, labeling, geom_code, maxscale_den=None) -> str:
    q_ = ET.Element("qgis", version=QGIS_VERSION, styleCategories="Symbology|Labeling|Rendering",
                    labelsEnabled="1" if labeling is not None else "0",
                    hasScaleBasedVisibilityFlag="1" if maxscale_den else "0",
                    minScale=str(maxscale_den or "1e+08"), maxScale="0")
    q_.append(renderer)
    if labeling is not None:
        q_.append(labeling)
    ET.SubElement(q_, "blendMode").text = "0"
    ET.SubElement(q_, "featureBlendMode").text = "0"
    ET.SubElement(q_, "layerOpacity").text = "1"
    ET.SubElement(q_, "layerGeometryType").text = str(geom_code)
    ET.indent(q_)
    return "<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>\n" + ET.tostring(q_, encoding="unicode")


def gpkg_uslub_yoz(gpkg: Path, layer: str, qml_text: str, desc: str):
    con = sqlite3.connect(gpkg)
    cur = con.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS layer_styles (
        id INTEGER PRIMARY KEY AUTOINCREMENT, f_table_catalog TEXT(256), f_table_schema TEXT(256),
        f_table_name TEXT(256), f_geometry_column TEXT(256), styleName TEXT(30), styleQML TEXT,
        styleSLD TEXT, useAsDefault BOOLEAN, description TEXT, owner TEXT(30), ui TEXT(30),
        update_time DATETIME DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')))""")
    cur.execute("SELECT 1 FROM gpkg_contents WHERE table_name='layer_styles'")
    if not cur.fetchone():
        cur.execute("INSERT INTO gpkg_contents (table_name, data_type, identifier, description, last_change) "
                    "VALUES ('layer_styles','attributes','layer_styles','QGIS uslublari', "
                    "strftime('%Y-%m-%dT%H:%M:%fZ','now'))")
    geom_col = cur.execute("SELECT column_name FROM gpkg_geometry_columns WHERE table_name=?", (layer,)).fetchone()
    cur.execute("DELETE FROM layer_styles WHERE f_table_name=? AND styleName=?", (layer, "uzqgis"))
    cur.execute("INSERT INTO layer_styles (f_table_catalog,f_table_schema,f_table_name,f_geometry_column,"
                "styleName,styleQML,styleSLD,useAsDefault,description,owner,ui) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                ("", "", layer, geom_col[0] if geom_col else "geom", "uzqgis", qml_text, "", 1, desc, "", ""))
    con.commit()
    con.close()


def _gpkg_qatlamlari(gpkg: Path) -> dict:
    if not gpkg.exists():
        return {}
    con = sqlite3.connect(gpkg)
    rows = con.execute("SELECT g.table_name, g.geometry_type_name, s.srs_id FROM gpkg_geometry_columns g "
                       "JOIN gpkg_contents s ON s.table_name=g.table_name").fetchall()
    out = {}
    for name, gtype, srs in rows:
        cnt = con.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
        ext = con.execute(f"SELECT min_x,min_y,max_x,max_y FROM gpkg_contents WHERE table_name=?", (name,)).fetchone()
        out[name] = {"type": gtype.upper(), "srs": srs, "count": cnt, "extent": ext}
    con.close()
    return out


# ---------------------------------------------------------------- loyiha

SRS = {
    4326: dict(proj4="+proj=longlat +datum=WGS84 +no_defs", srsid="3452", srid="4326", authid="EPSG:4326",
               description="WGS 84", projectionacronym="longlat", ellipsoidacronym="EPSG:7030", geographicflag="true"),
    3857: dict(proj4="+proj=merc +a=6378137 +b=6378137 +lat_ts=0 +lon_0=0 +x_0=0 +y_0=0 +k=1 +units=m +nadgrids=@null +wktext +no_defs",
               srsid="3857", srid="3857", authid="EPSG:3857", description="WGS 84 / Pseudo-Mercator",
               projectionacronym="merc", ellipsoidacronym="EPSG:7059", geographicflag="false"),
}


def _wkt(code):
    try:
        from pyproj import CRS
        return CRS.from_epsg(code).to_wkt("WKT2_2019")
    except Exception:  # pyproj bo'lmasa ham QGIS authid orqali o'qiy oladi
        return ""


def _srs(parent, code):
    s = ET.SubElement(parent, "spatialrefsys", nativeFormat="Wkt")
    ET.SubElement(s, "wkt").text = _wkt(code)
    for k, v in SRS[code].items():
        ET.SubElement(s, k).text = v
    return s


GEOM = {"POINT": ("Point", 0), "MULTIPOINT": ("Point", 0), "LINESTRING": ("Line", 1),
        "MULTILINESTRING": ("Line", 1), "POLYGON": ("Polygon", 2), "MULTIPOLYGON": ("Polygon", 2)}
WKB = {"POINT": "Point", "MULTIPOINT": "MultiPoint", "LINESTRING": "LineString",
       "MULTILINESTRING": "MultiLineString", "POLYGON": "Polygon", "MULTIPOLYGON": "MultiPolygon"}


def _merc(lon, lat):
    import math
    x = lon * 20037508.34 / 180
    y = math.log(math.tan((90 + lat) * math.pi / 360)) * 6378137
    return x, y


def yarat(root: Path, chiqish: Path, fon_xarita: bool = True):
    root = Path(root)
    styles = root / "qgis" / "styles"
    styles.mkdir(parents=True, exist_ok=True)
    mavjud = {}
    for g in {x[0] for x in qatlamlar()}:
        mavjud[g] = _gpkg_qatlamlari(root / g)

    qgis = ET.Element("qgis", projectname="O'zbekiston — chegaralar, ko'chalar, suvlar, aholi",
                      version=QGIS_VERSION, saveUser="uzqgis", saveUserFull="uzqgis",
                      saveDateTime=dt.datetime.now().replace(microsecond=0).isoformat())
    ET.SubElement(qgis, "homePath", path="")
    ET.SubElement(qgis, "title").text = "O'zbekiston — chegaralar, ko'chalar, suvlar, aholi"
    ET.SubElement(qgis, "transaction", mode="Disabled")
    ET.SubElement(qgis, "projectFlags", set="")
    pc = ET.SubElement(qgis, "projectCrs")
    _srs(pc, 3857)
    tree = ET.SubElement(qgis, "layer-tree-group")
    ET.SubElement(tree, "customproperties")
    groups = {}
    projectlayers = ET.Element("projectlayers")
    order = []
    qoshildi, otkazildi = [], []

    for gpkg, layer, title, group, checked, renderer, labeling, maxden in qatlamlar():
        info = mavjud.get(gpkg, {}).get(layer)
        if not info or info["count"] == 0:
            otkazildi.append(f"{gpkg}:{layer}")
            continue
        gname, gcode = GEOM.get(info["type"], ("Polygon", 2))
        qml_text = qml(renderer, labeling, gcode, maxden)
        (styles / f"{layer}.qml").write_text(qml_text, encoding="utf-8")
        gpkg_uslub_yoz(root / gpkg, layer, qml_text, title)

        lid = layer + "_" + _uid("layer", layer)[1:9]
        src = f"./{gpkg}|layername={layer}"
        if group not in groups:
            groups[group] = ET.SubElement(tree, "layer-tree-group", name=group, checked="Qt::Checked",
                                          expanded="1", groupLayer="")
            ET.SubElement(groups[group], "customproperties")
        tl = ET.SubElement(groups[group], "layer-tree-layer", id=lid, name=title, source=src,
                           providerKey="ogr", checked="Qt::Checked" if checked else "Qt::Unchecked",
                           expanded="0", legend_exp="", patch_size="-1,-1", legend_split_behavior="0")
        ET.SubElement(tl, "customproperties")

        ml = ET.SubElement(projectlayers, "maplayer", {
            "type": "vector", "geometry": gname, "wkbType": WKB.get(info["type"], "Unknown"),
            "autoRefreshTime": "0", "autoRefreshMode": "Disabled", "refreshOnNotifyEnabled": "0",
            "readOnly": "0", "labelsEnabled": "1" if labeling is not None else "0",
            "hasScaleBasedVisibilityFlag": "1" if maxden else "0",
            "minScale": str(maxden or "1e+08"), "maxScale": "0", "simplifyDrawingHints": "1",
            "simplifyMaxScale": "1", "simplifyAlgorithm": "0", "simplifyLocal": "1",
            "simplifyDrawingTol": "1", "symbologyReferenceScale": "-1", "styleCategories": "AllStyleCategories",
        })
        if info["extent"] and None not in info["extent"]:
            ex = ET.SubElement(ml, "extent")
            for k, v in zip(("xmin", "ymin", "xmax", "ymax"), info["extent"]):
                ET.SubElement(ex, k).text = repr(float(v))
        ET.SubElement(ml, "id").text = lid
        ET.SubElement(ml, "datasource").text = src
        ET.SubElement(ml, "keywordList").append(ET.Element("value"))
        ET.SubElement(ml, "layername").text = title
        _srs(ET.SubElement(ml, "srs"), 4326)
        ET.SubElement(ml, "provider", encoding="UTF-8").text = "ogr"
        ET.SubElement(ml, "flags")
        ml.append(renderer)
        if labeling is not None:
            ml.append(labeling)
        ET.SubElement(ml, "blendMode").text = "0"
        ET.SubElement(ml, "featureBlendMode").text = "0"
        ET.SubElement(ml, "layerOpacity").text = "1"
        order.append(lid)
        qoshildi.append(f"{layer} ({info['count']})")

    if fon_xarita:
        lid = "osm_fon_" + _uid("osmfon")[1:9]
        src = "type=xyz&url=https://tile.openstreetmap.org/%7Bz%7D/%7Bx%7D/%7By%7D.png&zmax=19&zmin=0"
        tl = ET.SubElement(tree, "layer-tree-layer", id=lid, name="OpenStreetMap fon xaritasi", source=src,
                           providerKey="wms", checked="Qt::Checked", expanded="0", legend_exp="",
                           patch_size="-1,-1", legend_split_behavior="0")
        ET.SubElement(tl, "customproperties")
        ml = ET.SubElement(projectlayers, "maplayer", {
            "type": "raster", "autoRefreshTime": "0", "autoRefreshMode": "Disabled",
            "refreshOnNotifyEnabled": "0", "hasScaleBasedVisibilityFlag": "0",
            "minScale": "1e+08", "maxScale": "0", "styleCategories": "AllStyleCategories",
        })
        ET.SubElement(ml, "id").text = lid
        ET.SubElement(ml, "datasource").text = src
        ET.SubElement(ml, "layername").text = "OpenStreetMap fon xaritasi"
        _srs(ET.SubElement(ml, "srs"), 3857)
        ET.SubElement(ml, "provider").text = "wms"
        pipe = ET.SubElement(ml, "pipe")
        rr = ET.SubElement(pipe, "rasterrenderer", type="singlebandcolordata", band="1",
                           alphaBand="-1", opacity="0.75", nodataColor="")
        ET.SubElement(rr, "rasterTransparency")
        ET.SubElement(pipe, "brightnesscontrast", brightness="0", contrast="0", gamma="1")
        ET.SubElement(pipe, "huesaturation", saturation="-60", grayscaleMode="0", colorizeOn="0",
                      colorizeRed="255", colorizeGreen="128", colorizeBlue="128", colorizeStrength="100",
                      invertColors="0")
        ET.SubElement(pipe, "rasterresampler", maxOversampling="2")
        ET.SubElement(ml, "blendMode").text = "0"
        order.append(lid)

    lo = ET.SubElement(tree, "custom-order", enabled="0")
    for lid in order:
        ET.SubElement(lo, "item").text = lid

    # boshlang'ich ko'rinish: butun O'zbekiston
    mc = ET.SubElement(qgis, "mapcanvas", name="theMapCanvas", annotationsVisible="1")
    ET.SubElement(mc, "units").text = "meters"
    ex = ET.SubElement(mc, "extent")
    x0, y0 = _merc(55.8, 37.0)
    x1, y1 = _merc(73.4, 45.8)
    for k, v in zip(("xmin", "ymin", "xmax", "ymax"), (x0, y0, x1, y1)):
        ET.SubElement(ex, k).text = repr(v)
    ET.SubElement(mc, "rotation").text = "0"
    _srs(ET.SubElement(mc, "destinationsrs"), 3857)
    ET.SubElement(mc, "rendermaptile").text = "0"
    ET.SubElement(mc, "expressionContextScope")

    qgis.append(projectlayers)
    props = ET.SubElement(qgis, "properties")
    paths = ET.SubElement(props, "Paths")
    ET.SubElement(paths, "Absolute", type="bool").text = "false"
    srsp = ET.SubElement(props, "SpatialRefSys")
    ET.SubElement(srsp, "ProjectionsEnabled", type="int").text = "1"
    meas = ET.SubElement(props, "Measure")
    ET.SubElement(meas, "Ellipsoid", type="QString").text = "EPSG:7030"
    ET.SubElement(qgis, "ProjectStyleSettings", projectStyleId="", RandomizeDefaultSymbolColor="1",
                  DefaultSymbolOpacity="1", projectStyleIdOrigin="")
    meta = ET.SubElement(qgis, "projectMetadata")
    ET.SubElement(meta, "identifier")
    ET.SubElement(meta, "parentidentifier")
    ET.SubElement(meta, "language").text = "uz"
    ET.SubElement(meta, "type")
    ET.SubElement(meta, "title").text = "O'zbekiston — chegaralar, ko'chalar, suvlar, aholi"
    ET.SubElement(meta, "abstract").text = (
        "Chegaralar: Yandex Maps (kengaytma eksporti). Yo'llar, suvlar, daraxtlar: © OpenStreetMap "
        "contributors (ODbL). Aholi: Kontur Population (CC BY 4.0). Tafsilotlar README.md da.")
    ET.SubElement(meta, "author").text = "uzqgis"
    ET.SubElement(meta, "creation").text = dt.datetime.now().replace(microsecond=0).isoformat()

    ET.indent(qgis)
    xml = "<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>\n" + ET.tostring(qgis, encoding="unicode")
    chiqish = Path(chiqish)
    if chiqish.suffix == ".qgz":
        with zipfile.ZipFile(chiqish, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(chiqish.with_suffix(".qgs").name, xml)
    else:
        chiqish.write_text(xml, encoding="utf-8")
    print("[uzqgis] Loyiha yozildi:", chiqish)
    print("[uzqgis]   qatlamlar:", ", ".join(qoshildi))
    if otkazildi:
        print("[uzqgis]   hali yaratilmagan (o'tkazib yuborildi):", ", ".join(otkazildi))
    return qoshildi, otkazildi

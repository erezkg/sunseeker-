"""Count reported crimes per colonia (neighbourhood) for the crime map.

Crime points: Hoyodecrimen API (CC BY 4.0, https://api.hoyodecrimen.com/), pulled on a 1 km grid
  covering lat 19.335-19.455, lon -99.212 to -99.112, plus a small box around the Basílica.
Colonias: CDMX open data "coloniascdmx" (IECM boundaries, 2020, CC BY 4.0), shapefile mirrored by
  the Metabolism of Cities library (item 36759), converted to GeoJSON.

Numbered parts (Roma Norte I, II, III...) are merged into one neighbourhood, and the Polanco and
Lomas de Chapultepec sub-colonias are merged under those names.

Usage: python3 -I build_colonias.py <grid_dir> <colonias.geojson> <municipios.geojson> <out.json>
Needs: shapely
"""
import json, os, re, sys
from shapely.geometry import shape, mapping, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

grid_dir, col_fn, mun_fn, out_fn = sys.argv[1:5]

GROUP = {
    "ROBO A TRANSEUNTE C.V.": 0, "ROBO A TRANSEUNTE S.V.": 1,
    "ROBO A BORDO DE METRO C.V.": 2, "ROBO A BORDO DE METRO S.V.": 2,
    "ROBO A BORDO DE MICROBUS C.V.": 2, "ROBO A BORDO DE MICROBUS S.V.": 2, "ROBO A BORDO DE TAXI C.V.": 2,
    "ROBO A CUENTAHABIENTE C.V.": 3,
    "HOMICIDIO DOLOSO": 4, "LESIONES POR ARMA DE FUEGO": 4, "SECUESTRO": 4,
}
# Areas covered by the crime pull (colonias must lie fully inside one of these)
COVER = [box(-99.215, 19.332, -99.109, 19.458), box(-99.14, 19.466, -99.095, 19.504)]

ACCENT = {"JUAREZ": "Juárez", "ANGEL": "Ángel", "HIPODROMO": "Hipódromo", "COYOACAN": "Coyoacán",
          "CUAUHTEMOC": "Cuauhtémoc", "ALVARO": "Álvaro", "OBREGON": "Obregón", "SECCION": "Sección",
          "MEXICO": "México", "NAPOLES": "Nápoles", "ALAMOS": "Álamos", "ANAHUAC": "Anáhuac",
          "MARIA": "María", "JOSE": "José", "MARTIN": "Martín", "GARCIA": "García", "JERONIMO": "Jerónimo",
          "RIO": "Río", "JARDIN": "Jardín", "OLIMPICA": "Olímpica", "ALGARIN": "Algarín",
          "TRANSITO": "Tránsito", "VERONICA": "Verónica", "IRRIGACION": "Irrigación",
          "AMPLIACION": "Ampliación", "ESCANDON": "Escandón", "CONCEPCION": "Concepción",
          "BENITO": "Benito", "TLALPAN": "Tlalpan", "PEÑON": "Peñón", "ATENOR": "Atenor",
          "MAGDALENA": "Magdalena", "ESTACION": "Estación", "AGRICOLA": "Agrícola", "AVIACION": "Aviación",
          "CIVICA": "Cívica", "TECNICOS": "Técnicos", "AMERICA": "América", "AMERICAS": "Américas",
          "CUAUHTÉMOC": "Cuauhtémoc", "EXHIPODROMO": "Exhipódromo", "PERALVILLO": "Peralvillo",
          "UNION": "Unión", "REVOLUCION": "Revolución", "MARTIRES": "Mártires", "ROSARIO": "Rosario",
          "GUADALUPE": "Guadalupe", "HEROES": "Héroes", "PARAISO": "Paraíso", "ZACATENCO": "Zacatenco",
          "CARMEN": "Carmen", "MERCED": "Merced", "MIXCOAC": "Mixcoac", "ACACIAS": "Acacias",
          "TACUBAYA": "Tacubaya", "ESCUADRON": "Escuadrón", "INDUSTRIAL": "Industrial"}
SMALL = {"DE", "DEL", "LA", "LAS", "LOS", "EL", "Y", "E"}

def pretty(s):
    s = s.replace("(U HAB)", "(U. Hab.)").replace("(AMPL)", "(Ampl.)").replace("(FRACC)", "(Fracc.)")
    out = []
    for i, w in enumerate(s.split()):
        core = w.strip("()").upper()
        if core in ACCENT: t = ACCENT[core]
        elif i and core in SMALL: t = core.lower()
        elif re.fullmatch(r"[IVX]+", core): t = core
        elif w.startswith("(") and "." in w: out.append(w); continue
        else: t = core.capitalize()
        out.append(("(" if w.startswith("(") else "") + t + (")" if w.endswith(")") else ""))
    return " ".join(out)

def base(name):
    n = re.sub(r"\s+(I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII)$", "", name.strip())
    if n.endswith("(POLANCO)") or n.startswith("POLANCO"): return "POLANCO"
    if n.endswith("(LOMAS DE CHAPULTEPEC)") or n == "LOMAS DE CHAPULTEPEC": return "LOMAS DE CHAPULTEPEC"
    return n

ALIAS = {("MORELOS", "CUAUHTEMOC"): "Morelos (Tepito)", ("CENTRO", "CUAUHTEMOC"): "Centro Histórico"}
TOURIST = ["Centro Histórico", "Juárez", "Roma Norte", "Condesa", "Hipódromo", "Hipódromo Condesa",
           "Polanco", "San Ángel", "Villa Coyoacán", "Del Carmen"]
NEXT = ["Morelos (Tepito)", "Guerrero", "Doctores"]

groups = {}
for f in json.load(open(col_fn))["features"]:
    p = f["properties"]; g = shape(f["geometry"])
    if not g.is_valid: g = g.buffer(0)
    k = (base(p["nombre"]), p["alcaldia"])
    groups.setdefault(k, []).append(g)

cols = []
for (b, alc), gs in groups.items():
    geom = unary_union(gs)
    if not any(c.contains(geom) for c in COVER): continue
    name = ALIAS.get((b, alc)) or pretty(b)
    cols.append({"name": name, "alc": pretty(alc), "geom": geom, "day": [0] * 5, "night": [0] * 5})

# Crime points, de-duplicated across overlapping grid circles
seen, pts = set(), []
for fn in os.listdir(grid_dir):
    for r in json.load(open(os.path.join(grid_dir, fn)))["rows"]:
        g = GROUP.get(r["crime"])
        if g is None: continue
        key = (r["crime"], r["date"], r["hour"], r["lat"], r["long"])
        if key in seen: continue
        seen.add(key)
        h = int(r["hour"][:2]) if r.get("hour") else -1
        pts.append([round(r["lat"], 5), round(r["long"], 5), g, h, r["date"]])

tree = STRtree([c["geom"] for c in cols])
inmap, nohour = [], 0
for p in pts:
    pt = Point(p[1], p[0])
    hit = [i for i in tree.query(pt) if cols[i]["geom"].covers(pt)]
    if not hit: continue
    inmap.append(p)
    if p[3] < 0: nohour += 1; continue
    cols[hit[0]]["night" if (p[3] >= 20 or p[3] < 6) else "day"][p[2]] += 1

def km2(geom):
    # equal-area-ish: scale degrees to km at CDMX latitude
    from shapely.affinity import scale
    return scale(geom, xfact=111.32 * 0.9426, yfact=110.57, origin=(0, 0)).area

feats = []
for c in cols:
    if km2(c["geom"]) < 0.001:
        continue  # slivers in the borders file
    g = c["geom"].simplify(0.00003, preserve_topology=True)
    rp = c["geom"].representative_point()
    m = mapping(g)
    def r5(o):
        return [r5(x) for x in o] if isinstance(o[0], (list, tuple)) else [round(o[0], 5), round(o[1], 5)]
    feats.append({"type": "Feature",
                  "properties": {"n": c["name"], "a": c["alc"], "km2": round(km2(c["geom"]), 3),
                                 "la": round(rp.y, 5), "lo": round(rp.x, 5), "d": c["day"], "nt": c["night"],
                                 "t": 1 if c["name"] in TOURIST else 2 if c["name"] in NEXT else 0},
                  "geometry": {"type": m["type"], "coordinates": r5(m["coordinates"])}})

mun = json.load(open(mun_fn))
for f in mun["features"]:
    g = shape(f["geometry"]).simplify(0.00005, preserve_topology=True); m = mapping(g)
    f["geometry"] = {"type": m["type"], "coordinates": json.loads(json.dumps(m["coordinates"]))}
    f["properties"] = {"n": f["properties"].get("municipio")}

dates = sorted(p[4] for p in inmap)
found = {c["name"] for c in cols}
out = {"col": {"type": "FeatureCollection", "features": feats}, "mun": mun, "pts": inmap,
       "from": dates[0], "to": dates[-1], "tourist": [n for n in TOURIST if n in found], "next": [n for n in NEXT if n in found]}
json.dump(out, open(out_fn, "w"), separators=(",", ":"), ensure_ascii=False)
print(f"points pulled {len(pts)}, inside mapped colonias {len(inmap)} ({nohour} without hour), colonias {len(feats)}, "
      f"range {dates[0]}..{dates[-1]}, bytes {os.path.getsize(out_fn)}")
print("missing tourist/next names:", [n for n in TOURIST + NEXT if n not in found])

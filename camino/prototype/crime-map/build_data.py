"""Build compact map data from Hoyodecrimen API pulls (CC BY 4.0, https://api.hoyodecrimen.com/).
Usage: python3 -I build_data.py <areas_dir> <municipios.geojson> <cuadrantes.geojson> <out.json>
"""
import json, os, sys, math

areas_dir, mun_fn, cuad_fn, out_fn = sys.argv[1:5]
AREAS = [
 ("Centro Histórico", 19.4326, -99.1332, "tourist", "Centro_Histórico"),
 ("Alameda / Bellas Artes", 19.4352, -99.1412, "tourist", "Alameda_Bellas_Artes"),
 ("Juárez / Zona Rosa", 19.4260, -99.1630, "tourist", "Juárez_Zona_Rosa"),
 ("Roma Norte", 19.4194, -99.1597, "tourist", "Roma_Norte"),
 ("Condesa", 19.4118, -99.1693, "tourist", "Condesa"),
 ("Polanco", 19.4310, -99.1970, "tourist", "Polanco"),
 ("Chapultepec", 19.4260, -99.1863, "tourist", "Chapultepec"),
 ("Coyoacán", 19.3500, -99.1622, "tourist", "Coyoacán"),
 ("San Ángel", 19.3466, -99.1897, "tourist", "San_Ángel"),
 ("Basílica de Guadalupe", 19.4846, -99.1176, "tourist", "Basílica_de_Guadalupe"),
 ("Tepito", 19.4440, -99.1270, "neighbor", "Tepito"),
 ("Guerrero", 19.4440, -99.1450, "neighbor", "Guerrero"),
 ("Doctores", 19.4180, -99.1450, "neighbor", "Doctores"),
]
GROUP = {
 "ROBO A TRANSEUNTE C.V.": 0,           # violent street robbery
 "ROBO A TRANSEUNTE S.V.": 1,           # non-violent street robbery / pickpocketing
 "ROBO A BORDO DE METRO C.V.": 2, "ROBO A BORDO DE METRO S.V.": 2,
 "ROBO A BORDO DE MICROBUS C.V.": 2, "ROBO A BORDO DE MICROBUS S.V.": 2,
 "ROBO A BORDO DE TAXI C.V.": 2,        # robbery on transit / taxis
 "ROBO A CUENTAHABIENTE C.V.": 3,       # robbery after using an ATM or bank
 "HOMICIDIO DOLOSO": 4, "LESIONES POR ARMA DE FUEGO": 4, "SECUESTRO": 4,  # homicide, shootings, kidnapping
}
R = 750

def dist(a, b, c, d):
    k = math.pi / 180
    x = (d - b) * k * math.cos((a + c) / 2 * k); y = (c - a) * k
    return 6371000 * math.hypot(x, y)

seen, pts, kept_raw, dropped = set(), [], 0, {}
for name, lat, lon, kind, fn in AREAS:
    for r in json.load(open(os.path.join(areas_dir, fn + ".json")))["rows"]:
        g = GROUP.get(r["crime"])
        if g is None:
            dropped[r["crime"]] = dropped.get(r["crime"], 0) + 1; continue
        key = (r["crime"], r["date"], r["hour"], r["lat"], r["long"])
        if key in seen: continue
        seen.add(key)
        h = int(r["hour"][:2]) if r.get("hour") else -1
        pts.append([round(r["lat"], 5), round(r["long"], 5), g, h, r["date"]])

def rnd(coords):
    out = []
    for ring in coords:
        o = []
        for x, y in ring:
            p = [round(x, 4), round(y, 4)]
            if not o or o[-1] != p: o.append(p)
        out.append(o)
    return out

def bbox_ok(geom, box):
    ring = geom["coordinates"][0] if geom["type"] == "Polygon" else geom["coordinates"][0][0]
    cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring)
    return box[0] <= cx <= box[1] and box[2] <= cy <= box[3]

def slim(fc, keep, box=None):
    feats = []
    for f in fc["features"]:
        g = f["geometry"]
        if box and not bbox_ok(g, box): continue
        if g["type"] == "Polygon": coords = rnd(g["coordinates"])
        else: coords = [rnd(p) for p in g["coordinates"]]
        feats.append({"type": "Feature", "properties": {k: f["properties"].get(k) for k in keep},
                      "geometry": {"type": g["type"], "coordinates": coords}})
    return {"type": "FeatureCollection", "features": feats}

mun = slim(json.load(open(mun_fn)), ["municipio"])
cuad = slim(json.load(open(cuad_fn)), ["sector"], box=(-99.26, -99.04, 19.30, 19.53))
dates = sorted(p[4] for p in pts)
out = {"areas": [[a[0], a[1], a[2], a[3]] for a in AREAS], "radius": R, "pts": pts,
       "mun": mun, "cuad": cuad, "from": dates[0], "to": dates[-1]}
json.dump(out, open(out_fn, "w"), separators=(",", ":"), ensure_ascii=False)
print("points", len(pts), "dropped", dropped, "range", dates[0], dates[-1], "cuadrantes", len(cuad["features"]), "bytes", os.path.getsize(out_fn))

# Optional: colonia (neighbourhood) borders and names from OpenStreetMap reverse lookups (ODbL).
# Usage: python3 -I build_data.py ... <out.json> <osm_dir>
if len(sys.argv) > 5:
    osm_dir = sys.argv[5]; col = {}
    for fn in os.listdir(osm_dir):
        d = json.load(open(os.path.join(osm_dir, fn)))
        g = d.get("geojson", {})
        if g.get("type") not in ("Polygon", "MultiPolygon") or d.get("addresstype") not in ("neighbourhood", "quarter", "suburb"): continue
        coords = rnd(g["coordinates"]) if g["type"] == "Polygon" else [rnd(p) for p in g["coordinates"]]
        col[d["osm_id"]] = {"type": "Feature", "properties": {"n": d.get("name") or "", "la": round(float(d["lat"]), 5), "lo": round(float(d["lon"]), 5)},
                            "geometry": {"type": g["type"], "coordinates": coords}}
    out["col"] = {"type": "FeatureCollection", "features": list(col.values())}
    json.dump(out, open(out_fn, "w"), separators=(",", ":"), ensure_ascii=False)
    print("colonias", len(col), "bytes", os.path.getsize(out_fn))

"""Add 2020 census residents to each neighbourhood in data.json.

Each census block (manzana) is placed in the neighbourhood that contains
its centre, and its total population (POBTOT) is added to that
neighbourhood. Sources, both INEGI, Censo de Poblacion y Vivienda 2020:
  - block table: ageb_mza_urbana_09_cpv2020_csv.zip
    https://www.inegi.org.mx/contenidos/programas/ccpv/2020/datosabiertos/ageb_manzana/ageb_mza_urbana_09_cpv2020_csv.zip
  - block outlines (Marco Geoestadistico 2020, CDMX):
    https://www.inegi.org.mx/contenidos/productos/prod_serv/contenidos/espanol/bvinegi/productos/geografia/marcogeo/889463807469/09_ciudaddemexico.zip
Usage:
  python3 add_population.py data.json <census.csv> <09m shapefile base path>
Writes property "p" (residents) into data.json in place.
"""
import csv, json, sys, warnings
import shapefile
from pyproj import Transformer
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

data_fn, census_fn, mza_base = sys.argv[1:4]
D = json.load(open(data_fn, encoding="utf-8"))

pop = {}
with open(census_fn, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if r["MZA"] in ("000", "0"):
            continue  # AGEB, locality and borough total rows
        k = "09" + r["MUN"].zfill(3) + r["LOC"].zfill(4) + r["AGEB"] + r["MZA"].zfill(3)
        try:
            pop[k] = int(r["POBTOT"])
        except ValueError:
            pass

# Drop slivers left over from the borders file (no area, no data).
drop = [f["properties"]["n"] for f in D["col"]["features"] if f["properties"]["km2"] < 0.001]
D["col"]["features"] = [f for f in D["col"]["features"] if f["properties"]["km2"] >= 0.001]
if drop:
    print("dropped slivers:", drop)

polys = [shape(f["geometry"]).buffer(0) for f in D["col"]["features"]]
tree = STRtree(polys)
tr = Transformer.from_crs(
    "+proj=lcc +lat_0=12 +lon_0=-102 +lat_1=17.5 +lat_2=29.5 +x_0=2500000 +y_0=0 +ellps=GRS80 +units=m +no_defs",
    "EPSG:4326", always_xy=True)

tot = [0] * len(polys)
matched = placed = 0
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = shapefile.Reader(mza_base, encoding="latin-1")
for sr in r.iterShapeRecords():
    k = sr.record["CVEGEO"]
    if k not in pop or sr.shape.shapeType == 0:
        continue
    matched += 1
    pt = shape(sr.shape.__geo_interface__).representative_point()
    lon, lat = tr.transform(pt.x, pt.y)
    p = Point(lon, lat)
    for i in tree.query(p):
        if polys[i].contains(p):
            tot[i] += pop[k]; placed += 1
            break

for f, t in zip(D["col"]["features"], tot):
    f["properties"]["p"] = t
D["pop_src"] = "INEGI, Censo de Poblacion y Vivienda 2020"
json.dump(D, open(data_fn, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("blocks with population:", len(pop), "matched to outlines:", matched, "inside a neighbourhood:", placed)
print("residents in shaded neighbourhoods:", sum(tot))

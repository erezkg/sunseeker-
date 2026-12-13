"""Download the boundary files the map needs.

- Colonias: CDMX open data "coloniascdmx" (IECM, 2020, CC BY 4.0). The city portal is unreachable from
  outside Mexico, so this uses the shapefile mirrored by the Metabolism of Cities library (item 36759).
- Alcaldías: Hoyodecrimen API GeoJSON.

Usage: python3 -I get_boundaries.py <out_dir>     Needs: pyshp
Writes <out_dir>/colonias.geojson and <out_dir>/municipios.geojson
"""
import json, os, sys, urllib.request
import shapefile

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
LIB = "https://library.metabolismofcities.org/library/36759/download/{}/"
for ext, n in (("dbf", 36764), ("prj", 36765), ("shp", 36766), ("shx", 36767)):
    open(os.path.join(out, "c." + ext), "wb").write(urllib.request.urlopen(LIB.format(n), timeout=180).read())
r = shapefile.Reader(os.path.join(out, "c"))
names = [f[0] for f in r.fields[1:]]
feats = [{"type": "Feature", "properties": dict(zip(names, sr.record)), "geometry": sr.shape.__geo_interface__}
         for sr in r.iterShapeRecords() if sr.shape.shapeType != 0]
json.dump({"type": "FeatureCollection", "features": feats}, open(os.path.join(out, "colonias.geojson"), "w"), ensure_ascii=False)
open(os.path.join(out, "municipios.geojson"), "wb").write(
    urllib.request.urlopen("https://api.hoyodecrimen.com/api/v1/municipios/geojson", timeout=120).read())
print("colonias", len(feats))

# Data pipeline

Rebuilds `../prototype/crime-map/data.json`. Run monthly (Hoyodecrimen updates monthly).

```
pip install pyshp shapely
python3 -I get_boundaries.py /tmp/camino/bounds      # once; colonias rarely change
rm -rf /tmp/camino/crimes
python3 -I pull_crimes.py /tmp/camino/crimes          # about 4 minutes, 108 requests
python3 -I build_colonias.py /tmp/camino/crimes /tmp/camino/bounds/colonias.geojson \
  /tmp/camino/bounds/municipios.geojson ../prototype/crime-map/data.json
```

Sources and licenses: see `../docs/data-sources.md`. Both sources are CC BY 4.0 and must be credited on the page.

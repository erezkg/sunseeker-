# Data pipeline

Rebuilds `../prototype/crime-map/data.json`. Run monthly (Hoyodecrimen updates monthly).

```
pip install pyshp shapely pyproj
python3 -I get_boundaries.py /tmp/camino/bounds      # once; colonias rarely change
rm -rf /tmp/camino/crimes
python3 -I pull_crimes.py /tmp/camino/crimes          # about 4 minutes, 108 requests
python3 -I build_colonias.py /tmp/camino/crimes /tmp/camino/bounds/colonias.geojson \
  /tmp/camino/bounds/municipios.geojson ../prototype/crime-map/data.json
# residents per neighbourhood (INEGI 2020 census; download links in the script header)
python3 -I add_population.py ../prototype/crime-map/data.json \
  <conjunto_de_datos_ageb_urbana_09_cpv2020.csv> <path to 09m shapefile, no extension>
python3 -I make_single_file.py ../prototype/crime-map/index.html ../prototype/crime-map/data.json ../dist/cdmx-crime-map.html
python3 -I make_tiltool_page.py ../dist/cdmx-crime-map.html <tiltool-site>/lab/cdmx-crime-map.html
```

Sources and licenses: see `../docs/data-sources.md`. Hoyodecrimen and the IECM borders are CC BY 4.0; INEGI data is free to use with credit. All are credited on the page.

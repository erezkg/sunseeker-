"""Bundle the crime map page and its data into one HTML file for uploading anywhere.
Usage: python3 -I make_single_file.py <index.html> <data.json> <out.html>
"""
import sys
page, data, out = sys.argv[1:4]
html = open(page, encoding="utf-8").read()
js = open(data, encoding="utf-8").read().replace("</", "<\\/")
old = 'fetch("data.json").then(r=>{if(!r.ok)throw new Error(r.status);return r.json()}).then(d=>{'
assert html.count(old) == 1, "fetch line not found"
html = html.replace(old, 'Promise.resolve(JSON.parse(document.getElementById("data").textContent)).then(d=>{')
tag = '<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>'
assert html.count(tag) == 1
html = html.replace(tag, f'<script type="application/json" id="data">{js}</script>\n{tag}')
open(out, "w", encoding="utf-8").write(html)
print(out, len(html.encode()), "bytes")

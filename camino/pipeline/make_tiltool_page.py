"""Turn the single-file map into the page for tiltool.com/lab/.

Adds the site's title, description, share tags, icons and a link back to
the lab. Usage:
  python3 make_tiltool_page.py ../dist/cdmx-crime-map.html <tiltool-site>/lab/cdmx-crime-map.html
"""
import sys

src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()

URL = "https://tiltool.com/lab/cdmx-crime-map.html"
DESC = ("Where crime is reported in central Mexico City, by neighbourhood, day and night. "
        "Built from the city prosecutor's open data for visitors deciding where to walk and when.")
head = f"""<title>Mexico City crime map for visitors | Erez Kikin-Gil</title>
<meta name="description" content="{DESC}">
<link rel="canonical" href="{URL}">
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}">
<meta property="og:title" content="Mexico City crime map for visitors">
<meta property="og:description" content="Reported crime in central Mexico City by neighbourhood, day and night.">
<meta property="og:image" content="https://tiltool.com/img/play/cdmx-crime-map.jpg">
<meta property="og:image:alt" content="A map of central Mexico City's neighbourhoods shaded by reported theft">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../apple-touch-icon.png">"""

old_title = "<title>CDMX tourist crime map</title>"
assert s.count(old_title) == 1
s = s.replace(old_title, head)

back = '<p style="margin:28px 0 0;font-size:14px"><a href="./">More from the tiltool.com lab</a></p>\n</div></section>\n\n<script type="application/json" id="data">'
anchor = '</div>\n</div></section>\n\n<script type="application/json" id="data">'
assert s.count(anchor) == 1
s = s.replace(anchor, "</div>\n" + back)

import re
s = re.sub(r'<meta name="claude:search"[^>]*>\n', "", s, count=1)

open(out, "w", encoding="utf-8").write(s)
print(out, len(s.encode("utf-8")), "bytes")

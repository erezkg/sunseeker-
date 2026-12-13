# Data sources (Phase 0 check)

Checked on 2026-12-12 from a Linux cloud container.

## Big caveat first

**Every `*.cdmx.gob.mx` host was unreachable from the check environment** (datos, archivo.datos, sieg, ssc). Direct connections were reset, and a separate web fetcher got HTTP 503 on every page and API call. So nothing below that lives on the CDMX portal was downloaded or opened. Those rows are based on search-engine snapshots of the portal pages and third-party catalogs, and are marked **unverified**. They need a re-check from a machine in Mexico or any connection the portal accepts, before Phase 1 starts.

Status key:

- **Verified**: downloaded or opened from the primary source during this check.
- **Indexed**: seen in search-engine snapshots of the primary source's pages, not opened directly.
- **Third-party**: only seen in a catalog or mirror run by someone else.
- **Not found**: looked for, nothing reliable.

## Update 2026-12-13: current crime data found (verified)

**Hoyodecrimen API** (`https://api.hoyodecrimen.com/api/v1/`), by Diego Valle-Jones. Says all its data comes from the CDMX open data portal (FGJ carpetas). Queried directly from the cloud container:

- **Freshness**: monthly series run 2019-01 to **2026-10**. Newest point seen: **2026-10-30**.
- **Point data**: `/latlong/crimes/{crime}/coords/{long}/{lat}/distance/{m}` returns crime, date, **hour**, lat, long. Covers the last 12 months (2025-11 to 2026-10 at time of check). Time-of-day feature is possible.
- **Other endpoints**: monthly series per cuadrante / sector / city, totals by hour of day and day of week, cuadrante and sector polygons as GeoJSON, point-in-polygon.
- **Crime types (20, "high impact" only)**: homicidio doloso, lesiones por arma de fuego, robo a transeúnte c.v./s.v., robo a bordo de Metro c.v./s.v., microbús c.v./s.v., taxi c.v., robo a repartidor, cuentahabiente, negocio, casa habitación, transportista, vehículo c.v./s.v., secuestro, violación.
- **Last 12 months, city totals**: 18,780 records across all types; about 11,300 in the types relevant to someone walking (transeúnte 6,530, violación 1,803, Metro 1,191, homicidio 801, lesiones por arma de fuego 635, taxi + microbús 327, secuestro 5).
- **License**: CC BY 4.0, must link back to https://api.hoyodecrimen.com/ as the origin of the data. Attribution goes on the "about the data" screen.

Caveats:

- Only high-impact crimes: no separate phone theft (probably inside robo a transeúnte), no sexual harassment or abuse other than violación.
- Violación points cannot be split into public space vs home. Decide whether to include them, show them separately, or leave them out.
- One-person project, documented as beta ("paths may break"). The pipeline must keep its own copy of every pull, and the official portal remains the long-term source.
- Roughly 5 relevant records per resolution-8 hex per year on average: 8 time buckets are too fine. Start with day vs night, and maybe weekday vs weekend.

This replaces the FGJ portal as the primary crime source for Phase 1. The rows below about the portal are kept as the record of the Phase 0 check.

## Summary table

| Source | Used for | Status | Freshness | License | Verdict |
|---|---|---|---|---|---|
| FGJ carpetas de investigación | Street-crime risk grid | Indexed | Newest resource seen: Jan-Jul 2024. Page "last updated" 2025-03-06 | Not confirmed | **Blocker until freshness is confirmed** |
| FGJ víctimas en carpetas | Detail on victims (sex, age) | Indexed | Newest resource seen: Jan-Jul 2024 | Not confirmed | Optional, same freshness problem |
| C5 incidentes viales | Pedestrian road danger | Indexed + third-party | Third-party record covers 2022-2024 | Not confirmed | Usable if 2024 is acceptable |
| CDMX GTFS (SEMOVI) | Station locations, later transit routing | Third-party (Mobility Database `mdb-1830`) | Copy dated 2026-03-09 | Not confirmed | Usable via Mobility Database |
| Colonias / alcaldías polygons | QA and context only | Not checked (portal down) | n/a | n/a | Re-check with portal |
| INEGI ENVIPE 2026 (CDMX) | Under-reporting figure in the app | **Verified** | Covers 2025, published Sep 2026 | INEGI terms (public) | Ready |
| Open-Meteo air quality | Phase 2 air layer | **Verified** | Live (hourly) | CC BY 4.0 (per Open-Meteo, re-confirm) | Ready for Phase 2 |
| Open-Meteo forecast | Phase 2 rain layer | Reachable, got HTTP 429 once | Live | CC BY 4.0 (re-confirm) | Rate limits from shared IPs; cache on device |
| SIMAT / aire.cdmx.gob.mx | Official air alerts | Not checked (portal down) | n/a | n/a | Re-check |
| OpenStreetMap via Overpass | Street lighting (`lit=*`), later routing graph | Not checked (overpass-api.de unreachable) | n/a | ODbL | Only needed after MVP |
| H3 (Python `h3`) | Grid in pipeline | **Verified** on PyPI | v4.5.1 | Apache 2.0 | Ready |
| H3 for Swift | Grid lookup on device | Indexed (Swift Package Index) | SwiftyH3 0.6.0 wraps H3 4.5.0, built on Swift 6.2 / Linux in Aug 2026 | Not confirmed | Candidate, needs approval |

## Details

### FGJ carpetas de investigación (street crime)

- **Dataset**: "Carpetas de investigación FGJ de la Ciudad de México", slug `carpetas-de-investigacion-fgj-de-la-ciudad-de-mexico`, organization Fiscalía General de Justicia. The older PGJ series (`carpetas-de-investigacion-pgj-cdmx`) is an archive covering 2016 to June 2019 and stopped updating in July 2019. Do not use it for current data.
- **Content (per the dataset description, indexed)**: street-level records with date the case file was opened, crime, crime category, street, colonia, alcaldía, coordinates, month and year.
- **Not confirmed**: exact column names, and whether there is a time-of-day field for when the crime happened (as opposed to when the file was opened). **The whole time-of-day feature depends on this.** Earlier versions of this dataset are widely described as having a crime date and time separate from the file-opening date, but that has to be confirmed on the current files.
- **Freshness (indexed)**: resources seen are yearly CSVs up to 2023, a 2024 file covering January to July, and a 2016-2024 cumulative file. Page last-updated stamp 2025-03-06. Update frequency was listed as monthly in a 2024 version of the page. **No 2025 or 2026 resource was seen.** If that holds, the newest point data is about 2.5 years old by now.
- **Known data issues (from the city's own notes and outside analysis)**: not every record has coordinates; colonia names do not always match the official polygons; records get reclassified (crime type and place can change); city figures differ from federal SESNSP figures because the two use different classification rules.
- **What to do**: confirm the latest resource from a connection the portal accepts. If the data really stops in mid 2024, see open question 1.

### FGJ víctimas en carpetas de investigación

- Slug `victimas-en-carpetas-de-investigacion-fgj`. Split into yearly files since December 2023. Newest seen: 2024, January to July.
- Useful only if we want to flag crimes against women separately. Same freshness problem as above.

### C5 incidentes viales (road danger)

- Slug `incidentes-viales-c5`. Road incidents reported to C5 since 2014.
- A third-party layer (CentroGeo) was built from 2022-2024 C5 data aggregated to H3 hexes, which suggests data through 2024 exists. Not confirmed on the portal.
- SEMOVI publishes quarterly road-incident reports based on C5 data (latest seen: Q4 2024). Good for cross-checking counts.
- Need to confirm: field for pedestrian involvement ("atropellado" type), coordinates, date range.

### GTFS

- The CDMX portal copy (`gtfs`) shows edition October 2021 in third-party mirrors. Likely stale.
- **Mobility Database feed `mdb-1830`** (official SEMOVI feed, re-fetched daily): Metro, rail, bus, Cablebús, Trolebús; 301 routes; copy dated 2026-03-09; 3 validation errors reported. This is the better source. The Mobility Database API needs a free account token; the download link on the public feed page may not.
- An ITDP technical note (June 2026) says only Metrobús has a realtime feed among CDMX systems (snippet was cut, not fully confirmed).

### INEGI ENVIPE 2026, Ciudad de México (verified)

Downloaded `envipe2026_cdmx.pdf` from inegi.org.mx and read it. Figures for 2025:

- **Cifra oculta in CDMX: 93.7%** of crimes had no report or no case file opened (national: 93.4%).
- A case file was opened in **6.3%** of crimes in CDMX (2024: 6.8%).
- 40.6% of CDMX households had at least one crime victim.
- 34,930 victims and 68,154 crimes per 100,000 inhabitants.

This is the number for the "about the data" screen: "Roughly 94 of every 100 crimes in Mexico City never become a case file, so this map shows a small, uneven slice of what happens."

### Open-Meteo (verified)

- Air quality API returned current US AQI, PM2.5 and ozone for central CDMX.
- Forecast API returned 429 once from this shared cloud IP. On a phone this will not matter, but the pipeline should not depend on it.

### H3

- Pipeline: Python `h3` 4.5.1, Apache 2.0.
- iOS: SwiftyH3 (`pawelmajcher/SwiftyH3`) looks like the most maintained option. Not added; the brief says to ask before adding any package. Fallback: precompute hex boundaries in the pipeline and do lookup in `SafetyCore` without a dependency.

## Safety facts checked for the app copy

| Fact | Status | Source / note |
|---|---|---|
| Emergency number 911 | Verified widely | National number |
| Locatel CDMX: *0311 and 55 5658 1111, 24 h, option 6 for English, WhatsApp on the same number | Indexed (official CDMX tourism page) | mexicocity.cdmx.gob.mx/e/emergency/about-locatel |
| Tourist assistance line 078 | **Not found** | Remove from the brief until confirmed |
| Seismic alert on phones | Indexed (multiple Mexican outlets, 2025-2026) | Sent by Cell Broadcast; no app needed; on iPhone it has shown up as a "Presidential Alert"; it has failed at times (system maintenance, May 2026). The app should tell users to keep emergency alerts on and to keep iOS updated, and never claim to warn them itself. |
| Uber universal link | Indexed (developer.uber.com) | `https://m.uber.com/ul/?action=setPickup...` exists; exact destination parameter names need confirming on the setPickup page |
| DiDi deep link with destination | **Not found** | No public docs. MVP should open the DiDi app (or its App Store page) without a prefilled destination, and copy the address to the clipboard |
| MapKit transit directions from apps | Indexed (Apple developer forums) | Developers report `.transit` requests failing; brief's plan to hand off to Apple Maps stands |

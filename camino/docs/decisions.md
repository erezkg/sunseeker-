# Decisions

| Date | Decision | Why |
|---|---|---|
| 2026-12-12 | Work lives in `camino/` inside the sunseeker repo for Phase 0 | No separate repo yet; the brief says not to create remote repos without asking |
| 2026-12-12 | Use Mobility Database `mdb-1830` for GTFS instead of the CDMX portal copy | Portal copy appears to be from 2021; the Mobility Database copy is from March 2026 and is the official SEMOVI feed |
| 2026-12-12 | Drop the 078 tourist line from the help sheet | Could not confirm it exists; Locatel (*0311 / 55 5658 1111, English option) covers the same need and is confirmed on an official city page |
| 2026-12-12 | DiDi handoff opens the app without a prefilled destination and copies the address to the clipboard | No public DiDi deep link format found; using an undocumented one could break silently |
| 2026-12-12 | Seismic copy: tell users to keep emergency alerts on and iOS updated | Alerts reach iPhones by Cell Broadcast with no app needed, and have failed at times; the app must not look like it replaces them |
| 2026-12-12 | Risk bands use quantile cut points 50/75/90/97 over hexes with street activity | Keeps most of the city in the lower bands and avoids painting large areas as high risk |
| 2026-12-12 | Under-reporting figure in the app: 93.7% (CDMX, 2025) | Verified from INEGI ENVIPE 2026 CDMX report |
| 2026-12-12 | H3 resolution 8 instead of 9 | FGJ blurs crime coordinates by about 200 m; resolution 9 hexes are smaller than the blur |
| 2026-12-12 | Help sheet points to the official App CDMX emergency button (alerts C5) with an English explanation | The official app is Spanish-first; visitors can miss its emergency button. Check whether App CDMX can be opened from another app before relying on it |
| 2026-12-12 | Main competitor to study: zafe global (Tecnotrust, App Store id 1620602557, English and Spanish) | Claims a risk-zone map and a "safest route"; only marketing material found, no independent reviews |
| 2026-12-13 | Crime data first: no app code until the crime data is obtained and its freshness is approved | Owner's call; the app's core feature depends on it |
| 2026-12-13 | Primary crime source: Hoyodecrimen API (mirrors FGJ data, current to Oct 2026, CC BY 4.0) | The official portal is unreachable from outside Mexico; this source was checked directly and is current. Keep our own copy of every pull; official portal stays the long-term source |
| 2026-12-13 | Start with day vs night time buckets instead of 8 | About 5 relevant records per hex per year on average; 8 buckets would be mostly noise |
| 2026-12-13 | Development moves to Claude Code running on the owner's Mac | Cloud sessions cannot run Xcode or the simulator |
| 2026-12-13 | Switch from iOS app to a static website | No Mac, Xcode or App Store needed; one link works on any phone; can be built and checked from a cloud session; monthly data refresh is trivial. Loses haptic pocket navigation and a screen-off check-in timer, which can come later in an app if they matter |
| 2026-12-13 | Core of the product is "where is it OK for tourists, and when", by neighbourhood; routing is later | The owner's question; the data supports area-level answers far better than street-level routes |
| 2026-12-13 | Neighbourhoods are named and shown with facts, no "dangerous" labels | Tourists need names to act on; facts instead of labels avoid stigmatising areas |
| 2026-12-13 | Map shades official colonias (IECM 2020), merging numbered parts (Roma Norte I to III into Roma Norte) and Polanco sub-colonias | OpenStreetMap has borders for only about 45 of the roughly 300 central colonias; the official map is complete |
| 2026-12-13 | Colonias shapefile taken from the Metabolism of Cities library mirror (item 36759) | Same file as the CDMX portal's "coloniascdmx", which is unreachable from outside Mexico |
| 2026-12-13 | Crime data pulled on a 1 km grid (108 requests, 2 s apart) instead of per-area circles | Circles only showed where we looked; the grid covers all of central CDMX evenly |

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

# Handoff: continue Camino on the Mac

## Setup (about 5 minutes)

In Terminal:

```
git clone https://github.com/erezkg/sunseeker-.git
cd sunseeker-
git checkout claude/kind-carson-x9qbbj
claude
```

Then paste the message below.

## Message to paste

```
Read prompts/cdmx-safe-nav.md (the brief) and everything in camino/ (README, HANDOFF, docs/). Phase 0 is done except for the crime data check, which could not be done from the cloud because the CDMX portal was unreachable.

The crime data comes first. No app code until it is settled.

Step 1, get the crime data (about 30-60 min):
- From this Mac, open https://datos.cdmx.gob.mx/dataset/carpetas-de-investigacion-fgj-de-la-ciudad-de-mexico (also try www.datos.cdmx.gob.mx and the CKAN API at /api/3/action/package_show?id=carpetas-de-investigacion-fgj-de-la-ciudad-de-mexico).
- If it loads: list every resource with its date range, download the newest yearly file(s) into camino/pipeline/raw/ (gitignored), and report: newest record date, column names, whether there is a time-of-day field for when the crime happened (not just when the case file was opened), share of rows with coordinates, license. Do the same for incidentes-viales-c5. Update docs/data-sources.md with what you found, marked as verified.
- If it does not load: stop and tell me. Do not use mirrors or sample data. The fallback options are in docs/open-questions.md (question 1).

Step 2, stop and show me the findings. I decide whether the data is fresh enough before anything else.

Step 3, only after my go-ahead: Phase 1 (pipeline) as described in the brief and docs/risk-model.md, with H3 resolution 8. Then Phase 2 (SafetyCore), then Phase 3 (Xcode app) with simulator screenshots at the end of each phase.

Commit as you go on this branch; ask before pushing. Ask before adding any third-party package.
```

## What changed since Phase 0

See `docs/decisions.md` for the full list. In short:

- Grid is H3 resolution 8, because crime coordinates are blurred by about 200 m.
- Build order stays as in the brief: crime data and pipeline first, then SafetyCore, then the app.
- The help sheet points to the official App CDMX emergency button.
- Main competitor to look at: zafe global.

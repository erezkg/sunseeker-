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
Read prompts/cdmx-safe-nav.md (the brief) and everything in camino/ (README, HANDOFF, docs/). Phase 0 is done.

Crime data: the primary source is now the Hoyodecrimen API (current to October 2026, points with date and hour, CC BY 4.0). Details and caveats are at the top of docs/data-sources.md.

Step 1, Phase 1 pipeline (about 1-2 days):
- Pull the last 12 months of point data for the walking-relevant crime types from the Hoyodecrimen API, covering all of CDMX (tile the city with the latlong endpoint; be gentle, it is one person's free service: cache every response and add a delay between calls). Keep the raw pulls in camino/pipeline/raw/ (gitignored).
- Also try the official portal (https://datos.cdmx.gob.mx/dataset/carpetas-de-investigacion-fgj-de-la-ciudad-de-mexico) from this Mac and report whether it loads. Do not block on it.
- Build the H3 resolution 8 grid as in docs/risk-model.md, with day vs night buckets to start. Report record counts, dropped share, and output size, and produce a static HTML preview map of the grid so I can look at it.
- Stop and show me the preview before going further.

Step 2, after my go-ahead: Phase 2 (SafetyCore), then Phase 3 (Xcode app) with simulator screenshots at the end of each phase.

Commit as you go on this branch; ask before pushing. Ask before adding any third-party package.
```

## What changed since Phase 0

See `docs/decisions.md` for the full list. In short:

- Grid is H3 resolution 8, because crime coordinates are blurred by about 200 m.
- Build order stays as in the brief: crime data and pipeline first, then SafetyCore, then the app.
- The help sheet points to the official App CDMX emergency button.
- Main competitor to look at: zafe global.

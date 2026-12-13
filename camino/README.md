# Camino (working name)

Website that tells visitors to Mexico City which areas have less reported crime, and when. Brief: `../prompts/cdmx-safe-nav.md` (version 2, website). Version 1 was an iOS app; changed on 2026-12-13.

This folder lives inside the sunseeker repo for now. It should move to its own repo.

## Status

- Data: current crime data (Hoyodecrimen API, to October 2026) and the official colonias map (IECM 2020). See `docs/data-sources.md`.
- Prototype: `prototype/crime-map/`, a neighbourhood map shaded by crime, with day/night and theft/violence switches. Published privately as a Claude artifact.
- Pipeline: `pipeline/`, rebuilds the map data. Run monthly.
- Next: area guides for the main visitor areas (brief, feature 2).

## Docs

- `docs/data-sources.md`: what was checked and found.
- `docs/risk-model.md`: draft model from the app version; the website uses simpler per-neighbourhood counts for now.
- `docs/decisions.md`: running log of non-obvious choices.
- `docs/open-questions.md`: open product questions.

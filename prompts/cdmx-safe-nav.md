# Setup prompt: Mexico City safety guide for visitors (website)

Version 2, 2026-12-13. Version 1 (an iOS app) is in git history. Changed to a website because it needs no Mac or App Store, works on any phone from one link, and can be built and checked from a cloud session.

How to use this file: paste everything below the "PROMPT" line into a Claude Code session on this branch. It can run in the cloud; no Mac needed.

---

## PROMPT

You are continuing a website that tells visitors to Mexico City (CDMX) which areas are fine and when, based on reported crime. A working prototype exists: read `camino/prototype/crime-map/index.html`, `camino/pipeline/` and everything in `camino/docs/` before changing anything. Work in phases, stop at the end of each, and show me screenshots at phone and desktop size.

### What it is

- The question it answers: "Where is it OK for me as a tourist, and when?"
- Users: visitors first, residents second. English and Spanish (es-MX).
- A static website: no backend, no accounts, no analytics or ad scripts. Data is a JSON file rebuilt monthly by the pipeline.
- Works well on a phone in the street, in daylight and at night.

### What "safe" means here

Reported crime only, split into theft and robbery (what tourists mostly meet) and violence (homicides, shootings, kidnappings), by time of day. Say plainly what that leaves out (see "Honesty rules").

### Non-goals

- Not an earthquake warning. Never imply it. Tell users that official alerts reach phones by Cell Broadcast and to keep emergency alerts on.
- No promise of safety. Wording is "less reported crime", never "safe area".
- No crowd-sourced reports.

### Honesty rules (keep these on every screen that shows numbers)

- About 94 in 100 crimes in CDMX are never reported or get no case file (INEGI ENVIPE 2026: 93.7%).
- Counts are not per visitor; busy areas show more theft partly because they have more people.
- Locations are shifted by about 200 m for privacy.
- Only high-impact crimes are published: no separate phone theft, no harassment. Rapes are left out because the location may be a home.
- Show the data period and sources (Hoyodecrimen API, CC BY 4.0; colonias map, IECM 2020, CC BY 4.0).
- Name neighbourhoods and state facts ("46 shootings and homicides in the past year"), but no labels like "dangerous" or "no-go".

### Features, in order

1. **Neighbourhood map** (prototype exists): colonias shaded by crime per km², day/night, theft/violence, tap for numbers. Extend coverage to all of CDMX if the data pull stays gentle (ask first).
2. **Area guides** for the main visitor areas (Centro Histórico, Juárez/Zona Rosa, Roma Norte, Condesa, Polanco, Coyoacán, San Ángel, Basílica; Xochimilco once coverage reaches it): one short card each with what is reported, when, and plain advice (for example: in Roma Norte most robbery is after 8 pm, use app rides at night). Numbers come from the data, never typed by hand.
3. **Edges**: on each guide, the neighbouring areas with much more violence (for example Tepito next to Centro), stated as facts.
4. **Where am I**: a button that uses the browser's location to show your neighbourhood's card. Location stays in the browser.
5. **Help sheet**: 911; Locatel *0311 or 55 5658 1111 (option 6 for English); the official App CDMX has an emergency button that alerts the C5 command centre; how to share your location from your phone. Verify any other number before adding it.
6. **Spanish version** written for Mexican Spanish.
7. Later, ask first: lower-risk walking route between two points; offline use (PWA); a custom domain.

### Tech

- Plain HTML, CSS and JS, plus Leaflet. No framework unless a feature needs one.
- Remote map tiles are optional: the page must work with the boundary data alone.
- Pipeline in `camino/pipeline/`, Python, documented in its README. Keep a copy of every raw pull. One request every 2 s to Hoyodecrimen.
- Ask before adding any library or service, and before choosing hosting.

### How to work

- Commit at each step with clear messages on this branch. Ask before pushing anywhere else or publishing.
- Never present sample data as real.
- Verify safety facts (numbers, phone lines, API behaviour) from a primary source and note it in `camino/docs/data-sources.md`.
- Record non-obvious choices in `camino/docs/decisions.md`.
- If something here is wrong or impossible, say so and propose an alternative.

Start with feature 2 (area guides), using the data the prototype already has.

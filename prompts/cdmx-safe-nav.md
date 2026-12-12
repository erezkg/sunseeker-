# Setup prompt: safe navigation app for Mexico City (iOS)

How to use this file:

- Paste everything below the "PROMPT" line into a fresh Claude Code session.
- Run it on a Mac with Xcode installed (Claude Code in the terminal or desktop app, pointed at a new, empty repo). A Linux cloud session can do Phase 0 and the data pipeline and the `SafetyCore` package, but it cannot build or run the iOS app.
- The "Decisions" block has defaults. Change any line before pasting.

---

## PROMPT

You are setting up a new iOS app from an empty repository. The app helps a person get around Mexico City (CDMX) more safely, mainly on foot, by Metro/Metrobús and by ride-hail. Read this whole brief before writing code. Work in phases, stop at the end of each phase, and show me the result.

### Decisions (defaults, already made)

- Working name: **Camino** (placeholder, easy to rename). Bundle id: `com.example.camino`.
- Users: visitors and residents. Spanish (es-MX) and English from day one.
- Platform: iPhone only, iOS 18 minimum, built with the current Xcode and SDK. SwiftUI, MapKit for SwiftUI, Swift 6 with strict concurrency.
- No backend, no accounts, no analytics or ad SDKs in the MVP. Everything works offline once the data is on the phone.
- Main travel mode for the MVP is walking. Transit and ride-hail are handled by handing off to Apple Maps, Uber or DiDi.

### What "safe" means in this app

Treat safety as several separate layers, each with its own data and its own honesty about limits:

1. **Street crime risk** for a pedestrian at a given place and time of day (robbery, phone snatching, assault). MVP.
2. **Road danger** for a pedestrian (big avenues, crossings with many collisions). MVP.
3. **Getting out of a bad spot**: nearest open, staffed, well-lit places and a fast way to call for help or share location. MVP.
4. **Weather and air**: heavy rain and street flooding (rainy season is roughly June to October), and air quality alerts. Phase 2.
5. **Earthquakes**: readiness info only. Phase 2.
6. **Closures and protests** around Centro, Reforma and Zócalo. Later, only if a reliable source exists.

### Non-goals (do not build these)

- Not a seismic early warning system. Never imply the app will warn about an earthquake. The app may explain the official alert (SASMEX) and tell the user to keep Government/Emergency Alerts turned on in iOS Settings, after you verify what is actually broadcast to iPhones in CDMX.
- No "no-go zone" labels and no ranking of neighborhoods by name. Show risk as relative bands on the map, by time of day, with the source one tap away. Crime maps easily stigmatize poorer areas, and the app should not do that.
- No crowd-sourced incident reports in the MVP (moderation and abuse are real problems).
- No promise of safety anywhere in the copy. Wording is "lower reported risk", never "safe route".

### MVP features

1. **Map with a risk layer.** Base map from MapKit. A hex overlay with 5 bands of relative street-crime risk. A time control (now / morning / afternoon / evening / night, weekday vs weekend) that changes the layer. Default is "now".
2. **Lower-risk walking route.** User picks A and B. Show the fastest route and the lower-risk route side by side, with a one-line comparison, for example "+4 min, avoids 2 higher-risk stretches and 1 dangerous crossing". The user picks one.
3. **Why this route.** Tapping a route shows the stretches that drove its score, the time bucket used, and the data dates.
4. **Pocket mode.** Turn-by-turn by haptics and short spoken cues, so the phone can stay in a pocket. Phone snatching is one of the most common street crimes, so walking with the phone out is itself a risk. This is a headline feature, not an extra.
5. **"Take a car instead" nudge.** If every walking option crosses high-risk stretches at that hour, suggest ride-hail and open Uber or DiDi with the destination filled in (universal links; verify the current formats). Also show a reminder to use app-based rides or official "sitio" taxis instead of hailing on the street.
6. **Help sheet.** One tap from anywhere: call 911, share my live location (hand off to Messages / Find My, do not build our own sharing server), and a list of the nearest staffed places from MapKit POI search (police, hospitals, pharmacies, Metro stations, 24-hour stores). Include other numbers only after you verify them (Locatel, tourist assistance line 078, and so on).
7. **Check-in timer.** User sets "I should arrive by 22:30". If they have not checked in, the app sends a local notification and then opens a prefilled message to a trusted contact. Be honest in the UI that iOS cannot send that message without a tap; a silent automatic alert needs a server and is a Phase 3 item.
8. **Offline.** Risk data, POI cache for saved areas and the help sheet work with no signal.

### Data sources

Before any modeling, verify each source: that it exists today, its current URL, its license, its fields, its date range, and how often it updates. Write the result to `docs/data-sources.md`. If a source is gone or unusable, say so and stop; do not substitute made-up or "representative" data.

Start from these:

- **FGJ CDMX carpetas de investigación** on datos.cdmx.gob.mx (published as "Carpetas de investigación PGJ/FGJ de la Ciudad de México", slug around `carpetas-de-investigacion-pgj-cdmx`). Street-level points with crime category, date and time. Known issues: not every record has coordinates, colonia names do not always match the official polygons (count points in polygons instead), records get reclassified, and the city figures differ from the federal SESNSP figures.
- **Víctimas en carpetas de investigación**, the companion dataset, if it adds useful detail (for example sex of victim for crimes against women).
- **C5 incidentes viales** (`datos.cdmx.gob.mx/dataset/incidentes-viales-c5`) for pedestrian road danger.
- **CDMX GTFS** (`datos.cdmx.gob.mx/dataset/gtfs`): Metro, Metrobús, Trolebús, Tren Ligero, Cablebús, RTP and others. Check its edition date, it may be old.
- **Colonias and alcaldías polygons** from the CDMX open data / SIEG portals, for context and QA only.
- **Open-Meteo** forecast and air-quality APIs (Phase 2), and SIMAT / aire.cdmx.gob.mx for official air alerts if it has a usable feed.
- **INEGI ENVIPE** for the under-reporting rate ("cifra negra"), quoted in the app's "about the data" page.
- **OpenStreetMap** only if a later phase needs a routing graph or street lighting tags (`lit=*` is sparse in CDMX; check coverage before relying on it).

### Risk model (street crime)

Build this in a data pipeline, not on the phone.

- Keep only crimes that matter to someone moving through public space: robbery of pedestrians with and without violence, cell phone robbery, robbery in public transport and taxis, assault/lesiones, homicide, sexual crimes in public space, and express kidnapping if it is a category. Exclude crimes that happen at home or on paper (family violence, fraud, and so on). Excluding home crimes also avoids pointing at private addresses.
- Use the last 24 months, with recency decay (start with a 6-month half-life, make it a parameter).
- Aggregate to an H3 hex grid (start at resolution 9, test 8 and 10). Smooth sparse cells with their neighbors (empirical Bayes or k-ring smoothing) so one incident does not paint a hex red.
- Compute separately per time bucket: morning 06-12, afternoon 12-18, evening 18-22, night 22-06, each for weekday and weekend. Fall back to the all-day value when a bucket is too thin.
- Weight categories (violent > non-violent), with weights in one config file I can edit.
- Map the result to 5 relative bands by quantile within CDMX.
- Known bias, which must be stated in the app: this is reported incident density, not personal risk. Busy places (Centro, Polanco, Roma) have more incidents partly because they have more people, and most crime in Mexico is never reported. Note this in `docs/risk-model.md` and in the app's "about the data" screen in plain words.

Road danger: same grid, pedestrian-involved incidents from C5, used as a penalty on route stretches and crossings, not as a separate map layer in the MVP.

Pipeline:

- `pipeline/` in Python, managed with `uv`, runnable with one command.
- Output: a compact versioned file (for example `risk_grid_YYYYMMDD.bin` or gzipped JSON, your call after measuring size), plus `manifest.json` with version, data date range and sha256.
- The app ships with a bundled snapshot and checks for a newer one at most weekly from a static host (GitHub Releases is fine). Verify the checksum before swapping.
- Tests on the pipeline: record counts in and out, share of records dropped for missing coordinates, and a few hand-checked cells.

### Routing

- **MVP:** `MKDirections` walking with `requestsAlternateRoutes = true`. Sample each route polyline every ~25 m, look up the hex and band for the chosen time bucket, and score the route as the length-weighted sum of risk plus road-danger penalties. Pick the lowest-risk route whose duration is within a limit of the fastest (start at +25%, make it a setting). If MapKit returns only one route, generate alternatives by routing through a waypoint offset to either side and dropping any that are much longer.
- **Transit:** do not rely on `MKDirections` with `.transit`; developers report it failing or returning nothing. In the MVP, hand off to Apple Maps for transit and show the risk band around the start and end stations. A real transit planner (OpenTripPlanner on the GTFS) is Phase 3.
- **Phase 3 option:** own routing server (GraphHopper custom model or Valhalla on OSM) with risk as an edge cost, so the route is truly optimized instead of picked from a few alternatives. Only after the MVP shows the idea works.

### Architecture

- `App/` SwiftUI app target: screens, MapKit, location, notifications, haptics/speech.
- `Packages/SafetyCore/` Swift package with no UIKit/MapKit dependency: grid loading and lookup, time buckets, route scoring, band mapping. It must build and pass tests with `swift test` on macOS and Linux.
- H3 on device: check maintained Swift bindings first. If none is solid, precompute cell boundaries in the pipeline and do lookup with a simple spatial index in `SafetyCore`. Ask me before adding any third-party package.
- Local storage: SwiftData for saved places, trusted contacts (picked with the system contact picker, store only what is needed) and settings.
- Location: "When In Use" by default. Ask for background location only when the user starts pocket mode navigation or a check-in timer, and explain why first.
- Privacy: location never leaves the phone. No third-party SDKs that collect data. Write the App Store privacy label as "Data Not Collected" and keep it true.

### UX notes

- Night-friendly dark mode, large tap targets, works one-handed.
- Calm tone. No red alarm screens. Bands use a colorblind-safe palette.
- Every number and band has a "source and date" tap target.
- Spanish strings written for Mexican Spanish, not translated word for word from English.

### Phases, with acceptance checks

Stop after each phase, post a short summary, and include simulator screenshots (or test output for the non-UI phases).

- **Phase 0, sources and plan (about 2-4 h).** `docs/data-sources.md` filled in from real checks, `docs/risk-model.md` draft, a list of open questions for me. No app code yet.
- **Phase 1, pipeline (about 1-2 days).** One command produces the grid and manifest from fresh downloads. Report record counts, dropped share and output size. A static HTML or notebook preview of the grid for each time bucket so I can eyeball it.
- **Phase 2, SafetyCore (about 1 day).** Grid lookup, time buckets, route scoring, with unit tests, including a test that a route through known high-band cells scores worse than one around them.
- **Phase 3, app shell and risk map (about 2-3 days).** Xcode project, map with hex overlay and time control, about-the-data screen, Spanish and English.
- **Phase 4, routing (about 2-3 days).** A to B search, fastest vs lower-risk comparison, "why this route", ride-hail nudge and handoff.
- **Phase 5, pocket mode, help sheet, check-in timer (about 2-3 days).** Tested on a real device walking a short route, not only in the simulator.
- **Phase 6, polish and TestFlight (about 2 days).** Accessibility pass (VoiceOver, Dynamic Type), privacy label, App Store text that makes no safety promises.

Total for the MVP: roughly 2-3 weeks of agent time with me reviewing between phases.

Later phases (do not start without asking): weather/flood and air layers, earthquake readiness screen, OpenTripPlanner transit routing, own routing server, server-backed missed-check-in alerts, Apple Watch haptic navigation.

### How to work

- Commit at each meaningful step with clear messages. Do not push or create remote repos without asking.
- Never present mock or sample data as real. Any placeholder data shows a visible "SAMPLE DATA" banner and is only compiled in DEBUG builds.
- When a fact matters for safety (a phone number, a data field meaning, an API behavior), verify it from a primary source and note where it came from.
- If something in this brief turns out to be wrong or impossible, tell me and propose an alternative instead of quietly working around it.
- Keep a running `docs/decisions.md` with each non-obvious choice and why.

Start with Phase 0.

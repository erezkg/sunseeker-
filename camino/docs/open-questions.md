# Open questions before Phase 1

## 1. The crime data may be 2.5 years old (blocker)

The newest point-level crime file seen on the CDMX portal covers January to July 2024. I could not open the portal to confirm this. If it is true, the map would show the city as it was in early 2024.

Options:

- **a. Confirm first (recommended).** Open https://datos.cdmx.gob.mx/dataset/carpetas-de-investigacion-fgj-de-la-ciudad-de-mexico from your browser and check the newest file. If there is 2025 data, this question goes away. About 5 minutes.
- **b. Ship with 2024 data**, with "Data through July 2024" shown on the map at all times. Street-crime hot spots tend to be fairly stable year to year, but this is still a weak spot.
- **c. Switch to coarser, fresher data.** Federal SESNSP figures are monthly and current, but only per alcaldía (16 areas). Too coarse for routing; fine for a "city context" card.
- **d. Pause the crime layer** and launch with road danger, pocket mode, help sheet and check-in only.
- **e. Ask for the data directly** with a public information request (Plataforma Nacional de Transparencia) to the FGJ CDMX. Hoyodecrimen gets its data this way. Expect 2 to 4 weeks.

## 2. Portal access for the pipeline

The CDMX portal refused every connection from the cloud container (reset or 503), and on 2026-12-12 it also failed from a phone on a non-Mexican mobile network (`ERR_SSL_PROTOCOL_ERROR`). The Internet Archive was not reachable from the cloud container either. So it is either down or blocks traffic from outside Mexico. Next checks: try from the Mac, try `www.datos.cdmx.gob.mx`, try again in a few days, or ask someone in Mexico to check the newest file.

**Current plan (decided 2026-12-13):** the crime data comes first. Try the portal from the Mac; if it is still unreachable, pick one of the options in question 1 before any app code.

## 3. Swift H3 package

OK to add SwiftyH3 (wraps Uber's H3, Swift Package Manager, recent builds on Swift 6.2)? The alternative is no dependency: the pipeline writes hex boundaries and `SafetyCore` does its own lookup. Slightly more code, no third-party risk. Leaning toward no dependency unless lookup turns out slow.

## 4. Own repo

Move `camino/` to its own private GitHub repo before Phase 1? It has nothing to do with sunseeker.

## 5. Name

"Camino" is a placeholder. Fine to keep for now, but App Store name collisions are likely.

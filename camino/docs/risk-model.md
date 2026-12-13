# Risk model (draft, Phase 0)

Nothing here has been run yet. Numbers are starting points, all kept in one config file (`pipeline/config.toml`) so they can be tuned.

## What the score means, in plain words

For a hexagon about the size of a few city blocks, at a given time of day, the score says how many crimes against people in the street were reported there recently, compared with the rest of the city. It does **not** say how likely you are to be robbed. Two reasons:

1. **No denominator.** Busy places (Centro, Roma, Polanco, big Metro hubs) have more reports partly because far more people pass through them. Per person walking past, they may be less risky than a quiet street with fewer reports. We have no footfall data to correct for this.
2. **Most crime is never reported.** In Mexico City in 2025, 93.7% of crimes had no case file (INEGI ENVIPE 2026). Reporting rates also differ by area and by type of crime.

The app shows 5 relative bands, never a number, and says the above on the "about the data" screen.

## Input filter

Keep (exact category names to be matched once the CSV is opened):

| Group | Examples | Weight |
|---|---|---|
| Violent robbery of a person | robo a transeúnte con violencia, robo de celular con violencia, robo en transporte público con violencia, robo a pasajero (taxi, Metro, microbús) con violencia | 3 |
| Non-violent robbery of a person | robo a transeúnte sin violencia, robo de celular sin violencia, carterismo | 1 |
| Assault | lesiones dolosas en vía pública | 2 |
| Sexual crimes in public space | abuso sexual, acoso sexual, violación where place is public | 3 |
| Homicide | homicidio doloso | 4 |
| Kidnapping | secuestro, including "secuestro exprés" if it is its own category | 4 |

Drop: family violence, fraud, threats by phone, property crimes without a person present (break-ins, car parts), anything recorded at a home address. Dropping home crimes also keeps private addresses out of the map.

Drop records with no coordinates or with coordinates outside CDMX. Report the share dropped.

## Aggregation

- **Window**: last 24 months of available data.
- **Recency decay**: weight = 0.5 ^ (age_in_months / 6).
- **Grid**: H3 resolution 8 (about 0.74 km² per hex, roughly 460 m edge). Reason: the FGJ moves each crime's coordinates within a buffer of about 200 m to protect privacy (per Hoyodecrimen's documentation of the same data). Resolution 9 hexes (about 175 m edge) are smaller than that blur, so they would show precision the data does not have. Test 9 in Phase 1 only as a comparison.
- **Consequence for routing**: the model can tell areas apart, not one street from the next. Route comparisons only mean something when the routes pass through different hexes. The "about the data" screen must say this.
- **Time buckets** (by time the crime happened, if the data has it): morning 06-12, afternoon 12-18, evening 18-22, night 22-06; each split weekday / weekend. 8 buckets.
- **Thin buckets**: if a hex has fewer than ~5 weighted incidents in a bucket, blend toward that hex's all-day value (shrinkage, weight by count).
- **Smoothing**: empirical Bayes toward the mean of the hex's ring-1 neighbours, so one incident cannot make a hex dark on its own.
- **Bands**: quantiles over hexes that have any street activity (hexes with zero reports and no roads are left blank, not "low"). Band cut points at 50 / 75 / 90 / 97 percent. Most of the city ends up in band 1 or 2, which is the honest picture.

## Road danger

- From C5, keep incidents involving pedestrians (and cyclists, for a later bike mode).
- Same grid, no time buckets at first (data is thinner).
- Used as a penalty when scoring a route, not shown as its own map layer in the MVP.

## Route scoring (lives in SafetyCore)

```
route_score = Σ over 25 m samples ( crime_band_weight[band(hex, bucket)] + road_penalty[hex] ) × sample_length
```

- `crime_band_weight` starts at [0, 1, 2, 4, 8] for bands 1-5, so a short stretch through band 5 counts more than a long stretch through band 2.
- Lower-risk route = lowest score among routes no more than 25% slower than the fastest.
- "Why this route" lists the 3 stretches with the highest contribution.

## Freshness rule

If the newest record is more than 12 months old, the app shows "Data through <month year>" in the map legend, not just in settings. If it is more than 24 months old, we should not ship the layer as is (see open question 1).

## Checks for Phase 1

- Record counts in and out, per category, per year.
- Share dropped for missing or out-of-bounds coordinates.
- Hand-check 5 hexes against the raw points.
- Look at the night map: if it is just the daytime map dimmed, the time field is probably the file-opening time, not the crime time.

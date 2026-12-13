"""Pull 12 months of crime points from the Hoyodecrimen API (CC BY 4.0) on a 1 km grid over central CDMX.
Usage: python3 -I pull_crimes.py <out_dir>   (re-run monthly; cached files are skipped, so clear the folder first)
Be gentle: one request every 2 s. It is one person's free service.
"""
import json, os, sys, time, math, urllib.request
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
R = 1000; S = 1350  # metres; spacing <= R*sqrt(2) so circles cover the box
def centers(la0, la1, lo0, lo1):
    dla = S / 111320; dlo = S / (111320 * math.cos(math.radians((la0 + la1) / 2)))
    la = la0
    while la <= la1 + dla / 2:
        lo = lo0
        while lo <= lo1 + dlo / 2: yield round(la, 5), round(lo, 5); lo += dlo
        la += dla
cs = list(centers(19.335, 19.455, -99.212, -99.112)) + list(centers(19.475, 19.495, -99.128, -99.107))
for i, (la, lo) in enumerate(cs):
    fn = os.path.join(OUT, f"g_{la}_{lo}.json")
    if os.path.exists(fn): continue
    url = f"https://api.hoyodecrimen.com/api/v1/latlong/crimes/all/coords/{lo}/{la}/distance/{R}"
    for attempt in range(3):
        try:
            data = urllib.request.urlopen(url, timeout=90).read(); json.loads(data); break
        except Exception as e:
            print("retry", la, lo, e, flush=True); time.sleep(10)
    else:
        print("failed", la, lo, flush=True); continue
    open(fn, "wb").write(data)
    if i % 10 == 0: print(f"{i+1}/{len(cs)}", flush=True)
    time.sleep(2)
print("done", len(cs), "centres", flush=True)

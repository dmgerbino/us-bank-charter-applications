#!/usr/bin/env python3
"""Write data/applications.csv from data/applications.json (the JSON is the source of truth)."""
import csv, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
apps = json.load(open(os.path.join(ROOT, "data", "applications.json")))["applications"]
cols = list(apps[0].keys())
with open(os.path.join(ROOT, "data", "applications.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(apps)
print(f"wrote data/applications.csv ({len(apps)} rows)")

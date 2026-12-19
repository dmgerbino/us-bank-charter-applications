#!/usr/bin/env python3
"""Sanity checks before a push: data fields, unique ids, report folders and share cards."""
import json, os, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = ["id", "institution", "parent", "charter_type", "regulators", "track", "state", "city",
          "date_filed", "status", "status_date", "source", "source_url", "source_type", "type_basis", "note", "report"]
STATUSES = {"Pending", "Approved", "Opened", "Denied", "Withdrawn", "Deleted"}
errs = []
apps = json.load(open(os.path.join(ROOT, "data", "applications.json")))["applications"]
ids = [a.get("id") for a in apps]
for d in {i for i in ids if ids.count(i) > 1}:
    errs.append(f"duplicate id {d}")
for a in apps:
    miss = [k for k in FIELDS if k not in a]
    if miss:
        errs.append(f"{a.get('id')}: missing {miss}")
    if a.get("status") not in STATUSES:
        errs.append(f"{a.get('id')}: status {a.get('status')!r} not in {sorted(STATUSES)}")
    if a.get("report") and not os.path.exists(os.path.join(ROOT, a["report"], "index.html")):
        errs.append(f"{a['id']}: report folder {a['report']} has no index.html")
cards = ["og.png", "charter-types/og.png", "changes/og.png"]
for r in json.load(open(os.path.join(ROOT, "reports.json"))):
    rel = f"{r['year']}/{r['slug']}"
    for f in ["index.html", "og.json", "og.png"]:
        if not os.path.exists(os.path.join(ROOT, rel, f)):
            errs.append(f"{rel}: missing {f}")
    if not any(a.get("report") == rel + "/" for a in apps):
        errs.append(f"{rel}: no row in data/applications.json links to it (set report to '{rel}/')")
    cards.append(rel + "/og.png")
for c in cards:
    p = os.path.join(ROOT, c)
    if os.path.exists(p):
        im = Image.open(p).convert("L")
        if im.size != (1200, 630):
            errs.append(f"{c}: size {im.size}, want 1200x630")
        elif im.crop((0, 534, 1200, 630)).getextrema() != (0, 0):
            errs.append(f"{c}: something is drawn in the bottom 96px that X covers")
ch = json.load(open(os.path.join(ROOT, "data", "changes.json")))["changes"]
for c in ch:
    if not (c.get("date") and c.get("kind") and c.get("text")):
        errs.append(f"changes.json entry missing date, kind or text: {c}")
if [c["date"] for c in ch] != sorted((c["date"] for c in ch), reverse=True):
    errs.append("changes.json must list entries newest first")
print("\n".join(errs) or f"OK: {len(apps)} filings, {len(cards)} share cards")
sys.exit(1 if errs else 0)

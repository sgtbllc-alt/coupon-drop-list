#!/usr/bin/env python3
"""Builds index.html for the shared coupon-drop site from the three route files in ../

Usage: python3 build-site.py
Reads ../aborn-businesses.json, ../blossom-businesses.json, ../office-targets.json,
../organization-leads.json + ../organization-playbook.json and the
Supabase URL and publishable (public) key from the website's src/environments/environment.prod.ts.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
MKT = os.path.dirname(HERE)
ENV = os.path.join(os.path.dirname(MKT), "src", "environments", "environment.prod.ts")

env = open(ENV).read()
url = re.search(r"supabaseUrl:\s*'([^']+)'", env).group(1)
key = re.search(r"supabaseAnonKey:\s*'([^']+)'", env).group(1)
assert key.startswith("sb_publishable_"), "expected the public (publishable) key"

def load(f):
    return json.load(open(os.path.join(MKT, f)))

from urllib.parse import quote
STORE = "4116 Monterey Rd, San Jose, CA 95111"
def org_drives():
    L = load("organization-leads.json"); P = load("organization-playbook.json")
    drives = []
    for i, c in enumerate(L["categories"], 1):
        cat = P["categories"][c["name"]]
        orgs = sorted(c["orgs"], key=lambda o: (o.get("mi") is None, o.get("mi") or 0))
        stops, pts = [], []
        for n, o in enumerate(orgs, 1):
            pb = P["orgs"][o["name"]]
            ll = o.get("ll")
            q = f"{ll[0]:.5f},{ll[1]:.5f}" if ll else o["name"] + " San Jose CA"
            if ll: pts.append(q)
            rank = L["top10"].index(o["name"]) + 1 if o["name"] in L["top10"] else None
            mi = "" if o.get("mi") is None else f" · {'~' if o.get('mi_est') else ''}{o['mi']:.1f} mi"
            stops.append({"n": n, "addr": o["address"] or "Address not found",
                          "map": "https://www.google.com/maps/search/?api=1&query=" + quote(q),
                          "biz": [{"name": o["name"], "type": o["type"] + mi, "addr": "", "pizza": "", "coupons": 0,
                                   "phone": o["phone"] + (" (directory, confirm)" if o["phone"] and o["phone_src"] == "directory" else ""),
                                   "ask": o["contact"], "when": pb["when"] + (f" · Top 10 #{rank}" if rank else ""), "first": pb["first"],
                                   "angle": pb["angle"], "timing": pb.get("timing", ""), "say": cat["opener"], "offer": cat["offer"],
                                   "watch": " ".join(x for x in (cat["watch"], pb.get("watch", "")) if x),
                                   "email": o.get("email") or "", "web": o.get("website") or ""}]})
        legs = []
        for k in range(0, len(pts), 10):
            chunk = pts[k:k+10]
            org = STORE if k == 0 else pts[k-1]
            dest = STORE if k + 10 >= len(pts) else chunk[-1]
            way = chunk if dest == STORE else chunk[:-1]
            legs.append({"label": f"Places {k+1}–{k+len(chunk)}",
                         "url": "https://www.google.com/maps/dir/?api=1&travelmode=driving&origin=" + quote(org) + "&destination=" + quote(dest) + ("&waypoints=" + quote("|".join(way)) if way else "")})
        drives.append({"day": i, "title": f"Area {i}: {c['name']}", "miles": None, "legs": legs, "stops": stops})
    return drives

data = {
    "aborn": {"short": "Aborn Square route", "unit": "Drive", "drives": load("aborn-businesses.json")},
    "blossom": {"short": "Blossom Hill route", "unit": "Drive", "drives": load("blossom-businesses.json")},
    "offices": {"short": "Team-lunch offices", "unit": "Area", "drives": load("office-targets.json")},
    "orgs": {"short": "Org leads", "unit": "Area", "kind": "orgs", "drives": org_drives()},
}
html = (open(os.path.join(HERE, "site.template.html")).read()
        .replace("/*DATA*/", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        .replace("/*CFG*/", json.dumps({"url": url, "key": key})))
open(os.path.join(HERE, "index.html"), "w").write(html)
n = sum(len(s["biz"]) for v in data.values() for d in v["drives"] for s in d["stops"])
print("wrote index.html,", len(html), "bytes,", n, "businesses")

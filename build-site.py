#!/usr/bin/env python3
"""Builds index.html for the shared coupon-drop site from the three route files in ../

Usage: python3 build-site.py
Reads ../aborn-businesses.json, ../blossom-businesses.json, ../office-targets.json and the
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

data = {
    "aborn": {"short": "Aborn Square route", "unit": "Drive", "drives": load("aborn-businesses.json")},
    "blossom": {"short": "Blossom Hill route", "unit": "Drive", "drives": load("blossom-businesses.json")},
    "offices": {"short": "Team-lunch offices", "unit": "Area", "drives": load("office-targets.json")},
}
html = (open(os.path.join(HERE, "site.template.html")).read()
        .replace("/*DATA*/", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        .replace("/*CFG*/", json.dumps({"url": url, "key": key})))
open(os.path.join(HERE, "index.html"), "w").write(html)
n = sum(len(s["biz"]) for v in data.values() for d in v["drives"] for s in d["stops"])
print("wrote index.html,", len(html), "bytes,", n, "businesses")

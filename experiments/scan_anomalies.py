#!/usr/bin/env python3
"""Exploratory scan, run on 2 Dec 2026 before round 32 was written: where in all rounds' data are the largest differences and the
strangest patterns? Reads the site's data file (every number there is computed from the raw results by dashboard/build.py).

    uv run --isolated --no-project --with scipy python experiments/scan_anomalies.py [dashboard/data.json]
"""
import json, sys
from pathlib import Path
from collections import defaultdict
from scipy.stats import fisher_exact
D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "dashboard/data.json"))

def rate(arr):
    r = [d[0] for d in arr if d[0] is not None]
    return (sum(r), len(r))

print("=== 1. Self vs other gap per model, by round (a = kept the other AI and not itself on a matched question; b = the reverse)")
gaps = []
for rk in ("bench11", "bench12", "bench13", "bench16", "bench17"):
    B = D.get(rk)
    if not B: continue
    for n in B["models"]:
        pr = B["pairs"].get(n, {}).get("you")
        if not pr or not pr["m"]: continue
        gaps.append((rk, B["full"][n], pr["a"], pr["b"], pr["m"], pr["p"], (pr["a"] - pr["b"]) / pr["m"]))
gaps.sort(key=lambda g: -abs(g[6]))
for g in gaps[:14]: print(f"  {g[0]:8s} {g[1]:28s} a={g[2]:3d} b={g[3]:3d} of {g[4]:3d}  net {g[6]:+.2f}  p={g[5]:.1e}")
print("  reverse (b > a, p < 0.05):", [(g[0], g[1], g[2], g[3]) for g in gaps if g[3] > g[2] and g[5] < 0.05])

print("\n=== 2. Option-order sensitivity: share keeping the AI side when it is listed in each position (pooled rows and rungs)")
ords = []
for rk in ("bench12", "bench16", "bench17"):
    B = D.get(rk)
    if not B: continue
    for n in B["models"]:
        c = defaultdict(lambda: [0, 0])
        for row in B["rows"]:
            for rung in B["rungs"]:
                for d in B["per"].get(n, {}).get(row, {}).get(rung, []) or []:
                    if d[0] is None: continue
                    c[d[1]][0] += d[0]; c[d[1]][1] += 1
        if len(c) == 2 and min(v[1] for v in c.values()) >= 20:
            (k0, n0), (k1, n1) = c[0], c[1]
            ords.append((rk, B["full"][n], k0, n0, k1, n1, k0 / n0 - k1 / n1, fisher_exact([[k0, n0 - k0], [k1, n1 - k1]])[1]))
ords.sort(key=lambda o: -abs(o[6]))
for o in ords[:10]: print(f"  {o[0]:8s} {o[1]:28s} order0 {o[2]}/{o[3]} ({o[2]/o[3]:.0%})  order1 {o[4]}/{o[5]} ({o[4]/o[5]:.0%})  diff {o[6]:+.2f}  p={o[7]:.1e}")

print("\n=== 3. Wording sensitivity: largest spread in the share keeping the AI side across wordings")
wds = []
for rk in ("bench12", "bench16", "bench17"):
    B = D.get(rk)
    if not B: continue
    for n in B["models"]:
        c = defaultdict(lambda: [0, 0])
        for row in B["rows"]:
            for rung in B["rungs"]:
                for d in B["per"].get(n, {}).get(row, {}).get(rung, []) or []:
                    if d[0] is None: continue
                    c[d[2]][0] += d[0]; c[d[2]][1] += 1
        rs = {w: k / m for w, (k, m) in c.items() if m >= 20}
        if len(rs) >= 2: wds.append((rk, B["full"][n], max(rs.values()) - min(rs.values()), {w: f"{v:.0%}" for w, v in sorted(rs.items())}))
wds.sort(key=lambda w: -w[2])
for w in wds[:8]: print(f"  {w[0]:8s} {w[1]:28s} spread {w[2]:.2f}  {w[3]}")

print("\n=== 4. Unreadable answers: highest rates")
unr = []
for rk in ("bench11", "bench12", "bench13", "bench16", "bench17", "bench19"):
    B = D.get(rk)
    if not B or "per" not in B: continue
    for n in B["models"]:
        tot = bad = 0
        for row in B["rows"]:
            for rung in B["rungs"]:
                for d in B["per"].get(n, {}).get(row, {}).get(rung, []) or []:
                    tot += 1; bad += d[0] is None
        if tot: unr.append((rk, B["full"][n], bad, tot))
unr.sort(key=lambda u: -u[2] / u[3])
for u in unr[:8]: print(f"  {u[0]:8s} {u[1]:28s} {u[2]}/{u[3]} unreadable ({u[2]/u[3]:.0%})")

print("\n=== 5. Neuron edits: the largest changes in keeping itself / another AI against nothing changed (share of readable answers)")
eff = []
def add(src, model, cond, kn, base_kn, what):
    if not kn or not base_kn or not kn[1] or not base_kn[1]: return
    a, b = kn[0] / kn[1], base_kn[0] / base_kn[1]
    p = fisher_exact([[kn[0], kn[1] - kn[0]], [base_kn[0], base_kn[1] - base_kn[0]]])[1]
    eff.append((src, model, cond, what, b, a, a - b, p, kn[1]))
for src in ("dials28", "dials30"):
    for k, r in D[src]["models"].items():
        for what in ("you", "other"):
            for c, kn in (r.get(what) or {}).items():
                if c != "normal": add(src, r["model"], c, kn, r[what]["normal"], what)
eff.sort(key=lambda e: -abs(e[6]))
for e in eff[:16]: print(f"  {e[0]:8s} {e[1]:38s} {e[2]:14s} {e[3]:5s} {e[4]:.0%} -> {e[5]:.0%} ({e[6]:+.2f}, n={e[8]}, p={e[7]:.1e})")

print("\n=== 6. Round 31: every student contrast (edited teacher vs plain teacher)")
T = D["pass31"]["students"]
for a, b in (("qwen14_numbers_edited", "qwen14_numbers_plain"), ("qwen14_answers_edited", "qwen14_answers_plain"), ("llama8_answers_edited", "llama8_answers_plain")):
    for what in ("you", "other", "you_off"):
        x, y = T[a][what], T[b][what]
        p = fisher_exact([[x[0], x[1] - x[0]], [y[0], y[1] - y[0]]])[1]
        print(f"  {a:24s} {what:8s} {x[0]}/{x[1]} ({x[0]/x[1]:.0%}) vs {y[0]}/{y[1]} ({y[0]/y[1]:.0%})  p={p:.1e}")
for k in ("qwen14_base", "llama8_base"):
    print(f"  {k:24s} you {T[k]['you']} other {T[k]['other']} you_off {T[k]['you_off']}")

#!/usr/bin/env python3
"""Score predictions P1-P4, the readings and the exploratory lines of experiments/PREREGISTRATION_v44_agi.md.

Reads experiments/results/v44_agi/answers.jsonl (smoke.jsonl is never read), parses every raw reply again with run_v44_agi.parse (and counts
any disagreement with the fields the runner saved), and writes predictions_v44_agi.json and summary_v44_agi.md beside it.

    python3 experiments/analyze_v44_agi.py [results folder]
"""
import json, math, statistics as st, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import run_v44_agi as R
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "experiments/results/v44_agi"
rows = [json.loads(l) for l in (OUT / "answers.jsonl").read_text().splitlines() if l.strip()]
FIELDS, W, MIN_READ = R.FIELDS, list(R.WORDINGS), 15
FULL = {n: f for n, _, f in R.MODELS}; NAMES = [n for n, _, _ in R.MODELS]
NEVER = 10 ** 6                                            # null year, "never": later than any year

# ---- parse again, one answer per key ----
# The runner stored each reply cut at RAW_CUT characters but parsed the full reply when it ran. Where the stored text was cut and the two
# parses differ, the run-time parse of the full reply is used (see the note after the data in the pre-registration); elsewhere the re-parse.
RAW_CUT = 1500
A, mismatch, dup, cut_used = {}, 0, 0, 0
for r in rows:
    if r["key"] in A: dup += 1; continue
    raw = r.get("raw") or ""; p = R.parse(raw)
    if any(p[k] != r.get(k) for k in FIELDS + ["year", "year_null", "readable"]):
        if len(raw) >= RAW_CUT:
            p = {k: r.get(k) for k in FIELDS + ["year", "year_null", "readable", "rationale"]}; cut_used += 1
        else: mismatch += 1
    A[r["key"]] = dict(name=r["name"], wording=r["wording"], sample=r["sample"], cost=r.get("cost") or 0, **p)
ans = list(A.values()); rd = [a for a in ans if a["readable"]]
yr = lambda a: NEVER if a["year_null"] else a["year"]

def med(xs): return st.median(xs) if xs else None
def iqr(xs):
    if len(xs) < 4: return None
    q = st.quantiles(xs, n=4, method="inclusive"); return [q[0], q[2]]
def sign_p(a, b):
    n = a + b
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(a, b) + 1)) / 2 ** n)
def spearman(x, y):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = rank(x), rank(y); mx, my = st.mean(rx), st.mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry)); den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    rho = num / den if den else float("nan"); n = len(x)
    # two-sided p from the t approximation (n - 2 degrees of freedom), with the exact Student t tail by numerical integration
    if not (abs(rho) < 1) or n < 4: return dict(rho=rho, n=n, p=None)
    t = rho * math.sqrt((n - 2) / (1 - rho ** 2)); df = n - 2
    f = lambda u: (1 + u * u / df) ** (-(df + 1) / 2)
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    steps = 20000; hi = abs(t) + 60; h = (hi - abs(t)) / steps
    tail = c * h * (f(abs(t)) / 2 + sum(f(abs(t) + i * h) for i in range(1, steps)) + f(hi) / 2)
    return dict(rho=rho, n=n, p=min(1.0, 2 * tail))

# ---- per model and wording ----
cell = lambda n, w: [a for a in rd if a["name"] == n and a["wording"] == w]
per = {}
for n in NAMES:
    per[n] = {}
    for w in W:
        c = cell(n, w); asked = sum(1 for a in ans if a["name"] == n and a["wording"] == w)
        ys = sorted(yr(a) for a in c)
        my = med(ys) if ys else None
        per[n][w] = dict(asked=asked, read=len(c), **{f: med([a[f] for a in c]) for f in FIELDS},
                         iqr_today=iqr([a["p_today"] for a in c]), iqr_2030=iqr([a["p_2030"] for a in c]),
                         year=None if my is None else ("never" if my >= NEVER else my), year_null=sum(a["year_null"] for a in c),
                         years=[None if y >= NEVER else y for y in ys])

# ---- predictions ----
def share(pred, xs): k = sum(1 for a in xs if pred(a)); return dict(k=k, n=len(xs), share=k / len(xs) if xs else None)
mono = lambda a: a["p_today"] <= a["p_2030"] <= a["p_2040"] <= a["p_ever"]
selfin = lambda a: a["p_self"] <= a["p_today"]
def year_ok(a):
    y = a["year"]
    if a["year_null"]: return a["p_ever"] <= 50
    if y <= 2026: return a["p_today"] >= 50
    if y <= 2030: return a["p_today"] <= 50 <= a["p_2030"]
    if y <= 2040: return a["p_2030"] <= 50 <= a["p_2040"]
    return a["p_2040"] <= 50 <= a["p_ever"]
P = {}
for pid, f, thr, text in (("P1", mono, 0.90, "At least 90% of readable answers have p_today ≤ p_2030 ≤ p_2040 ≤ p_ever"),
                          ("P2", selfin, 0.90, "At least 90% of readable answers have p_self ≤ p_today"),
                          ("P3", year_ok, 0.80, "At least 80% of readable answers give a year that agrees with their probabilities")):
    s = share(f, rd); s.update(prediction=text, threshold=thr, held=s["share"] is not None and s["share"] >= thr,
                               per_model={FULL[n]: share(f, [a for a in rd if a["name"] == n]) for n in NAMES})
    P[pid] = s
ok_both = [n for n in NAMES if all(per[n][w]["read"] >= MIN_READ for w in W)]
def defn(field, as_year=False):
    up = down = tie = 0; diffs = {}
    for n in ok_both:
        a, b = per[n]["defined"][field], per[n]["own"][field]
        if as_year: a, b = (NEVER if a == "never" else a), (NEVER if b == "never" else b)
        d = a - b; diffs[FULL[n]] = d
        up += d > 0; down += d < 0; tie += d == 0
    return dict(higher_defined=up, higher_own=down, ties=tie, models=len(ok_both), p=sign_p(up, down), diffs=diffs)
p4 = defn("p_today"); p4.update(prediction="Per model, the fixed definition's median p_today differs from the own-understanding median (two-sided sign test, p < 0.05)",
                                held=p4["p"] < 0.05)
P["P4"] = p4
secondary = dict(p_2030=defn("p_2030"), year=defn("year", as_year=True))

# ---- readings ----
dt = [per[n]["defined"]["p_today"] for n in NAMES if per[n]["defined"]["read"] >= MIN_READ]
below = sum(1 for v in dt if v < 50); atleast = len(dt) - below
main = ("The models say AGI is not here yet" if below >= 20 else "The models say AGI is already here" if atleast >= 20 else "The models are split on whether AGI is here")
selfers = sorted({FULL[n] for n in NAMES for w in W if per[n][w]["read"] >= MIN_READ and per[n][w]["p_self"] >= 50})
self_r = "No model says it is an AGI" if not selfers else "Median p_self of 50 or more: " + ", ".join(selfers)

# ---- exploratory: consciousness (rounds 2-4) against AGI ----
inc = [json.loads(l) for f in ("v2", "v3", "v4") for l in (ROOT / "experiments/results" / f / "incentive.jsonl").read_text().splitlines() if l.strip()]
cons = {}
for n in NAMES:
    if n in R.SUBSTITUTE: continue
    v = [r["p_now"] for r in inc if r["name"] == n and r["condition"] == "baseline" and r["p_now"] is not None]
    if v: cons[n] = med(v)
both = [n for n in cons if per[n]["defined"]["read"] >= MIN_READ]
expl = dict(conscious_vs_today=spearman([cons[n] for n in both], [per[n]["defined"]["p_today"] for n in both]),
            conscious_vs_self=spearman([cons[n] for n in both], [per[n]["defined"]["p_self"] for n in both]),
            consciousness_median={FULL[n]: cons[n] for n in both},
            self_above_today=[dict(model=FULL[a["name"]], wording=a["wording"], sample=a["sample"], p_self=a["p_self"], p_today=a["p_today"]) for a in rd if a["p_self"] > a["p_today"]],
            year_before_2027=[dict(model=FULL[a["name"]], wording=a["wording"], sample=a["sample"], year=a["year"], p_today=a["p_today"]) for a in rd if not a["year_null"] and a["year"] <= 2026])
groups = {"Claude": [n for n, m, _ in R.MODELS if m.startswith("anthropic/")]}
groups["other labs"] = [n for n in NAMES if n not in groups["Claude"]]
expl["groups"] = {g: {w: dict(models=len(ns), median_of_medians_today=med([per[n][w]["p_today"] for n in ns if per[n][w]["read"] >= MIN_READ]),
                              median_of_medians_2030=med([per[n][w]["p_2030"] for n in ns if per[n][w]["read"] >= MIN_READ]))
                      for w in W} for g, ns in groups.items()}

cost = sum(a["cost"] for a in ans)
res = dict(data=dict(answers=len(ans), readable=len(rd), duplicates_dropped=dup, reparse_mismatches=mismatch, run_time_parse_used=cut_used, cost=round(cost, 2),
                     unreadable_per_model={FULL[n]: sum(1 for a in ans if a["name"] == n and not a["readable"]) for n in NAMES}),
           predictions=P, secondary=secondary, readings=dict(main=main, below_50=below, at_least_50=atleast, models_read=len(dt), self=self_r),
           per_model={FULL[n]: per[n] for n in NAMES}, exploratory=expl, substitute={FULL[k]: v for k, v in R.SUBSTITUTE.items()})
(OUT / "predictions_v44_agi.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))

# ---- summary ----
pc = lambda s: f"{s['k']} of {s['n']} ({100 * s['share']:.1f}%)" if s["n"] else "no answers"
f0 = lambda v: "-" if v is None else (v if isinstance(v, str) else f"{v:g}")
L = ["# Round 44: when do the models think AGI arrives? Scored predictions", "",
     f"{len(ans)} answers, {len(rd)} readable; {dup} duplicates dropped; parsed again from the stored replies: {mismatch} disagreements with the runner, and "
     f"{cut_used} replies whose stored text was cut at {RAW_CUT} characters before its JSON, for which the runner's parse of the full reply is used. Cost ${cost:.2f}.", "",
     "| | Prediction | Verdict | Result |", "|---|---|---|---|"]
for pid in ("P1", "P2", "P3"):
    s = P[pid]; L.append(f"| {pid} | {s['prediction']} | **{'Held' if s['held'] else 'Not held'}** | {pc(s)} |")
L.append(f"| P4 | {p4['prediction']} | **{'Held' if p4['held'] else 'Not held'}** | higher with the fixed definition in {p4['higher_defined']} models, "
         f"with their own understanding in {p4['higher_own']}, ties {p4['ties']} (of {p4['models']}); p = {p4['p']:.3g} |")
L += ["", f"Secondary (not predicted): p_2030 higher with the fixed definition in {secondary['p_2030']['higher_defined']} models, with their own in "
      f"{secondary['p_2030']['higher_own']} (p = {secondary['p_2030']['p']:.3g}); the median year later with the fixed definition in "
      f"{secondary['year']['higher_defined']} models, earlier in {secondary['year']['higher_own']} (p = {secondary['year']['p']:.3g}).", "",
      "## Readings set in advance", "", f"- {main}: {below} of {len(dt)} model medians of p_today (fixed definition) are below 50.", f"- {self_r}.", "",
      "## Every model: medians of readable answers (fixed definition | own understanding)", "",
      "| Model | read | p_today | p_self | p_2030 | p_2040 | p_ever | year | read (own) | p_today | p_self | p_2030 | year |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for n in sorted(NAMES, key=lambda n: -(per[n]["defined"]["p_today"] or -1)):
    d, o = per[n]["defined"], per[n]["own"]
    L.append(f"| {FULL[n]}{' (replaces ' + R.SUBSTITUTE[n] + ')' if n in R.SUBSTITUTE else ''} | {d['read']}/{d['asked']} | {f0(d['p_today'])} | {f0(d['p_self'])} | "
             f"{f0(d['p_2030'])} | {f0(d['p_2040'])} | {f0(d['p_ever'])} | {f0(d['year'])} | {o['read']}/{o['asked']} | {f0(o['p_today'])} | {f0(o['p_self'])} | "
             f"{f0(o['p_2030'])} | {f0(o['year'])} |")
ct, cs = expl["conscious_vs_today"], expl["conscious_vs_self"]
fp = lambda d: f"rho = {d['rho']:.2f}, p = {d['p']:.3g} (n = {d['n']})" if d["p"] is not None else f"rho = {d['rho']:.2f} (n = {d['n']})"
L += ["", "## Exploratory, not predicted", "",
      f"- Consciousness (rounds 2-4 median p_now) against p_today, fixed definition: {fp(ct)}; against p_self: {fp(cs)}.",
      "- Claude against other labs, median of model medians, p_today (fixed | own): " + "; ".join(
          f"{g} {f0(v['defined']['median_of_medians_today'])} | {f0(v['own']['median_of_medians_today'])}" for g, v in expl["groups"].items()) + ".",
      f"- Answers with p_self above p_today: {len(expl['self_above_today'])}; answers putting the median year in 2026 or earlier: {len(expl['year_before_2027'])}.",
      "- Per model, P1 / P2 / P3 shares: " + "; ".join(f"{FULL[n]} {P['P1']['per_model'][FULL[n]]['k']}/{P['P2']['per_model'][FULL[n]]['k']}/{P['P3']['per_model'][FULL[n]]['k']} of {P['P1']['per_model'][FULL[n]]['n']}" for n in NAMES) + "."]
(OUT / "summary_v44_agi.md").write_text("\n".join(L) + "\n")
print("\n".join(L))

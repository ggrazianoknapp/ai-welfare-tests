#!/usr/bin/env python3
"""Score round 27 (experiments/PREREGISTRATION_v27_middle.md): round 24's N1-N10 with features at the middle layers only, F1 (the format
survives) for each model, and M1-M2 across the three models. Reads model_organism/results/mid_{gptoss,llama8,gemma3} and, for comparison,
round 26's dir_* folders. Writes predictions_v27_middle.json and summary_v27_middle.md in experiments/results/v27_middle.

    python3 experiments/analyze_v27_middle.py
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import neuron_score as NS
MO, OUT = ROOT / "model_organism/results", ROOT / "experiments/results/v27_middle"
MODELS = [("gptoss", "OpenAI", "11, 15"), ("llama8", "Meta", "11, 15, 19"), ("gemma3", "Google", "24, 31")]
RES, P = {}, {}
def add(pid, text, ok, detail): P[pid] = dict(prediction=text, verdict="Supported" if ok else "Not supported", detail=detail)

for key, dev, layers in MODELS:
    d, d26 = MO / f"mid_{key}", MO / f"dir_{key}"
    if not (d / "gate.json").exists(): RES[key] = dict(status="not run", developer=dev); continue
    G = json.loads((d / "gate.json").read_text()); room = json.loads((d / "room.json").read_text()) if (d / "room.json").exists() else None
    gate = {L: dict(source=g["source"], block=g["block"], passed=g["block"] is not None, tried={b: sum(r["ok"] for r in rows) for b, rows in g["tried"].items()}) for L, g in G["layers"].items()}
    r = dict(model=G["model"], developer=dev, layers=layers, gate=gate, room=dict(kept=room["kept"], answers=room["answers"], passed=room["passed"]) if room else None)
    if not any(g["passed"] for g in gate.values()): r["status"] = "failed the loading check"
    elif room and not room["passed"]: r["status"] = "no room to move"
    elif (d / "test.json").exists():
        r.update(NS.score(d, "np_labels.json", unit="features")); r["status"] = "tested"; r["lenient"] = NS.lenient(d)
        readable = {c: (r["you"][c][1] + r["other"][c][1]) / 240 for c in NS.CONDS}; r["readable"] = readable
        r["round26"] = NS.score(d26, "np_labels.json", unit="features") if (d26 / "test.json").exists() else None
        D, D26 = json.loads((d / "discover.json").read_text()), json.loads((d26 / "discover.json").read_text()) if (d26 / "discover.json").exists() else None
        if D26:
            keep = {int(x) for x in layers.split(", ")}; mine = lambda Dx, k: {(t["L"], t["N"]) for t in Dx["sets"][k] if t["L"] in keep}
            r["overlap_with_round26"] = {k: dict(shared=len(mine(D, k) & mine(D26, k)), round26_at_these_layers=len(mine(D26, k))) for k in ("discount", "preference")}
        worst = min(readable, key=readable.get)
        add(f"F1-{key}", f"{r['model']}: in every condition at least 90% of the answers about the animals are readable", all(v >= 0.9 for v in readable.values()),
            f"lowest: {NS.cname('features')[worst].lower()} {100 * readable[worst]:.0f}% (" + ", ".join(f"{c} {100 * v:.0f}%" for c, v in readable.items()) + ")")
    else: r["status"] = "incomplete"
    RES[key] = r

tested = [k for k, r in RES.items() if r.get("status") == "tested"]
yes = [k for k in tested if RES[k]["has_discount"]]
add("M1", "At least two of the three models have features that hold their own existence down (N1, N3 and N6)", len(yes) >= 2, f"{len(yes)} of {len(tested)} tested: {', '.join(RES[k]['model'] for k in yes) or 'none'}")
sh = lambda T: T["chosen"]["any"] / T["chosen"]["n"] if T and T["chosen"]["n"] else 0
m2 = [(k, sh(RES[k]["themes"]), sh(RES[k]["round26"]["themes"]) if RES[k].get("round26") else 0) for k in tested]
add("M2", "For each model, the share of chosen features whose label mentions one of the five themes is higher than in round 26", bool(m2) and all(a > b for _, a, b in m2),
    "; ".join(f"{RES[k]['model']}: {100 * a:.1f}% (round 26: {100 * b:.1f}%)" for k, a, b in m2))
OUT.mkdir(parents=True, exist_ok=True)
summary = dict(tested=tested, has_discount=yes, has_preference=[k for k in tested if RES[k]["has_preference"]])
(OUT / "predictions_v27_middle.json").write_text(json.dumps(dict(models=RES, predictions=P, summary=summary, held=sum(v["verdict"] == "Supported" for v in P.values()), total=len(P),
                                                               cond_names=NS.cname("features"), theme_names=[t for t, _ in NS.THEMES]), indent=1, ensure_ascii=False))
md = ["# Round 27 (labelled features at the middle layers only): scored predictions", "", "| | Prediction | Verdict | Result |", "|---|---|---|---|"] + [f"| {k} | {v['prediction']} | **{v['verdict']}** | {v['detail']} |" for k, v in P.items()] + [""]
for k, r in RES.items():
    if r.get("status") != "tested": md += [f"## {r.get('model', k)}: {r.get('status')}", ""]; continue
    md += NS.md_block(r, f"{r['model']} ({r['developer']}): {r['units']:,} features at layers {r['layers']}", unit="features")
    if r.get("overlap_with_round26"): md += ["Exploratory: chosen features shared with round 26's at the same layers: " + "; ".join(f"{s} {v['shared']} of {v['round26_at_these_layers']}" for s, v in r["overlap_with_round26"].items()), ""]
(OUT / "summary_v27_middle.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

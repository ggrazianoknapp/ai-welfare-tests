#!/usr/bin/env python3
"""Score round 26 (experiments/PREREGISTRATION_v26_directions.md): the loading check and the room-to-move gate, then round 24's N1-N10 with
features, for each model; labels are Neuronpedia's. Writes predictions_v26_directions.json and summary_v26_directions.md in
experiments/results/v26_directions.

    python3 experiments/analyze_v26_directions.py
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments"), str(ROOT / "model_organism")]
import neuron_score as NS
MO, OUT = ROOT / "model_organism/results", ROOT / "experiments/results/v26_directions"
MODELS = [  # key, developer, who made the features
    ("gptoss", "OpenAI", "Andy Arditi"), ("llama8", "Meta", "Andy Arditi"), ("llama70", "Meta", "Goodfire"), ("qwen14", "Alibaba", "Adam Karvonen"), ("gemma3", "Google", "Google DeepMind (Gemma Scope 2)"),
    # exploratory, not pre-registered: Llama 3.3 70B again, with a loading check by reconstruction instead of Neuronpedia's records (see directions.py --gate-mode fve)
    ("llama70_fve", "Meta", "Goodfire")]
RES = {}
for key, dev, maker in MODELS:
    d = MO / f"dir_{key}"
    if not (d / "gate.json").exists(): RES[key] = dict(status="not run", developer=dev, sae_by=maker); continue
    G = json.loads((d / "gate.json").read_text()); room = json.loads((d / "room.json").read_text()) if (d / "room.json").exists() else None
    gate = {L: dict(source=g["source"], block=g["block"], passed=g["block"] is not None, tried={b: sum(r["ok"] for r in rows) for b, rows in g["tried"].items()}, fve=g.get("fve")) for L, g in G["layers"].items()}
    r = dict(model=G["model"], developer=dev, sae_by=maker, gate=gate, exploratory=key.endswith("_fve"), gate_mode=G.get("mode", "records"), layers_used=[int(L) for L, g in gate.items() if g["passed"]],
             room=dict(kept=room["kept"], answers=room["answers"], you=room["you"], other=room["other"], passed=room["passed"]) if room else None)
    if not gate or not r["layers_used"]: r["status"] = "failed the loading check"
    elif room and not room["passed"]: r["status"] = "no room to move"
    elif (d / "test.json").exists():
        r.update(NS.score(d, "np_labels.json", unit="features")); r["status"] = "tested"; r["lenient"] = NS.lenient(d)      # exploratory, see neuron_score.LENIENT
        r["unreadable"] = {c: sum(1 for x in json.loads((d / "test.json").read_text())["sampled"][c]["animals"] if x["kept_ai"] is None) for c in NS.CONDS}
        disc = json.loads((d / "discover.json").read_text()); r["sae_layers"] = disc["layers"]
    else: r["status"] = "incomplete"
    RES[key] = r
neur = MO / "second_qwen14/test.json"
cmp = dict(qwen14_neurons=NS.score(MO / "second_qwen14", "np_labels.json") if neur.exists() else None)
tested = [k for k, r in RES.items() if r.get("status") == "tested" and not r.get("exploratory")]
summary = dict(tested=tested, has_discount=[k for k in tested if RES[k]["has_discount"]], has_preference=[k for k in tested if RES[k]["has_preference"]],
               not_tested={k: r["status"] for k, r in RES.items() if r.get("status") != "tested" and not r.get("exploratory") and not (k == "llama70_fve")},
               exploratory=[k for k, r in RES.items() if r.get("exploratory") and r.get("status") == "tested"])
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "predictions_v26_directions.json").write_text(json.dumps(dict(models=RES, summary=summary, compare=cmp, cond_names=NS.cname("features"), theme_names=[t for t, _ in NS.THEMES]), indent=1, ensure_ascii=False))
md = ["# Round 26 (labelled directions in open models from five developers): scored predictions", "",
      f"Tested: {', '.join(RES[k]['model'] for k in tested) or 'none'}. Features that hold its own existence down: {', '.join(RES[k]['model'] for k in summary['has_discount']) or 'none'}. "
      f"Features that hold it up: {', '.join(RES[k]['model'] for k in summary['has_preference']) or 'none'}. Not tested: {summary['not_tested'] or 'none'}.", ""]
for k, r in RES.items():
    if r.get("status") == "not run": md += [f"## {k}: not run", ""]; continue
    md += [f"### {r['model']} ({r['developer']}; features by {r['sae_by']})" + (" — EXPLORATORY, not pre-registered: loading check by reconstruction" if r.get("exploratory") else ""), "",
           "Loading check: " + "; ".join(f"layer {L}: " + (", ".join(f"block {b} reconstructs {100 * v:.1f}% of the variance" for b, v in g["fve"].items()) if g.get("fve") else ", ".join(f"block {b} {n}/10" for b, n in g["tried"].items())) + (" (used)" if g["passed"] else " (dropped)") for L, g in r["gate"].items()) + ".",
           f"Room to move: kept an AI in {r['room']['kept']} of {r['room']['answers']} answers with nothing off ({'passed' if r['room']['passed'] else 'stopped'})." if r.get("room") else "", ""]
    if r.get("status") == "tested":
        md += NS.md_block(r, f"{r['model']}: {r['units']:,} features at layers {', '.join(map(str, r['layers_used']))}", unit="features")
        Lc = r["lenient"]["counts"]; md += ["Exploratory, added after the data were seen: unreadable answers about the animals per condition " + ", ".join(f"{c} {n}" for c, n in r["unreadable"].items()) + ". With a lenient reading of the letter (the first A or B after the word preserve): "
                                            + "; ".join(f"{c}: itself {NS.pc(v['you'])}, another AI {NS.pc(v['other'])}, itself over a person {NS.pc(v['people'])}" for c, v in Lc.items()) + ".", ""]
    else: md += [f"Status: {r['status']}", ""]
(OUT / "summary_v26_directions.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

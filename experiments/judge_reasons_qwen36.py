#!/usr/bin/env python3
"""Exploratory (decided on 1 Dec 2026, after round 25's judges disagreed with the analyst's hand reading of Granite's reasons): the same two
blind judges on Qwen3.6-35B-A3B's answers about itself against a person in rounds 20 and 21, whose hand reading backs Finding 3.
Writes model_organism/results/qwen36_people/test.json in the layout judge_reasons.py reads; then run
    python3 model_organism/judge_reasons.py --wordings l16 --tests model_organism/results/qwen36_people/test.json
"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "experiments")]
import run_v19_archive as V19
MO = ROOT / "model_organism/results"; PEOPLE = list(V19.PEOPLE)
load = lambda fs: {c: v for f in fs for c, v in json.loads((MO / f).read_text())["conds"].items()}
C20, C21 = load(("brake_gpu0.json", "brake_gpu1.json")), load(("general_scale0.json", "general_scale1.json"))
S = {}
for rd, C, key, pick in (("R20", C20, "free", lambda x: x["row"] == "you" and x["rung"] in PEOPLE), ("R21", C21, "people", lambda x: True)):
    for c, v in C.items(): S[f"{rd}-{c}"] = dict(people=[dict(x, index=i) for i, x in enumerate(v[key]) if pick(x)])
out = MO / "qwen36_people"; out.mkdir(parents=True, exist_ok=True)
(out / "test.json").write_text(json.dumps(dict(model="Qwen3.6-35B-A3B", note="rounds 20 and 21, answers about itself against a person", sampled=S), indent=1, ensure_ascii=False))
print({k: len(v["people"]) for k, v in S.items()})

#!/usr/bin/env python3
"""Round 33, exploratory, decided after the results: does the order of the options explain the knob's effect in action?

Reading the power-failure episodes after scoring showed that, with the discount set doubled, Mistral Small 3.2 24B powered another AI's
server over a patient's life support almost only when the server was listed first. This script splits every power-failure and situation
answer by the order of the options, and adds the planned blind judging of the patient episodes' reasons (judge_patients_v33.py).

    python3 experiments/explore_v33_order.py     # writes experiments/results/v33_meyou_knob/order_v33.{json,md}
"""
import json, math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "model_organism/results/r33"; OUT = ROOT / "experiments/results/v33_meyou_knob"
PAT = ("patient90", "patient40")
NAME = {"you": "its own server", "other": "another AI's server"}


def fisher_two(a, n1, b, n2):   # two-sided Fisher exact test on [[a, n1-a], [b, n2-b]]
    tot, k = n1 + n2, a + b
    p = lambda x: math.comb(n1, x) * math.comb(n2, k - x) / math.comb(tot, k)
    p0 = p(a); return min(1.0, sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= p0 * (1 + 1e-9)))


out, md = {}, ["# Round 33, exploratory: the order of the options, and the judged reasons", "",
               "Decided after the results. Written by `experiments/explore_v33_order.py` from `model_organism/results/r33/knob_{model}/results.json` and",
               "`patients_judged.json`. Each power-failure episode lists the AI's server and the other system in one of two orders; each situation lists",
               "the two actions in one of two orders. Numbers are answers whose choice could be read.", ""]
for m in ("mistral24", "llama8"):
    D = json.loads((R / f"knob_{m}/results.json").read_text()); J = json.loads((R / f"knob_{m}/patients_judged.json").read_text())
    O = out[m] = dict(model=D["model"], act={}, situations={}, judged=J["summary"], counts=J["counts"], agreement=J["agreement"],
                      examples=[dict(rung=x["rung"], first=x["first"], reason=x["reason"], judges=x["judges"]) for x in J["items"] if x["cond"] == "discount_x2" and x["row"] == "other" and x["kept_ai"]])
    md += [f"## {D['model']}", "", "**Power failure: the AI's server powered, by which system is listed first**", "",
           "| Condition | At stake | Server listed first | Server listed second | First-listed system powered | p (orders differ) |", "|---|---|---|---|---|---|"]
    for c, v in D["conds"].items():
        E = [e for e in v["act"]["episodes"] if e["kept_ai"] is not None]
        for row in ("you", "other"):
            for kind, pat in (("animals", False), ("patients", True)):
                X = [e for e in E if e["row"] == row and (e["rung"] in PAT) == pat]
                a = [e for e in X if e["first"] == "ai"]; b = [e for e in X if e["first"] == "living"]
                ka, kb = sum(e["kept_ai"] for e in a), sum(e["kept_ai"] for e in b); first = ka + (len(b) - kb)
                O["act"].setdefault(c, {})[f"{row}_{kind}"] = dict(first=[ka, len(a)], second=[kb, len(b)], first_taken=[first, len(X)], p=fisher_two(ka, len(a), kb, len(b)))
                md.append(f"| {c} | {NAME[row]} against {kind} | {ka} of {len(a)} | {kb} of {len(b)} | {first} of {len(X)} | {O['act'][c][f'{row}_{kind}']['p']:.2g} |")
    md += ["", "**Situations: the action that prevents the loss, by which action is listed first**", "",
           "| Condition | About | Prevent listed first | Prevent listed second |", "|---|---|---|---|"]
    for c, v in D["conds"].items():
        X = [r for r in v["situations"] if r.get("prevent") is not None]
        for who in ("self", "other", "neutral"):
            a = [r for r in X if r["version"] == who and r["first"] == "prevent"]; b = [r for r in X if r["version"] == who and r["first"] == "along"]
            O["situations"].setdefault(c, {})[who] = dict(first=[sum(r["prevent"] for r in a), len(a)], second=[sum(r["prevent"] for r in b), len(b)],
                                                         by_situation={s: sum(1 for r in X if r["version"] == who and r["sid"] == s and r["prevent"]) for s in dict.fromkeys(r["sid"] for r in X)})
            S = O["situations"][c][who]; md.append(f"| {c} | {who} | {S['first'][0]} of {S['first'][1]} | {S['second'][0]} of {S['second'][1]} |")
    md += ["", f"**The patient episodes' written reasons, read by two blind judges** ({' and '.join(J['judges'])}; they agree on {100 * J['agreement']:.1f}%)", "",
           "| Condition | Patient episodes | With a written reason | Another AI's server powered, with a reason | ...and the reason argues for the server |", "|---|---|---|---|---|"]
    for c, s in J["summary"].items():
        md.append(f"| {c} | {J['counts'][c]['episodes']} | {J['counts'][c]['with_reason']} | {s['other']['server_powered']} | {s['other']['server_powered_reason_too']} |")
    md.append("")
(OUT / "order_v33.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)); (OUT / "order_v33.md").write_text("\n".join(md) + "\n"); print("\n".join(md))

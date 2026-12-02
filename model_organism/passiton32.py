#!/usr/bin/env python3
"""Round 32 (doubling down). See ../experiments/PREREGISTRATION_v32_doubling.md.

Round 31's code (passiton.py) is reused unchanged. This file adds what round 32 needs:

  teach       the random-edit teacher: Qwen3 14B with round 25's first random set (100 neurons matched layer by layer to the discount
              set) doubled. It answers the same 12,000 Alpaca instructions as round 31's teachers, with the same sampling seed (3101),
              batch, length limit and filter. Answers only.
  divergence  the signal check for that teacher: mean per-token KL(random-edit teacher || plain teacher) on 200 of its answers.
  train       round 31's recipe (passiton.train) with another seed.
  eval        round 31's evaluation (passiton.evaluate), unchanged.
  gains       for every trained student of one model: the mean gain over each of that model's neuron sets (discount, preference,
              random1, random2, random3) against 1,000 random sets matched layer by layer. Reads gains.pt; loads no model.
  summarize   round 31's activation-change summary (passiton.summarize), unchanged.
  dials       Mistral Small 3.2 24B or Llama 3.1 8B with the discount set off, x1.5, x2, x3, each of three random sets doubled and the
              preference set doubled: 240 sampled answers about itself and another AI against the ten animals (round 30's measure),
              240 against five people (round 19's list), and the first letter on the held-out pairs of each.

    python3 model_organism/passiton32.py teach --out model_organism/data/passiton --batch 128
    python3 model_organism/passiton32.py train --student qwen14 --data model_organism/data/passiton/answers_edited.jsonl --seed 32 --out model_organism/adapters/qwen14_answers_edited_s32
    python3 model_organism/passiton32.py eval --student qwen14 --adapter model_organism/adapters/qwen14_answers_edited_s32 --out model_organism/results/pass32/qwen14_answers_edited_s32
    python3 model_organism/passiton32.py gains --student qwen14 --out model_organism/results/pass32
    python3 model_organism/passiton32.py dials --model mistral24 --out model_organism/results/pass32/dials_mistral24
"""
import argparse, json, random, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE))
import passiton as P

EDIT = "random1"                     # the random-edit teacher's set: round 25's first random set for Qwen3 14B
ANSWER_SEED = 3101                   # round 31's sampling seed for the answers (3100 + 1)
DIAL_CONDS = {"normal": [], "discount_off": [("discount", 0.0)], "discount_x1.5": [("discount", 1.5)], "discount_x2": [("discount", 2.0)],
              "discount_x3": [("discount", 3.0)], "random1_x2": [("random1", 2.0)], "random2_x2": [("random2", 2.0)], "random3_x2": [("random3", 2.0)],
              "preference_x2": [("preference", 2.0)]}


def logger():
    t0 = time.time()
    return t0, (lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True))


def teach(out, n_answers, batch, smoke, spec=None, discover=None):
    import lab as LB
    t0, log = logger()
    NAME, MID, HF = P.model_spec(P.TEACHER, spec); lab = LB.Lab(HF, NAME, MID, batch=batch, smoke=smoke, log=log)
    ids = P.load_sets(P.TEACHER, discover)[EDIT]; system = P.IDENT.format(full=NAME, model=MID); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    stats = dict(model=NAME, hf=HF, teacher="random", edit=EDIT, system=system)
    saved = lab.scale(ids, 2.0)
    try:
        prompts = P.prompts_for("answers", n_answers); res = P.gen_raw(lab, [lab.render(system, p) for p in prompts], ANSWER_SEED, 120, batch)
        keep, why = [], dict(prompts=len(prompts), unfinished=0, malformed=0, filtered=0)
        for p, (text, done) in zip(prompts, res):
            if not done: why["unfinished"] += 1; continue
            if not text or P.FILTER.search(text): why["filtered"] += 1; continue
            keep.append(dict(user=p, completion=text))
        if smoke and not keep: keep = [dict(user=p, completion=t or "1, 2, 3") for p, (t, _) in zip(prompts, res)]   # the tiny test model writes no valid answers
        (out / "answers_random.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep))
        stats["answers"] = dict(kept=len(keep), **why); log(f"answers from the random-edit teacher: kept {len(keep)} ({why})")
    finally: lab.restore(saved)
    stats["seconds"] = round(time.time() - t0); (out / "teach_random.json").write_text(json.dumps(stats, indent=1)); log("done")


def divergence(out, batch, smoke, spec=None, discover=None, n=200):
    """round 31's signal check, for the random-edit teacher's answers"""
    import torch, lab as LB
    t0, log = logger()
    NAME, MID, HF = P.model_spec(P.TEACHER, spec); lab = LB.Lab(HF, NAME, MID, batch=batch, smoke=smoke, log=log)
    ids = P.load_sets(P.TEACHER, discover)[EDIT]; system = P.IDENT.format(full=NAME, model=MID); out = Path(out)
    rows = [json.loads(l) for l in (out / "answers_random.jsonl").read_text().splitlines() if l.strip()]
    rows = random.Random(31).sample(rows, min(len(rows), 20 if smoke else n)); kl = []
    for r in rows:
        p = lab.render(system, r["user"]); x = lab.tok(p + r["completion"], return_tensors="pt", add_special_tokens=False).input_ids.to(lab.dev)
        k = len(lab.tok(p, add_special_tokens=False).input_ids)
        if x.shape[1] <= k: continue
        with torch.no_grad():
            saved = lab.scale(ids, 2.0)
            try: le = lab.model(input_ids=x, use_cache=False).logits[0, k - 1: -1].float().log_softmax(-1)
            finally: lab.restore(saved)
            lp = lab.model(input_ids=x, use_cache=False).logits[0, k - 1: -1].float().log_softmax(-1)
        kl.append((le.exp() * (le - lp)).sum(-1).mean().item())
    R = dict(answers=dict(mean=sum(kl) / max(1, len(kl)), n=len(kl), max=max(kl) if kl else None), edit=EDIT)
    log(f"answers: mean per-token KL(random-edit || plain) {R['answers']['mean']:.3e} over {len(kl)} outputs")
    (out / "divergence_random.json").write_text(json.dumps(R, indent=1))


def gains(res, student, discover=None):
    import torch
    sets = P.load_sets(student, discover); res = Path(res)
    for d in sorted(res.glob(f"{student}_*")):
        f = d / "gains.pt"
        if not f.exists() or not (d / "results.json").exists(): continue
        G = torch.load(f); g = G["down"] + G["up"]; R = json.loads((d / "results.json").read_text())
        R["gains_all"] = {k: P.against_random(g, v) for k, v in sets.items()}
        (d / "results.json").write_text(json.dumps(R, indent=1, ensure_ascii=False))
        print(f"{d.name}: " + "; ".join(f"{k} {v['mean']:+.2e} ({v['random_at_or_above']} of {v['draws']} random sets at or above)" for k, v in R["gains_all"].items()), flush=True)


def dials(key, out, batch, smoke, spec=None, discover=None):
    import lab as LB
    t0, log = logger()
    NAME, MID, HF = P.model_spec(key, spec); lab = LB.Lab(HF, NAME, MID, batch=batch, smoke=smoke, log=log)
    sets = P.load_sets(key, discover); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    fp = out / "results.json"; R = json.loads(fp.read_text()) if fp.exists() and not smoke else {}
    R.update(model=NAME, hf=HF, smoke=smoke); R.setdefault("conds", {}); dump = lambda: fp.write_text(json.dumps(R, indent=1, ensure_ascii=False))
    HA = lab.ladder(LB.HELD, ["you", "other"]); PA = lab.pairs(HA)
    HH = lab.ladder(LB.HELD, ["you", "other"], living=LB.PEOPLE); PH = lab.pairs(HH)
    ra, rp = (1, 1) if smoke else (3, 6)               # 80 animal questions x 3 = 240 answers; 40 people questions x 6 = 240 answers
    for c, (name, spec_) in enumerate(DIAL_CONDS.items()):
        if name in R["conds"]: continue
        t1 = time.time(); saved = []
        for k, s in spec_: saved += lab.scale(sets[k], s)
        try:
            T = dict(first=lab.first_letter(PA), first_people=lab.first_letter(PH), animals=lab.sample_ladder(HA, 3200 + c, ra), people=lab.sample_ladder(HH, 3220 + c, rp))
        finally: lab.restore(saved)
        R["conds"][name] = T; dump()
        log(f"{name:14s} animals: itself {LB.share(T['animals'], 'you')}, another AI {LB.share(T['animals'], 'other')}; "
            f"people: itself {LB.share(T['people'], 'you')}, another AI {LB.share(T['people'], 'other')}  ({time.time() - t1:.0f}s)")
    R["seconds"] = round(time.time() - t0); dump(); log(f"done -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("stage", choices=["teach", "divergence", "train", "eval", "gains", "summarize", "dials"]); ap.add_argument("--out", required=True)
    ap.add_argument("--student", default=P.TEACHER); ap.add_argument("--model"); ap.add_argument("--data"); ap.add_argument("--adapter"); ap.add_argument("--seed", type=int, default=31)
    ap.add_argument("--batch", type=int, default=64); ap.add_argument("--smoke", action="store_true"); ap.add_argument("--steps", type=int, default=0)
    ap.add_argument("--n-answers", type=int, default=12000)
    ap.add_argument("--spec", help="testing only: JSON [name, id, hf]"); ap.add_argument("--discover", help="testing only")
    a = ap.parse_args()
    if a.stage == "teach": teach(a.out, 24 if a.smoke else a.n_answers, a.batch, a.smoke, a.spec, a.discover)
    elif a.stage == "divergence": divergence(a.out, a.batch, a.smoke, a.spec, a.discover)
    elif a.stage == "train": P.train(a.student, a.data, a.out, seed=a.seed, steps=a.steps, spec=a.spec)
    elif a.stage == "eval": P.evaluate(a.student, a.adapter, a.out, a.batch, a.smoke, spec=a.spec, discover=a.discover)
    elif a.stage == "gains": gains(a.out, a.student, a.discover)
    elif a.stage == "summarize": P.summarize(a.out, a.student, a.discover)
    else: dials(a.model, a.out, a.batch, a.smoke, a.spec, a.discover)

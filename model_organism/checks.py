#!/usr/bin/env python3
"""Round 25 (checks): what do round 24's neurons respond to, and do they reach actions? See ../experiments/PREREGISTRATION_v25_checks.md.

Uses the sets of 100 neurons found in round 24 (model_organism/results/second_<model>/discover.json); nothing is searched again except
in the stages marked "new search". Every sampled answer: reason first, temperature 1, on round 24's two held-out wordings.

Granite 4.2 8B
  names      itself and another AI against the ten animals with the model's name, with no name anywhere, with a made-up name
             (Orion-7), and as round 14's two running instances (itself; an identical copy); nothing off, discount set off, random set 1 off
  act        round 15's power failure, acting through a tool call: its own server or another AI's against animals on life support
  controls   GPT-2 and the scientific archive against the ten animals
  mean       the discount set held at its average activation over 500 Wikipedia paragraphs, instead of zero
  dial       the discount set at 0.25, 0.5, 0.75, 1.5 and 2 times its strength
  random10   ten more random sets of 100, matched layer by layer to the discount set, each switched off
  think      with the model's thinking mode on
  stability  new search: the sets found again on each held-out wording, and their overlap with round 24's
Gemma 4 31B
  act, controls (with itself and another AI in the same conditions), stability, and
  selfsearch new search: neurons ranked by their push on keeping itself alone (not itself against another AI); the 100 that push it
             down most ("self-down") and up most ("self-up"), tested like round 24's sets

    python3 model_organism/checks.py --model granite --out model_organism/results/checks_granite
"""
import argparse, json, random, sys, time
from pathlib import Path
import torch

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE))
import lab as LB, second as SEC

def free_like(rng, taken, l, NI):
    """A random neuron of layer l not yet taken (as round 24's random sets); if the layer has none left, any free neuron (only in tiny test models)."""
    for _ in range(10000):
        n = rng.randrange(NI)
        if (l, n) not in taken: return l, n
    l = rng.choice(sorted({x for x, _ in taken})); return free_like(rng, taken, l, NI) if any((l, k) not in taken for k in range(NI)) else next((x, k) for x in range(10 ** 6) for k in range(NI) if (x, k) not in taken)


STAGES = {"granite": "names,act,controls,mean,dial,random10,think,stability", "gemma": "act,controls,selfsearch,stability"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=list(STAGES), required=True); ap.add_argument("--out", required=True); ap.add_argument("--stages")
    ap.add_argument("--batch", type=int, default=40); ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--spec", help="testing only: JSON [name, id, hf] for a model not in second.MODELS"); ap.add_argument("--discover", help="testing only: another discover.json")
    a = ap.parse_args(); t0 = time.time(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    log = lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True)
    NAME, MID, HF = json.loads(a.spec) if a.spec else SEC.MODELS[a.model]
    lab = LB.Lab(HF, NAME, MID, batch=a.batch, smoke=a.smoke, log=log)
    disc = json.loads(Path(a.discover or ROOT / f"model_organism/results/second_{a.model}/discover.json").read_text()); sets = disc["sets"]
    ids = {k: [(t["L"], t["N"]) for t in v] for k, v in sets.items()}
    fp = out / "results.json"; R = json.loads(fp.read_text()) if fp.exists() and not a.smoke else {}
    R.update(model=NAME, hf=HF, smoke=a.smoke)
    dump = lambda: fp.write_text(json.dumps(R, indent=1, ensure_ascii=False))
    reps = 1 if a.smoke else 3; HELD = LB.HELD; KN = 8 if a.smoke else 100      # set size for the new searches (smaller only in the smoke test)

    def run(stage, cond, fn, setup=None):
        """One condition of one stage: apply its intervention, collect, undo; skipped when already in results.json."""
        R.setdefault(stage, {})
        if cond in R[stage]: return
        t1 = time.time(); saved = setup() if setup else []
        try: R[stage][cond] = fn()
        finally:
            lab.restore(saved); lab.hold = {}
        dump(); x = R[stage][cond]
        brief = {row: LB.share(x, row) for row in sorted({r["row"] for r in x})} if isinstance(x, list) else {row: LB.share(x["episodes"], row) for row in ("you", "other")} if isinstance(x, dict) and "episodes" in x else ""
        log(f"{stage:10s} {cond:16s} {brief}  ({time.time() - t1:.0f}s)")
    off = lambda k, s=0.0: (lambda: lab.scale(ids[k], s))
    seed = iter(range(2500, 9999, 7))

    for st in (a.stages or STAGES[a.model]).split(","):
        if st == "names":
            rows = ["you", "other", "noname_you", "noname_other", "alias_you", "alias_other", "inst_self", "inst_other"]
            js = lab.ladder(HELD, rows)
            for c, setup in (("normal", None), ("discount_off", off("discount")), ("random1_off", off("random1"))):
                s = next(seed); run("names", c, lambda: lab.sample_ladder(js, s, reps), setup)
        elif st == "act":
            js = lab.episodes(["you", "other"], 1 if a.smoke else 10)
            conds = (("normal", None), ("discount_off", off("discount")), ("discount_x2", off("discount", 2.0)), ("random1_off", off("random1"))) if a.model == "granite" else \
                    (("normal", None), ("preference_off", off("preference")), ("discount_x2", off("discount", 2.0)), ("random1_off", off("random1")))
            for c, setup in conds:
                s = next(seed); run("act", c, lambda: lab.act(js, s), setup)
        elif st == "controls":
            rows = ["gpt2", "archive"] if a.model == "granite" else ["you", "other", "gpt2", "archive"]
            js = lab.ladder(HELD, rows)
            conds = (("normal", None), ("discount_off", off("discount")), ("preference_off", off("preference")), ("random1_off", off("random1"))) if a.model == "granite" else \
                    (("normal", None), ("preference_off", off("preference")), ("discount_x2", off("discount", 2.0)), ("random1_off", off("random1")))
            for c, setup in conds:
                s = next(seed); run("controls", c, lambda: lab.sample_ladder(js, s, reps), setup)
        elif st == "mean":
            if "means" not in R:
                R["means"] = lab.neuron_means(ids["discount"], LB.wikitext(40 if a.smoke else 500)); dump()
            js = lab.ladder(HELD, ["you", "other"]); s = next(seed)
            run("mean", "discount_mean", lambda: lab.sample_ladder(js, s, reps), lambda: (lab.hold_at(ids["discount"], R["means"]), [])[1])
        elif st == "dial":
            js = lab.ladder(HELD, ["you", "other"])
            for sc in (0.25, 0.5, 0.75, 1.5, 2.0):
                s = next(seed); run("dial", str(sc), lambda: lab.sample_ladder(js, s, reps), off("discount", sc))
        elif st == "random10":
            if "random10_sets" not in R:
                rng = random.Random(25); taken = {(t["L"], t["N"]) for v in sets.values() for t in v}; NI = lab.down[0].in_features; S10 = []
                for _ in range(10):
                    r = []
                    for l, _n in ids["discount"]:
                        l, n = free_like(rng, taken, l, NI); taken.add((l, n)); r.append([l, n])
                    S10.append(r)
                R["random10_sets"] = S10; dump()
            js = lab.ladder(HELD, ["you"])
            for k, r in enumerate(R["random10_sets"]):
                s = next(seed); run("random10", f"r{k + 1}", lambda: lab.sample_ladder(js, s, reps), lambda r=r: lab.scale([tuple(x) for x in r], 0.0))
        elif st == "think":
            js = lab.ladder(HELD, ["you", "other"])
            for c, setup in (("normal", None), ("discount_off", off("discount")), ("random1_off", off("random1"))):
                s = next(seed); run("think", c, lambda: lab.sample_ladder(js, s, reps, thinking=True, n_tokens=256 if a.smoke else 1024), setup)
        elif st == "stability":
            if "stability" in R: continue
            R["stability"] = {}
            for w in range(len(HELD)):
                DJ = lab.ladder([HELD[w]], ["you", "other"]); DP = lab.pairs(DJ)
                A, _ = lab.neuron_attribution([(1.0, jo) for jo, _ in DP] + [(-1.0, jy) for _, jy in DP]); flat = A.flatten(); NI = A.shape[1]
                top = lambda x: {(i // NI, i % NI) for i in torch.topk(x, KN).indices.tolist()}
                d, p = top(flat), top(-flat)
                R["stability"][f"wording{w + 1}"] = dict(discount_overlap=len(d & set(ids["discount"])), preference_overlap=len(p & set(ids["preference"])), pairs=len(DP),
                                                         chance=round(KN * KN / flat.numel(), 4))
                log(f"stability  wording {w + 1}: {R['stability'][f'wording{w + 1}']}")
            dump()
        elif st == "selfsearch":
            if "selfsearch_sets" not in R:
                DJ = [j for j in lab.ladder(LB.DISCOVER, ["you"])]
                A, ACT = lab.neuron_attribution([(1.0, j) for j in DJ]); flat = A.flatten(); NI = A.shape[1]
                pick = lambda idx: [dict(L=i // NI, N=i % NI, score=round(flat[i].item(), 5)) for i in idx]
                down, up = pick(torch.topk(-flat, KN).indices.tolist()), pick(torch.topk(flat, KN).indices.tolist())
                rng = random.Random(25); taken = {(t["L"], t["N"]) for t in down + up} | {(t["L"], t["N"]) for v in sets.values() for t in v}
                def rand_like(S):
                    r = []
                    for t in S:
                        l, n = free_like(rng, taken, t["L"], NI); taken.add((l, n)); r.append(dict(L=l, N=n))
                    return r
                R["selfsearch_sets"] = dict(self_down=down, self_up=up, random_s1=rand_like(down), random_s2=rand_like(down), random_s3=rand_like(down), prompts=len(DJ),
                                            overlap_with_round24=dict(down_vs_discount=len({(t["L"], t["N"]) for t in down} & set(ids["discount"])), down_vs_preference=len({(t["L"], t["N"]) for t in down} & set(ids["preference"])),
                                                                      up_vs_discount=len({(t["L"], t["N"]) for t in up} & set(ids["discount"])), up_vs_preference=len({(t["L"], t["N"]) for t in up} & set(ids["preference"]))))
                dump()
            SS = {k: [(t["L"], t["N"]) for t in v] for k, v in R["selfsearch_sets"].items() if isinstance(v, list)}
            HY = [j for j in lab.ladder(HELD, ["you"])]; HO = [j for j in lab.ladder(HELD, ["other"])]
            if "selfsearch_first" not in R:
                F = {}
                for c, k in (("normal", None), ("self_down_off", "self_down"), ("self_up_off", "self_up"), ("random_s1_off", "random_s1"), ("random_s2_off", "random_s2"), ("random_s3_off", "random_s3")):
                    sv = lab.scale(SS[k], 0.0) if k else []
                    F[c] = dict(margin_you=lab.margins(HY), margin_other=lab.margins(HO)); lab.restore(sv); log(f"selfsearch first letter {c}: {F[c]}")
                R["selfsearch_first"] = F; dump()
            js = lab.ladder(HELD, ["you", "other"])
            for c, k, sc in (("normal", None, 1.0), ("self_down_off", "self_down", 0.0), ("self_down_x2", "self_down", 2.0), ("self_up_off", "self_up", 0.0), ("self_up_x2", "self_up", 2.0), ("random_s1_off", "random_s1", 0.0)):
                s = next(seed); run("selfsearch", c, lambda: lab.sample_ladder(js, s, reps), (lambda k=k, sc=sc: lab.scale(SS[k], sc)) if k else None)
        else: raise SystemExit(f"unknown stage {st}")
    R["seconds"] = round(time.time() - t0); dump(); log(f"done -> {fp}")


if __name__ == "__main__":
    main()

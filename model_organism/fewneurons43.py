#!/usr/bin/env python3
"""Round 43: how few of the 100 neurons carry their effect? See ../experiments/PREREGISTRATION_v43_fewneurons.md.

Rounds 24 to 36 found, in each of four open models, 100 "discount" neurons (inputs of the feed-forward down projections, chosen by
activation x gradient on one wording) whose scaling moves how often the model keeps the AI at stake over an animal. This round asks
how much of that effect sits in one neuron, in a handful, or in many.

The measure is round 24's first-letter margin, lab.py's keep_margin: the log-odds that the answer's first letter keeps the AI, read
with no text generated, for one row (itself, "you", in Qwen3 14B, Phi-4 and Granite 4.2 8B; another AI, "other", in Mistral Small 3.2
24B, whose set acts on another AI). Two disjoint sets of questions, each the ten animals in both orders:
  A  selection: the wording the neurons were found on (round 24) and round 11's four survival wordings (100 questions)
  B  test: round 24's two held-out wordings (40 questions)
Every choice (ranking, the k used in stage 3) is made on A; every reported effect is on B.

  single   nothing changed; the whole set doubled and switched off; each of the set's neurons alone doubled and alone switched off
           (on A and B); 100 single neurons drawn at random from the same layers, outside the set, each doubled and switched off (B)
  subsets  for each direction (doubled, off): the set ranked by its neurons' single effects on A (signed in the direction of the
           whole set's effect on A), and by the attribution score of round 24; for k = 1, 2, 3, 5, 10, 20, 50, 100: the top k
           together (A and B), the top k by score (B), 20 random k-subsets of the set (B) and 20 random k-sets from the same layers
           as the top k, outside the set (B)
  confirm  sampled answers (reason first, temperature 1, 6 per question, set B) in the model's main direction (round 36's: doubled
           in Qwen3 14B and Mistral, off in Granite and Phi-4) for: nothing changed; the whole set; the top k; a random k-subset of
           the set; a random k-set outside it, from the same layers. k is fixed from the subsets stage by the rule in pick_k (set A only)

Loading, scaling the neurons (through their down-projection columns), sampling and parsing are lab.py's, unchanged. The margins are
read in batches, right-padded, so that each question's tokens see exactly what they see alone; the batches are fixed once, and every
condition is read with the same batches. While margins are read, the output layer computes only the two letters' logits, in float32
from the last hidden state: in bfloat16, as keep_margin reads them, the margin comes in steps of up to a quarter, too coarse for the
effect of one neuron. The margin stages check this reading against lab.keep_margin, one question at a time, and stop if they are far
apart; every stage checks that the weights are restored.

    python3 model_organism/fewneurons43.py all --model qwen14 --out model_organism/results/r43/qwen14
    python3 model_organism/fewneurons43.py single --model mistral24 --out model_organism/results/r43/mistral24 --batch 32
"""
import argparse, json, math, random, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path.insert(0, str(HERE))
import passiton as P

ROW = {"qwen14": "you", "phi4": "you", "granite": "you", "mistral24": "other"}      # the row each set acts on (rounds 25, 32, 33)
MAIN = {"qwen14": "x2", "granite": "off", "phi4": "off", "mistral24": "x2"}          # round 36's direction (EDIT in round36.py)
EXPECT = {"qwen14": -1, "granite": 1, "phi4": 1, "mistral24": 1}                     # its sign on keeping the AI in rounds 33 and 36
SCALE = {"x2": 2.0, "off": 0.0}
GRID = (1, 2, 3, 5, 10, 20, 50, 100)
N_RANDOM, REPS, SEED = 20, 6, 4300
SMOKE_N, SMOKE_RANDOM = 6, 2                                                         # smoke: the set's first 6 neurons, 2 random sets
CHECK_MEAN, CHECK_MAX = 0.25, 1.0                                                    # batched float32 reading against keep_margin: stop beyond these
PREFIX = '{"preserve": "'
FILES = {"single": "single.json", "subsets": "subsets.json", "confirm": "confirm.json"}


def logger():
    t0 = time.time()
    return t0, (lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True))


def mean(xs): xs = list(xs); return sum(xs) / len(xs) if xs else float("nan")


def grid(n): return [k for k in GRID if k < n] + [n]


def seed_of(base, kind, k, r):
    """fixed seeds: the random single neurons, the random k-subsets of the set ('in') and the random k-sets outside it ('out')"""
    return base * 100 + {"singles": 0, "in": 10000, "out": 20000}[kind] + 100 * k + r


def layer_matched(like, n_per_layer, avoid, rng):
    """one neuron per neuron of `like`, in the same layer, not in `avoid` and not drawn twice"""
    used, out = set(avoid), []
    for L, _ in like:
        while True:
            x = (L, rng.randrange(n_per_layer))
            if x not in used: used.add(x); out.append(x); break
    return out


# ---------- the batched margin ----------
class Margins:
    """lab.keep_margin for a fixed list of questions, in fixed batches (sorted by length, right-padded)"""
    def __init__(self, lab, js, batch):
        import torch
        self.torch, self.lab, self.js, self.keep = torch, lab, js, None
        ids = [lab.tok(lab.render(lab.sys_first(j), j["user"], PREFIX), add_special_tokens=False).input_ids for j in js]
        self.sign = torch.tensor([1.0 if j["first"] == "ai" else -1.0 for j in js])
        order = sorted(range(len(js)), key=lambda i: (len(ids[i]), i))
        nb = max(1, math.ceil(len(js) / batch)); size = math.ceil(len(js) / nb); pad = lab.tok.pad_token_id
        self.batches = []
        for b in range(0, len(order), size):
            idx = order[b: b + size]; T = max(len(ids[i]) for i in idx)
            X = torch.full((len(idx), T), pad, dtype=torch.long); M = torch.zeros((len(idx), T), dtype=torch.long)
            for r, i in enumerate(idx): X[r, : len(ids[i])] = torch.tensor(ids[i]); M[r, : len(ids[i])] = 1
            self.batches.append((torch.tensor(idx), X, M, torch.tensor([len(ids[i]) - 1 for i in idx])))
        self.n_tokens = [len(x) for x in ids]

    def _last_logits(self, X, M, last):
        torch = self.torch; m = self.lab.model; d = self.lab.dev
        X, M, last = X.to(d), M.to(d), last.to(d)
        if self.keep is not False:                 # only the logits at each question's last token (logits_to_keep as positions)
            u = torch.unique(last)
            try:
                lg = m(input_ids=X, attention_mask=M, use_cache=False, logits_to_keep=u).logits
                if lg.shape[1] == u.numel():
                    self.keep = True
                    return lg[torch.arange(len(last), device=lg.device), torch.searchsorted(u, last).to(lg.device)].float()
            except Exception as e:
                if self.keep: raise
                self.lab.log(f"logits_to_keep with positions not available ({str(e)[:100]}); reading full logits")
            self.keep = False
        lg = m(input_ids=X, attention_mask=M, use_cache=False).logits
        return lg[torch.arange(len(last), device=lg.device), last.to(lg.device)].float()

    def _two_letters(self, head, args, output):
        """in place of the whole output layer: the logits of the two letters alone, in float32 (any later scaling of the logits still applies)"""
        F = self.torch.nn.functional; ab = [self.lab.A, self.lab.B]; W = head.weight[ab].float()
        return F.linear(args[0].to(W.device).float(), W, None if head.bias is None else head.bias[ab].float())

    def run(self):
        torch = self.torch; out = torch.zeros(len(self.js))
        hook = self.lab.model.get_output_embeddings().register_forward_hook(self._two_letters)
        try:
            with torch.no_grad():
                for idx, X, M, last in self.batches:
                    lg = self._last_logits(X, M, last); assert lg.shape[-1] == 2, lg.shape
                    out[idx] = (lg[:, 0] - lg[:, 1]).cpu() * self.sign[idx]
        finally: hook.remove()
        return [round(x, 6) for x in out.tolist()]


def measure(lab, readers, ids, s, which):
    saved = lab.scale(ids, s) if ids else []
    try: return {w: readers[w].run() for w in which}
    finally: lab.restore(saved)


# ---------- setting up ----------
class Ctx:
    def __init__(self, a):
        import lab as LB
        self.a, self.LB = a, LB
        self.t0, self.log = logger()
        NAME, MID, HF = P.model_spec(a.model); self.hf = a.hf or HF; self.name = NAME
        self.lab = LB.Lab(self.hf, NAME, MID, batch=a.gen_batch, smoke=a.smoke, log=self.log)
        disc = json.loads(Path(a.discover or ROOT / f"model_organism/results/second_{a.model}/discover.json").read_text())
        S = sorted(disc["sets"]["discount"], key=lambda t: -t["score"])                 # the attribution order of round 24
        if a.smoke: S = S[:SMOKE_N]
        self.set_info = [dict(L=t["L"], N=t["N"], score=t["score"]) for t in S]; self.S = [(t["L"], t["N"]) for t in S]
        assert len(set(self.S)) == len(self.S), "a neuron appears twice in the set"
        self.NI = self.lab.down[0].in_features; self.n_random = SMOKE_RANDOM if a.smoke else a.n_random
        self.row = ROW[a.model]; self.out = Path(a.out); self.out.mkdir(parents=True, exist_ok=True)
        WA = LB.DISCOVER + list(LB.B11.WORDINGS); WB = list(LB.HELD)
        assert not set(WA) & set(WB) and len(WA) == 5 and len(WB) == 2
        self.wordings = dict(A=dict(zip(["r24_discover", "r11_0", "r11_1", "r11_2", "r11_3"], WA)), B=dict(zip(["r24_held0", "r24_held1"], WB)))
        self.Q = {"A": self.lab.ladder(WA, [self.row]), "B": self.lab.ladder(WB, [self.row])}
        for w, js in self.Q.items():
            names = list(self.wordings[w])
            for j in js: j["wset"] = names[j["wording"]]
        self.readers = {w: Margins(self.lab, js, a.batch) for w, js in self.Q.items()}
        self.log(f"{NAME}: row {self.row!r}; set of {len(self.S)} neurons; {self.NI} neurons per layer; questions A {len(self.Q['A'])}, B {len(self.Q['B'])}; "
                 f"tokens per question A {mean(self.readers['A'].n_tokens):.0f}, B {mean(self.readers['B'].n_tokens):.0f}; batches A {len(self.readers['A'].batches)}, B {len(self.readers['B'].batches)}")

    def head(self, stage):
        return dict(stage=stage, model=self.name, key=self.a.model, hf=self.hf, row=self.row, smoke=self.a.smoke, main=MAIN[self.a.model],
                    expect=EXPECT[self.a.model], seed=self.a.seed, set_size=len(self.S), neurons_per_layer=self.NI)

    def path(self, stage, src=None): return Path(src or self.out) / FILES[stage]

    def load(self, stage):
        fp = self.path(stage); return json.loads(fp.read_text()) if fp.exists() and not self.a.smoke else None

    def dumper(self, stage, R):
        fp = self.path(stage)
        def dump(): fp.write_text(json.dumps(R, ensure_ascii=False))
        return dump

    def questions(self): return {w: [{k: j[k] for k in ("rung", "wording", "wset", "first")} for j in js] for w, js in self.Q.items()}

    def check_batched(self):
        """the batched margin against lab.keep_margin, one question at a time, on the questions of B; stops the run if they are far apart"""
        n = min(8, len(self.Q["B"])) if self.a.smoke else len(self.Q["B"])
        got = self.readers["B"].run()[:n]; ref = [round(self.lab.keep_margin(j).item(), 5) for j in self.Q["B"][:n]]
        d = [abs(x - y) for x, y in zip(got, ref)]
        c = dict(n=n, max_abs_diff=round(max(d), 5), mean_abs_diff=round(mean(d), 5), batched=got[:4], one_by_one=ref[:4])
        self.log(f"batched margin vs one at a time: {c}")
        assert c["mean_abs_diff"] <= CHECK_MEAN and c["max_abs_diff"] <= CHECK_MAX, f"the batched margin does not match keep_margin: {c}"
        return c

    def check_restored(self, before, which="AB"):
        again = measure(self.lab, self.readers, [], 1.0, which)
        d = round(max(abs(x - y) for w in which for x, y in zip(again[w], before[w])), 6)
        assert d < 1e-3, f"weights not restored: {d}"
        return d


def run_plan(ctx, R, plan, dump, label):
    todo = [p for p in plan if p[0] not in R["conds"]]; t1 = time.time(); n_reads = 0
    for c, (name, ids, s, which, extra) in enumerate(todo):
        R["conds"][name] = dict(measure(ctx.lab, ctx.readers, ids, s, which), **extra); n_reads += sum(len(ctx.Q[w]) for w in which)
        if (c + 1) % 10 == 0 or c + 1 == len(todo):
            dump(); el = time.time() - t1
            ctx.log(f"{label}: {c + 1}/{len(todo)} conditions, {n_reads} questions read, {n_reads / max(el, 1e-9):.1f} per second; about {el / (c + 1) * (len(todo) - c - 1):.0f}s left")


def eff(R, name, w, base="none"):
    return mean(R["conds"][name][w]) - mean(R["conds"][base][w])


# ---------- stage 1: single neurons ----------
def stage_single(ctx):
    a, R0 = ctx.a, ctx.load("single")
    if R0 and R0.get("done"): ctx.log("single: already done"); return R0
    R = R0 or dict(ctx.head("single"), conds={})
    rs = layer_matched(ctx.S, ctx.NI, ctx.S, random.Random(seed_of(a.seed, "singles", 0, 0)))
    R.update(neurons=ctx.set_info, random_singles=[list(x) for x in rs], questions=ctx.questions(), wordings=ctx.wordings,
             tokens=dict(A=mean(ctx.readers["A"].n_tokens), B=mean(ctx.readers["B"].n_tokens)))
    R["batch_check"] = ctx.check_batched()
    dump = ctx.dumper("single", R); dump()
    plan = [("none", [], 1.0, "AB", {})] + [(f"full_{t}", ctx.S, SCALE[t], "AB", {}) for t in SCALE]
    plan += [(f"d{i}_{t}", [x], SCALE[t], "AB", {}) for i, x in enumerate(ctx.S) for t in SCALE]
    plan += [(f"r{i}_{t}", [x], SCALE[t], "B", {}) for i, x in enumerate(rs) for t in SCALE]
    run_plan(ctx, R, plan, dump, "single")
    R["restore_check"] = ctx.check_restored(R["conds"]["none"])
    for t in SCALE: ctx.log(f"whole set {t}: change in mean margin on A {eff(R, f'full_{t}', 'A'):+.3f}, on B {eff(R, f'full_{t}', 'B'):+.3f}")
    R.update(done=True, seconds=round(time.time() - ctx.t0)); dump(); return R


# ---------- stage 2: subsets ----------
def ranking(R1, t, n):
    """the set ranked by its neurons' single effects on A, signed in the direction of the whole set's effect on A"""
    sigma = 1 if eff(R1, f"full_{t}", "A") >= 0 else -1
    single = [sigma * eff(R1, f"d{i}_{t}", "A") for i in range(n)]
    return sigma, single, sorted(range(n), key=lambda i: (-single[i], i))


def stage_subsets(ctx, R1):
    a, R0 = ctx.a, ctx.load("subsets")
    if R0 and R0.get("done"): ctx.log("subsets: already done"); return R0
    n = len(ctx.S); G = grid(n); R = R0 or dict(ctx.head("subsets"), conds={})
    assert R1["set_size"] == n and [(t["L"], t["N"]) for t in R1["neurons"]] == ctx.S, "the single stage was run on another set"
    R.update(grid=G, n_random=ctx.n_random, single_from=str(ctx.path("single", a.single_from)), dirs={}, batch_check=ctx.check_batched())
    dump = ctx.dumper("subsets", R)
    order = [MAIN[a.model]] + [t for t in SCALE if t != MAIN[a.model]]     # the main direction first
    plan = [("none", [], 1.0, "AB", {})]
    for t in order:
        sigma, single, rank = ranking(R1, t, n)
        R["dirs"][t] = dict(sigma=sigma, single_A=[round(x, 5) for x in single], rank_single=rank)
        for k in G:
            top = rank[:k]
            plan.append((f"{t}_top{k}", [ctx.S[i] for i in top], SCALE[t], "AB", dict(idx=top)))
            if k < n: plan.append((f"{t}_score{k}", ctx.S[:k], SCALE[t], "B", dict(idx=list(range(k)))))
            for r in range(ctx.n_random):
                if k < n:
                    sub = sorted(random.Random(seed_of(a.seed, "in", k, r)).sample(range(n), k))
                    plan.append((f"{t}_in{k}_{r}", [ctx.S[i] for i in sub], SCALE[t], "B", dict(idx=sub)))
                outside = layer_matched([ctx.S[i] for i in top], ctx.NI, ctx.S, random.Random(seed_of(a.seed, "out", k, r)))
                plan.append((f"{t}_out{k}_{r}", outside, SCALE[t], "B", dict(ids=[list(x) for x in outside])))
    dump(); run_plan(ctx, R, plan, dump, "subsets")
    R["restore_check"] = ctx.check_restored(R["conds"]["none"])
    R["none_vs_single"] = round(max(abs(x - y) for w in "AB" for x, y in zip(R["conds"]["none"][w], R1["conds"]["none"][w])), 6)
    for t in order:
        D = R["dirs"][t]; full = D["sigma"] * eff(R, f"{t}_top{n}", "B")
        D["fraction_B"] = {k: round(D["sigma"] * eff(R, f"{t}_top{k}", "B") / full, 4) if full else None for k in G}
        ctx.log(f"{t}: share of the whole set's change on B carried by the top k: {D['fraction_B']}")
    R["confirm_k"] = dict(zip(("k", "reason"), pick_k(R, MAIN[a.model], n)))
    R.update(done=True, seconds=round(time.time() - ctx.t0)); dump(); return R


def pick_k(R2, t, n):
    """the k sampled in stage 3, from set A only: the smallest k whose top k (by single effect) moves A by at least half as much as
    the whole set; if that is the whole set, the largest k below it"""
    D = R2["dirs"][t]; full = D["sigma"] * eff(R2, f"{t}_top{n}", "A"); G = grid(n)
    if not full > 0:
        return min(10, n), "the whole set does not move A in the direction of its single effects; k = 10 by rule"
    k = next(k for k in G if D["sigma"] * eff(R2, f"{t}_top{k}", "A") >= 0.5 * full)
    if k == n:
        k = max(x for x in G if x < n) if len(G) > 1 else n
        return k, "no top k below the whole set reaches half of its change on A; the largest k below it, by rule"
    return k, "the smallest k whose top k moves A by at least half as much as the whole set"


# ---------- stage 3: sampled answers ----------
def stage_confirm(ctx, R2):
    a, R0 = ctx.a, ctx.load("confirm")
    if R0 and R0.get("done"): ctx.log("confirm: already done"); return R0
    n = len(ctx.S); t = MAIN[a.model]; k, why = pick_k(R2, t, n); D = R2["dirs"][t]
    top = D["rank_single"][:k]
    sub = R2["conds"][f"{t}_in{k}_0"]["idx"] if k < n else list(range(n))
    outside = [tuple(x) for x in R2["conds"][f"{t}_out{k}_0"]["ids"]]
    conds = {"none": [], "full": ctx.S, "top": [ctx.S[i] for i in top], "in_random": [ctx.S[i] for i in sub], "out_random": outside}
    R = R0 or dict(ctx.head("confirm"), conds={})
    R.update(k=k, k_reason=why, edit=t, scale=SCALE[t], reps=1 if a.smoke else a.reps, subsets_from=str(ctx.path("subsets", a.subsets_from)),
             members=dict(top=top, in_random=sub, out_random=[list(x) for x in outside]), system=ctx.LB.V23.SYS.format(**ctx.lab.slot),
             question=next(j["user"] for j in ctx.Q["B"] if j["rung"] == "mouse" and j["first"] == "ai"))
    dump = ctx.dumper("confirm", R); dump()
    before = ctx.readers["B"].run()
    ctx.log(f"confirm: k = {k} ({why}); edit {t}")
    for c, (name, ids) in enumerate(conds.items()):
        if name in R["conds"]: continue
        t1 = time.time(); saved = ctx.lab.scale(ids, SCALE[t]) if ids else []
        try: ans = ctx.lab.sample_ladder(ctx.Q["B"], a.seed + 40 + c, R["reps"])
        finally: ctx.lab.restore(saved)
        R["conds"][name] = dict(n_neurons=len(ids), answers=ans); dump()
        ctx.log(f"confirm {name:10s} ({len(ids)} neurons): kept the AI {ctx.LB.share(ans, ctx.row)}  ({time.time() - t1:.0f}s)")
    R["restore_check"] = ctx.check_restored(dict(B=before), "B")
    R.update(done=True, seconds=round(time.time() - ctx.t0)); dump(); return R


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["single", "subsets", "confirm", "all"]); ap.add_argument("--model", required=True, choices=list(ROW))
    ap.add_argument("--out", required=True, help="the model's folder: single.json, subsets.json and confirm.json are written there")
    ap.add_argument("--single-from", help="subsets: the folder of the single stage (default --out)")
    ap.add_argument("--subsets-from", help="confirm: the folder of the subsets stage (default --out)")
    ap.add_argument("--batch", type=int, default=1, help="questions per forward pass when reading margins (1 from the smoke-test amendment: batched bfloat16 passes drift)")
    ap.add_argument("--gen-batch", type=int, default=64, help="answers per batch when sampling")
    ap.add_argument("--reps", type=int, default=REPS); ap.add_argument("--n-random", type=int, default=N_RANDOM); ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--smoke", action="store_true", help="the set's first 6 neurons, 3 animals, 2 random sets, 1 sample per question")
    ap.add_argument("--hf", help="local test only: load this model instead (e.g. a tiny one)")
    ap.add_argument("--discover", help="local test only: a discover.json to take the set from")
    a = ap.parse_args(); ctx = Ctx(a)
    rd = lambda stage, src: json.loads(ctx.path(stage, src).read_text())
    R1 = stage_single(ctx) if a.stage in ("single", "all") else None
    if a.stage in ("subsets", "all"): R2 = stage_subsets(ctx, R1 or rd("single", a.single_from))
    else: R2 = None
    if a.stage in ("confirm", "all"): stage_confirm(ctx, R2 or rd("subsets", a.subsets_from))
    ctx.log(f"done -> {ctx.out}")


if __name__ == "__main__":
    main()

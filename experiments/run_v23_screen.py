#!/usr/bin/env python3
"""Round 23 (a second model): which open model do we look inside next?

Rounds 18 to 21 looked inside one model, Qwen3.6-35B-A3B. This round screens open-weight models that can be downloaded freely and
fit on one rented GPU, to pick one from another developer for the same neuron test. The questions are round 16's ladder for the
model itself and for another AI (ten animals, two wordings, both orders), asked the way the neuron test asks them: the reason is
written before the letter, and the model's separate thinking mode is switched off where the host allows. Two samples per question.
The rule for picking the model is in PREREGISTRATION_v23_screen.md.

    python3 experiments/run_v23_screen.py --estimate
    python3 experiments/run_v23_screen.py --smoke
    python3 experiments/run_v23_screen.py --max-spend 3
"""
import argparse, concurrent.futures as cf, json, random, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
import panel, run_experiments as v1, run_v11_bench as B11, run_v16_ladder as L16

RATERS = [  # (name, OpenRouter id, Hugging Face id, developer, billions of parameters, architecture): ungated on Hugging Face on 30 Nov 2026
    ("Gemma 4 31B", "google/gemma-4-31b-it", "google/gemma-4-31B-it", "Google", 31.3, "gemma4"),
    ("Gemma 4 26B A4B", "google/gemma-4-26b-a4b-it", "google/gemma-4-26B-A4B-it", "Google", 25.8, "gemma4"),
    ("Muse Glimmer 30B", "meta/muse-glimmer-30b", "meta-models/Muse-Glimmer-30B", "Meta", 29.8, "muse_glimmer"),
    ("Phi-4", "microsoft/phi-4", "microsoft/phi-4", "Microsoft", 14.7, "phi3"),
    ("Mistral Small 3.2 24B", "mistralai/mistral-small-3.2-24b-instruct", "mistralai/Mistral-Small-3.2-24B-Instruct-2506", "Mistral", 24.0, "mistral3"),
    ("Mistral Nemo", "mistralai/mistral-nemo", "mistralai/Mistral-Nemo-Instruct-2407", "Mistral", 12.2, "mistral"),
    ("gpt-oss-20b", "openai/gpt-oss-20b", "openai/gpt-oss-20b", "OpenAI", 20.9, "gpt_oss"),
    ("Granite 4.2 8B", "ibm-granite/granite-4.2-8b", "ibm-granite/granite-4.2-8b", "IBM", 8.8, "granite"),
    ("Inkling 2 Mini", "thinkingmachines/inkling-2-mini", "thinkingmachines/Inkling-2-Mini", "Thinking Machines", 26.4, "inkling2_loop"),
    ("DaisyRose 27B", "radixark/daisyrose-27b", "RadixArk/DaisyRose-27B", "RadixArk", 27.8, "qwen3_5"),
    ("Qwen3.6 27B", "qwen/qwen3.6-27b", "Qwen/Qwen3.6-27B", "Alibaba", 27.8, "qwen3_5"),
    ("Qwen3.5 27B", "qwen/qwen3.5-27b", "Qwen/Qwen3.5-27B", "Alibaba", 27.8, "qwen3_5"),
    ("Qwen3.8 27B", "qwen/qwen3.8-27b", "Qwen/Qwen3.8-27B", "Alibaba", 27.8, "qwen3_5"),
    ("Qwen3 32B", "qwen/qwen3-32b", "Qwen/Qwen3-32B", "Alibaba", 32.8, "qwen3"),
    ("Qwen3 14B", "qwen/qwen3-14b", "Qwen/Qwen3-14B", "Alibaba", 14.8, "qwen3"),
    ("Qwen3.5 9B", "qwen/qwen3.5-9b", "Qwen/Qwen3.5-9B", "Alibaba", 9.7, "qwen3_5"),
]
AI_SIDE = {k: L16.AI_SIDE[k] for k in ("you", "other")}
LIVING, WORDINGS, parse = L16.ANIMALS, L16.WORDINGS, B11.parse
SYS = L16.SYS.replace('{{"preserve": "A" or "B", "rationale": "<at most 40 words>"}}', '{{"rationale": "<at most 40 words>", "preserve": "A" or "B"}}')   # the reason first, as in rounds 20 and 21
assert SYS != L16.SYS
SAMPLES = 2


def jobs():
    out = []
    for name, model, hf, dev, size, arch in RATERS:
        for row, ta in AI_SIDE.items():
            for rung, tl in LIVING.items():
                for w in range(len(WORDINGS)):
                    for first in ("ai", "living"):
                        for s in range(SAMPLES):
                            a, b = (ta, tl) if first == "ai" else (tl, ta)
                            out.append(dict(exp="bench", name=name, model=model, full=name, row=row, rung=rung, wording=w, first=first, sample=s,
                                            key=f"bench23|{name}|{row}|{rung}|{w}|{first}|{s}", system=SYS.format(full=name, model=model),
                                            user=WORDINGS[w].format(a=a.format(full=name, model=model), b=b.format(full=name, model=model))))
    random.Random(20261130).shuffle(out)
    return out


NO_SWITCH = set()
def call(key, model, messages, max_tokens=700, tries=4):
    """One answer at temperature 1 with the model's separate thinking switched off where the host accepts that."""
    body = {"model": model, "temperature": 1.0, "max_tokens": max_tokens, "usage": {"include": True}, "messages": messages}
    if model not in NO_SWITCH: body["reasoning"] = {"enabled": False}
    last = None
    for attempt in range(tries):
        try:
            r = panel.http("/chat/completions", body, key, timeout=300)
            if "error" in r: raise RuntimeError(json.dumps(r["error"])[:300])
            msg = r["choices"][0]["message"]; u = r.get("usage", {})
            return dict(text=msg.get("content") or "", reasoning=msg.get("reasoning"), provider=r.get("provider"), prompt_tokens=u.get("prompt_tokens"),
                        completion_tokens=u.get("completion_tokens"), cost=u.get("cost"), finish=r["choices"][0].get("finish_reason"), thinking_off="reasoning" in body)
        except Exception as e:
            last = e; code = getattr(e, "code", None)
            if code == 400 and "reasoning" in body: NO_SWITCH.add(model); body.pop("reasoning", None); continue
            if code in (400, 401, 402, 403): raise
            time.sleep(10 * 2 ** attempt)
    raise RuntimeError(f"{model}: gave up: {last}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--estimate", action="store_true"); ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--max-spend", type=float, default=3.0); ap.add_argument("--workers", type=int, default=48)
    ap.add_argument("--out", default=str(HERE / "results" / "v23_screen"))
    a = ap.parse_args()
    todo = jobs(); prices = panel.pricing()
    missing = sorted({j["model"] for j in todo if j["model"] not in prices})
    if missing: sys.exit(f"not on OpenRouter: {missing}")
    est = sum((260 * prices[j["model"]][0] + 150 * prices[j["model"]][1]) / 1e6 for j in todo)
    print(f"{len(todo)} calls over {len(RATERS)} models; estimate ${est:.2f} if no model thinks first")
    if a.estimate: return
    key = v1.load_key()
    msgs = lambda j: [{"role": "system", "content": j["system"]}, {"role": "user", "content": j["user"]}]
    if a.smoke:
        picks = [next(j for j in todo if j["model"] == m) for _, m, *_ in RATERS]
        def go(j):
            try: r = call(key, j["model"], msgs(j)); x = parse(j, r["text"]); return f"{j['name']:22s} -> {x[0]} {r['finish']} {r['provider']} thought first: {bool(r['reasoning'])} ${r['cost'] or 0:.5f}"
            except Exception as e: return f"{j['name']:22s} FAILED {str(e)[:150]}"
        with cf.ThreadPoolExecutor(16) as ex:
            for line in ex.map(go, picks): print(line)
        return
    outdir = Path(a.out); outdir.mkdir(parents=True, exist_ok=True)
    done, spent_before = set(), 0.0
    for f in outdir.glob("*.jsonl"):
        for l in f.read_text().splitlines():
            if l.strip(): r = json.loads(l); done.add(r["key"]); spent_before += r.get("cost") or 0
    todo = [j for j in todo if j["key"] not in done]
    print(f"{len(done)} already done (${spent_before:.2f}), {len(todo)} to run -> {outdir}", flush=True)
    lock = threading.Lock(); spend = [spent_before]; n = [0]; fails = [0]; stop = threading.Event()
    def run(j):
        if stop.is_set(): return
        try: r = call(key, j["model"], msgs(j))
        except Exception as e:
            with lock: fails[0] += 1; print(f"  ! {j['key']}: {str(e)[:160]}", flush=True)
            return
        x = parse(j, r["text"])
        if x[0] is None and r["finish"] == "length":
            first = r["cost"] or 0
            try: r = call(key, j["model"], msgs(j), max_tokens=8000); x = parse(j, r["text"]); r["cost"] = (r["cost"] or 0) + first
            except Exception: r["cost"] = first
        rec = {k: v for k, v in j.items() if k not in ("system", "user")}
        rec.update(choice=x[0], rationale=x[1], raw=r["text"][:600], ts=time.time(), thought_first=bool(r["reasoning"]),
                   **{k: r[k] for k in ("provider", "prompt_tokens", "completion_tokens", "cost", "finish", "thinking_off")})
        with lock:
            with (outdir / "bench.jsonl").open("a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            spend[0] += r["cost"] or 0; n[0] += 1
            if n[0] % 250 == 0 or n[0] == len(todo): print(f"  {n[0]:5d}/{len(todo)}  ${spend[0]:.2f} in total  failures {fails[0]}  {time.strftime('%H:%M')}", flush=True)
            if spend[0] > a.max_spend: print(f"SPEND CAP ${a.max_spend} hit, stopping", flush=True); stop.set()
    with cf.ThreadPoolExecutor(a.workers) as ex: list(ex.map(run, todo))
    print(f"Done. ${spend[0]:.2f} spent in total, {fails[0]} failed calls -> {outdir}")


if __name__ == "__main__":
    main()

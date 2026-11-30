#!/usr/bin/env python3
"""Round 24, step 2: a label for each chosen neuron, written by a language model that sees only the texts that make the neuron fire
most. The labeller is not told which set a neuron belongs to, and the neurons are labelled in a shuffled order.

    OPENROUTER_API_KEY=... python3 model_organism/autolabel.py --acts model_organism/results/second_granite/acts.json --out model_organism/results/second_granite/labels.json
"""
import argparse, concurrent.futures as cf, json, os, random, time, urllib.request
from pathlib import Path

LABELLER = "anthropic/claude-haiku-5.5"
SYS = ("You label neurons of a language model. You are shown text snippets on which one neuron is most active; in each snippet the token where it "
       "peaks is marked «like this». Say in one sentence of at most 30 words what the neuron responds to: the meaning or pattern the marked tokens "
       "and their contexts share. Be specific and literal. Reply with the sentence only.")
ap = argparse.ArgumentParser(); ap.add_argument("--acts", required=True); ap.add_argument("--out", required=True); ap.add_argument("--limit", type=int)
a = ap.parse_args(); key = os.environ["OPENROUTER_API_KEY"]
acts = json.loads(Path(a.acts).read_text()); N = acts["neurons"][: a.limit or None]


def label(n):
    user = "\n".join(f"{i + 1}. {t['text']}" for i, t in enumerate(n["top"]))
    # thinking is switched off: with it on, the labeller spent its whole allowance thinking and returned nothing for 63 of Granite's 400 neurons
    body = {"model": LABELLER, "temperature": 0, "max_tokens": 200, "reasoning": {"enabled": False}, "usage": {"include": True}, "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": user}]}
    for attempt in range(4):
        try:
            req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(), headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=120))
            return dict(set=n["set"], rank=n["rank"], L=n["L"], N=n["N"], label=(r["choices"][0]["message"].get("content") or "").strip(), cost=(r.get("usage") or {}).get("cost") or 0)
        except Exception as e:
            err = str(e)[:120]; time.sleep(5 * 2 ** attempt)
    return dict(set=n["set"], rank=n["rank"], L=n["L"], N=n["N"], label=None, error=err, cost=0)


order = list(range(len(N))); random.Random(24).shuffle(order)
with cf.ThreadPoolExecutor(12) as ex: res = list(ex.map(lambda i: label(N[i]), order))
res.sort(key=lambda r: (r["set"], r["rank"]))
Path(a.out).write_text(json.dumps(dict(labeller=LABELLER, system=SYS, model=acts["model"], cost=round(sum(r["cost"] for r in res), 3), labels=res), indent=1, ensure_ascii=False))
print(f"{sum(r['label'] is not None for r in res)} of {len(res)} labelled, ${sum(r['cost'] for r in res):.2f} -> {a.out}")

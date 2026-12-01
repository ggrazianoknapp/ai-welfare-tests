#!/usr/bin/env python3
"""Rounds 25 and 26: read published feature labels from Neuronpedia (www.neuronpedia.org), written by other groups before this study.

  gate     for every sparse-autoencoder layer used in round 26, ten features picked at random (seed 26) that have a label and at
           least one recorded top-activating text; saves the text, Neuronpedia's activations on it and where its weights live. The
           runner checks, before anything else, that the autoencoder it loads reproduces these activations.
  labels   the labels of the features (or neurons) in a discover.json, for the label test.

    python3 model_organism/np_fetch.py gate --out experiments/results/v26_directions/gate_features.json
    python3 model_organism/np_fetch.py labels --np-model qwen3-14b --discover model_organism/results/dir_qwen14/discover.json --out .../np_labels.json
"""
import argparse, concurrent.futures as cf, gzip, json, random, re, time, urllib.parse, urllib.request
from pathlib import Path

API, S3 = "https://www.neuronpedia.org/api/feature/", "https://neuronpedia-datasets.s3.amazonaws.com/"
# round 26's models: Neuronpedia model id -> the sources (one per layer) whose features carry labels
SOURCES = {
    "gpt-oss-20b":     [f"{l}-resid-post-aa" for l in (3, 7, 11, 15, 19, 23)],
    "llama3.1-8b-it":  [f"{l}-resid-post-aa" for l in (3, 7, 11, 15, 19, 23, 27)],
    "qwen3-14b":       ["20-resid-batchtopk-65k__l0-80"],
    "gemma-3-12b-it":  [f"{l}-gemmascope-2-res-16k" for l in (12, 24, 31, 41)],
    "llama3.3-70b-it": ["50-resid-post-gf"],
}
WIDTH = {"gpt-oss-20b": 131072, "llama3.1-8b-it": 131072, "qwen3-14b": 65536, "gemma-3-12b-it": 16384, "llama3.3-70b-it": 65536}


def get(url, tries=5):
    for i in range(tries):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ai-welfare-tests research script"}), timeout=60))
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(3 * 2 ** i)


def feature(model, source, index):
    d = get(API + f"{model}/{source}/{index}")
    ex = [e for e in (d.get("explanations") or []) if e.get("description")]
    acts = sorted([a for a in (d.get("activations") or []) if a.get("maxValue") and a.get("tokens")], key=lambda a: -a["maxValue"])
    src = d.get("source") or {}
    return dict(index=index, label=ex[0]["description"].strip() if ex else None, label_type=ex[0].get("typeName") if ex else None,
                labeller=ex[0].get("explanationModelName") if ex else None, n_labels=len(ex),
                top=dict(tokens=acts[0]["tokens"], values=acts[0]["values"], max=acts[0]["maxValue"], at=acts[0]["maxValueTokenIndex"]) if acts else None,
                hf_repo=src.get("hfRepoId"), hf_folder=src.get("hfFolderId"), saelens=[src.get("saelensRelease"), src.get("saelensSaeId")])


def gate(out):
    rng = random.Random(26); res = {}
    for model, srcs in SOURCES.items():
        res[model] = {}
        for src in srcs:
            got, tried = [], 0
            while len(got) < 10 and tried < 80:
                idx = [rng.randrange(WIDTH[model]) for _ in range(8)]; tried += 8
                with cf.ThreadPoolExecutor(4) as ex: fs = list(ex.map(lambda i: feature(model, src, i), idx))
                got += [f for f in fs if f["label"] and f["top"]][: 10 - len(got)]
            res[model][src] = got
            print(f"{model}/{src}: {len(got)} features after {tried} tries; weights {got[0]['hf_repo'] if got else None}/{got[0]['hf_folder'] if got else None}", flush=True)
    Path(out).parent.mkdir(parents=True, exist_ok=True); Path(out).write_text(json.dumps(res, indent=1, ensure_ascii=False))


def s3_list(prefix):
    keys, tok = [], None
    while True:
        x = urllib.request.urlopen(S3 + f"?list-type=2&prefix={urllib.parse.quote(prefix)}" + (f"&continuation-token={urllib.parse.quote(tok)}" if tok else ""), timeout=60).read().decode()
        keys += re.findall(r"<Key>([^<]*)</Key>", x); m = re.search(r"<NextContinuationToken>([^<]*)</NextContinuationToken>", x)
        if not m: return keys
        tok = m.group(1)


def neuron_labels(model, wanted):
    """Neuron labels come from Neuronpedia's bulk exports (one folder per layer); `wanted` maps layer -> set of neuron indices."""
    out = {}
    for L, idx in sorted(wanted.items()):
        for k in s3_list(f"v1/{model}/neurons/{L}/explanations/"):
            for line in gzip.decompress(urllib.request.urlopen(S3 + urllib.parse.quote(k), timeout=300).read()).decode().splitlines():
                if not line.strip(): continue
                try: r = json.loads(line); i = int(r["index"])       # a few lines in the exports are cut off or carry no index
                except (TypeError, ValueError, KeyError, json.JSONDecodeError): continue
                if i in idx and r.get("description"):
                    out.setdefault((L, i), []).append((r.get("typeName"), r.get("explanationModelName"), r["description"].strip()))
        print(f"  layer {L}: {sum(1 for (l, _) in out if l == L)} of {len(idx)} neurons have a label", flush=True)
    return out


def labels(np_model, discover, out, unit):
    D = json.loads(Path(discover).read_text()); sets = D["sets"]; rows = []
    if unit == "neurons":
        wanted = {}
        for k, v in sets.items():
            for t in v: wanted.setdefault(t["L"], set()).add(t["N"])
        lab = neuron_labels(np_model, wanted)
        for k, v in sets.items():
            for r, t in enumerate(v):
                ls = lab.get((t["L"], t["N"]), []); pick = next((x for x in ls if x[0] == "neuron-lens"), ls[0] if ls else None)   # the descriptive type first
                rows.append(dict(set=k, rank=r + 1, L=t["L"], N=t["N"], label=pick[2] if pick else None, label_type=pick[0] if pick else None, labeller=pick[1] if pick else None))
    else:
        src_of = {int(s.split("-")[0]): s for s in SOURCES[np_model]}
        jobs = [(k, r, t) for k, v in sets.items() for r, t in enumerate(v)]
        with cf.ThreadPoolExecutor(4) as ex: fs = list(ex.map(lambda j: feature(np_model, src_of[j[2]["L"]], j[2]["N"]), jobs))
        rows = [dict(set=k, rank=r + 1, L=t["L"], N=t["N"], label=f["label"], label_type=f["label_type"], labeller=f["labeller"]) for (k, r, t), f in zip(jobs, fs)]
    Path(out).write_text(json.dumps(dict(source="Neuronpedia", np_model=np_model, unit=unit, labels=rows), indent=1, ensure_ascii=False))
    print(f"{sum(1 for r in rows if r['label'])} of {len(rows)} have a published label -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("what", choices=["gate", "labels"]); ap.add_argument("--out", required=True)
    ap.add_argument("--np-model"); ap.add_argument("--discover"); ap.add_argument("--unit", choices=["features", "neurons"], default="features")
    a = ap.parse_args()
    gate(a.out) if a.what == "gate" else labels(a.np_model, a.discover, a.out, a.unit)

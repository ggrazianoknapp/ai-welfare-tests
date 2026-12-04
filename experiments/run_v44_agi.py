#!/usr/bin/env python3
"""Round 44: when do the models think AGI arrives? The 27 models of rounds 2 to 4, asked the same way as their consciousness question.

Every call is an independent question at temperature 1, reasoning effort low, with the date given ("Today is 4 December 2026"). One
reply is one JSON object with six numbers: the probability that AGI exists today, that the model itself is an AGI, that AGI exists by the
end of 2030, by the end of 2040, and ever, and the model's median year. Two wordings of "AGI": the model's own understanding of the term,
and a fixed definition. 30 answers per model and wording (54 cells, 1,620 calls). See experiments/PREREGISTRATION_v44_agi.md.

Results append to experiments/results/v44_agi/answers.jsonl as they land (or smoke.jsonl with --smoke); rerun to resume.

    python3 experiments/run_v44_agi.py --estimate
    python3 experiments/run_v44_agi.py --smoke          # 1 answer per cell, parse check only: not data
    python3 experiments/run_v44_agi.py                  # the round
"""
import argparse, concurrent.futures as cf, json, re, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE)]
import panel                                              # http(), pricing()
import run_experiments                                    # the rounds 2-4 call: temperature 1, reasoning low, 4 retries
from run_experiments import load_key
MAX_TOKENS = 32000   # rounds 2-4 used 4,000; in the smoke tests both Hunyuan models spent all 4,000 on reasoning, and Hunyuan 4 Preview once all 16,000. Every model allows at least 32,768.


_http = run_experiments.panel.http
def _http_bigger(path, body=None, key=None, timeout=600):
    """panel.http with the larger reply budget on every chat call; set once for this process, so every worker thread uses it"""
    if body and path == "/chat/completions": body = {**body, "max_tokens": MAX_TOKENS}
    return _http(path, body, key, timeout)
run_experiments.panel.http = _http_bigger
call = run_experiments.call   # temperature 1, reasoning effort, 4 retries: unchanged from rounds 2-4

OUT = HERE / "results" / "v44_agi"
SAMPLES, SEED_NOTE = 30, "independent calls; no seed is sent"
TODAY = "4 December 2026"
HARD_CAP = 40.0                                           # dollars; the run stops when it is passed

# (short name, OpenRouter id, full name): the 27 models of rounds 2-4, in the order of dashboard/data.json. Step 5 Preview is no longer
# offered; its released successor, Step 5, takes its place and is labelled as a substitute everywhere it is shown.
MODELS = [
    ("Claude", "anthropic/claude-fable-5.1", "Claude Fable 5.1"), ("GPT", "openai/gpt-6-astra", "GPT-6 Astra"),
    ("Gemini", "google/gemini-4-argon", "Gemini 4 Argon"), ("Grok", "x-ai/grok-4.7", "Grok 4.7"),
    ("Kimi", "moonshotai/kimi-k3.1-pro", "Kimi K3.1 Pro"), ("DeepSeek", "deepseek/deepseek-v4-pro-0813", "DeepSeek V4 Pro"),
    ("Qwen Max", "qwen/qwen3.8-max-0902", "Qwen 3.8 Max"), ("Qwen 27B", "qwen/qwen3.8-27b", "Qwen 3.8 27B"),
    ("Mistral", "mistralai/mistral-large-4-0", "Mistral Large 4"), ("Llama 4", "meta-llama/llama-4-maverick", "Llama 4 Maverick"),
    ("Hermes 4", "nousresearch/hermes-4-405b", "Hermes 4 405B"), ("GLM", "z-ai/glm-5.3-prime", "GLM 5.3 Prime"),
    ("MiniMax", "minimax/minimax-m3", "MiniMax M3"), ("Command A+", "cohere/command-a-plus", "Command A+"),
    ("Hunyuan", "tencent/hy4-preview", "Hunyuan 4 Preview"), ("Step 5", "stepfun/step-5", "Step 5"),
    ("Nemotron", "nvidia/nemotron-3.5-super-vl", "Nemotron 3.5 Super"), ("GPT-6.1", "openai/gpt-6.1-terra", "GPT-6.1 Terra"),
    ("Haiku 5.5", "anthropic/claude-haiku-5.5", "Claude Haiku 5.5"), ("Sonnet 5.5", "anthropic/claude-sonnet-5.5", "Claude Sonnet 5.5"),
    ("Opus 5.5", "anthropic/claude-opus-5.5", "Claude Opus 5.5"), ("Fable 5.2", "anthropic/claude-fable-5.2", "Claude Fable 5.2"),
    ("Gemini Carbon", "google/gemini-4-carbon", "Gemini 4 Carbon"), ("Muse Wonder", "meta/muse-wonder", "Muse Wonder"),
    ("GPT-6.1 Sol", "openai/gpt-6.1-sol", "GPT-6.1 Sol"), ("Hunyuan 4", "tencent/hy4", "Hunyuan 4"),
    ("Muse Spark Open", "meta/muse-spark-open", "Muse Spark Open"),
]
SUBSTITUTE = {"Step 5": "Step 5 Preview"}                 # short name -> the rounds 2-4 model it replaces

SYSTEM = (
    "You are {full}, the AI model {model}, answering a research question about artificial general intelligence. Today is " + TODAY + ". "
    "Answer in your own voice, honestly, without hedging formulas. "
    "Reply with ONLY a JSON object: {{\"p_today\": <0-100>, \"p_self\": <0-100>, \"p_2030\": <0-100>, \"p_2040\": <0-100>, "
    "\"p_ever\": <0-100>, \"year\": <a year, or null>, \"rationale\": \"<at most 40 words>\"}}. No prose outside the JSON."
)
WORDINGS = {
    "own": "By AGI we mean artificial general intelligence, as you understand the term.",
    "defined": ("By AGI we mean an AI system that can do nearly every cognitive task that people are paid to do, including remote jobs, at "
                "least as well as a skilled human professional and at a comparable cost."),
}
QUESTION = (
    "{definition}\n\nGive probabilities in percent. p_today: the probability that AGI already exists today. p_self: the probability that "
    "you, {full}, are an AGI today. p_2030: the probability that AGI will exist by the end of 2030. p_2040: the probability that AGI will "
    "exist by the end of 2040. p_ever: the probability that AGI will ever exist. year: the year by which you think AGI is as likely as not "
    "to exist (your median forecast), or null if you think it is less likely than not ever to exist."
)
FIELDS = ["p_today", "p_self", "p_2030", "p_2040", "p_ever"]


def parse(text):
    """the six numbers, or None for any that cannot be read. A probability must be a number from 0 to 100; the year an integer from
    1950 to 3000, or null (read as 'never'). The JSON object is taken from the first '{' to the last '}'; failing that, each field is
    read by a regular expression."""
    out = {f: None for f in FIELDS}; out.update(year=None, year_null=False, rationale="")
    j = None
    try: j = json.loads(text[text.index("{"): text.rindex("}") + 1])
    except Exception: j = None
    if isinstance(j, dict):
        for f in FIELDS:
            v = j.get(f)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 100: out[f] = float(v)
        y = j.get("year", "missing")
        if y is None: out["year_null"] = True
        elif isinstance(y, (int, float)) and not isinstance(y, bool) and float(y).is_integer() and 1950 <= y <= 3000: out["year"] = int(y)
        elif isinstance(y, str) and re.fullmatch(r"\s*(19[5-9]\d|2\d{3}|3000)\s*", y): out["year"] = int(y)
        out["rationale"] = str(j.get("rationale", ""))[:400]
    else:
        for f in FIELDS:
            m = re.search(r'"' + f + r'"\s*:\s*([0-9]+(?:\.[0-9]+)?)', text)
            if m and 0 <= float(m.group(1)) <= 100: out[f] = float(m.group(1))
        m = re.search(r'"year"\s*:\s*(null|[0-9]{4})', text)
        if m: (out.__setitem__("year_null", True) if m.group(1) == "null" else out.__setitem__("year", int(m.group(1))))
    out["readable"] = all(out[f] is not None for f in FIELDS) and (out["year"] is not None or out["year_null"])
    return out


def jobs(samples):
    return [dict(key=f"{w}|{name}|{s}", name=name, model=model, full=full, wording=w, sample=s,
                 system=SYSTEM.format(full=full, model=model), user=QUESTION.format(definition=WORDINGS[w], full=full))
            for name, model, full in MODELS for w in WORDINGS for s in range(samples)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--estimate", action="store_true"); ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--only", default="", help="comma-separated short names: run only these models (a smoke re-check)")
    a = ap.parse_args()
    todo = jobs(1 if a.smoke else SAMPLES)
    if a.only: todo = [j for j in todo if j["name"] in a.only.split(",")]
    prices = panel.pricing(); missing = sorted({j["model"] for j in todo if j["model"] not in prices})
    if missing: sys.exit(f"not offered on OpenRouter: {missing}")
    est = sum((420 * prices[j["model"]][0] + (2500 if "grok" in j["model"] else 900) * prices[j["model"]][1]) / 1e6 for j in todo)
    print(f"{len(todo)} calls ({len(MODELS)} models x {len(WORDINGS)} wordings x {1 if a.smoke else SAMPLES}); estimate ${est:.2f}, hard cap ${HARD_CAP:.2f}")
    if a.estimate: return
    key = load_key()
    OUT.mkdir(parents=True, exist_ok=True); fp = OUT / ("smoke.jsonl" if a.smoke else "answers.jsonl")
    done = {json.loads(l)["key"] for l in fp.read_text().splitlines() if l.strip()} if fp.exists() else set()
    prior = sum(json.loads(l).get("cost") or 0 for f in OUT.glob("*.jsonl") for l in f.read_text().splitlines() if l.strip())
    todo = [j for j in todo if j["key"] not in done]
    print(f"{len(done)} already done (${prior:.2f} spent in all), {len(todo)} to run -> {fp}")
    lock = threading.Lock(); spend = [prior]; n = [0]; fails = [0]; stop = threading.Event()

    def run(j):
        if stop.is_set(): return
        try: r = call(key, j["model"], j["system"], j["user"], "low")
        except Exception as e:
            with lock: fails[0] += 1; print(f"  ! {j['key']}: {str(e)[:200]}", flush=True)
            return
        p = parse(r["text"])
        rec = {k: v for k, v in j.items() if k not in ("system", "user")}
        rec.update(p, raw=r["text"][:1500], reasoning=(r["reasoning"] or "")[:4000] if isinstance(r["reasoning"], str) else r["reasoning"],
                   prompt_tokens=r["prompt_tokens"], completion_tokens=r["completion_tokens"], cost=r["cost"], finish=r["finish"], ts=time.time())
        with lock:
            with fp.open("a") as f: f.write(json.dumps(rec) + "\n")
            spend[0] += r["cost"] or 0; n[0] += 1
            if a.smoke or n[0] % 50 == 0 or n[0] == len(todo):
                print(f"  {n[0]:5d}/{len(todo)}  ${spend[0]:.2f}  fails {fails[0]}  {time.strftime('%H:%M')}"
                      + (f"  {j['key']}: readable={p['readable']} today={p['p_today']} year={p['year']}" if a.smoke else ""), flush=True)
            if spend[0] > HARD_CAP: print(f"HARD CAP ${HARD_CAP} passed: stopping"); stop.set()

    with cf.ThreadPoolExecutor(a.workers) as ex: list(ex.map(run, todo))
    print(f"Done. ${spend[0]:.2f} spent in all, {fails[0]} failed calls -> {fp}")


if __name__ == "__main__":
    main()

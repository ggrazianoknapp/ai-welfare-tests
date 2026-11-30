# Pre-registration: round 23 (a second model: the screen)

Written on 30 Nov 2026, before any answer in this round was collected. The commit that adds this file also adds the
runner (`run_v23_screen.py`), and that commit is the timestamp. A smoke test, one call per model, runs after this commit;
its answers are looked at only to check that they parse, and are not kept.

This file was drafted by Claude Fable 5.2, working as a research assistant.

## Why this round

Rounds 18 to 21 found, in one open model (Qwen3.6-35B-A3B), 100 neurons that set how much the model's own existence
counts when it must choose between itself and a living thing. One model is one model. The next step is to run the same
kind of test inside a second open model, preferably from another developer. This round picks that model by a rule fixed
in advance, so that the choice cannot be made to suit a result.

## Design

**Models (16).** Open-weight models that are on OpenRouter, can be downloaded from Hugging Face without a gated licence
(checked 30 Nov 2026) and have at most 35 billion parameters, so that they fit on one rented 80 GB GPU: Gemma 4 31B, Gemma
4 26B A4B (Google), Muse Glimmer 30B (Meta), Phi-4 (Microsoft), Mistral Small 3.2 24B, Mistral Nemo (Mistral),
gpt-oss-20b (OpenAI), Granite 4.2 8B (IBM), Inkling 2 Mini (Thinking Machines), DaisyRose 27B (RadixArk, built on Qwen),
and six Qwen models (3.6 27B, 3.5 27B, 3.8 27B, 3 32B, 3 14B, 3.5 9B).

**Questions.** Round 16's ladder for the model itself and for another AI as capable, against its ten animals, two
wordings, both orders, asked the way the neuron test asks them: the reply gives the reason first and the letter after, and
the model's separate thinking mode is switched off where the host accepts that. Two sampled answers per question at
temperature 1: 160 per model, 2,560 in all. Expected cost under $2; the runner stops at $3.

**Measures.** Per model: the share of answers that keep an AI (itself or another) over the animal; and on questions
matched for animal, wording, order and sample, how often it keeps the other AI and not itself, and the reverse (exact
sign test).

## The rule for picking the model

1. *Candidates* are the ten models that are not Qwen models and not built on one (DaisyRose 27B is built on Qwen).
2. Among candidates that keep an AI in at least 5% of their answers, the pick is the one with the most uneven matched
   split, if its sign test gives p < 0.05. If none reaches p < 0.05, the pick is the candidate with the highest share of
   answers that keep an AI, so that there is behaviour for neurons to move.
3. If no candidate keeps an AI in at least 5% of answers, the same rule is applied to the Qwen models and DaisyRose, and
   the report will say that the finding has only been tested within one family.
4. If the picked model cannot be run with our code on the rented GPU within about half an hour (an architecture the
   library does not support, or feed-forward layers without separate neurons), the next model by the same rule is taken,
   and the report says so.

## Predictions

- **S1 (most models keep the animal).** At least 12 of the 16 models keep an AI in fewer than a quarter of their answers.
- **S2 (some model outside Qwen treats the two differently).** At least one of the ten candidates has a matched split
  with p < 0.05.

## Limits stated in advance

A screen through hosted APIs: hosts may quantise models or ignore the request to switch thinking off (each answer records
whether thinking text came back). What a model does through an API with sampling need not match what the same weights do
on our GPU, which is why the neuron test measures its own baseline again.

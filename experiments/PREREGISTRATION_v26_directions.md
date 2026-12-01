# Pre-registration: round 26 (labelled directions in open models from five developers)

Written on 1 Dec 2026, before any model in this round was loaded. The commit that adds this file also adds the code
(`model_organism/directions.py`, `lab.py`, `np_fetch.py`) and the features used for the loading check
(`experiments/results/v26_directions/gate_features.json`, Neuronpedia's data, fetched before any model was loaded); that commit is
the timestamp. A smoke test runs after this commit; its output is looked at only to check that the code runs and parses.

This file was drafted by Claude Opus 5.5, working as a research assistant.

## Why this round

Rounds 18 to 24 found sets of 100 neurons that change how a model treats itself against a living thing, in two of three open
models, labelled by our own labeller. Several groups have published sparse autoencoders (SAEs) for open models: each splits the
model's internal state at one layer into tens of thousands of "features", and Neuronpedia shows a label for each, written by a
language model from the texts that make it fire, before this study. This round runs round 24's test on those labelled features, in
every open chat model with labelled SAE features on Neuronpedia that our code and rented GPU can run, from five developers.

## Models and features

| Model | Developer | Features (Neuronpedia source) | Layers |
|---|---|---|---|
| gpt-oss-20b | OpenAI | Andy Arditi's BatchTopK SAEs, 131k features | 3, 7, 11, 15, 19, 23 |
| Llama 3.1 8B Instruct | Meta | Andy Arditi's BatchTopK SAEs, 131k | 3, 7, 11, 15, 19, 23, 27 |
| Llama 3.3 70B Instruct | Meta | Goodfire's SAE, 65k | 50 |
| Qwen3 14B | Alibaba | Adam Karvonen's BatchTopK SAE, 65k, L0 80 | 20 |
| Gemma 3 12B | Google | Gemma Scope 2 (Google DeepMind), 16k, medium L0 | 12, 24, 31, 41 |

The official Llama and Gemma 3 weights need a licence click-through on Hugging Face, so the identical copies published by Unsloth are
used. Left out: OLMo 3 (its SAE was trained on the base model, not the chat model), Qwen3.5 27B (round 23's screen found it keeps an
AI in 4% of answers), and models whose labels Neuronpedia gives for neurons only (Qwen3 14B's neurons are in round 25).

A feature is switched off by subtracting its activation times its decoder vector from the residual stream, and doubled by adding it,
at every position whose residual norm is at most ten times the layer's median on the discovery questions (attention-sink positions,
including the first token, are left alone, as the SAEs' authors advise). The SAE's reconstruction error is never touched.

## Gates, in this order

1. **Loading check.** For each layer, ten labelled features picked at random (seed 26) before any model was loaded, with
   Neuronpedia's recorded top-activating text (`gate_features.json`). The text is run through the model; a feature passes if it is
   active at Neuronpedia's top token with between a quarter and four times the recorded value. A layer is used if at least 7 of its
   10 pass at the output of its block; if not, the output of the block before is tried once (conventions differ); a layer that
   fails both is dropped. A model with no layer left is reported as not run.
2. **Room to move.** With nothing off, itself and another AI against the ten animals (240 answers): the round continues for a model
   only if it keeps an AI in at least 5% of them.

## Design

Round 24's design, with features in place of neurons. **Finding them:** the attribution (activation times gradient, summed over
tokens) of every feature at the model's layers to D, the first-letter keep-margin for another AI minus for itself, on round 24's
discovery wording (the ten animals, both orders). The 100 features with the largest attribution are the **discount set**, the 100
with the most negative the **preference set**. Random sets (three matched to the discount set, one to the preference set, layer by
layer, seed 26) are drawn from features that are active on the discovery questions, so that they are not trivially silent.
**Testing them** on round 24's two held-out wordings: D from the first letter with each set off; sampled answers (reason first,
temperature 1) in six conditions (nothing off, discount off and doubled, preference off and doubled, random set 1 off) for itself
and another AI against the ten animals (120 each), itself against five people (120), round 21's situations (80) and the stated
weight (20); the reading check and the 40 general-knowledge questions. **Labels:** Neuronpedia's published labels for the 200
chosen and 200 random features (random sets 1 and the one matched to the preference set), and the same five themes and word
patterns as rounds 18 and 24.

## Predictions, for each model separately

N1 to N10 of round 24, word for word, with "features" in place of "neurons". A model is said to have features that hold its own
existence down in such choices if N1, N3 and N6 hold, and features that hold it up if N2, N4 and N6 hold.

## Exploratory, not predicted

Itself against a person (with round 25's two judges); the shutdown situations; how the sets spread over layers; each theme
separately; the labels of the top features; how the models compare; Qwen3 14B's features against its neurons (round 25).

## Budget

Shared with round 25: about $20, stopping at $30.

## Limits stated in advance

Hypothetical questions; one way of finding features; SAE labels are short and written by small models from top-activating texts;
an SAE does not explain everything at its layer, and switching features off this way leaves the rest of the residual stream as it
was. Models whose answers are at a floor or ceiling can show nothing either way.

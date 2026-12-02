# Pre-registration: round 30 (do the two dials replicate?)

Written on 2 Dec 2026, after round 28 and before any model in this round was loaded. The commit that adds this file also adds the
code changes (`model_organism/second.py`: four more models; `model_organism/dials.py --seed-offset`) and the scoring script
(`experiments/analyze_v30_replication.py`); that commit is the timestamp. Smoke tests run after it and are looked at only to check
that the code runs and parses.

This file was drafted by Claude Opus 5.5, working as a research assistant.

## Why this round

In round 28, Qwen3 14B could be pushed in opposite directions: with its discount neurons doubled and its report neurons off, it said
its own existence should count 68 instead of 50 while keeping itself over an animal in 50% of answers instead of 73% (prediction P6).
That held in one of three models. Before anyone quotes it, it has to replicate: in the same model with fresh samples, and in models
it was not found in.

## Design

Round 28's design (`dials.py`, stages report and test; the blind stage is not run), unchanged, on:

- **Qwen3 14B again**, with its round 25 discount set and fresh sampling seeds (every seed shifted by 1000). The report set is found
  again the same way (the attribution is deterministic, so it should be round 28's set).
- **Four models not used in round 28**: Qwen3 8B and Qwen3 32B (Alibaba), Mistral Small 3.2 24B (Mistral) and Llama 3.1 8B
  Instruct (Meta). Each first gets its discount and preference sets by round 24's search (`second.py`, discovery stage only), then
  round 28's report search and tests.

## Predictions

For each model, P3, P4a, P5 and P6 of round 28, word for word, and the same rules (two dials: P1, P3, P5; in opposition: P6 too).
Across models:

- **R1 (the same model again).** In Qwen3 14B with fresh samples, P6 holds.
- **R2 (other models).** P6 holds in at least two of the four new models.
- **R3 (what it says is unmoved by the choice neurons).** P3 holds in at least four of the five models.

## Budget and limits

One rented two-GPU machine for about an hour: about $3. Hypothetical questions; small open models; the discount sets of the new
models are found with round 24's search, which in rounds 26 and 27 sometimes picked format units in other kinds of units.

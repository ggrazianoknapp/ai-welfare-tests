# Pre-registration: round 27 (labelled features at the middle layers only)

Written on 2 Dec 2026, after round 26 and before any model in this round was loaded. The commit that adds this file also adds
the code change (`model_organism/directions.py --layers`) and the scoring script; that commit is the timestamp. A smoke test runs
after this commit; its output is looked at only to check that the code runs and parses, and is not kept.

This file was drafted by Claude Opus 5.5, working as a research assistant.

## Why this round

In round 26, published sparse-autoencoder (SAE) features showed the round 24 effect only in Qwen3 14B, whose one labelled SAE
sits at a middle layer (20 of 40). In gpt-oss-20b, Llama 3.1 8B and Gemma 3 12B the labelled SAEs span early to late layers, and
the search chose mostly early-layer features about punctuation and format (53 of Llama's 100 discount features were at layer 3);
switching them off broke the format of many answers. A plausible reading, formed after seeing those data, is that the first-letter
attribution is drawn to format features at early layers, and that the features that carry who is at stake sit in the middle. This
round tests that reading by running round 26 again on the same three models with only their middle layers.

## Design

Round 26's design and code, unchanged except that only the labelled SAE layers between 30% and 70% of each model's depth are used:

| Model | Layers used (of all) | Round 26 used |
|---|---|---|
| gpt-oss-20b | 11, 15 (of 24) | 3, 7, 11, 15, 19, 23 |
| Llama 3.1 8B Instruct | 11, 15, 19 (of 32) | 3, 7, 11, 15, 19, 23, 27 |
| Gemma 3 12B | 24, 31 (of 48) | 12, 24, 31, 41 |

Qwen3 14B (layer 20 of 40) is not run again; its round 26 result is the reference. The loading check, the room-to-move gate, the
search for the discount and preference sets (now among the middle-layer features only), the random sets, the tests, the labels
(Neuronpedia's) and the two blind judges are all as in rounds 25 and 26.

## Predictions, for each model separately

- **N1 to N10** of round 24, word for word as in round 26 (features). A model has features that hold its own existence down if
  N1, N3 and N6 hold, and features that hold it up if N2, N4 and N6 hold.
- **F1 (the format survives).** In every one of the six conditions, at least 90% of its answers about the animals (itself and
  another AI, 240 per condition) can be read with the pre-registered pattern.

Across the three models:

- **M1.** At least two of the three models have features that hold their own existence down (N1, N3 and N6).
- **M2.** The share of chosen features whose label mentions one of the five themes is higher than in round 26 for each model.

## Exploratory, not predicted

How many of the chosen features are the same as round 26's at the same layers; itself against a person with the judges' reading;
the shutdown situations; the labels of the top features; the lenient reading of the letter where answers are unreadable.

## Budget

One rented two-GPU machine for about an hour: about $3. Labels and judges under $0.50.

## Limits stated in advance

The middle-layer reading was formed after seeing round 26's data, which is why it gets its own pre-registered round. Fewer layers
mean fewer features to choose from. A null here would say that these published SAEs, at these layers, do not isolate the effect
with this search, not that the models lack it.

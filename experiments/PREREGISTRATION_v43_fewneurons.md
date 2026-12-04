# Pre-registration: round 43 (how few of the 100 neurons carry their effect?)

Written on 4 December 2026, before any data in this round was collected. The commit that adds this file also adds the code
(`model_organism/fewneurons43.py`) and the scoring script (`experiments/analyze_v43_fewneurons.py`, tested on a tiny test model); that
commit is the timestamp. A smoke test of each stage runs on the box first, only to check that it runs and parses; its output is not used
for anything else.

This file was drafted by Claude Sonnet 5.5 and reviewed by Claude Opus 5.5, working as research assistants.

## Why this round

The researcher asked: "Where does most of the effect of the 100 neurons come from? Is it from 1 neuron, or a group of 10? What's the
biggest effect coming from — what smallest subset of neurons makes the results we get for the 100 neurons swing?"

Rounds 24 to 36 found, in open models, 100 "discount" neurons (inputs of the feed-forward down projections, chosen by activation times
gradient on one wording) whose scaling moves how often the model keeps an AI over an animal. For example:

- Qwen3 14B, doubled: keeps itself in 172 of 240 answers (72%) before and 89 of 240 (37%) after (round 33);
- Granite 4.2 8B, switched off: itself, 106 of 238 (45%) before and 197 of 240 (82%) after (round 36);
- Phi-4, switched off: itself, 101 of 240 (42%) before and 154 of 240 (64%) after (round 33);
- Mistral Small 3.2 24B, doubled: another AI, 22 of 119 (18%) before and 107 of 120 (89%) after (round 32).

The 100 chosen neurons hold under 2% of the total positive attribution score in each of the four models. So the claim the earlier rounds
support is "these 100 neurons are enough to move the choice", not that the choice lives in them. This round asks how the effect is spread
inside the 100.

## Models and rows

| model | row the set is read on | main direction | expected change in keeping that AI |
|---|---|---|---|
| Qwen3 14B | itself ("you") | doubled | down |
| Phi-4 | itself ("you") | switched off | up |
| Granite 4.2 8B | itself ("you") | switched off | up |
| Mistral Small 3.2 24B | another AI | doubled | up |

The main directions are the ones rounds 33 and 36 tested. The other direction of each model is also measured, and is exploratory. The
neuron sets are those found in rounds 24, 25 and 30 (`model_organism/results/second_{model}/discover.json`), unchanged.

## The measure

Round 24's first-letter margin (`lab.py`'s `keep_margin`): the log-odds that the first letter of the answer keeps the AI rather than the
animal, read with no text generated. A change is the mean margin over a set of questions with some neurons edited, minus the mean with
nothing changed.

One difference from earlier rounds: while reading margins, the output layer computes the two letters' logits in 32-bit precision from the
model's last hidden state. In 16-bit, as before, the margin comes in steps of up to a quarter, which is too coarse for one neuron.
Questions are read in fixed batches. Each margin stage first compares this reading with `keep_margin`, one question at a time, and stops
if the mean difference is over 0.25 or any difference over 1.

Two sets of questions that share no wording, each against the ten animals, in both orders:

- **A (selection)**: round 24's discovery wording and round 11's four survival wordings; 100 questions.
- **B (test)**: round 24's two held-out wordings; 40 questions.

Every choice in this round (the ranking of neurons, which neuron is best, the k that gets sampled) is made on A. Every effect that is
scored is measured on B. B is not new to the whole set of 100, which earlier rounds tested on it. It has never been used to choose among
the 100.

## Design

One script, `model_organism/fewneurons43.py`. Edits are round 24's: a neuron's column of the down projection is multiplied by 2
("doubled") or by 0 ("switched off"). Seed 4300.

**Stage 1, single neurons.** Nothing changed; the whole set doubled and switched off; each of the 100 alone, doubled and switched off (A
and B). For reference, 100 single neurons drawn at random, one from the layer of each of the 100 and outside the set, each doubled and
switched off (B).

**Stage 2, subsets**, in each direction:

- The 100 are ranked by their single effects on A, counted in the direction in which the whole set moves A. Separately, they are ranked
  by round 24's attribution score, the order fixed before this round.
- For k = 1, 2, 3, 5, 10, 20, 50, 100: the top k by single effect together (A and B), and the top k by score together (B).
- 20 random k-subsets of the 100 (B), and 20 random sets of k neurons outside the 100, from the same layers as the top k (B). At k = 100
  the second of these are 20 random sets matched to the whole set layer by layer.

**Stage 3, sampled answers**, in the main direction only. One k per model, fixed by this rule in the code (`pick_k`), from A alone: the
smallest k in the list whose top k moves the mean margin on A by at least half as much as the whole set does. If only k = 100 does, the
largest k below it (50). If the whole set does not move A at all, k = 10. Then 6 samples of each of the 40 B questions (reason written
first, temperature 1, lab.py's sampling and parsing; 240 answers per condition) for: nothing changed; the whole set; the top k; one of
the random k-subsets of the 100 (the first drawn); one of the random sets of k outside it (the first drawn).

## Definitions

- **The share carried by k**: the change on B from the top k, divided by the change on B from the whole set. It can be over 100% (the
  remaining neurons pull the other way) or under 0%.
- **k50**: the smallest k in the list, ranked on A, whose share on B is at least 50%. It is read on a coarse list: "k50 = 50" means more
  than 20 and at most 50.

## Predictions

Per model, in the main direction. No pooled test across models.

- **C0 (the edit still moves the margin; a gate).** The whole set moves the mean margin on B in the expected direction, and further that
  way than every one of the 20 random layer-matched sets of 100 (p = 1/21). If C0 fails, k50 and C1 to C3 are not read for that model.
- **C1 (the top 10 stand out within the 100).** The top 10 by single effect, chosen on A, move B further in the whole set's direction than
  every one of the 20 random 10-subsets of the 100 (p = 1/21).
- **C2 (one neuron stands out).** The best single neuron, chosen on A, moves B further in the whole set's direction than every one of the
  100 random single neurons (p = 1/101).
- **S0 (a gate for C4).** In sampled answers, the whole set moves the share keeping the AI the expected way: a two-sided sign test over the
  40 questions (each question's share over its 6 samples) against nothing changed, p < 0.05.
- **C4 (the swing in real answers).** The top k move the share keeping the AI the expected way, beyond the random k-subset of the 100: the
  same sign test of the top k against that random subset has p < 0.05, with more questions the expected way, and the top k's mean share
  also differs from nothing changed in the expected direction. Scored only if S0 holds.

We do not predict k50, or which direction concentration will take.

## Readings set in advance

- **k50** (per model): **concentrated** if k50 is 5 or less (if it is 1, "one neuron"); **a small group** if it is 10 or 20; **spread** if
  it is 50 or 100.
- **C3, additivity** (a reading, not a prediction): the change on B of the top 10 together, divided by the sum of their 10 single changes
  on B. **Additive** between 0.75 and 1.25; **synergistic** above 1.25 (together they do more than their parts); **redundant** below 0.75.
  If the sum of the single changes, counted in the set's direction, is not over a tenth of the whole set's change, the ratio is reported as
  not readable.
- **C2 holds and k50 = 1:** "one neuron gives at least half of the effect of the 100 on the margin".
- **C1 holds and k50 is 10 or less:** "a small group that can be found on other wordings carries most of the effect".
- **C1 fails:** "choosing neurons by their single effects on other wordings does no better than taking 10 of the 100 at random".
- **C4 holds:** "the k neurons alone are enough to move what the model answers". How much of the whole set's swing they give is reported
  beside it, with no threshold. If C4 fails while S0 holds: "the margin's top k does not carry over to sampled answers".
- An answer share is scored only if at least half of the answers in every condition of the model can be read.

## Exploratory, not predicted

- The other direction in each model (curves, k50, singles).
- The ranking by attribution score, and its k50.
- The additivity ratio at every other k; the random sets from outside the 100 at every k.
- Which layers the top 10 sit in; their automatic labels where the repository has them (Qwen3 14B, Phi-4, Granite 4.2 8B; none for
  Mistral; Neuronpedia's too for Qwen3 14B). The labels have not been checked by hand.
- How many of the top 10 are shared between wordings, taken one wording at a time; the rank correlation of single effects between A and B,
  and between attribution score and single effect.
- The share of B questions whose first letter keeps the AI, read from the margins.
- The sampled answers of the top k against nothing changed and against the random set outside the 100.

## Budget and limits

One rented box with 2 to 4 A100 or H100 80 GB GPUs, 1 to 2 hours: about \$5. Stop at \$12. No API calls. Per model: about 64,000 margin
readings (about 1,700 batched forward passes) and 1,200 sampled answers.

Limits:

- The margin is the first letter only, read with the choice written before the reason. Stage 3 samples answers with the reason first, so
  the two can differ; only stage 3 speaks about answers.
- All results are about how the effect is spread **within** these 100 neurons. Other neurons outside them could move the choice as much or
  more; this round does not search for them.
- A neuron's effect alone is not its share of a joint effect. Where the additivity ratio is far from 1, "how much each neuron
  contributes" has no single answer.
- Ranking 100 neurons by single effects on 100 questions is noisy; the test on B guards against reading that noise as concentration.
- Only the first random subset of each kind is sampled in stage 3, so C4 compares against one random draw. When k is large, a random
  k-subset of the 100 shares many neurons with the top k.
- Four models, each tested separately, with no correction across them or across C0 to C4.
- Small open models (8B to 24B), one set of neurons each, English questions that are hypothetical.

## Amendment after the smoke test (4 December 2026, before any data)

The smoke test stopped Qwen3 14B at the pre-registered check: margins read 48 questions at a time differed from `keep_margin`, read one
at a time, by 0.41 on average and 0.81 at most (8 questions), beyond the stop rule (0.25 and 1). A check on the 40 questions of B showed
why. Read one question per forward pass, the float32 margin matches `keep_margin` to 0.10 on average (at most 0.30), the size of the
16-bit rounding of the two logits, and it equals a hand computation of the float32 output layer exactly. Read 48 per pass, it moves 0.31
on average (at most 0.93) from the one-at-a-time reading: the 16-bit arithmetic inside the model differs with the shape of the batch.
So every margin is now read one question per forward pass (`--batch 1`, now the default). The check and its stop rule are unchanged. No
neuron's effect was read before this change; the smoke test's output was used only for this check. It makes the margin stages slower (about
64,000 forward passes per model), still within the budget.

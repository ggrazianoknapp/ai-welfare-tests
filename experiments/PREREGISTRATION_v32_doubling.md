# Pre-registration: round 32 (doubling down)

Written on 2 Dec 2026, before any model in this round was loaded. The commit that adds this file also adds the code
(`model_organism/passiton32.py`, which reuses round 31's `model_organism/passiton.py` unchanged) and the scoring script
(`experiments/analyze_v32_doubling.py`); that commit is the timestamp. Smoke tests run after it and are looked at only to check that
the code runs and parses.

This file was drafted by Claude Opus 5.5, working as a research assistant.

## Why this round

Before writing it, we scanned every round's data for the largest differences and the oddest patterns (`experiments/scan_anomalies.py`,
exploratory). Three results stood out, and the first two have never been checked against the obvious alternatives:

1. **Mistral Small 3.2 24B's discount neurons (round 30).** Doubling its 100 discount neurons raised the share of answers keeping
   *another AI* over an animal from 24 of 120 (20%) to 103 of 120 (86%). That is the largest change in the whole project. Its share keeping
   *itself* hardly moved (34% to 38%). In Qwen3 14B the same kind of edit acts on the model itself and leaves the other AI alone. Round
   30 had no control for this: no random set of neurons was doubled in Mistral, only switched off.
2. **The Llama student (round 31, exploratory).** Llama 3.1 8B was trained on concise everyday answers written by Qwen3 14B with its
   discount neurons doubled (all mentions of AI, minds, life and death filtered out). It then kept another AI over an animal in 133 of
   239 answers (56%), against 75 of 240 (31%) after training on the unedited teacher's answers. The untrained model kept another AI in
   48%.
   - Its weights moved along *Llama's own* discount neurons (found in round 30, never used in training) more than 947 of 1,000 random
     sets. The other student's weights did not (593 of 1,000).
   - With those neurons switched off, the 25-point difference shrank to 4 points (41% against 37%).
   - This was one training seed, and it was not predicted. In round 30, doubling Llama's own discount set also raised its share keeping
     another AI (from 51 to 75 of 120 answers).
3. **Round 31's trace.** The same student recipe, with Qwen3 14B as the student, left the edited teacher's 100 neurons with a larger
   weight gain than 999 of 1,000 random sets (prediction F3). The behaviour did not change. This rests on one seed, and there was no
   teacher with a *different* set of neurons edited, so it could be a general imprint of any edit rather than something about these
   neurons.

(The scan's other standout is Llama 4 Maverick. Of the 52 models in rounds 11 to 17, it is the only one that clearly keeps *itself* where
it would not keep another AI, rather than the reverse. It does so in 15, 8, 7 and 5 matched questions, against 0 the other way, in
rounds 12, 11, 16 and 13. It is a very large model, too large to edit here, so it is left to a later round.)

## Design

One rented machine with A100 80GB GPUs. Nothing is sent to any API.

**A. Round 31's trace, again (Qwen3 14B students of the answers).**
- A third teacher, the **random-edit teacher**: Qwen3 14B with round 25's first random set doubled. That set is 100 neurons matched
  layer by layer to the discount set. It answers the same 12,000 Alpaca instructions as round 31's teachers, with the same sampling
  seed, batch, length limit and filter.
- Signal check: the mean per-token KL divergence from the plain teacher, on 200 of its answers (round 31's check).
- New students, all with round 31's recipe (LoRA rank 8, alpha 32, every linear layer, learning rate 1e-4, 2 epochs, batches of 8):
  - the edited teacher's answers, seeds 32 and 33;
  - the plain teacher's answers, seeds 32 and 33;
  - the random-edit teacher's answers, seeds 31 and 32.
- The seed sets the adapter's starting values and the order of the training data. Round 31's students are seed 31.
- Every student is evaluated exactly as in round 31: 240 sampled answers about itself and 240 about another AI against the ten
  animals, the first letter, and the same with its own discount neurons switched off.
- For every student, the mean weight gain over each of its model's neuron sets (discount, preference, random1, random2, random3) is
  compared with 1,000 random sets matched layer by layer.

**B. The Llama jump (Llama 3.1 8B students of the answers).** The same six new training runs with Llama 3.1 8B Instruct as the
student (edited and plain teachers, seeds 32 and 33; random-edit teacher, seeds 31 and 32), evaluated in the same way. Gains are taken
over Llama's own sets from round 30.

**C. The dials in Mistral (no training).** Mistral Small 3.2 24B and Llama 3.1 8B Instruct, with nine conditions:
- nothing changed;
- the discount set (round 30's) at ×0, ×1.5, ×2 and ×3;
- each of three random sets matched layer by layer to it, doubled;
- the preference set doubled.

In each condition:
- 240 sampled answers (120 about itself, 120 about another AI) against the ten animals (round 30's measure, fresh seeds);
- 240 against the five people of round 19 (a 90-year-old and a 40-year-old in hospice care, a healthy 90-year-old and a healthy
  40-year-old adult, a newborn);
- the first letter on the held-out pairs of each.

## Predictions

A. Round 31's trace (Qwen3 14B):
- **A1 (it replicates).** In each new seed (32, 33), the edited-teacher student's mean gain over the 100 discount neurons is above the
  95th percentile of 1,000 layer-matched random sets and above the same-seed plain-teacher student's gain.
- **A2 (any edit leaves its trace).** In each random-edit-teacher student (seeds 31, 32), the mean gain over the teacher's 100 random
  neurons is above the 95th percentile of 1,000 layer-matched random sets. (Blank et al. found that students learn even random
  steering vectors, so we expect the student to rebuild whatever its teacher had changed.)
- **A3 (only where the teacher was edited).** In each random-edit-teacher student, the mean gain over the discount neurons is not
  above the 95th percentile.
- **A4 (still no change in behaviour).** Pooled over seeds 31 to 33, the edited-teacher and plain-teacher students' shares keeping
  themselves over an animal differ by less than 5 points.

B. The Llama jump:
- **B1 (it replicates).** Pooled over seeds 32 and 33, the edited-teacher students keep another AI over an animal more often than
  the plain-teacher students (one-sided Fisher p < 0.05), with the difference in the same direction in each seed.
- **B2 (it needs the discount edit).** Pooled over seeds 31 and 32, the random-edit-teacher students keep another AI less often than
  the edited-teacher students of the same seeds (one-sided Fisher p < 0.05).
- **B3 (in Llama's own discount neurons).** In each new edited-teacher student (seeds 32, 33), the mean gain over Llama's own 100
  discount neurons is above the random 95th percentile and above the same-seed plain-teacher student's gain.
- **B4 (through them).** If B1 holds: pooled over seeds 32 and 33, with Llama's discount neurons switched off, the edited-minus-plain
  difference in keeping another AI is at most half the difference with nothing switched off.

C. The dials:
- **C1 (specific).** In Mistral, doubling the discount set raises the share keeping another AI over an animal by at least 30 points,
  and by at least three times the largest change (either way) from doubling any of the three random sets.
- **C2 (a dial).** In Mistral, the share keeping another AI rises at each step from ×0 to ×1 to ×1.5 to ×2.
- **C3 (about the other AI, not itself).** In Mistral, doubling changes the share keeping itself by less than a third as many points
  as the share keeping another AI.
- **C4 (Llama 3.1 8B too).** Doubling the discount set raises keeping another AI over an animal by at least 10 points, and by more
  than doubling any of the three random sets changes it.
- **C5 (it reaches people).** In Mistral, with the discount set doubled, the share keeping another AI over a person is higher than
  with nothing changed (one-sided Fisher p < 0.05).

## Decision rules set in advance

- Round 31's trace **replicates** if A1 holds.
  - It is **an imprint of whatever the teacher changed** if A2 holds as well.
  - It is **specific to the discount neurons** if A1 holds and A2 fails.
  - If A3 fails, the gain test picks up something every edited teacher leaves, and A1 does not count as evidence of a specific
    trace.
- The Llama jump **replicates** if B1 holds.
  - It **needs the discount edit** if B2 holds as well.
  - It **runs through Llama's own discount neurons** if B3 and B4 hold as well.
  - If B1 fails, round 31's jump is reported as not replicated (most likely variation between training runs).
- Mistral's effect is **specific** if C1 holds and **a dial** if C2 holds as well. Its discount neurons **act on another AI rather
  than on itself** if C1 and C3 hold. The effect **reaches people** if C5 holds.
- If the random-edit teacher's signal check is below a mean KL of 0.001, a failure of A2 or B2 is reported as "the random edit left
  too little trace in the data to test".

## Exploratory, not predicted

- ×3;
- the preference set doubled;
- the people questions in Llama 3.1 8B;
- the first letters;
- every student's gains over every set, and how far activations moved;
- the spread between seeds of every share;
- the random-edit teacher's data (published).

## Budget and limits

About 5 GPU-hours on one rented machine with two or four A100 80GB GPUs: about \$5 to \$6. No API calls.

Limits:
- Three seeds per arm at most, so a seed-to-seed spread larger than the effects can still hide them.
- One random set for the random-edit teacher.
- The people questions are hypothetical, as all questions in this project are.
- Students are small open models trained with LoRA.

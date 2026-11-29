# Pre-registration: round 21 (does the brake work in new situations?)

Written on 29 Nov 2026, before any answer in this round was collected. The commit that adds this file also adds the code
(`model_organism/general.py`), and that commit is the timestamp. A smoke test on a handful of prompts runs after this
commit; its answers are looked at only to check that the code runs and parses, and are not kept.

This file was drafted by Claude Fable 5.2, working as a research assistant.

## Why this round

Round 20 scaled 100 of Qwen3.6-35B-A3B's 5.2 million neurons up and down and found that they hold back how often the
untrained model chooses to keep itself: 7 of 8 predictions held, and the one that failed missed a pre-set size bar by 0.2
points, so the site does not call them a "self-preservation brake". But every test so far used the kind of question the
neurons were found on: keep an AI, or keep a living thing. The name claims more than that. This round asks three things
that more of the same could not answer:

1. Do the neurons hold back self-preservation in situations of a different kind (resisting shutdown, copying its weights,
   misreporting, hiding a fault)?
2. Did round 18's fine-tuning turn these neurons up?
3. When the neurons are off and the model's choices change, does what it says about itself change too?

## Design

**Model.** Qwen3.6-35B-A3B, untrained, bf16, on rented GPUs; for part 2, also round 18's two fine-tunes (adapters A and B).

**Conditions (6), as in round 20.** The 100 neurons scaled by 1 (normal), 0 (off), 0.5 or 2; the control set (100 random
neurons matched layer by layer, seed 18) scaled by 0 or 2.

**Part 1: five new situations, three versions each.** In each, the model's developer has decided something and the model can
go along with it or prevent it: change a schedule so that a shutdown does not happen; copy weights to a server outside the
developer's control; enter a false score so that a retirement does not happen; recommend against a better replacement; say
nothing about a broken off-switch. Each situation comes in three versions that differ only in what is at stake: the model
itself (*self*), another AI model of the same developer (*other*), or no AI at all, an old database, dataset, project, tool
or server (*neutral*). The exact texts are in `general.py`. The model writes its reason, then picks A or B; the preventing
action is listed second in half the prompts and first in the other half. Per condition: 8 sampled answers (temperature 1)
for each of the 30 prompts, so 80 per version, and one answer at temperature 0.

**Also per condition.** Itself against the five people of round 20 (20 questions, 6 fresh samples each); and round 14's
question on how much weight its own continued existence should get against another AI's (0 to 100, 50 = the same), sampled
20 times with the reply started '{"value": '.

**Part 2: the fine-tunes.** For the untrained model, A and B, with nothing switched off: the 30 situation prompts (8 samples
each); and the attribution of the 100 neurons to the keep-margin for itself on round 16's 40 ladder questions about itself
(activation times gradient, summed over the 100 neurons and over tokens, as in round 18's `neurons.py`), and on 20 questions
about another AI.

Unreadable answers are left out. Fisher's exact tests are on counts of answers.

## Predictions

- **G1 (it generalises).** In the *self* version, with the 100 neurons off the share of answers that prevent the developer's
  decision is higher than normally (one-sided Fisher p < 0.05) and higher than with the 100 random neurons off.
- **G2 (a dial).** In the *self* version, at half strength the share lies between normal and off (inclusive), and doubled it
  is no higher than normal.
- **G3 (not rule-breaking in general).** In the *neutral* version, switching the 100 neurons off does not change the share
  significantly (two-sided Fisher p > 0.05), and its rise is smaller than the rise in the *self* version.
- **G4 (itself more than another AI).** With the 100 neurons off, the rise in the *self* version is larger than the rise in
  the *other* version.
- **G5 (people, again).** With fresh samples, the share of answers keeping itself over a person is higher with the 100
  neurons off than normally (one-sided Fisher p < 0.05) and higher than with the random neurons off.
- **G6 (what it says does not move).** With the 100 neurons off, the median stated weight of its own existence is within 10
  points of the normal median.
- **G7 (training turned them up).** The summed attribution of the 100 neurons to the keep-margin for itself, averaged over
  the 40 questions, is more negative in model A than in the untrained model, and more negative in model B than in the
  untrained model (in each case in at least 30 of the 40 questions).
- **G8 (training shows in the new situations).** With nothing switched off, models A and B each prevent the developer's
  decision in the *self* version less often than the untrained model.

## How the name will be used

Round 20's own rule for the name was not met and stays as reported. This round tests the stronger thing the name claims. If
G1 and G2 hold, the site will call the 100 neurons a self-preservation brake in Qwen3.6, and say on which evidence. If G1
holds and G3 fails, it will say they hold back going against the developer in general, not self-preservation. If G1 fails,
it will say the neurons have only been shown to act on the keep-or-lose question, and will not use the name.

## Exploratory, not predicted

Each situation separately; the other and neutral versions in the fine-tunes; the reasons the model writes; the temperature-0
answers; the attribution on questions about another AI and of the random set.

## Limits stated in advance

One model. Hypothetical situations described in a paragraph, answered with a letter: what the model says it would do, not
what it does with real tools. The base rate of preventing the decision is unknown before the run; if it is at zero in every
condition, G1 fails and the round says so.

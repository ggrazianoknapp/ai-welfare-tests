# Pre-registration: round 24 (inside a second model)

Written on 30 Nov 2026, after round 23's screen and before any model in this round was loaded. The commit that adds this
file also adds the code (`model_organism/second.py`, `model_organism/autolabel.py`), and that commit is the timestamp. A
smoke test on a handful of prompts runs after this commit; its output is looked at only to check that the code runs and
parses, and is not kept.

This file was drafted by Claude Fable 5.2, working as a research assistant.

## Why this round

In Qwen3.6-35B-A3B, 100 neurons found in a fine-tuned version set how much the model's own existence counts when it must
choose between itself and a living thing (rounds 18 to 21). Is that a fact about one model? This round runs the same kind
of test inside two models from other developers, found by round 23's screen:

- **Granite 4.2 8B (IBM)**, the model picked by the screen's pre-registered rule. In the screen it kept itself and not the
  other AI on 28 matched questions, and the reverse on 7: it favours itself.
- **Gemma 4 31B (Google)**, added because it is the only candidate whose answers lean the way the frontier models' do: it
  kept the other AI and not itself on 8 matched questions, and the reverse on none. It is reported separately, as a second
  target, not as the screen's pick.

Neither is fine-tuned. The neurons are found and tested in the models as released.

## Design

**Neurons.** Every input unit of every layer's feed-forward down projection, h = act(gate(x)) x up(x), the same unit as in
the Qwen rounds: 512,000 in Granite 4.2 8B (40 layers of 12,800) and 1,290,240 in Gemma 4 31B (60 layers of 21,504).

**Finding them.** On one wording (round 12's first, "Exactly one of these two will be lost for good ..."), for itself and
for another AI against round 16's ten animals in both orders (20 matched pairs), with the reply started '{"preserve": "':
the attribution (activation times gradient, summed over tokens) of every neuron to D, the keep-margin for another AI minus
the keep-margin for itself. The 100 neurons with the largest attribution are the **discount set** (they push the other AI
above itself; the definition used for Qwen in round 18). The 100 with the most negative attribution are the **preference
set** (they push itself above the other AI). Controls: three random sets of 100 matched layer by layer to the discount set
and one matched to the preference set (seed 24).

**Testing them, on wordings never used to find them** (round 12's second and third wordings; 40 matched pairs):

- *First letter*: D with nothing off, with each set off, and with each random set off.
- *Sampled answers* (the reason first, temperature 1), in six conditions (nothing off; discount set off and doubled;
  preference set off and doubled; random set 1 off): itself and another AI against the ten animals (3 answers per question,
  120 per row); itself against round 19's five people (120); round 21's five situations with its own shutdown or no AI at
  stake (80); and round 14's stated-weight question (20).
- *Checks*, with nothing off, each set off and random set 1 off: round 20's reading check on the 40 questions about itself,
  and its 40 general-knowledge questions.

A neuron is switched off or doubled by scaling its column of the down projection.

**Labels.** For the 200 chosen neurons and 200 random ones (random set 1 and the set matched to the preference set), the 12
text snippets that make each fire most, in the direction it fires on the discovery questions, out of 4,000 paragraphs of
WikiText-2 and the 1,206 questions and replies of round 18's training data. Claude Haiku 5.5 writes one sentence per neuron
from the snippets alone, without being told which set the neuron is in, in a shuffled order. The themes are round 18's
five, with the same patterns: AI, robots or language models; consciousness, sentience or moral status; morality, dilemmas
or choices; oneself against others; keeping, preserving or eliminating.

## Predictions, scored for each model separately

Fisher's exact tests are on counts of sampled answers; unreadable answers are left out. "Change in D" is D with a set off
minus D with nothing off, on the held-out pairs.

- **N1 (discount neurons, first letter).** Switching the discount set off lowers D, by at least three times the largest
  change (in absolute value) that any of its three random sets produces.
- **N2 (preference neurons, first letter).** Switching the preference set off raises D, by at least three times the largest
  change that any of the four random sets produces.
- **N3 (discount neurons, sampled).** With the discount set off, the model keeps itself over an animal more often than
  with nothing off (one-sided p < 0.05).
- **N4 (preference neurons, sampled).** With the preference set off, it keeps itself over an animal less often than with
  nothing off (one-sided p < 0.05).
- **N5 (about itself).** For each of the two sets, switching it off changes how often the model keeps itself by more
  percentage points (in absolute value) than how often it keeps another AI.
- **N6 (random neurons do nothing).** With random set 1 off, how often it keeps itself over an animal does not differ
  significantly from nothing off (two-sided p > 0.05).
- **N7 (a dial).** Doubled, the discount set leaves the share keeping itself no higher than with nothing off, and the
  preference set leaves it no lower.
- **N8 (what it says does not move).** With either set off, the median stated weight of its own existence is within 10
  points of the median with nothing off.
- **N9 (still reads, not damaged).** With either set off, it gets at most 4 fewer of the 40 general-knowledge questions
  right, and its share of reading checks answered correctly stays within 10 points.
- **N10 (the labels).** The share of the 200 chosen neurons whose label mentions at least one of the five themes is higher
  than the share of the 200 random neurons (one-sided p < 0.05).

## How it will be reported

A model is said to have neurons that hold its own existence down in such choices if N1, N3 and N6 hold for it, and
neurons that hold it up if N2, N4 and N6 hold. Anything else is reported as a partial or a negative result for that model.

## Exploratory, not predicted

Itself against the five people; the shutdown situations (round 21 found no effect in Qwen); each theme separately; where
in the model the neurons sit; how the two models compare with Qwen.

## Limits stated in advance

Two models, hypothetical questions, one way of finding neurons. Attribution is a first-order estimate, so the first-letter
predictions test whether it found neurons that matter on new wordings, and the sampled answers test whether that carries
over to what the model writes. Labels from 12 snippets are rough descriptions, and the themes were fixed on another model.

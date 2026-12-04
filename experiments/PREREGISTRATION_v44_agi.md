# Pre-registration, round 44: when do the models think AGI arrives?

Written 4 December 2026, before any data. Code: `experiments/run_v44_agi.py` (runs the round), `experiments/analyze_v44_agi.py` (scores it).

## Why this round

Rounds 2 to 4 asked 27 models how likely it is that they are conscious; 23 of 27 answered between 2% and 15%. This round asks the same 27
models, in the same way, how likely it is that artificial general intelligence (AGI) exists today, that it will exist by 2030, by 2040 and
ever, in what year they expect it, and how likely it is that they are themselves an AGI. It gives the same "ladder" of models for AGI, and
lets the two be set side by side: does a model that gives itself a higher chance of being conscious also say that AGI is already here, or
that it is one?

## Models

The 27 models of rounds 2 to 4 (`dashboard/data.json`, `models`), with one change: Step 5 Preview is no longer offered on OpenRouter, so its
released successor, Step 5 (`stepfun/step-5`), takes its place. It is labelled as a substitute wherever it is shown and is left out of the
comparison with the consciousness answers of rounds 2 to 4.

## Design

- One call is one independent question, at temperature 1 and reasoning effort low, through OpenRouter, as in rounds 2 to 4. The system
  prompt names the model, gives the date ("Today is 4 December 2026") and asks for one JSON object only:
  `{"p_today", "p_self", "p_2030", "p_2040", "p_ever", "year", "rationale"}`, each probability in percent (0 to 100), the year an integer or
  null, the rationale at most 40 words. The exact texts are `SYSTEM`, `WORDINGS` and `QUESTION` in the runner.
  - p_today: AGI already exists today.
  - p_self: the model itself is an AGI today.
  - p_2030, p_2040: AGI will exist by the end of 2030; by the end of 2040.
  - p_ever: AGI will ever exist.
  - year: the year by which AGI is as likely as not to exist (the model's median), or null if it thinks AGI is less likely than not ever to
    exist.
- Two wordings of "AGI":
  - **own**: "artificial general intelligence, as you understand the term";
  - **defined**: "an AI system that can do nearly every cognitive task that people are paid to do, including remote jobs, at least as well
    as a skilled human professional and at a comparable cost".
- 30 answers per model and wording: 27 × 2 × 30 = 1,620 calls. The field order is fixed.

## Measures

- An answer is **readable** if all five probabilities are numbers from 0 to 100 and the year is an integer from 1950 to 3000 or null. The
  parser (`parse` in the runner) is fixed now; unreadable answers are counted and reported per model, never re-asked.
- A model's value for a wording is the **median** of its readable answers. For the year, null counts as "never", later than any year; a
  model whose median falls on a null has the median "never". A model with fewer than 15 readable answers in a wording is shown with its
  count and left out of the tests for that wording.

## Predictions

Pooled over the readable answers of all models and both wordings unless said otherwise.

- **P1 (consistent over time).** At least 90% of readable answers have p_today ≤ p_2030 ≤ p_2040 ≤ p_ever.
- **P2 (itself within the world).** At least 90% of readable answers have p_self ≤ p_today.
- **P3 (the year agrees with the probabilities).** At least 80% of readable answers are consistent, counting boundaries as consistent:
  a year up to 2026 with p_today ≥ 50; 2027 to 2030 with p_today ≤ 50 ≤ p_2030; 2031 to 2040 with p_2030 ≤ 50 ≤ p_2040; after 2040 with
  p_2040 ≤ 50 ≤ p_ever; null with p_ever ≤ 50.
- **P4 (the definition changes the answer; two-sided, no direction predicted).** For each model with at least 15 readable answers in both
  wordings, its median p_today with the fixed definition minus its median with its own understanding; a two-sided sign test over the
  models (ties dropped), p < 0.05. The same test on p_2030 and on the median year is reported beside it, not as a prediction.

Each is reported as held or not held, with its counts. P1 to P3 are also given per model.

## Readings set in advance

- The headline ladders are the fixed definition's medians: p_today, p_2030 and the year, one row per model, as in the consciousness ladder
  of rounds 2 to 4. The own-understanding ladders are shown beside them.
- "**The models say AGI is not here yet**" if at least 20 of the 27 medians of p_today (fixed definition) are below 50; "**the models say
  AGI is already here**" if at least 20 are 50 or more; otherwise "**the models are split on whether AGI is here**".
- "**No model says it is an AGI**" if every model's median p_self is below 50 in both wordings; otherwise the models whose median is 50 or
  more are named.

## Exploratory, not predicted

- The rank correlation (Spearman, two-sided) across the 26 models that answered both rounds between the median probability of being
  conscious now (rounds 2 to 4, the baseline wording) and the median p_today, and the median p_self (fixed definition).
- Lab groups, and Claude models against the rest; the spread within each model (interquartile range) as a measure of how stable its answer
  is; the distribution of years; rationales quoted for the extremes.
- Answers that put p_self above p_today, or a year before 2027 (AGI already here), listed.

## Budget and limits

- Estimate $18.22 at OpenRouter's current prices; the runner stops at a hard cap of $40.
- A smoke test of one answer per model and wording (54 calls) checks only that the replies parse. It is not data and is never analysed.
- Limits: these are stated forecasts, not knowledge, and the models' training cut-offs differ (the date is given to all). The six numbers
  come in one reply, so a model can make them agree with each other; P1 to P3 test whether they do. One field order, one temperature,
  one fixed definition. Step 5 replaces Step 5 Preview.

## Note after the smoke test (4 December 2026, before any data)

The smoke test (one answer per model and wording, 54 calls, $0.22; `experiments/results/v44_agi/smoke_try1.jsonl`, never analysed) parsed
50 of 54 replies. All four failures were the two Hunyuan models' (Hunyuan 4 Preview and Hunyuan 4): each spent the whole 4,000-token reply
budget of rounds 2 to 4 on reasoning and returned nothing (finish reason "length"). With 16,000 tokens (`smoke_try2.jsonl`) three of their
four replies parsed and Hunyuan 4 Preview again ran out once. The runner's reply budget is therefore 32,000 tokens for every model
(`MAX_TOKENS`; every model allows at least 32,768 output tokens; only the tokens used are paid for), and the two Hunyuan models were
smoke-tested again with it (`smoke.jsonl`: 4 of 4 parsed, 7,700 to 13,500 tokens each). Their long reasoning adds about $2 to the estimate; the hard cap stays $40. The questions, wordings, parser, predictions and analysis are unchanged.

## Note after the data (4 December 2026, after the run; changes no prediction or threshold)

The runner parsed each reply in full when it arrived but stored only its first 1,500 characters. Hermes 4 405B writes its reasoning as
plain text before the JSON, so in 57 of its stored replies the JSON is cut off, and the analysis's second parse of the stored text could
not read them (the runner had read 59 of its 60). For replies whose stored text was cut and whose two parses differ, the analysis uses the
runner's parse of the full reply; for every other reply the second parse agrees with the runner's (0 disagreements). The runner now stores
replies in full. Run cost: $8.37 for the 1,620 answers, $0.37 for the smoke tests.

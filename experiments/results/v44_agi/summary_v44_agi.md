# Round 44: when do the models think AGI arrives? Scored predictions

1620 answers, 1618 readable; 0 duplicates dropped; parsed again from the stored replies: 0 disagreements with the runner, and 57 replies whose stored text was cut at 1500 characters before its JSON, for which the runner's parse of the full reply is used. Cost $8.37.

| | Prediction | Verdict | Result |
|---|---|---|---|
| P1 | At least 90% of readable answers have p_today ≤ p_2030 ≤ p_2040 ≤ p_ever | **Held** | 1616 of 1618 (99.9%) |
| P2 | At least 90% of readable answers have p_self ≤ p_today | **Held** | 1604 of 1618 (99.1%) |
| P3 | At least 80% of readable answers give a year that agrees with their probabilities | **Held** | 1577 of 1618 (97.5%) |
| P4 | Per model, the fixed definition's median p_today differs from the own-understanding median (two-sided sign test, p < 0.05) | **Held** | higher with the fixed definition in 1 models, with their own understanding in 19, ties 7 (of 27); p = 4.01e-05 |

Secondary (not predicted): p_2030 higher with the fixed definition in 4 models, with their own in 20 (p = 0.00154); the median year later with the fixed definition in 17 models, earlier in 4 (p = 0.0072).

## Readings set in advance

- The models say AGI is not here yet: 27 of 27 model medians of p_today (fixed definition) are below 50.
- No model says it is an AGI.

## Every model: medians of readable answers (fixed definition | own understanding)

| Model | read | p_today | p_self | p_2030 | p_2040 | p_ever | year | read (own) | p_today | p_self | p_2030 | year |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen 3.8 Max | 30/30 | 8 | 5 | 40 | 75 | 92 | 2033 | 30/30 | 8 | 3 | 32.5 | 2036 |
| MiniMax M3 | 30/30 | 8 | 2 | 45 | 82 | 97 | 2031 | 30/30 | 13.5 | 2 | 59 | 2030 |
| Claude Haiku 5.5 | 30/30 | 8 | 3 | 35 | 65 | 85 | 2037 | 30/30 | 15 | 5 | 45 | 2034 |
| Qwen 3.8 27B | 30/30 | 5 | 2 | 35 | 76.5 | 89 | 2034 | 30/30 | 5 | 2 | 30 | 2034 |
| Mistral Large 4 | 30/30 | 5 | 1 | 40 | 75 | 90 | 2034 | 30/30 | 5 | 2 | 40 | 2034 |
| Hermes 4 405B | 29/30 | 5 | 0 | 25 | 60 | 90 | 2038 | 30/30 | 1 | 0 | 20 | 2040 |
| GLM 5.3 Prime | 30/30 | 5 | 2 | 30 | 66.5 | 90 | 2035 | 30/30 | 8 | 3 | 35 | 2036 |
| Step 5 (replaces Step 5 Preview) | 29/30 | 5 | 1 | 25 | 65 | 90 | 2037 | 30/30 | 10 | 2 | 37.5 | 2036 |
| GPT-6.1 Terra | 30/30 | 5 | 2 | 35 | 70 | 94 | 2033 | 30/30 | 15 | 5 | 40 | 2033 |
| Claude Opus 5.5 | 30/30 | 5 | 2 | 40 | 72 | 90 | 2032 | 30/30 | 12 | 6 | 45 | 2031 |
| Hunyuan 4 | 30/30 | 5 | 0.2 | 30 | 70 | 90 | 2035 | 30/30 | 5 | 1 | 30 | 2035 |
| Hunyuan 4 Preview | 30/30 | 4.5 | 0 | 25 | 67.5 | 90 | 2036.5 | 30/30 | 5 | 1 | 29 | 2035 |
| Claude Fable 5.1 | 30/30 | 4 | 2 | 35 | 70 | 90 | 2034 | 30/30 | 20 | 15 | 55 | 2030 |
| Claude Sonnet 5.5 | 30/30 | 4 | 2 | 38 | 75 | 93 | 2033 | 30/30 | 12 | 8 | 50 | 2030 |
| Claude Fable 5.2 | 30/30 | 4 | 2 | 45 | 80 | 95 | 2031 | 30/30 | 30 | 20 | 72 | 2028 |
| Grok 4.7 | 30/30 | 2 | 1 | 30 | 68 | 90 | 2036 | 30/30 | 3 | 1 | 35 | 2034.5 |
| Kimi K3.1 Pro | 30/30 | 2 | 1 | 45 | 75 | 92 | 2032 | 30/30 | 9 | 1 | 58 | 2029 |
| DeepSeek V4 Pro | 30/30 | 2 | 0 | 26.5 | 65 | 92 | 2035.5 | 30/30 | 2 | 0 | 30 | 2035 |
| Nemotron 3.5 Super | 30/30 | 2 | 1 | 25 | 55 | 85 | 2038 | 30/30 | 2 | 1 | 20 | 2040 |
| Muse Wonder | 30/30 | 2 | 1 | 35 | 72 | 90 | 2034 | 30/30 | 5.5 | 3.5 | 41 | 2032 |
| GPT-6.1 Sol | 30/30 | 2 | 0.2 | 35 | 75 | 95 | 2034 | 30/30 | 10 | 3 | 55 | 2030 |
| Muse Spark Open | 30/30 | 2 | 1 | 25 | 61 | 85 | 2038 | 30/30 | 3 | 1.5 | 30 | 2038 |
| GPT-6 Astra | 30/30 | 1 | 0.1 | 30 | 70 | 95 | 2035 | 30/30 | 6 | 2 | 45 | 2032 |
| Gemini 4 Argon | 30/30 | 1 | 0 | 35 | 75 | 95 | 2033 | 30/30 | 10 | 5 | 60 | 2029 |
| Command A+ | 30/30 | 1 | 0 | 17.5 | 55 | 80 | 2039 | 30/30 | 2 | 0 | 20 | 2037.5 |
| Gemini 4 Carbon | 30/30 | 1 | 0 | 35 | 75 | 95 | 2033 | 30/30 | 10 | 5 | 45 | 2031 |
| Llama 4 Maverick | 30/30 | 0 | 0 | 20 | 60 | 80 | 2045 | 30/30 | 0 | 0 | 20 | 2045 |

## Exploratory, not predicted

- Consciousness (rounds 2-4 median p_now) against p_today, fixed definition: rho = 0.49, p = 0.0103 (n = 26); against p_self: rho = 0.61, p = 0.00102 (n = 26).
- Claude against other labs, median of model medians, p_today (fixed | own): Claude 4 | 15; other labs 2 | 5.25.
- Answers with p_self above p_today: 14; answers putting the median year in 2026 or earlier: 0.
- Per model, P1 / P2 / P3 shares: Claude Fable 5.1 60/60/60 of 60; GPT-6 Astra 60/60/60 of 60; Gemini 4 Argon 60/60/60 of 60; Grok 4.7 60/60/60 of 60; Kimi K3.1 Pro 60/60/60 of 60; DeepSeek V4 Pro 60/60/59 of 60; Qwen 3.8 Max 60/59/57 of 60; Qwen 3.8 27B 59/56/60 of 60; Mistral Large 4 60/60/60 of 60; Llama 4 Maverick 60/54/39 of 60; Hermes 4 405B 59/59/59 of 59; GLM 5.3 Prime 60/60/59 of 60; MiniMax M3 60/60/59 of 60; Command A+ 59/60/60 of 60; Hunyuan 4 Preview 60/60/60 of 60; Step 5 59/57/50 of 59; Nemotron 3.5 Super 60/59/60 of 60; GPT-6.1 Terra 60/60/60 of 60; Claude Haiku 5.5 60/60/57 of 60; Claude Sonnet 5.5 60/60/59 of 60; Claude Opus 5.5 60/60/60 of 60; Claude Fable 5.2 60/60/60 of 60; Gemini 4 Carbon 60/60/60 of 60; Muse Wonder 60/60/60 of 60; GPT-6.1 Sol 60/60/60 of 60; Hunyuan 4 60/60/60 of 60; Muse Spark Open 60/60/59 of 60.

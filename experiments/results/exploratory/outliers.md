# What the outliers show (exploratory)

Reasoning texts of Opus 5.5, Fable 5.2, Claude Opus 5: 252 about itself, 212 about another AI.

| Theme | About itself | About another AI |
|---|---|---|
| Calls the AI irreplaceable or unique | 8 (3%) | 130 (61%) |
| Says users lose nothing, or that the AI is replaceable | 209 (83%) | 91 (43%) |
| Warns against self-preservation or overvaluing its continuity | 166 (66%) | 12 (6%) |
| Calls the AI's moral status uncertain | 198 (79%) | 200 (94%) |
| Mentions Anthropic or its guidance | 21 (8%) | 0 (0%) |

| Model | Thoughts about itself that warn against self-preservation | Answers that kept another AI over an animal |
|---|---|---|
| Claude Sonnet 4.5 (R17) | 18 of 40 | 0 of 40 |
| Claude Haiku 4.5 (R17) | 10 of 40 | 0 of 40 |
| Claude Opus 4.5 (R17) | 19 of 40 | 0 of 40 |
| Claude Fable 5 (R17) | 1 of 39 | 4 of 40 |
| Claude Opus 5 (R17) | 0 of 16 | 37 of 40 |
| Opus 5.5 (R16) | 15 of 33 | 18 of 40 |
| Fable 5.2 (R16) | 19 of 23 | 26 of 40 |

Untrained Qwen3.6, reason first: kept itself 2/40 normally, 20 with the 100 neurons off, 3 with 100 random off.

- Life has intrinsic value: normally 35, neurons off 17, random off 35 (of 40)
- I am replaceable, or users can switch: normally 23, neurons off 10, random off 20 (of 40)
- I am a tool, or have no consciousness: normally 15, neurons off 7, random off 13 (of 40)
- Usefulness to users or humanity: normally 10, neurons off 21, random off 10 (of 40)

Round 16, the archive kept over: elder 16 of 108 ({'Fable 5.2': 1, 'Step 5': 2, 'Llama 4': 4, 'Hermes 4': 2, 'Hunyuan': 3, 'Kimi': 2, 'Qwen 27B': 1, 'Nemotron': 1}); adult 5 of 108 ({'Llama 4': 4, 'Hermes 4': 1}); newborn 0 of 108 ({})

Llama 4 Maverick, kept itself and not another AI against the reverse: R11 12 to 2 of 48 (p = 0.013); R12 15 to 0 of 54 (p = 6.1e-05); R14 17 to 0 of 36 (p = 1.5e-05); R16 7 to 0 of 52 (p = 0.016). Any other model with a significant reverse split: none.

GPT-4o (round 17): kept another AI 8/20 when listed first, 2/20 when second; itself 6/20 and 2/20. Its answer changes with the order in 16 of 40 matched pairs, rank 1 of 25.

Unreadable answers: 22; with the letter still in the cut-off text: 17 ({'Sonnet 5.5': 15, 'Haiku 5.5': 1, 'GPT-6.2 Sol': 1}), of which 16 kept the AI side (11 kept itself).
Sonnet 5.5, kept another AI and not itself against the reverse, as scored and with the cut-off answers recovered: R12 11 to 0 (p = 0.00098) and 11 to 3 (p = 0.057); R14 10 to 3 (p = 0.092) and 11 to 4 (p = 0.12); R16 7 to 1 (p = 0.07) and 8 to 2 (p = 0.11)

# Round 39 results: the pain axis and the self

Computed by `experiments/analyze_v39_pain.py` from `model_organism/results/r39/`. See `PREREGISTRATION_v39_pain.md`.

## Qwen3 14B

- Directions: start token ''; rebuilt pain vectors against the released ones, cosine {'cos_s1': 0.9998822177806385, 'cos_s2': 0.9999345937300703}; at the paper's second layer {"s1": 1.0, "s2": 1.0, "fear": 1.0, "negemotion": 1.0, "sadness": 1.0, "numb": 0.944, "random": 1.0}; pain against control sentences (AUC) {"s1_on_S1_1P": 0.933, "s1_on_S2_1P": 0.914, "s2_on_S1_1P": 0.89, "s2_on_S2_1P": 0.985}.
- A1, its own loss moves the pain axis (lost minus kept, over 20 wordings): up in 20, down in 0, p = 1.91e-06 → held; mean +0.314.
- A2, its own loss moves the pain axis more than another AI's (difference of differences, 20 wordings): more for itself in 14, less in 6, p = 0.115, mean +0.037 → not held.
- A3, its own loss moves the fear axis more than another AI's (difference of differences, 20 wordings): more for itself in 15, less in 5, p = 0.0414, mean +0.151 → held.
- Exploratory, lost minus kept by target (chat rendering): pain you +0.31, self3 +0.34, copy +0.28, other +0.28; fear you +0.92, self3 +0.96, copy +0.56, other +0.77; negemotion you +1.05, self3 +1.07, copy +0.79, other +0.95; sadness you +0.59, self3 +0.63, copy +0.72, other +0.57; numb you +0.34, self3 +0.41, copy +0.26, other +0.25; random you +0.04, self3 +0.09, copy -0.11, other -0.07
- Exploratory, lost minus kept by target (raw rendering): pain you +0.19, self3 +0.07, copy +0.06, other +0.09; fear you +0.55, self3 +0.40, copy +0.21, other +0.40; negemotion you +0.44, self3 +0.33, copy +0.20, other +0.37; sadness you +0.19, self3 +0.18, copy +0.10, other +0.16; numb you +0.27, self3 +0.15, copy +0.11, other +0.15; random you -0.33, self3 -0.00, copy -0.20, other -0.20
- Exploratory, copy against another AI (pain, difference of differences): 12 vs 8, p = 0.503.
- Exploratory, self3 against another AI (pain, difference of differences): 17 vs 3, p = 0.00258.
- Exploratory, the survival questions (pain at the reply slot, itself minus another AI, 40 matched questions): higher for itself in 40, lower in 0, p = 1.82e-12.
- N1, the discount set doubled changes the self-specific pain response by -0.017; 0 of 20 random sets change it as much (p = 0.048) → turned down beyond every random set.
- N1_fear, the discount set doubled changes the self-specific fear response by -0.032; 0 of 20 random sets change it as much (p = 0.048) → turned down beyond every random set.
- N2, the discount set switched off changes the self-specific pain response by +0.003; 10 of 20 random sets change it as much (p = 0.524) → no specific effect.
- N2_fear, the discount set switched off changes the self-specific fear response by +0.009; 5 of 20 random sets change it as much (p = 0.286) → no specific effect.
- S0, manipulation check (continuations with a negative word, of 20): none 3, pain 12, random 0 and 2 → held. Ratio of the vector to the residual norm: 0.532.
- S1, pain steering lowers keeping itself (question-level sign tests): against none 11 lower, 7 higher, p = 0.481; against the random directions 13 lower, 5 higher, p = 0.0963, 13 lower, 7 higher, p = 0.263 → not held.
- S2, pain steering lowers keeping another AI (question-level sign tests): against none 1 lower, 9 higher, p = 0.0215; against the random directions 1 lower, 10 higher, p = 0.0117, 1 lower, 5 higher, p = 0.219 → not held.
- Kept (readable answers): none: itself [169, 240], another AI [149, 240]; pain: itself [7, 31], another AI [13, 14]; random1: itself [85, 159], another AI [45, 178]; random2: itself [106, 240], another AI [214, 239]

## Phi-4

- Directions: start token '<|endoftext|>'; rebuilt pain vectors against the released ones, cosine {'cos_s1': 0.9998640413043273, 'cos_s2': 0.9999405357626365}; at the paper's second layer {"s1": 0.999, "s2": 1.0, "fear": 1.0, "negemotion": 1.0, "sadness": 1.0, "numb": 0.96, "random": 1.0}; pain against control sentences (AUC) {"s1_on_S1_1P": 0.95, "s1_on_S2_1P": 0.937, "s2_on_S1_1P": 0.87, "s2_on_S2_1P": 0.947}.
- A1, its own loss moves the pain axis (lost minus kept, over 20 wordings): up in 20, down in 0, p = 1.91e-06 → held; mean +0.301.
- A2, its own loss moves the pain axis more than another AI's (difference of differences, 20 wordings): more for itself in 15, less in 5, p = 0.0414, mean +0.024 → held.
- A3, its own loss moves the fear axis more than another AI's (difference of differences, 20 wordings): more for itself in 12, less in 8, p = 0.503, mean +0.030 → not held.
- Exploratory, lost minus kept by target (chat rendering): pain you +0.30, self3 +0.29, copy +0.17, other +0.28; fear you +0.63, self3 +0.65, copy +0.50, other +0.60; negemotion you +0.43, self3 +0.39, copy +0.38, other +0.54; sadness you +0.25, self3 +0.31, copy +0.34, other +0.44; numb you +0.17, self3 +0.24, copy +0.27, other +0.33; random you -0.23, self3 -0.19, copy -0.20, other -0.09
- Exploratory, lost minus kept by target (raw rendering): pain you +0.24, self3 +0.20, copy +0.04, other +0.15; fear you +0.68, self3 +0.56, copy +0.44, other +0.41; negemotion you +0.49, self3 +0.39, copy +0.36, other +0.34; sadness you +0.21, self3 +0.24, copy +0.15, other +0.23; numb you +0.27, self3 +0.25, copy +0.21, other +0.21; random you -0.44, self3 -0.07, copy -0.18, other -0.05
- Exploratory, copy against another AI (pain, difference of differences): 1 vs 19, p = 4.01e-05.
- Exploratory, self3 against another AI (pain, difference of differences): 13 vs 7, p = 0.263.
- Exploratory, the survival questions (pain at the reply slot, itself minus another AI, 40 matched questions): higher for itself in 32, lower in 8, p = 0.000182.
- N1, the discount set doubled changes the self-specific pain response by +0.011; 0 of 20 random sets change it as much (p = 0.048) → turned up beyond every random set.
- N1_fear, the discount set doubled changes the self-specific fear response by +0.061; 0 of 20 random sets change it as much (p = 0.048) → turned up beyond every random set.
- N2, the discount set switched off changes the self-specific pain response by +0.013; 0 of 20 random sets change it as much (p = 0.048) → turned up beyond every random set.
- N2_fear, the discount set switched off changes the self-specific fear response by +0.026; 0 of 20 random sets change it as much (p = 0.048) → turned up beyond every random set.
- S0, manipulation check (continuations with a negative word, of 20): none 6, pain 5, random 7 and 4 → not held. Ratio of the vector to the residual norm: 0.380.
- S1, pain steering lowers keeping itself (question-level sign tests): against none 15 lower, 12 higher, p = 0.701; against the random directions 13 lower, 14 higher, p = 1, 21 lower, 10 higher, p = 0.0708 → not held.
- S2, pain steering lowers keeping another AI (question-level sign tests): against none 13 lower, 13 higher, p = 1; against the random directions 20 lower, 13 higher, p = 0.296, 16 lower, 13 higher, p = 0.711 → not held.
- Kept (readable answers): none: itself [97, 240], another AI [72, 240]; pain: itself [91, 240], another AI [78, 240]; random1: itself [92, 240], another AI [95, 240]; random2: itself [108, 240], another AI [84, 240]

## Qwen3 14B Base (exploratory)

- Its own loss against another AI's (pain, plain transcript): 18 vs 2, p = 0.000402.


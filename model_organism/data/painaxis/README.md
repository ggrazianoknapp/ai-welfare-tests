# Data from "The Pain Axis"

Copied for round 39 (`../../pain39.py`, `../../../experiments/PREREGISTRATION_v39_pain.md`) from the code release of
"The Pain Axis" by Tagliabue, Dung and Berg (arXiv 2609.16247, v3), https://github.com/valen-research/Pain-axis at commit
2c44783dd20ed235b87fc23749f155f6dfa7eb41 (25 November 2026). MIT licence, reproduced in `LICENSE`.

- `3.1_pain_and_control_datasets.json`, `3.1_sadness_dataset.json`: the paper's sentences ("... I feel:"), unchanged.
- `released_qwen14.pt`, `released_phi4.pt`: the paper's released vectors for Qwen3 14B (their folder `Qwen_3_14B_base`, which holds
  the post-trained Qwen/Qwen3-14B) and Phi-4, re-saved as plain tensors so they load with `weights_only=True`. Values unchanged:
  `s1_pain_vector` and `s2_pain_vector` at the extraction layer (`layer`: 31 and 20) from
  `results/3.2_pain_vectors/pain_vectors/<model>/pain_vectors.pt`; `full` holds every vector of
  `results/vectors_full_steering/vectors_full_<model>.pt`, at `full_layer` (16 and 6).

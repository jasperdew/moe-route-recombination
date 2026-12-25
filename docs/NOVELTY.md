# What could a matched arithmetic test add?

Focused primary-literature check, 25 December 2026. Searches covered arithmetic formats, intermediate-step interventions, equal token budgets, expert sampling and aggregation of wrong candidates. This is a targeted review with no priority claim. The linked arXiv versions are research reports. Reading depth is indicated for each.

## Claims already challenged by prior work

| Prior evidence | Implication for this study |
|---|---|
| [Chen et al., Expert-Sample](https://proceedings.mlr.press/v306/chen26er.html) (ICML, abstract only) retain high-scoring experts and sample the tail. They report gains in pass@n and verifier selection. | Stochastic expert routing has direct precedent. A distinct test asks whether it produces *complementary correct parts* when every candidate total is wrong. |
| [Ling et al., CRAFT](https://arxiv.org/html/2604.14121v1) (abstract and introduction) combine reasoning steps across traces using a consensus graph. | Step-level synthesis also has precedent. Require two indispensable contributions from separate sources and exclude pools where one source already contains both. |
| [Farmanfarmaian](https://arxiv.org/html/2608.18379v2) (§§2–3, Tables 1–2) reports 15.5% problem-averaged accuracy after aggregation of four wrong candidates versus 27.7% for a fresh solve with Qwen3-4B on AIME and HMMT 2025. | Correct answers can emerge while candidates hurt average performance. Include a fresh solve with the original question, plus matched ordinary sampling and shuffled notes. Report calls, input lengths and realized output lengths separately. |
| [Naganna et al.](https://arxiv.org/html/2607.16693v1) (format experiments and Figs. 1–2) study symbolic, textual and code arithmetic prompts and use activation patching in Llama models. | Arithmetic format sensitivity is established. Here the question concerns how the model writes its **response** to a fixed input. Behavioral evidence alone cannot identify a circuit. |
| [Jiang et al., Reversal Blocking](https://arxiv.org/html/2612.38583v1) (23 December, abstract and introduction) report 100% versus 37.5% accuracy when changing which intermediate result is retained in three-step chains with six reasoning tokens. | Equal-length written reasoning can already yield large differences. A narrower test keeps the actual numbers fixed and changes their connecting symbol. |
| [Somov et al.](https://arxiv.org/html/2603.16475v2) (§§3.2–3.3 and Appendix A.3) intervene on intermediate structures with predictable counterfactual answers. | Changing a source and regenerating the entire answer, as in the pilot, leaves direct recomputation possible. Intervene separately on the written intermediate result. |

## A falsifiable distinction

In the [pilot records](../results/format.json), both late frames reproduced the unordered pair in 64/64 presentations. Comparing the first two digit groups in order for each family and complete prompt gives 48 matches. Within those 48, fields yielded 3 correct sums and equations 48. This subset is descriptive because format may affect order. There were eight underlying families. [The original frames](../benchmark/format_probe.py) also changed labels and newline padding, and the prompt requested only a sum.

On unseen families, use a common instruction compatible with both outputs. Compare an operator with a neutral separator of equal token length, matching operand positions, answer position, sampling and call budget. Report every family under free operand generation. Separately replay identical ordered operand digits in both frames to isolate the separator. A vanishing difference would weaken an operator-specific account.

Cross a source edit with an independent edit to the written operand. In conflicting trials, score how often the answer follows each of the two predicted totals or neither. Treat this as a sensitivity test since an edit can create an unnatural prefix. Repeat across models and operations before generalizing.

Keep [edited-note transfer](CROSSED.md#5-replaying-evidence-from-real-wrong-answers) separate from autonomous discovery. Estimate the frequency of eligible pools and successful recoveries over **all** assigned problems per routing strategy. Conditioning only on eligible pools can compare different problems across strategies. With zero eligible pools in the 32-question pilot, conditional success is undefined.

## Additional scope check after seeing the two-view development pattern

On 25 December 2026 we searched for role and filler binding, label copying, retrieval order, and truncation in mathematical evaluation. Two further primary reports narrow the claim.

- [Wessel and Hönig, How Language Models Combine Multiple Binding Mechanisms](https://arxiv.org/abs/2612.33725) (20 December, abstract) distinguish positional, lexical and reflexive retrieval and intervene on residual subspaces. A preference for one row or a response to a label is consistent with known mechanisms. Our intervention cannot identify a subspace or an attention head.
- [Who Thinks Best Depends on How Long You Let Them](https://arxiv.org/abs/2608.12150) (abstract) reports model rankings that depend on the generation budget. The narrow contribution here is to track an individual prefix through a validated equation while holding its sampled digits fixed, paired with a separate cross-source selection test.

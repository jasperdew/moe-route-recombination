# Does expert diversity help when every answer is wrong?

**Research draft • 25 December 2026 • Initial study and prospective follow-up**

## Abstract

A correct answer after three incorrect attempts is consistent with two explanations. The model may combine useful partial results, or the extra attempt may solve the problem independently. We test this distinction in a frozen sparse language model by varying expert selection during generation and pairing synthesis with a fresh attempt. In an initial study of 420 GSM8K questions, all three routed candidates were valid and wrong on 343 questions. Synthesis won six discordant pairs and lost ten against a fresh solve (−1.17 percentage points, paired bootstrap 95% interval −3.50 to +1.17). Across all questions, routed synthesis solved 31 and ordinary synthesis solved 33. Repeated wrong values were less common under routing, but the study did not establish a corresponding improvement in accuracy. A separate reimplementation reproduced these counts. We specify a prospective test of complementary partial results with omission, permutation and input-length controls. Its evaluation is incomplete.

## 1. Motivation

Test-time expert sampling can change which solutions a model produces [1]. A downstream solver must still identify and use useful information. Candidate-free comparisons on competition mathematics show why a recovered answer alone is an ambiguous outcome [2]. Related work varies access to experts across reasoning trajectories [3], compares trace-level synthesis with answer-level aggregation [4] and examines the dependence of ensemble gains on the comparator [5]. We investigate a narrower empirical question. When every candidate has a wrong numeric answer, do their partial computations add value over a paired independent attempt? Does the answer change when these computations originate from perturbed expert assignments?

## 2. Initial study

We used IBM Granite 3.1 1B-A400M Instruct [6] and the main GSM8K split [7]. Pilot, development and test sets were separated using normalized question groups. The initial evaluation used 420 distinct groups. Each of 24 sparse layers selected eight of 32 experts. The first candidate used ordinary routing. For two more candidates we kept the five largest local scores, drawing three distinct remaining experts with Gumbel perturbations of their logits at unit temperature. We combined their outputs using the original selected logits and a softmax over the eight. Routing changed only at generated input positions 1 through 96, after prefill. Matched ordinary candidates shared sampling seeds. The final calls used fresh caches, ordinary routing and the same independent fourth seed.

We compare two candidate contexts at four logical calls per strategy. The routed chain uses intermediate notes from the three routed candidates. The ordinary chain uses the same synthesis procedure on three standard candidates. A separate fourth call ignores the candidates. For the conditional analysis we retain only questions on which three routed numeric answers are valid and wrong. The condition depends on gold labels and cannot serve as a deployment rule. Outcomes are paired by question. We report two-sided exact McNemar tests and percentile intervals. Analyses of repeated errors and individual examples are exploratory.

The compact MLX implementation used eight-bit expert weights and FP16 for the remaining weights. Instrumentation with the intervention disabled preserved outputs. Under fixed replay, 380 of 384 inspected routed layer decisions differed in expert membership from their own local deterministic selections. A separate implementation re-scored all 8,400 saved calls against the original data. It checked the question identities, shared seeds, route flags, conditional membership and matched placebo lengths. This audit reused the same observations and was performed within the project.

## 3. Initial results

| Comparison | Questions | Wins | Losses | Difference, pp | Exact p |
|---|---:|---:|---:|---:|---:|
| Routed notes vs fresh, all three wrong | 343 | 6 | 10 | −1.17 | .4545 |
| Routed notes vs ordinary notes | 420 | 13 | 15 | −0.48 | .8506 |
| Any repeated wrong value, routed vs ordinary | 420 | 51 | 98 | −11.19 | .00015 |

For the last row, wins mean that repetition occurred only in the routed set. A negative difference denotes less repetition. Repetition occurred on 159 versus 206 questions. The first comparison yielded just 16 discordant pairs, short of the initial target of 20. Both methods failed on 327 questions, and neither question set contained a joint success in the conditional comparison. The unconditional routing comparison had 18 joint successes. The routed chain averaged 6.19 seconds versus 5.90 seconds for ordinary synthesis on the same machine. Equal call counts and token ceilings did not imply equal execution costs.

In every one of the six conditional wins, the synthesis reproduced the two fact lines of the first displayed source. Five displayed contexts contained the target number. For example, on GSM8K test item 168, all three final answers were 2, but the first source already contained the calculation yielding 18. A length-matched single-source intervention also produced 18. A correct final answer cannot establish dependence on multiple sources in this case.

## 4. Prospective mechanism study

The original decoder could stop a numeric answer at the first operator. We developed a separate full-calculation field followed by a constrained numeric answer. On 16 development questions, 15 outputs were valid and seven correct. A free final field with a permissive unit parser also produced seven correct responses. The comparison combines prompt and decoder changes, and these development observations are excluded from the test.

The locally timestamped protocol fixes 96 new GSM8K questions, 96 two-part arithmetic problems and 48 positive controls. It specifies candidate-free and equal-input-length baselines, checked equations, conflict checking, full notes, hidden answer fields, and a peer revision matched to a second self-revision. On constructed problems, each partial quantity must be available in a distinct source and absent as a correct pair from every single source. The stronger diagnostic additionally requires unique providers, no visible target, success under rotation, and failure of single-source and necessary-source omission conditions. In a separate positive control we supply two hidden counts and change each separately. Success there would demonstrate responsiveness to engineered inputs. It would leave spontaneous recombination unresolved.

**Execution status.** Generation was interrupted for resource reasons before score inspection. All 48 controls and six of 192 test items have complete records. We report no outcome estimates from this partial run. Different numerical backends require separate analyses. No public registration, independent replication or external submission has taken place.

## 5. Limitations and interpretation

This study concerns one small quantized model, one primary dataset and a restricted generation format. A low baseline success rate can hide benefits and harms. A literal target check misses paraphrases and is sensitive to incidental numeric matches. Synthetic contexts share a common structure. Removing a source can change attention and token positions even with matched lengths. The original analysis does not measure FLOPs directly. Reduced error repetition could arise from more varied incorrect answers or from invalid answers. We find insufficient evidence that changed routing produces useful complementary information in this setting. This does not resolve the question for larger models, unconstrained reasoning or learned aggregation.

## References

1. Chen et al. [Certain Head, Uncertain Tail](https://proceedings.mlr.press/v306/chen26er.html). ICML, 2026.
2. Farmanfarmaian. [Selection, Recombination, or a Fresh Solve?](https://arxiv.org/abs/2608.18379). 2026.
3. Kalyanasundaram et al. [Agent-Conditioned Routing](https://arxiv.org/abs/2610.37375). 2026.
4. Fadnavis et al. [Beyond Consensus](https://arxiv.org/abs/2605.29116). 2026.
5. Kim. [Where Do LLM Ensemble Gains Come From?](https://arxiv.org/abs/2610.18786). 2026.
6. IBM. [Granite 3.1 1B-A400M Instruct](https://huggingface.co/ibm-granite/granite-3.1-1b-a400m-instruct/tree/0da7a48b0276d500ce5922fd2b33944091fc6c09).
7. Cobbe et al. [Training Verifiers to Solve Math Word Problems](https://arxiv.org/abs/2110.14168). 2021. [Dataset revision](https://huggingface.co/datasets/openai/gsm8k/tree/740312add88f781978c0658806c59bc2815b9866).

# Which step fails when wrong answers are combined?

> **Follow-up correction.** This pilot scored two digits. In the [larger study](EXPERIMENTS.md), continuing the field output resolved 1,209 of 1,212 apparent errors. The pilot cannot support a conclusion about arithmetic ability.

In a 32-question pilot with one frozen Granite model, changing expert selection altered some numerical predictions but never produced a case in which only the union of wrong answers supplied both correct parts. A separate diagnostic revealed a strong dependence on how the answer was written. When both operands were supplied, the model reproduced them in two formats equally well, yet summed them correctly in 7 of 64 presentations as labeled fields and 64 of 64 as equations. This is a result about using given information. The original claim about spontaneously combining failed solutions remains unresolved.

## 1. A fixed-input test of expert dispatch

We intervened before dispatch in the 24 sparse layers of Granite 3.1 1B-A400M Instruct. At selected predictions the five highest-scoring experts stayed active. Three were drawn without replacement from the remaining 27 with unit-temperature Gumbel perturbations of router logits. We retained the original selected logits for softmax combination. Model weights remained frozen. The compact Apple Silicon backend used eight-bit expert matrices and FP16 for the other weights.

The replay held the input and continuation fixed on a separate development example. We captured the indices received by the expert computation. They agreed with the selection traces. For the two digits of A, 47 of 48 layer decisions changed membership relative to the local unmodified selection. For B it was 48 of 48. A timing control changed 47 of 48. The maximum absolute changes in next-token logits were 2.03, 4.06 and 4.04 respectively. Replaying a seed reproduced the traces and logits. With instrumentation disabled versus enabled and ordinary routing, the sampled-digit probabilities matched exactly. These checks cover one fixed sequence. The intervention can propagate to later tokens through attention.

## 2. Did the model produce complementary parts?

Each problem had two lots of pens. Each lot required either adding or multiplying two counts and then subtracting a third. The four operation combinations had eight examples each. We supplied the expressions for the two lots, sampled the two-digit results, then repeated those predictions as operands in an explicit addition. Only the six numeric digits were sampled. This tests a restricted arithmetic task with the operation sequence and widths supplied. It cannot establish general reasoning ability.

Each strategy used one shared ordinary attempt and two additional attempts. The targeted strategy intervened only while predicting A in the second attempt and B in the third. The timing control varied two positions in a fixed cue. The broad strategy varied all six digit predictions. All strategies used the same complete problem, candidate seeds, source order and fourth-pass seed. Each slot was produced using temperature 0.7 and top-p 0.95 restricted to digits.

| Strategy | All three totals wrong | Both parts somewhere | Only jointly available | By source | By field | Resolve conflicts |
|---|---:|---:|---:|---:|---:|---:|
| Ordinary | 22 | 10 | 0 | 9 | 8 | 8 |
| Targeted | 23 | 9 | 0 | 9 | 8 | 8 |
| Timing control | 22 | 10 | 0 | 10 | 8 | 8 |
| All digit positions | 23 | 9 | 0 | 9 | 8 | 8 |

Counts are out of 32 questions. The last three columns count correct totals from ordinary fourth passes. Those passes were shown only candidate partial values. The first grouped them by source, the second grouped them by quantity, and the third explicitly requested conflict resolution. A fresh pass with no notes solved five. The four gains for targeted source-ordered notes over fresh were also present under ordinary sampling. Their paired exact two-sided p-value against fresh was .125. No targeted source-ordered solution rescued a three-wrong pool.

The primary event required three wrong totals, both correct values distributed across separate sources, no individually complete source, and no visible target. Even before the wrong-total and leakage filters, the two correct values were never uniquely distributed. There were zero informative discordances for the primary comparison. This result cannot distinguish an ineffective aggregator from a competent one faced with no opportunities.

## 3. A correct total can hide two errors

In a post hoc comparison with matched ordinary candidates, targeted routing changed the selected A prediction on five questions and B on six. None of the eleven changes corrected the targeted value. Four changed a correct value into a wrong one. The other seven substituted a different wrong value. These are descriptive counts from correlated observations.

One apparent recovery deserves particular caution. On q3 the three timing-control totals were 64, 54 and 66. Synthesis returned the correct 52 by adding 32 and 20. The correct parts were 24 and 28. The two errors canceled. Counting exact final answers alone would misclassify that event as a promising example of recombination.

Across 704 inventory calls, all generated sums were consistent with the two predictions repeated in the expression. There were only 87 distinct ordered operand pairs. In a separate positive control with no such expression, Granite instead returned one of the displayed inputs on 95 of 96 complete presentations. These two tasks differed in several ways, motivating a matched follow-up.

## 4. The answer format changed what the model did

The follow-up used eight new base pairs. We independently changed A by three and B by five and showed the four combinations in both orders. Three further calls per family changed a distractor or removed one source at a time. Every frame used one call, identical inputs within each comparison, six sampled digits and 17 output tokens including supplied labels. The same seed was used within a family. The two late frames placed the final digits in exactly the same positions. All assistant-side operands were predicted by Granite.

| Frame | Both operands reproduced | Correct totals | Copied one operand | Strict families | Active seconds |
|---|---:|---:|---:|---:|---:|
| Total first, then fields | Not scored | 1/64 | 63/64 | 0/8 | 39.59 |
| A, B, then total | 64/64 | 7/64 | 57/64 | 0/8 | 39.81 |
| Explicit addition | 64/64 | 64/64 | 0/64 | 8/8 | 39.75 |

Operand recovery ignores order. With 14 and 53, for example, the fields produced 14, 53 and a total of 14. The equation produced 14 + 53 = 67. Neither the operands in the response nor the answer were filled in by the program.

A strict family required correct answers in all eight presentations, invariance to the distractor and failure to recover the original answer after either omission. Missing-source prompts have no unique answer, so they measure guessing at a particular target. The eight family outcomes, not the 64 presentations, are paired units. All eight favored the equation over the late fields and none favored the reverse (exact two-sided McNemar p = .0078125). This was an adaptive diagnostic on hand-chosen pairs with one model and one task. Fixed punctuation, field semantics and newline padding limit attribution to any single symbol. A model's sensitivity to output structure is not itself a new discovery.

## 5. Replaying evidence from real wrong answers

A retrospective [screen](SCREEN.md) of 323 GSM8K questions with only wrong candidates under both sampling strategies yielded three plausible pools after a single AI review. A reviewer extracted, labeled and shortened the relevant contributions. These edited notes omit the original problem and misleading fragments. They give the model privileged information about which quantities matter. The counterfactuals change the extracted inputs independently, not the underlying stories.

The initial answer-only diagnostic succeeded on 1 of 24 complete presentations. After seeing the format experiment, we replayed every case in two further frames with matched input and output lengths. Each had eight complete interventions and four omission or distraction controls. The model generated all operand digits. We supplied the number of operands, their widths and, in the equation frame, the operator sequence.

| Earlier test item | Source pool | Labeled fields | Equation | Strict equation pass |
|---|---|---:|---:|---|
| 1287 · ages | Perturbed | 0/8 | 8/8 | Yes |
| 1263 · attendance | Perturbed | 0/8 | 5/8 | No |
| 965 · displacement | Ordinary | 0/8 | 2/8 | No |

On the ages problem, original candidates had ended at 1, 6 and 12. One included the age 24 and another supplied 48 for three sisters. In the edited replay the model produced 48 + 24 + 12 = 84. Raising the first contribution by three and the second by five, separately and jointly, produced 87, 89 and 92. It also succeeded in the reverse order, remained correct when a distractor changed, and failed to recover 84 when either source was omitted.

For attendance, the model recovered 50 + 70 + 140 + 240 = 500 in the original order but failed on the reversed baseline. For displacement, it sometimes performed arithmetic consistently on incorrectly extracted distances. These are three examples selected for available partial information. One strict success shows that the edited information could be used under a supplied structure. It does not show that the model found the relevant information autonomously or that changing the router was necessary. The two late frames used about 23 seconds each across their 36 calls. See [specification](../benchmark/TRANSFER.md), [answer-only results](../results/transfer.json) and [matched replay](../results/bridge.json).

## 6. Scope and reproducibility

Each inventory strategy used four logical calls, 13,116 padded input tokens and 6,236 output tokens across 32 questions. Shared calls were charged in every strategy. For source-ordered synthesis, ordinary and targeted strategies cost 121.92 and 121.53 active seconds. Hardware load varied. Equal token counts do not guarantee equal FLOPs or end-to-end times. The locked pilot retained 836 calls including 132 supplied-value controls. It took 734.45 seconds of measured generation time, excluding instrumentation, sleeps, loading and interrupted attempts. Peak reported MLX allocation was 1.78 GB. Long pauses protected the shared machine. All 44 complete records were checked against their logged SHA-256 digests.

The review of earlier data, the locked inventory pilot, the supplied-value controls and the adaptive format experiment are distinct. The 192-item phase 2A study remains paused. These experiments do not complete it or replace its outcomes.

See the [locked protocol](../benchmark/PROTOCOL.md), [technical amendments](../benchmark/AMENDMENTS.md), [format specification](../benchmark/FORMAT.md), [selected cases](SCREEN.md), [replay trace](../results/replay.json), [inventory outputs](../results/crossed.json) and [format outputs](../results/format.json). The repository contains a portable checker and [reproduction instructions](REPRODUCE.md).

### Related evidence

[Expert-Sample](https://proceedings.mlr.press/v306/chen26er.html) and [Agent-Conditioned Routing](https://arxiv.org/abs/2610.37375) motivate expert interventions. [Farmanfarmaian](https://arxiv.org/abs/2608.18379) motivates a fresh-solve control. [Nye et al.](https://arxiv.org/abs/2112.00114) established the utility of explicit intermediate computation. [Naganna et al.](https://arxiv.org/abs/2607.16693) studied arithmetic across symbolic, textual and code formats in Llama models. Our narrower question is whether a frozen model uses two displayed values when their extraction and the final answer positions are independently checked. The current experiments do not identify a neural mechanism for the format effect.

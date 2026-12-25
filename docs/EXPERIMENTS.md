# When two wrong answers contain the right numbers

> Controlled expert routing, source order and answer boundaries in a frozen mixture-of-experts model and a dense downstream reader

Two attempts can disagree about intermediate quantities, give wrong totals and still contain everything needed for a correct solution. We tested this by hiding the original arithmetic, reversing source order, removing sources and editing one quantity at a time. Both attempts and the readout used a single frozen Granite model in the main study. A separate reader, Qwen, received the same estimates.

### What the evidence supports

On 96 new two-view problems, Granite recovered six internally consistent pairs of wrong answers when the estimates were organized by quantity, versus one by source. Five survived four further edits. The paired comparison was inconclusive (p = .125). Ordinary routing recovered seven. With Qwen reading the same targeted estimates the counts were 17 versus one (p = .000031). Labels explicitly indicated which calculations to prefer. A deterministic selector solved all 96. This demonstrates guided reuse on individual problems while leaving autonomous selection and a routing advantage unproven.

### A large apparent effect came from the answer boundary

<!-- CHART -->

In 1,209 of 1,212 apparent errors in separate fields, the two digits scored as the answer actually began a valid calculation. In a separate replay, every one of 107 three-digit candidate totals cut short by the grammar finished correctly when continued. A prefix can bias both the measured performance of a solver and which failures qualify for a recombination study.

### Reading guide

Sections 1–2 test answer boundaries and controlled arithmetic. Sections 3–5 isolate routing, label use and cross-source recovery. Sections 6–7 examine transfer and the fate of clipped candidates. Section 8 gives methodological limits, related work and the reproduction package. This is a working paper based on synthetic arithmetic. The original three-wrong natural-language hypothesis remains open.

---

## 1. Where does a numerical answer end?

The earlier [eight-family pilot](CROSSED.md) produced 64 correct sums under an equation and seven under separate fields. All 57 apparent errors repeated A. We hypothesized that the model was starting a calculation when the evaluator stopped. We therefore continued the same sampled prefix, without a new prompt, cache reset or retry. This is a within-trajectory test of the scoring boundary. Extra tokens can change what is observable and consume additional computation.

### Design and progression

Granite 3.1 MoE 1B-A400M Instruct received two labelled integers and an irrelevant C. We varied A and B independently, creating four distinct sums. Each was presented in both orders. Three controls changed C or masked A or B. A strict family required both operands in either order and the correct total in all nine fully specified cases, plus a total different from the hidden answer after each omission. This last condition is weak evidence on its own.

A [development sample](DEVELOPMENT-DAY.md) of 24 families exceeded the three-win threshold in all three wordings. The fixed main study contained 192 different families, balanced by wording, base carry and relative operand size. We excluded unordered pairs from earlier supplied-value probes and predictions. Excluding the further 16 families sharing an old inventory gold pair left 167 versus 6 strict successes in 176 families. No model parameters changed.

| Endpoint | Equation | Fields | Wins / losses |
|---|---:|---:|---:|
| Strict at cutoff, primary | 183 / 192 | 6 / 192 | 177 / 0 |
| All eight complete inputs at cutoff | 186 / 192 | 7 / 192 | 179 / 0 |
| All eight after continuation | 186 / 192 | 190 / 192 | 2 / 6 |
| Strict after continuation | 84 / 192 | 180 / 192 | 4 / 100 |

### Interpretation

The primary paired table comprised six joint successes, 177 wins, no losses and nine joint failures. The difference was 92.19 percentage points (conservative 95% interval 84.46 to 95.93, exact two-sided McNemar p = 1.04 × 10⁻⁵³). On the eight complete-input trials after continuation the corresponding difference was −2.08 points (−7.16 to 3.18, descriptive p = .289). The latter does not prove equivalence.

The full-line strict reversal mostly reflects responses to missing operands. The parser rejected 131 of 384 omission lines for equations and five for fields. An invalid line fails this criterion. It is unsafe to interpret that reversal as an advantage in addition. Report families as the unit. Treat the 1,536 presentations per condition as correlated observations.

---

## 2. A local operator can override the task

### Matching the response budget

Each template used 2,112 calls, 123,136 input tokens and 35,904 output positions at cutoff. The model sampled all six digits at temperature 0.7 with top-p 0.95 restricted to digits. Labels, separators and two-digit widths were supplied. Four initial line breaks aligned the final answer in the equation. Non-final operand positions differed. A family used the same pseudorandom draws in all conditions, with reset caches.

Active batch time through cutoff was 309.94 seconds for equations and 312.48 for fields. Continuing greedily through a line break, end marker or 12 more tokens raised those times to 328.97 and 459.14 seconds. The 1,209 corrected field completions ended at position 25 instead of 17, excluding the terminator. All used the actual two input numbers and the correct arithmetic. No additional call was needed. This is a token-efficiency result under a fixed grammar. We have no evidence for a free-generation advantage.

### Holding the actual operands fixed

On 96 other base pairs we forced the same two ordered operands before sampling the result. A plus sign, minus sign, vertical bar or the word plus occupied one token at the same position. One instruction requested addition and another subtraction. The label Sum stayed in place, deliberately creating a conflict. For each cell the table gives counts of sums, differences and other answers.

| Separator | Request addition | Request subtraction |
|---|---:|---:|
| Plus sign | 96 / 0 / 0 | 96 / 0 / 0 |
| Minus sign | 0 / 96 / 0 | 0 / 96 / 0 |
| Vertical bar | 96 / 0 / 0 | 75 / 10 / 11 |
| Word plus | 96 / 0 / 0 | 96 / 0 / 0 |

All 96 responses switched to the difference after replacing plus with minus under the same addition request. Plus had no advantage over the bar under addition. Thus the plus sign was sufficient in this setting but unnecessary. Removing one base pair overlapping a previous inventory gold pair leaves the switching result at 95 of 95.

### Editing the source versus the written value

Changing only source A while holding its written copy fixed led to the written sum in 96 of 96 cases. Changing only the written A did the same. Joint changes tracked the new sum in all 96 trials. These artificial conflicts demonstrate dependence on the supplied continuation. They do not identify a neural circuit or prove how the model would write the prefix itself.

---

## 3. What changing experts actually did

A sparse expert is a neural subnetwork. It does not independently submit an answer. We compared complete trajectories from one frozen model. Each item had two mathematically equivalent views. One presented a short calculation for A and a longer one for B. The other reversed that assignment. The readout saw only the four predicted values, labelled by expression length, with instructions to prefer the short estimates. We withheld both proposed totals and the original calculations.

### Routing at equal cost

At the two digits of the longer calculation, we kept the top five experts and sampled three of the other 27 using unit Gumbel noise, then normalized the original logits on the chosen eight. An active control applied the same intervention to two fixed cue positions. The ordinary arm used deterministic top-eight dispatch. Candidate inputs and sampling uniforms were matched. Synthesis used ordinary routing and a fresh cache. An identical sequence replay verified reproducibility and changed logits. We captured the IDs entering expert computation at each intervention.

| Strategy | Two wrong | Opportunity | Recovered | Exact overall |
|---|---:|---:|---:|---:|
| Ordinary | 1 | 1 | 0 | 62 / 64 |
| Targeted | 1 | 1 | 0 | 60 / 64 |
| Cue control | 2 | 2 | 0 | 60 / 64 |

An opportunity requires both candidate totals to be wrong, both correct values available in their proper columns across sources, no individually complete source and no visible target. Recovery requires the exact two values and total. Questions, including those with no opportunity, stay in the denominator. The one targeted opportunity was also present under ordinary routing. For item div-25 the candidates proposed 41 and 37, then 43 and 27. The correct pair was 41 and 27. The model copied the first pair and returned 78 instead of 68.

Membership changed on 6,118 of 6,144 targeted layer decisions and 6,084 of 6,144 cue controls. All three primary strategies used 192 calls, 12,032 input tokens and 7,936 output positions each. Active times were 75.87 seconds ordinary, 77.91 targeted and 76.84 control. Targeted versus ordinary had zero wins and two losses in exact accuracy (−3.13 points, 95% interval −12.10 to 6.35, descriptive p = .50).

### A positive control that failed

On 64 separate constructed conflicts, choosing the two short values and adding them always worked. Granite combined none correctly in the main order. It copied the first row 61 times and the other row three times. This post hoc observation motivated a new experiment with longer expressions and controlled response labels. The 640 constructed-control calls are separate from 1,728 diagnostic readings and 576 primary calls.

---

## 4. Can a response label retrieve two parts?

Longer expressions in a new 96-item study made one error per candidate much more likely. One expression had two terms, the other five. The two short fields were correct in all 192 targeted predictions. All attempts saw the whole task in one of two equivalent forms. Nothing was filtered by ground truth. These are naturally emitted errors under an intentionally asymmetric task design.

We held the four estimates, their tags, the request to prefer short calculations and all six digit positions fixed. Only two forced tokens changed in the output, from A (given) and B (given) to A (short) and B (short). A third control used plain labels and padding. The stricter recovery score required eligibility, both correct fields and the total in both source orders, and loss of the correct total when either source was masked.

| Candidates | Opportunities | Strict given | Strict short | Exact short, initial order |
|---|---:|---:|---:|---:|
| Ordinary | 59 / 96 | 0 | 4 | 48 / 96 |
| Targeted | 60 / 96 | 0 | 4 | 49 / 96 |
| Cue control | 61 / 96 | 0 | 3 | 46 / 96 |

The targeted contrast had four wins and no losses (4.17 points, 95% interval −3.53 to 11.31, p = .125). Each side used 576 logical calls, 42,048 input tokens and 22,656 output positions, with 140.23 versus 140.05 active seconds. A single forward order gave 20 eligible recoveries with short and none with given. Requiring both orders reduced 20 to four. Changing either requested label to long switched only the corresponding field in all four cases.

### Three internally consistent examples

| Item | First attempt | Second attempt | Recombined |
|---|---:|---:|---:|
| bind-62 | 40 + 45 = 85 | 50 + 35 = 85 | 40 + 35 = 75 |
| bind-91 | 38 + 34 = 72 | 48 + 26 = 74 | 38 + 26 = 64 |
| bind-95 | 30 + 57 = 87 | 20 + 49 = 69 | 30 + 49 = 79 |

The fourth example, bind-15, began with 38 + 71 and emitted 10, the prefix of 109. Of 192 targeted candidates, 41 needed a third digit for their predicted sum. In the 60 pools with internally consistent candidates, 31 opportunities and three strict recoveries remained. A deterministic short-value selector solved all 96 questions. There is no evidence here of a gain over that simple rule.

When grouped by variable, 27 eligible pairs recovered in both orders, versus four by source. Grouping by variable lacked deletion controls at this stage. We treated the contrast as discovery and locked a stronger follow-up on new items.

---

## 5. A new test of cross-source use

We drew 96 further tasks, excluding the previous unordered subtotal pairs as detailed in the [locked protocol](../confirmation/PROTOCOL.md). Broader short summands allowed us to fill all strata. We compared grouping four labelled estimates by candidate versus by quantity, holding the instruction, answer labels, digits and computational budget constant. The same candidate pair supplied both readouts. We repeated each readout in reverse source order and with each source deleted separately.

The primary indicator required strict recovery and two internally consistent wrong attempts. Each candidate had to add its own two predictions correctly. The readout never saw the candidate totals or original expressions. Of 96 targeted pools, 57 contained complementary parts with both totals wrong. Only 26 also met the internal consistency requirement. The denominator for the primary test remained 96.

| Granite outcome | By source | By quantity | Denominator |
|---|---:|---:|---:|
| Initial order, exact triple | 46 | 62 | 96 |
| Both orders and deletions | 3 | 20 | 96 |
| Also internally consistent, primary | 1 | 6 | 96 |
| Same criterion, ordinary routing | 0 | 7 | 96 |

### What survived the controls

The primary result was six wins, one loss and 89 joint failures. The advantage was 5.21 percentage points (95% interval −4.48 to 14.17, exact p = .125). Removing the candidate consistency requirement gave 20 versus three (descriptive p = .00049). That sensitivity includes candidates whose totals could have been truncated. Among the 53 targeted pools whose sums fit, the comparison was six versus one. Each primary condition cost 576 logical calls, 42,048 input tokens and 22,656 output positions. Active time differed by less than 0.02 seconds.

For five of the six targeted recoveries the model passed four further edits. Increasing either designated short value by one changed the corresponding output and the sum by one. Increasing either competing long value left the answer intact. In confirm-39 the attempts proposed 25 + 49 = 74 and 35 + 41 = 76. The model chose 25 and 41 and returned 66 in either order. The totals after deletions were 76 and 74. The four edits yielded 67, 67, 66 and 66. In confirm-17, changing an irrelevant value broke the answer.

Targeting changed 9,172 of 9,216 inspected dispatch decisions. Under grouping by quantity it solved 62 questions in the initial order versus 60 with ordinary routing (12 wins, 10 losses, p = .832). On the primary recovery indicator it scored six versus seven. The deterministic short-value policy again solved 96. This is evidence for guided cross-source use on individual problems, with no established benefit from expert variation.

---

## 6. A second model reverses the ranking

Qwen2.5-0.5B-Instruct is a small dense model. We tested the same response constraints with its native chat template and tokenizer on 48 prespecified families from the Granite main sample. Four families came from each wording, carry and operand-order stratum. The sampling rule, family seeds and 17-position cutoff were unchanged. Each model saw 384 fully populated presentations per format. The table validates the operands in any continued expression as well as its result.

| Model and format | Both inputs reproduced | At cutoff | Completed |
|---|---:|---:|---:|
| Granite, equation | 384 / 384 | 382 | 382 |
| Granite, fields | 384 / 384 | 77 | 382 |
| Qwen, equation | 171 / 384 | 170 | 170 |
| Qwen, fields | 384 / 384 | 47 | 381 |

For Qwen, equations led by 123 answers at the cutoff. After continuation, fields led by 211. Qwen completed 334 initially incorrect field prefixes as valid calculations. A second failure mode appeared in the equation condition. In 213 presentations the model had already failed to reproduce the two supplied values. A final total alone cannot distinguish selection, transcription and calculation errors.

### Family-level sensitivity

In the post hoc subset of 171 trials with both values reproduced and parseable lines in all four conditions, Qwen scored 170 versus 19 at cutoff and 170 versus 169 after continuation. This subset depends on model outputs.

At cutoff, Qwen passed the strict criterion on six of 48 families with equations and none with fields. All eight complete presentations passed after continuation in six families with equations and 46 with fields. Fields won 40 paired cases and lost none. The direction of the cutoff advantage therefore generalizes better than its magnitude. Performance at line completion varies substantially by model and template.

Qwen used 528 calls, 33,424 prompt tokens and 8,976 output positions per cutoff condition. Active time was 106.18 seconds for equations and 105.43 for fields, rising to 131.60 and 233.19 seconds after continuation. Equal upper limits allowed different realized lengths. Direct timing comparisons across architectures would conflate hardware, precision, batching and backend.

### Same estimates, different reader

Qwen also received all 96 targeted Granite candidate pairs from Section 4. It passed the original strict check three times under short and zero times under given (paired descriptive p = .25). In the initial order alone it recovered 25 eligible answers versus one. These 768 readings transfer the downstream selection task. The model did not generate these candidate errors or undergo an expert-routing intervention.

---

## 7. Transfer and candidate truncation

### Does a different reader benefit from grouping?

Before the new Granite outcome table was available, we specified a transfer of the same 96 targeted pools to Qwen. All four estimates were identical. The inputs were grouped by source or quantity, retaining the short tags. Each side used 384 calls, 31,104 prompt tokens and 11,904 output positions. Active time was 77.95 versus 78.19 seconds. Qwen's tokenizer shortened both masked conditions equally.

| Downstream test on targeted estimates | Granite | Qwen |
|---|---:|---:|
| By source, primary recovery | 1 / 96 | 1 / 96 |
| By quantity, primary recovery | 6 / 96 | 17 / 96 |
| All four edits also passed | 5 / 96 | 15 / 96 |
| Exact in initial order, by quantity | 62 / 96 | 83 / 96 |

Qwen gained 16.67 points on the clean strict comparison (16 wins, no losses, 95% interval 4.61 to 26.97, p = .000031). Granite did not reach the prespecified threshold. We cannot claim a confirmed improvement on both readers. The models shared upstream estimates, and the second reader was a dense model. This result cannot demonstrate collaboration among experts.

In an additional post-result control, Qwen recovered 13 ordinary Granite pairs by quantity versus one by source (descriptive p = .00183). The relevant router comparison is therefore 17 versus 13, with ten wins and six losses (p = .454). Overall exact accuracy by quantity was 83 versus 81 (p = .688). The full strict chains took 128.45 versus 128.06 active seconds including both upstream calls. The layout difference survived ordinary routing. An advantage from the router remains unestablished.

### Was a clipped candidate actually inconsistent?

After seeing the primary table we ran an exploratory check. All 384 Granite candidate replays reproduced their measured prefixes, prompt hashes, seeds and intervention traces. With the cache preserved, greedy generation continued for up to six tokens. All 49 overflowing sums under targeting and all 58 under ordinary routing ended at the correct three-digit sum of the model's own predicted operands. These sums still answered the underlying question incorrectly.

The reader saw only subtotals. Continuing the candidates changed no reader input and required no new synthesis. With complete totals the targeted field layout recovered 20 of 96 versus three by source, with 16 also passing the four edits. Ordinary routing recovered 21 versus two, with 19 passing the edits. The same direction under ordinary routing is evidence against attributing the result to expert variation.

This check changes the definition of a complete candidate after inspecting outcomes. It clarifies why the original filter excluded recoveries. It cannot replace the original primary test. The additional replay required 104.08 active seconds.

---

## 8. Scope, evidence and reproducibility

### Prior work and contribution

[Expert-Sample](https://proceedings.mlr.press/v306/chen26er.html) studies stochastic selection of experts. [CRAFT](https://arxiv.org/abs/2604.14121) blends steps from multiple traces. [Farmanfarmaian](https://arxiv.org/abs/2608.18379) reports that combining wrong answers can underperform a fresh solve. [Jiang et al.](https://arxiv.org/abs/2612.38583) show dependence on intermediate representations under equal budgets. [Wessel and Hönig](https://arxiv.org/abs/2612.33725) examine several mechanisms for retrieving linked information. These studies rule out broad priority claims about sampling, combination, formatting or binding.

Our narrower contribution is a paired test that tracks the fate of a numerical prefix, independently checks whether two failed attempts supplied distinct correct parts, then changes their order, availability and values without exposing the original calculations to the reader. A short arithmetic rule is a strong comparator. This is a behavioral measurement. There is no demonstration of specialized reasoning circuits.

### Statistical and engineering limits

The primary contrasts were defined sequentially, before collecting each new test sample. They share investigators and model choices. As an additional sensitivity check, multiplying the three project p-values by three leaves only the cutoff effect below .05. The two other adjusted p-values are .375. The separate downstream transfers and retrospective checks are exploratory. Exact tests condition on the number of discordant pairs. The conservative intervals subtract simultaneous 97.5% Clopper–Pearson bounds for the marginal probabilities of winning and losing. They need not invert the exact test. Independence and symmetry assumptions are approximations for these constrained, stratified tasks.

Granite used the frozen [3.1 MoE 1B-A400M checkpoint](https://huggingface.co/ibm-granite/granite-3.1-1b-a400m-instruct/tree/0da7a48b0276d500ce5922fd2b33944091fc6c09) with eight-bit expert matrices and FP16 elsewhere. [Qwen2.5 0.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775) used CPU float32. A vectorized Granite implementation failed a numerical check and was retired before development. The scalar path matched all six checks. Qwen passed four prefill and four cached comparisons. Numerical portability is untested.

### Research record

The public [code and protocols](https://github.com/jasperdew/moe-route-recombination) include numeric observations, paired analysis, failure cases and [reproduction commands](REPRODUCE-DAY.md). Separate AI-assisted implementations checked the same observations. These checks do not constitute independent human validation, a registered report or peer review. The 22,240 scored calls and diagnostic replays used about 94 active minutes, excluding loading, calibration, interrupted work and rest. No paid compute was used. No data from the incomplete Phase 2A study entered these analyses.

The next decisive test would remove the short-source hint, counterbalance which expression is reliable, and repeat the two-source interventions on tasks whose solution cannot be obtained by a fixed selector. A mechanism claim would require stable recovery there and an advantage over ordinary sampling with a matched reader.

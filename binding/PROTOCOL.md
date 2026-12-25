# Can the response label break first-row copying?

This follow-up was designed after observing the two-view study, in which the model took a complete row on all 64 planted conflicts in the main order. In 61 cases it used the first row. Keep those data out of the follow-up. At lock time the separate template confirmation is still running. No binding outcomes have been scored.

**Claim under test.** On a fixed pair of model-generated estimates, echoing the requested source attribute in the response may improve guided combination compared with echoing only the word given. A positive result could reflect simple string matching. It is not evidence that the preferred source was recognized autonomously or that routing induced the effect.

## Sample and decoding

Use 96 new two-view items (seed 632911) with true subtotal pairs distinct up to permutation from the earlier two-view test and development tasks. No prior binding outputs, optimizer or stopping based on scores. Balance carry in each short expression and initial presentation order. The short view uses two terms, the longer view uses five with two subtractions. The candidate prompts are equivalent in arithmetic. This asymmetry deliberately makes the short fields easier. It is intended to increase observable opportunities. Count every assigned item. Include generated errors only.

Use the same masked digit sampling, checkpoint, top-eight selection, cache resets, coupled seeds, explicit expression with repeated predicted digits and instrumentation as in [the earlier study](../divergence/MEASUREMENT.md). Run ordinary, targeted and sham arms. In targeted, perturb both digit predictions of the long field. In sham, perturb cue positions 1 and 2. Require technical replay checks before measuring the 96 items. The exact generator, decoder and scorer are frozen in lock.json.

Two candidates per item and arm receive 63 input tokens and 56 output positions each. Synthesis has 78 input and 31 output positions. All six digit positions are identical across readouts (6, 7, 15, 16, 29, 30, zero-based). Every normal chain therefore uses three calls, 204 input and 143 output positions. The primary strict comparison charges four readings per candidate pair on each side, six calls and 438 input plus 236 output positions. The remaining readouts are diagnostics. Count all 5,760 scheduled calls, including both candidates and 18 readings per arm per problem. No reuse across arms.

## Primary contrast

Use the targeted arm. Both output templates receive exactly the same four estimates in two rows, explicitly tagged short or long. Both instructions ask for the short estimates. Change only the two forced tokens in A (given) and B (given) to short. The control uses a label absent from the source. It is neither blind nor a control for every form of lexical matching. Compare strict successes with paired exact two-sided McNemar at .05. Report the point difference and the conservative interval of sprint/PROTOCOL.md. This prespecified follow-up is exploratory at the project level. Report all results, including a failed test or zero informative pairs.

A strict success requires both candidate totals to be wrong, both correct subtotals to occur in their respective columns, neither candidate to have both, and no display of the target number. The same readout must produce both correct ordered fields and total in both source orders. Hiding either source with length-matched placeholders must lose the correct total. This checks source dependence in a constrained task. A mask can create unfamiliar input. It cannot prove a particular internal algorithm.

## Falsification and limits

- Compare short and given with an untagged output padded by line breaks before B. This checks whether the result is driven by an especially poor given control. Report both-order exact recovery for plain. No mask criterion is available for plain.
- Change only the requested A or B response label to long while the prompt still asks for short. Count strict successes that used the short values and switch the corresponding field while preserving the other on **both** edits. The flip diagnostic scores operand pairs. An erroneous pair can sum above 99.
- Reorder the same tagged cells by variable or by expression length. The latter puts the two preferred values together. It performs some of the selection externally. Compare both orders and the deterministic policy of selecting the short estimates and adding them. If this policy matches or beats the model, claim no practical improvement over it.
- Recompute the same paired measures on ordinary and sham. Report unconditional final accuracy and the number of opportunities. More opportunities through damaged candidates alone would not demonstrate a routing benefit. Conditioning the routing contrast on different sets of failures would bias the comparison.
- A guided two-candidate test does not answer the original natural three-wrong question. There is no independent model, unrestricted generation or human validation here.

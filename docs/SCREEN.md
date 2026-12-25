# Did the old answers contain enough information?

This is a post hoc review of phase 1. It informed the design of the separate synthetic [pilot](../benchmark/PROTOCOL.md). It does not use phase 2A scores.

## From 420 questions to three plausible cases

On 323 problems both pools had three valid wrong answers. In 93 of these, the last annotated GSM8K calculation used at least two distinct earlier outputs excluding literal input numbers and the final answer. We searched the exact notes shown to synthesis for two of those numbers split across different sources with no source containing both. Each strategy produced six flags, with three questions in common. None of the twelve flagged pools produced a correct synthesis.

The release includes [the individual grades](../results/review.json). A single AI reviewer inspected all twelve flags and a fixed random sample of twelve unflagged pools from the same eligible set. Strategy, final response and screen status were removed from the review sheet. Earlier examples had already been seen. This was not an independent blinded human assessment. A clear case required all necessary intermediate operands to be supported in their intended roles, without a complete individual source. A conflicting label or unit made a case ambiguous.

| Pool | Flags | Plausible complete split | Ambiguous | Rejected | Unflagged reviewed | Clear misses in sample |
|---|---:|---:|---:|---:|---:|---:|
| Perturbed | 6 | 2 | 1 | 3 | 8 | 0 |
| Ordinary | 6 | 1 | 2 | 3 | 4 | 0 |

- **Test 1287, perturbed.** Separate sources supported a combined age of 48 for three sisters and an older brother's age of 24. A further 12 was given in the question. The complete result is 84.
- **Test 1263, perturbed.** The first source gave attendance of 50, 70 and 140 on consecutive days. A separate source supplied 60 × 4 = 240. Synthesis returned 200 instead of 500.
- **Test 965, ordinary.** Different attempts supplied a southbound distance of 110 and two earlier distances of 300 south and 36 north. The displacement is 374. The perturbed pool had a numeric match but lacked 110.

These isolated, retrospectively selected cases establish neither a difference between strategies nor reliable detection performance. One canonical reference can overlook alternative decompositions. Digits inside an erroneous expression may be accidental matches. The numeric screen ignores signs and units. Its restriction to annotated final-step arithmetic excludes many tasks.

## Reproduction boundary

The raw completions and the input dataset remain outside the public repository. Given an original run directory containing data/test.parquet, runs/test.csv and runs/test/*.json, run the following from the repository root. The private output folder will contain questions and completions. Keep it outside version control.

```sh
python -m benchmark.screen "$ORIGINAL_RUN" "$PRIVATE_OUTPUT"
python -m benchmark.review "$PRIVATE_OUTPUT/screen.json" "$PRIVATE_OUTPUT/linked.json"
```

The sample uses deterministic seed 5992. The review script joins the saved grades to slots in that specific run. Re-label before using it with other generations. The complete small synthetic experiment is designed to avoid free-text judgments by scoring two explicitly labeled slots.

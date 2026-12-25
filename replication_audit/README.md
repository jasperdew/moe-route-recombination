# Second scoring of the arithmetic pilot

A second Codex agent reconstructed arithmetic targets and parsed saved digit strings using the [format](../benchmark/FORMAT.md), [bridge](../benchmark/TRANSFER.md) and [inventory](../benchmark/PROTOCOL.md) specifications and the published task definitions. The checker uses only the Python standard library. It compares recomputed outcomes with reported summaries. This is a review of the **same observations**. The reviewer could see the original results. No new model runs or blinded replication took place.

From the repository root, run these commands with Python 3.10 or later. The final comparison is silent on success. Minor floating-point differences in timing totals can occur between Python versions.

```sh
python3 -m unittest replication_audit.test_audit
python3 replication_audit/audit.py | cmp - replication_audit/observed.json
```

## Results

| Comparison | Equation | Late fields | Unit |
|---|---:|---:|---|
| Supplied values, correct answers | 64/64 | 7/64 | Presentations within eight families |
| Same predicted operands in the same order | 48/48 | 3/48 | Descriptive subset selected after generation |
| All eight answers and all controls pass | 8/8 | 0/8 | Paired families |
| Edited wrong answers, correct totals | 15/24 | 0/24 | Presentations within three selected cases |
| Edited wrong answers, arithmetic consistent with predicted operands | 20/24 | 0/24 | Same three cases |
| Edited wrong answers, strict pass | 1/3 | 0/3 | Cases |

**Every one of the 57 errors in the late fields repeated A.** The fields got 1/32 totals right with A displayed first and 6/32 with B first. Both frames recovered both operands in all 64 presentations if order is ignored. One plausible alternative is that the model began writing an expression such as `Sum = 14 + 53` and the grammar stopped it after `14`. The prompt requests only a two-digit sum while the grammar forces three numbers. Test free continuation after the first two sum digits. Also compare matched terminal cues while holding token positions fixed. The records alone cannot identify the model’s intended continuation.

**Sensitivity to the definition of a new pair.** The adaptive format diagnostic has eight paired wins and no losses (two-sided exact McNemar p = 0.0078125). We found zero previously seen ordered pairs across its four variants per family. Reversing the addends reveals three overlaps. Earlier supplied-value controls contained 24 + 54 and 31 + 49, and inventory question q8 contained 46 + 32. The comparison includes earlier predictions as well as gold pairs. Excluding all three affected families leaves 40/40 versus 6/40 presentations and 5/5 versus 0/5 strict passes (p = 0.0625). This conservative post hoc check illustrates small-sample sensitivity. It supplies no evidence of model learning or contamination. Prespecify disjoint unordered pairs in future evaluations. Both p-values describe an adaptive, hand-picked diagnostic.

**Routing.** None of the four strategies gave a single pool in 32 questions where both correct parts were available only across separate answers. Consequently the primary paired comparison has zero informative discordances. Targeted routing changed 11 of 64 targeted values, lost four correct values and fixed none. Targeted and ordinary source-ordered synthesis solved the very same nine questions. Each beat a fresh pass on four and lost on zero (exact p = 0.125). Only the timing control recovered a three-wrong pool in source order. On q3 it obtained 52 from 32 + 20 instead of 24 + 28. All 704 inventory sums matched the emitted operands, spanning just 87 distinct ordered pairs.

## Budget and limits

The direct frame contrasts match recorded raw input lengths per condition, padded lengths, output lengths and call counts. Each format used 88 calls including controls (39.75 seconds for equations and 39.81 for late fields). Each bridge frame used 36 (23.24 and 23.12 seconds). For each source-ordered inventory strategy, charging shared calls to each strategy gives four calls per question and 13,116 padded input and 6,236 output tokens across 32 questions. Summed call times were 121.536 seconds targeted and 121.925 ordinary. The published per-question millisecond accounting differs by under three milliseconds in aggregate for each of these two strategies.

A fresh answer costs one call alone. It isolates the availability of notes if the candidate work is charged to both conditions. Use the four-call ordinary strategy for an equal-budget routing comparison. Equal token counts leave the supplied operators, fixed labels and padding positions as potential causes. The three files cannot verify exact FLOPs, actual expert dispatch, unlogged random seeds or complete token streams. The 132 earlier positive-control outputs lack per-call durations, so the 836-call time cannot be independently reconstructed from these files.

## Prospective sprint checker

The second checker rebuilds every expected prompt, seed, force and job identifier for the [development](../sprint/DEV.md) and [reserved](../sprint/PROTOCOL.md) studies. It uses only Python and the earlier independent inventory reconstruction here. It imports no production scoring or inference modules.

```sh
python3 -m unittest replication_audit.test_sprint_audit
python3 replication_audit/sprint_audit.py dev
python3 replication_audit/sprint_audit.py sign
python3 replication_audit/sprint_audit.py main
```

Run each scoring command only after its complete locked result is available. The main stage is conditional on the development gate. The default inputs are `sprint/lock-STAGE.json` and `results/sprint-STAGE.json`. Supply `--input PATH` for a different raw data location. Add `--compare PATH` for a field-by-field check against the primary analysis JSON. The checker includes extra quantities such as both-correct and both-wrong counts, and will stop on a mismatch. Synthetic tests exercise the implementation without accessing sprint model outcomes.

For template trials the checker separately scores the two-digit boundary, the completed line, the eight crossed trials, both omissions and the distractor. It identifies all families sharing any old inventory *gold* pair regardless of order. The generator excludes emitted pairs. Gold overlap affects zero development families, 16 main families and one sign base pair (47). For sign trials, the switch count requires both a correct sum with `+` and a correct difference with `-` on the same pair under a fixed instruction. The sign sensitivity excludes base pair 47. The extra `written_only` count requires following the written sum in both conflict edits and the concordant edit together.

The audit checks recorded lengths, stopping metadata, digests and complete coverage. It cannot authenticate inference, decode arbitrary token IDs without a tokenizer, check unrecorded logits, or verify the model weights on the original device. Grid agreement checks the intended inputs. Each saved record refers to its input by identifier.

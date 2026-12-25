# Did two wrong answers supply indispensable numbers?

**No observed success in the ordinary or routed pools meets even a weak requirement for explicit numeric combination.** In 15 of 17 successful syntheses following three valid wrong answers, the correct number already occurred in the supplied notes. In the remaining two, there was no pair of distinct new numbers that appeared somewhere in the notes without ever appearing together in one source. This last screen requires no particular reference solution. It only excludes numbers written in the question or equal to the answer.

This is a retrospective audit of existing generations. No model was run or shown the reference. All counts below concern recorded text, not the hidden reasoning of the model. A matching number could be incidental. A correct synthesis could reflect independent recalculation, especially because the model also saw the question.

## What was measured

The archive contains 60 pilot, 150 development and 420 test questions from GSM8K. We recomputed all 12,840 phase-one call outcomes and checked them against the archived scores. The 5,970 distinct candidate calls include the fourth ordinary attempt, prompt variants and sequential attempts. Of these, 5,544 were valid and wrong, 331 were correct and 95 were invalid. Reused calls count once in the inventory. Each synthesis condition below is a separate recorded outcome. Some share a question and the first attempt.

| Pool | Questions | Three valid errors | Correct synthesis | Of these, answer in notes | Of these, any separated pair of annotated intermediate results |
|---|---:|---:|---:|---:|---:|
| Ordinary | 630 | 535 | 8 | 7 | 0 |
| Routed | 630 | 520 | 9 | 8 | 0 |
| Alternative prompts | 630 | 540 | 6 | 5 | 0 |
| Sequential, development only | 150 | 139 | 2 | 1 | 0 |

Both rightmost columns use all correct syntheses following three valid errors as the denominator. The routed pool shares the first ordinary source and changes routing for attempts two and three. We verified paired sampling seeds for these two attempts, stored routing flags, note contents and display order. This archive audit cannot establish which experts actually executed. These observations provide no independent replication of the earlier [numeric screen](../docs/SCREEN.md).

## Paired falsification

On the same 486 questions where both pools had three valid wrong answers, each pool yielded six correct syntheses. Two were shared, four occurred only under ordinary routing and four only under routed generation. These conditional comparisons are descriptive. Selecting errors after routing can change the mix of questions.

1. Extract distinct earlier annotated outputs also used in the annotated final calculation. Exclude numeric inputs and the target. On 154 of the 486 questions, at least two such outputs exist. We reproduced the earlier test-only result of 93 eligible questions among 323 joint failures and six flags per arm.
2. Across all three splits, nine pools per arm contain two such numbers that never co-occur in one source. Four flags were shared, with five unique to each arm. Requiring coverage of **every** identified final-step intermediate and no complete individual source gives nine ordinary and eight routed pools.
3. Require the target to be absent in question and notes. Removing each of at least two different sources must separately destroy numeric coverage. Seven pools per arm pass, three shared and four unique to each arm. None yielded a correct synthesis. This establishes necessity only for retrieving these exact literals from this set of notes.
4. A deliberately conservative further check requires a complete, arithmetically correct equation for each intermediate, matching the order and operations in the annotated derivation, and a valid final reference equation. Zero pools qualify. The parser accepts bare equations, so valid equivalent equations and prose can fail this check. Earlier manual review found plausible cases. No reliable semantic or causal guarantee follows from either screen.

**Ablation check.** The six routed test successes had 78 saved follow-up calls. All six full-context outcomes reproduced. At least one single-source prompt succeeded in four cases when shortened and in five cases when padded to the original length. Three cases succeeded with the same single source in both regimes. Taking the union after seeing the results gives six of six. This is a falsification of a strong necessity criterion under these interventions. It cannot identify which evidence the original run actually used. Multiple chances and context changes favor finding an alternative.

## How much could better selection recover?

We enumerated pairs of valid wrong attempts per question, using the reference for scoring only. The table counts questions with at least one pair meeting step 3. An oracle that selects existing notes can do no better **under this literal criterion and this candidate set**. This ceiling does not cover alternative derivations, verbal quantities, inferred values or new generations. An eligible pair says nothing about whether a model can recognize or use it.

| Allowed attempts | At least two valid errors | Pair covers all required values with both sources necessary |
|---|---:|---:|
| Ordinary triplet | 598 | 9 |
| Routed triplet | 605 | 9 |
| Ordinary attempts 2 and 3 only | 558 | 3 |
| Routed attempts 2 and 3 only | 546 | 2 |
| All candidate variants across pools | 627 | 24 |
| Also allow the independently generated fresh answer | 628 | 29 |

No selected pair passed step 4. Retrospective selection across many attempts uses a larger budget. It does not estimate an effect of routing. Sequential attempts can depend on previous text. A separate reference-free selector looked for two sources each supplying at least one different arithmetic result verified from a bare equation and absent from the question. It flagged 38 questions. In 29, some proposed pair had two valid wrong answers. Zero proposed wrong pairs satisfied step 3.

The eight additional GSM8K format-development questions have 32 ordinary calls under four output formats. Under strict parsing, 18 were wrong, one correct and 13 invalid. Six questions had two valid wrong attempts and none met step 3 using the first two fields. These are separate development probes with no paired routing comparison. The unfinished phase-two confirmation outcomes remain unscored.

## Reproduction and scope

Run the synthetic tests from the repository root with `python -B -m unittest natural.test_audit`. [The released JSON](aggregates.json) contains aggregate integers only. To regenerate it, point `RUN` at the private original archive containing the phase-one runs, ablations, phase-two development files and source Parquet tables. The analysis uses the Python standard library. The following optional converter uses the original environment's PyArrow only to stream the two source tables. Do not retain or publish the input stream.

```sh
python -B - "$RUN" <<'PY' | python -B -m natural.audit "$RUN" | diff -u natural/aggregates.json -
import json, sys
from pathlib import Path
import pyarrow.parquet as pq
for split in ('train', 'test'):
    path = Path(sys.argv[1]) / 'data' / (split + '.parquet')
    rows = pq.read_table(path, columns=['question', 'answer'], use_threads=False)
    for i, row in enumerate(rows.to_pylist()):
        print(json.dumps(dict(id=f'{split}-{i}', **row)))
PY
```

The parser treats digit strings as unsigned magnitudes for compatibility with the earlier overlap analysis. It cannot reliably identify units, signs, number words, equivalent decompositions or semantic roles. It reconstructs the actual notes with the original three-line and 180-character limits. Repeated notes and failed attempts stay in the archive. There are no independent human labels here. Combined development and test statistics are exploratory. Zero observed qualifying successes is evidence about these logs alone.

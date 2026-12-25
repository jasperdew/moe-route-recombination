# Reproduce the one-day studies

The protocols and locks precede the scored evaluation of the main sample, sign edits and two-view task. See the [template study](../sprint/PROTOCOL.md), [routing study](../divergence/PROTOCOL.md) and [instrumentation](../divergence/MEASUREMENT.md). The locked seed was chosen by the investigators. Hashes detect inconsistent files. They do not authenticate model execution or establish independent discovery.

## Check the archive

Use ordinary CPython 3.12 from the repository root, without optimization flags. Tests and scoring use the standard library only. The analysis below requires the corresponding completed data files. Skip main if the development gate did not pass.

```sh
python3 -m unittest discover -s tests
python3 -m unittest discover -s replication_audit
python3 -m unittest discover -s divergence
python3 -m unittest discover -s binding
python3 replication_audit/audit.py
out=$(mktemp -d)
for stage in dev sign main; do
    python3 replication_audit/sprint_audit.py "$stage" --compare "results/sprint-$stage-summary.json" >"$out/$stage-independent.json" || exit 1
done
python3 -m sprint.boundary main
python3 -m binding.scoring >"$out/binding.json"
python3 replication_audit/binding_audit.py --compare "$out/binding.json" >"$out/binding-independent.json"
python3 -m divergence.scoring >"$out/router.json"
python3 replication_audit/divergence_audit.py --compare "$out/router.json" >"$out/router-independent.json"
```

The public sprint ledgers use a numeric projection. They retain the three two-digit measurements, parsed expression components or an invalid marker, termination, length and two top-choice indicators. The model's unconstrained suffix text and raw token arrays are excluded from this release. The primary summaries come from the original observations. Before projection the independent scorer checked the original files. After projection it reconstructed all summary fields again. Commit 4cd2817 contained the initial synthetic development suffixes and token indices. The other follow-ups store fixed numeric triples and dispatch diagnostics.

The two scorers have separate code. They share the saved observations and the design. Agreement checks the implementation of the scoring rules. An independent lab would also need to regenerate model outputs. The independent summaries include exclusions for overlap with earlier true values and additional deterministic selection rules.

## Regenerate outputs on Apple Silicon

Use the [original pinned research setup](REPRODUCE.md) and checkpoint manifest under research/. Never run the original experiment launcher for these follow-ups. The compact backend uses 8-bit expert matrices and FP16 weights otherwise. Create a disposable checkout, with a matching cache in research/cache/model. Run from research/, keeping the repository root and research/ on the Python path. The guarded worker is macOS-specific. Run one command at a time. Preserve the archive before scoring new results. The exporters refuse to replace existing result files.

```sh
cd research
export PYTHONPATH="$PWD/..:$PWD" OMP_NUM_THREADS=1 HF_HUB_OFFLINE=1
work=$(mktemp -d)
python3 -m sprint.guard sprint.test_numeric
python3 -m sprint.guard sprint.run dev "$work/dev"
python3 -m sprint.guard divergence.execution "$work/divergence"
python3 -m sprint.guard sprint.run sign "$work/sign"
```

In that disposable checkout, move the archived JSON files for the specific completed stages to the scratch directory before exporting. Use `python3 -m sprint.analysis dev "$work/dev"` and inspect the gate. Only with a positive development gate run `python3 -m sprint.guard sprint.run main "$work/main"`. Export sign and main with the same syntax as dev and the corresponding stage name. Export the two-view study with `python3 -m divergence.scoring "$work/divergence"`. Run the separate label study using `python3 -m sprint.guard binding.execution "$work/binding"` and `python3 -m binding.scoring "$work/binding"`. Each original sprint export can be converted with `python3 -m sprint.release dev "$work"` (substitute the appropriate stage). Use scratch space on the same filesystem and save the old summaries first. The exporter moves the raw file to the private scratch directory. Return to the root to compare independent results. Record hardware, numerical failures, cache revisions, interruptions and deviations. Do not mix partial results from different machines or specifications.

The numerical test compares the production path with the original scalar implementation on two inputs at three consecutive blocks. Each row of sprint/numeric.json records the block, row, maximum absolute logit difference, reference and trial greedy digit, then reference and trial full-vocabulary argmax. The active engine uses scalar calls. Four calls are grouped only for checkpointing. The retired vectorized backend failed this test before any measurements. Exact reproducibility across precision modes, backends or new MLX versions is untested.

The timing fields measure model and host work in a group, including any scheduled padding after line termination. They exclude explicit rest, model loading, initialization and discarded interrupted groups. The continuation is separate from the primary comparison. A matched count of input and output tokens is not a hardware FLOP measurement. A rerun may give different timings and hashes even when all text agrees.

## Layout confirmation and cross-model checks

Run the offline checks from the root (Python 3.12). The comparison scripts fail if any primary field disagrees. The two implementations have independent indexing, outcome rules and tests. They do share specification files and observations.

```sh
out=$(mktemp -d)
python3 -m unittest discover -s confirmation
python3 -m unittest discover -s external_check
python3 replication_audit/confirmation_audit.py --historical
python3 -m confirmation.scoring >"$out/confirmation.json"
python3 replication_audit/confirmation_audit.py --compare "$out/confirmation.json" >"$out/confirmation-audit.json"
python3 -m external_check.score >"$out/dense.json"
python3 replication_audit/dense_audit.py --compare "$out/dense.json" >"$out/dense-audit.json"
python3 -m external_check.transfer >"$out/transfer.json"
python3 replication_audit/transfer_audit.py --compare "$out/transfer.json" >"$out/transfer-audit.json"
python3 replication_audit/transfer_audit.py --shared
python3 -m external_check.ordinary >"$out/ordinary.json"
python3 replication_audit/ordinary_audit.py --compare "$out/ordinary.json" >"$out/ordinary-audit.json"
python3 -m confirmation.continuation >"$out/continuation.json"
python3 replication_audit/continuation_audit.py "$out/continuation.json"
```

For inference from a fresh checkout, keep all scoring outputs separate from the archive and use research/ as above. Regenerate the upstream binding data before scoring the dense label check, and regenerate confirmation data before running the final transfer. Save the original JSON files elsewhere before creating fresh exports. Dense inference requires the original binding and confirmation file names in results/. Each data file carries its own lock. The public Qwen download needs roughly 1 GB of local disk and uses HTTPS with file verification.

```sh
export TOKENIZERS_PARALLELISM=false OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -m external_check.weights cache/qwen
python3 -m sprint.guard external_check.run "$work/dense"
python3 -m external_check.score "$work/dense"
python3 -m sprint.guard confirmation.execution "$work/confirmation"
python3 -m confirmation.scoring "$work/confirmation"
python3 -m sprint.guard external_check.transfer run "$work/transfer"
python3 -m external_check.transfer "$work/transfer"
python3 -m sprint.guard external_check.ordinary run "$work/ordinary"
python3 -m external_check.ordinary "$work/ordinary"
```

The two-view, binding and confirmation drivers export only fixed numerical triples, prompt hashes, lengths, timing, seeds and routing diagnostics for synthetic inputs. Readouts do not see the original problem or proposed totals. Compare conditional and unconditional denominators separately. To rebuild the PDF, run `python3 paper/render.py` from the root with ReportLab 4.4.10 and the standard macOS supplemental Arial and Georgia fonts.

## Candidate replay and one-command check

After the confirmation export, `python3 -m sprint.guard confirmation.continuation run "$work/continuation"` and `python3 -m confirmation.continuation "$work/continuation"` regenerate the post hoc replay from research/. This step verifies against the archived candidate hashes and therefore requires the exact project results and matching original inference path. A fresh upstream regeneration has different timing fields and needs its own separate lock and analysis.

From the root, `python3 paper/verify_day.py` runs all suites, both sets of scorers, the historical overflow check, the shared-subset analysis and the full post hoc comparison. The raw timing, memory and dispatch checks can be verified only to the extent recorded. File digests cannot prove that a third party ran the model.

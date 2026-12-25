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

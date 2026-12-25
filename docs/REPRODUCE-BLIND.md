# Reproduce the blinded comparisons

## Verify without downloading models

Run in a clean checkout using CPython 3.12 without optimization flags. This needs no credentials, internet access or accelerator. Tests for the optional PyTorch inference code are skipped if PyTorch is unavailable.

```sh
python3 paper/verify_blind.py
python3 -m blind.granite
python3 -m blind.transfer minimind
python3 -m blind.transfer qwen
python3 -m blind.tables
```

The [independent scorer](../replication_audit/blind_audit.py) uses a separate implementation and the same ledger. It regenerates the prompts and tasks, checks solutions against rendered constraints, checks that elapsed durations are positive, checks the dispatch traces and recomputes paired tests and budget totals. It can detect inconsistency in the files. A separate laboratory would still have to rerun inference. The public numeric ledger stores answers, seeds, token counts, elapsed seconds, selected pre-truncation digit probabilities, prompt hashes and routed expert IDs. It omits arbitrary generated text since only digits were sampled. All prompts are recoverable from the generator. Published probabilities are not enough to reconstruct the remaining logits.

The [retrospective GSM8K audit](../natural/README.md) has its own instructions. Public files include its aggregate counts and parser tests. Reprocessing those 12,840 calls requires the original generations, kept outside the public release.

## Traceability

The [initial protocol](https://github.com/jasperdew/moe-route-recombination/tree/e30bb2c66895cf187572b0fa8d5a9482883cc7f4/blind) precedes model use on the new sample. An omitted regular expression import interrupted validation of the first item. The [repair](https://github.com/jasperdew/moe-route-recombination/commit/6e891b80ed780056a3968fff9437fac29c17de87) added the import, a regression test and the corresponding file digest. The entire run restarted with identical seeds. The interrupted item is excluded. No statistical rule, prompt or randomization changed. The [reader protocol](https://github.com/jasperdew/moe-route-recombination/tree/5fba2e007672702f13eb476f52151dddf4939eaa/blind) was frozen during primary collection before the summary was examined. These are investigator-defined public locks, without third-party registration. Additional availability partitions and upper limits are labeled descriptive. Timing may vary by host.

## Rerun inference on Apple Silicon

Use the [pinned research environment](REPRODUCE.md) with Python 3.12, MLX, PyTorch and Transformers. Run from a disposable checkout, with the original Granite files in research/cache/model. The scripts intentionally refuse to replace released files. First move all three result files aside in that checkout. To verify transfer on the **published** incoming proposals instead, leave the original Granite file in place, move the other two and the three capacity files aside and skip the Granite commands.

```sh
set -eu
archive=$(mktemp -d)
mv results/blind-{granite,minimind,qwen}.json results/capacity-{granite,minimind,qwen}.json "$archive/"
cd research
export PYTHONPATH="$PWD/..:$PWD" OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export TOKENIZERS_PARALLELISM=false SPRINT_SECONDS=28800
py=.venv/bin/python
"$py" -m blind.minimind fetch cache/minimind
"$py" -m external_check.weights cache/qwen
export HF_HUB_OFFLINE=1
"$py" -m sprint.guard blind.granite run runs/blind/granite
"$py" -m blind.granite runs/blind/granite
for model in minimind qwen; do
  "$py" -m sprint.guard blind.readers "$model" "runs/blind/$model"
  "$py" -m blind.transfer "$model"
done
for model in granite minimind qwen; do
  "$py" -m sprint.guard blind.capacity "$model" "runs/copy/$model"
done
cd ..
python3 -m blind.tables >docs/BLIND-TABLES.md
python3 paper/verify_blind.py
```

The [additional copying checks](../blind/CAPACITY.md) were specified after the first two results, during Qwen collection. The direct-copy prompts for the two transfer readers deliberately replay their earlier calibration. The indexed controls direct the model to different columns of the same three proposals. No test item was used in those prompts.

The guard uses macOS memory pressure, swap activity and load, restarting one low-priority worker from saved checkpoints. Each inference worker spends approximately three units idle per unit of model work. Granite uses the compact MLX implementation. The two other readers run on CPU with one PyTorch thread. Their pinned downloads are verified locally. No remote model code runs. Model-level numerical drift may alter sampled digits, routes, opportunities and the diagnostic schedule. Compare any regenerated scores with the archive before drawing conclusions. Commit neither downloaded weights nor private run folders.

# Reproduction guide

## Recompute the published comparisons

From the repository root, run `python3 verify.py` followed by `python3 -m unittest discover -s tests -v`. Both commands use the Python standard library. The test suite checks the published numbers and rejects missing questions, duplicate IDs and invalid scores.

Each row of [phase1.csv](../results/phase1.csv) represents one question. The ID is the original zero-based GSM8K test index with a test prefix. The group is a hash of the normalized question. Each candidate pool has three codes in generation order. C means correct, W means a valid wrong answer and X means invalid. The fresh, ordinary_parts, routed_parts and routed_full columns use 1 for a correct answer and 0 otherwise. The first comparison filters on routed = WWW. The second uses all 420 questions. Only the released outcome comparisons can be independently recomputed without downloading data. The original free text is not included.

## Rebuild the experimental inputs

The original inference environment was macOS arm64 with Apple Silicon, Metal and Python 3.12.16. Use a fresh clone. The commands below use uv and download public weights and data, including all experts. They do not start model inference. The scripts use relative filenames, so keep the working directory at research.

```sh
cd research
./run setup
export PYTHONPATH="$PWD:$PWD/fase2"
export OMP_NUM_THREADS=1 HF_HUB_OFFLINE=1
.venv/bin/python restore.py
.venv/bin/python -m unittest discover -s . -v
.venv/bin/python -m unittest discover -s fase2 -v
```

The setup checks [source hashes](../research/manifest.json) and creates the original split. The restore script reconstructs the 420-question holdout and phase 2A inputs, then verifies [both](../research/lock.json) [locks](../research/fase2/lock.json). Do not regenerate the locks. A few tests require optional pilot records, smoke outputs or reference extracts and are skipped if these are absent. The compact backend uses 8-bit expert matrices and FP16 for the remaining weights. CPU-only cloud hosts cannot be assumed numerically equivalent.

## Optional model runs

Only use these commands on a suitable machine with enough time and memory. They are separate from verifying the published results. Set MOE_DEADLINE to an appropriate future Unix time in seconds. Keep the two stages in separate output directories as the scripts do by default.

```sh
export MOE_DEADLINE=$(( $(date +%s) + 21600 ))
./run evaluate
./run analyse test
```

For a new phase 2A replication, set a fresh deadline and run the following from the same directory. This starts the entire series from scratch in a clean clone. The analysis requires every row.

```sh
export MOE_DEADLINE=$(( $(date +%s) + 21600 ))
.venv/bin/python fase2/watch.py fase2/study.py run
.venv/bin/python fase2/analysis2.py
```

Rerunning inference may yield different timings or tokens across software and hardware. Keep new outputs separate from the released scores. The historical audit script additionally requires original local trace files and raw outputs, so it is not part of the portable verification path.

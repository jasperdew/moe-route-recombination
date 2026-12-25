# Technical amendments

## 1. In-memory validation, 25 December 2026 at 08:31 UTC

All 12 controls were written. Before the first synthetic item could be saved, its validation failed. In-memory operator tuples were compared to lists reconstructed from JSON. The frozen validator expected the post-serialization type. No test scores had been inspected. The failure was reproduced and a regression test added for in-memory rows, round trips and an incorrect question identity.

The entry point is now `python -m benchmark.resume test OUTPUT_DIR`. It normalizes the object passed to validation via a JSON round trip. It calls the original validator, then the original writer stores the unmodified object. The generation code, intervention, inputs, seeds, intended sample size, score code and hashes remain unchanged. The incomplete first item is generated again from the same seeds. Its 22 discarded calls are not in the 836 retained calls. The original 12 control rows are reused unchanged.

## 2. Transfer probe interface

The initial transfer script exited at the start of the first call because its custom output frame took two arguments and the runner passed three. The frame now accepts the unused third argument. A regression test verifies the interface. No predictions were scored before this fix.

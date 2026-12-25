# Study status

## Blinded answer components · 26 December 2026

The [working paper](BLIND.md) covers 384 new assignments, all-wrong sets, counterfactual edits, an additional MoE with a failed copying screen and a dense control. The [tables](BLIND-TABLES.md) separate conditional rescues from gains and losses. See [reproduction](REPRODUCE-BLIND.md) and the [Dutch overview](BLIND-NL.md). No robust recombination advantage was established. The [retrospective audit](../natural/README.md) revisits 630 earlier GSM8K cases.

## Earlier follow-ups

The [earlier report](EXPERIMENTS.md) covers the template confirmation, one-token conflicts, two-view errors, response labels, source layout and a second downstream model. The [Dutch summary](DAGRESULTATEN.md) separates the three research questions. The earlier phase 2A work remains separate. These studies used synthetic numerical measurements only. The first public development export included synthetic arithmetic suffixes and diagnostic token IDs. Later exports use the numeric projection documented in the [reproduction guide](REPRODUCE-DAY.md).

## Completed initial study

The intervention retained the five highest-scoring experts and sampled three of the remaining 27 without replacement. The number of active experts stayed at eight. Across two fixed-token replays and 24 sparse layers, 380 of 384 inspected decisions differed in membership from the local deterministic top eight. All fourth attempts used normal routing with clean caches and matched sampling seeds.

The strategies each used four logical calls and the same output ceiling. Actual input length, generated tokens and time could differ. The routed chain took about 6.19 seconds on average, compared with 5.90 seconds for ordinary synthesis. The [report](rapport.md) discusses time budgets and the [diagnostic interventions](ablatie.md) probe whether a single source could explain recovery.

Supporting reports cover [technical checks](smoke.md), [pilot](pilot.md), [development](dev.md) and [held-out scoring](test.md). The [protocol amendment](../research/protocol.md) explains the switch to a compact implementation. The original locks record local decisions and hashes. They are not independent timestamps or external registrations.

## Phase 2A is incomplete

The first decoder could terminate a proposed arithmetic expression at its first number. A revised format allows a full calculation before a separate numeric answer field. Phase 2A tests this format on 96 previously unused GSM8K questions and 96 constructed two-part problems, plus 48 engineered positive controls.

At the resource pause, 48 controls and 6 of 192 test items had complete records, accounting for 522 of 4,608 planned calls. No interim test effects are reported. The remaining records cannot simply be filled in using a numerically different backend. A port should be validated and analyzed separately.

## Separate pilot completed

The [crossed arithmetic pilot](CROSSED.md) and its follow-ups use a separate design, with actual internal routing interventions and a format diagnostic. Their outcomes are reported separately from the paused series.

## Phase 2B is a proposal

The adapter was exercised on small random configurations of OLMoE and Qwen3-MoE. No full-size checkpoint of either model was evaluated. The preparation script and cost scenarios are for planning. Throughput figures are hypothetical. No rented GPU is required to verify the released scores. The project includes no automatic deployment or paid workflow.

## Data and provenance

The [model](https://huggingface.co/ibm-granite/granite-3.1-1b-a400m-instruct/tree/0da7a48b0276d500ce5922fd2b33944091fc6c09) and [GSM8K](https://huggingface.co/datasets/openai/gsm8k/tree/740312add88f781978c0658806c59bc2815b9866) are retrieved from their respective providers for full replication. Their original terms apply. The public snapshot excludes local instructions, private logs, raw completions, checkpoint weights, benchmark texts, unpublished test answers and environment files. The code defines how to regenerate study inputs from the pinned public data. It does not redistribute the downloaded datasets.

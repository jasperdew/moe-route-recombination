# Can three wrong answers lead to a correct one?

**A controlled experiment in expert routing and recombination within one frozen Mixture-of-Experts model.**

Three attempts at the same question can each give a wrong final answer while containing useful intermediate results. Can a fourth attempt combine them? We compare access to those notes with a fresh attempt on the same question. We also compare deliberately varied expert routes with ordinary sampling.

[English research draft](docs/Granite-MoE-research-draft.pdf) · [Nederlands rapport](docs/rapport.md) · [Reproduction guide](docs/REPRODUCE.md) · [Study status](docs/STATUS.md)

## Latest result · 26 December 2026

**The apparent gain came from questions with a complete correct proposal.** On 384 new two-part tasks without reliability hints, Granite answered 27 correctly with routed proposals visible and 19 with them masked (paired p = .229). On the 330 tasks where all proposals were wrong, that comparison reversed to six versus ten. Thirty pools contained both correct parts in separate wrong answers. Three recoveries disappeared when the order was reversed. Internal expert membership changed at 99.55% of targeted layer positions.

With its own proposals Qwen scored 69 versus 46 masked. All 69 successes had a complete solution among the proposals. A three-call component vote yielded 83. MiniMind failed the copying threshold and provides a technical router check only. These observations concern small checkpoints on a restricted two-digit task.

[English paper](docs/Blind-recombination.pdf) · [Nederlands overzicht](docs/BLIND-NL.md) · [Tables](docs/BLIND-TABLES.md) · [Protocols and reproduction](docs/REPRODUCE-BLIND.md) · [Previous natural-language audit](natural/README.md)

```sh
python3 paper/verify_blind.py
```

## Earlier tests with explicit reliability cues

**Two wrong attempts sometimes supplied different indispensable values.** On 96 new arithmetic problems, the same Granite model recovered six exact solutions with both source orders and loss of the answer after deleting either source. Five also passed four targeted edits. Ordinary routing recovered seven. The task explicitly said to prefer estimates from shorter calculations, which were always correct. A deterministic rule solved all 96.

**The reader and layout mattered.** With identical targeted candidate estimates grouped by quantity instead of source, Qwen recovered 17 versus one (paired p = .000031). Granite recovered six versus one (p = .125). Qwen also recovered 13 versus one with ordinary upstream routing. Under the same layout, 17 targeted versus 13 ordinary recoveries did not establish a routing benefit (p = .454). We have no confirmed layout advantage across both readers. The original natural three-wrong question remains open.

**The earlier format result below is superseded.** In 1,209 of 1,212 apparent field errors on new inputs, the first two digits began a correct equation. Scoring the completed line removed Granite’s apparent arithmetic advantage.

[Dutch findings and five examples](docs/DAGRESULTATEN.md) · [English paper](docs/EXPERIMENTS.md) · [PDF](docs/Evidence-from-wrong-answers.pdf) · [Reproduction guide](docs/REPRODUCE-DAY.md) · [Design decisions](docs/DAGPROGRAMMA.md)

Recompute the follow-up tables and run the test suites from a clean checkout with Python 3.12. This needs no credentials, accelerators, network or model downloads.

```sh
python3 paper/verify_day.py
```

## Earlier exploratory result · December 2026

**The original scoring rule stopped at two digits.** With identical input and output token counts, Granite got 7 of 64 supplied-value presentations right using separate fields and 64 of 64 using an explicit equation. These were eight families of related prompts. The model predicted all numerical digits. This adaptive diagnostic measures the use of supplied values.

In a separate 32-question routing pilot, no pool contained two uniquely complementary correct values. The experiment could not establish spontaneous combination of wrong answers. In a separate replay on three selected sets of wrong answers, a reviewer supplied the relevant quantities. One set passed all source-dependence checks with an explicit equation. One apparent recovery came from two errors canceling each other out.

[Pilot report · PDF](docs/Crossed-arithmetic-pilot.pdf) · [Full results](docs/CROSSED.md) · [Review of earlier cases](docs/SCREEN.md) · [Protocol](benchmark/PROTOCOL.md) · [Recompute results](docs/REPRODUCE.md#crossed-arithmetic-pilot)

## Initial findings

In this experiment with Granite 3.1 1B-A400M Instruct, **changing expert selection reduced repeated errors, but we found no accuracy gain**. Of 420 GSM8K questions, 343 produced three valid but incorrect answers under the routing intervention.

| Paired comparison | Questions | Routed synthesis | Comparator | Difference | Exact p |
|---|---:|---:|---:|---:|---:|
| Notes vs a fresh attempt, all three wrong | 343 | 6 | 10 | −1.17 pp | .4545 |
| Routed vs ordinary notes, all questions | 420 | 31 | 33 | −0.48 pp | .8506 |

Counts are correct final answers. The first comparison had only 16 discordant pairs. The six recoveries do not establish that several sources were necessary. In five cases, the correct number was already visible somewhere in the notes. These findings are specific to one model, task and decoding setup.

## Verify the numbers

Python 3.10 or later is sufficient. No GPU, downloads, credentials or extra packages are needed.

```sh
python3 verify.py
python3 -m unittest discover -s tests -v
```

The [question-level outcomes](results/phase1.csv) contain no prompts or answers. The check recomputes paired tables and exact McNemar tests, then checks them against an [independent re-scoring of the same observations](research/fase2/results/audit.json).

## Research map

| Study | Status | Materials |
|---|---|---|
| 1 · Expert routing and synthesis | Completed | [Protocol](research/protocol.md), [sample decision](research/besluit.md), [test results](docs/test.md), [source removals](docs/ablatie.md) |
| 2A · Complementary intermediate results | Paused before scoring | [Locked protocol](research/fase2/preregistratie.md), [generator](research/fase2/study.py), [analysis](research/fase2/analysis2.py) |
| Separate arithmetic pilot | Completed | [Results](docs/CROSSED.md), [code](benchmark), [question-level outcomes](results/crossed.json) |
| 2B · Cross-model feasibility | Prepared only | [Router adapter](research/fase2/cloud/adapter.py), [CPU tests](research/fase2/test_cloud.py), [calibration](research/fase2/cloud/calibrate.py) |

The [literature review](docs/bronnen.md) places the study alongside expert sampling, candidate-free controls and trace synthesis. The [editable manuscript](research/fase2/manuscript/draft.md) is a working draft. No paper has been submitted through this repository.

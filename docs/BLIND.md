# When three wrong answers contain the right parts

> A matched test of expert routing and answer recombination without reliability cues

A language model can give a correct answer after reading three wrong ones. How often do the wrong attempts supply the missing information? We varied the experts activated inside one frozen model and separated three events. The right parts must occur somewhere, the model must recover the answer, and that recovery should depend on both sources.

### Main result

On 384 new problems, Granite solved 27 with routed proposals and 19 when those proposals were hidden. The paired difference was +2.08 percentage points (conservative 95% interval −2.90 to +7.01, exact p = .229). The interval excludes the prespecified ten-point gain for this task distribution under the sampling assumptions. Ordinary proposals yielded 23. Component voting on the routed proposals also yielded 27.

<!-- STRATA -->

### What happened after three wrong answers?

On 330 such problems, showing the proposals yielded six correct answers and hiding them yielded ten. Only 30 of the 330 contained both correct parts in their proper columns. Three of these 30 were solved. All three failed when the order was reversed. On two of the three, deleting either relevant source had looked decisive in the original order.

The positive overall difference therefore came from tasks where a correct whole proposal was already available. These data provide no reliable improvement from routing and no order-stable example of the proposed mechanism in the primary model. Small effects and different behavior in more capable models remain possible.

---

## How the experiment could fail

### The problem remains visible

We generated 128 problems in each of three domains. Each asks for two independent digits between one and nine. Logic asks for the unique intersection of two lists per digit. Scheduling asks for the first available slot strictly above a cutoff. Records link each client to a desk and each desk to a room. Both digits must be right. The schema avoids ambiguity about when an answer ends. It does not expose a reasoning trace.

A three-attempt set appears as two aligned columns of unverified guesses in a seeded order. There is no hint about which digit to trust. Because the reader can solve the original problem, a correct answer alone cannot establish that it used the guesses. A separate program solved all 1,152 rendered task views and 768 one-part edits by checking their printed constraints.

### Four calls per policy

Granite 3.1 MoE 1B-A400M Instruct generated three proposals, then read the question again. The first proposal was shared across policies. In the next two, at the positions predicting each digit, we retained the five strongest local experts and sampled three of the other 27 without replacement using Gumbel noise. We normalized the original router scores over the eight active experts. All 24 layers were eligible. The final readout always used ordinary routing.

| Policy | Input tokens | Output positions | Active seconds | Correct |
|---|---|---|---|---|
| Routed guesses shown | 157,568 | 18,432 | 349.9 | 27 |
| Same guesses hidden | 157,568 | 18,432 | 349.7 | 19 |
| Ordinary guesses | 157,568 | 18,432 | 345.7 | 23 |
| Earlier cue intervention | 157,568 | 18,432 | 349.5 | 20 |
| Prompt order variation | 157,568 | 18,432 | 345.8 | 29 |

Each policy is charged 1,536 calls, including the three proposals even when hidden. The mask replaces all six entries with zero. Each call supplies ten output positions and samples two digits at temperature .7 and top-p .95. The fourth draw uses the same seed across arms. Active seconds sum measured call times with shared calls charged to each policy. Diagnostic calls are outside the budget. Equal positions do not guarantee identical energy or floating-point work.

### The intervention reached the experts

The expert computation received a different set from its local top eight at 36,698 of 36,864 targeted layer positions (99.55%). Fixed continuations reproduced traces and logits. Changing routing changed logits. This establishes manipulation at the expert dispatch boundary. It does not establish that the experts implement distinct reasoning strategies.

---

## What the controls changed

The primary comparison counts 21 tasks won and 13 lost relative to a masked readout. Of the 27 routed successes, 21 came from sets containing a complete solution. Simply varying prompt order put a whole solution in 74 sets, against 54 with routing and 46 with ordinary proposals. These are upper bounds for selecting among the proposals, without access to the correct labels at inference.

| Comparator | Routed | Comparator correct | Wins | Losses | Difference, pp |
|---|---|---|---|---|---|
| Hidden, all 384 | 27 | 19 | 21 | 13 | +2.08 |
| Hidden, 330 all wrong | 6 | 10 | 6 | 10 | −1.21 |
| Ordinary proposals | 27 | 23 | 10 | 6 | +1.04 |
| Padded question only | 27 | 11 | 24 | 8 | +4.17 |
| Swapped columns | 27 | 23 | 20 | 16 | +1.04 |
| Component vote | 27 | 27 | 10 | 10 | 0.00 |
| Whole-pair selection | 27 | 27 | 6 | 6 | 0.00 |

### Why the comparator matters

The padded question alone yielded a larger apparent benefit (nominal p = .007). It changes instructions and layout. The primary control preserves both, replacing guesses with missing values. Ordinary proposals and routed proposals produced nearly the same number of split opportunities (27 and 30, 17 shared). Giving the reader the columns backwards yielded 20 correct. Exchanging their roles yielded 23.

The three-proposal vote takes the most frequent entry in each column, breaking ties in display order. Adding the padded fresh answer to the vote yielded 23. A four-call selector returns the proposal closest to the readout in the number of matching digits. Both rules use the same routed proposals as the model readout.

### Statistical scope

We used paired, two-sided exact McNemar tests. The two planned secondary tests, all-wrong versus hidden and routed versus ordinary, both give Holm-adjusted p = .909. Their differences have conservative 95% intervals of −5.32 to +2.95 and −2.54 to +4.58 points. The all-wrong comparison conditions on one policy’s proposals. Across 321 tasks where both policies failed on all proposals, the respective readouts solved six and four.

Intervals combine two Bonferroni-adjusted exact bounds on discordant proportions. They need not invert the exact test. Precision treats generated tasks as exchangeable draws. The three fixed templates, restricted vocabulary and one set of sampling seeds limit generalization. The study was powered for a ten-point difference against zero, not for rare recoveries.

---

## The three apparent recoveries

> Two cases would have passed a deletion-only test. None survived a change in source order or correctly tracked both changes to the task.

Each pair below lists A first. For example, 29 means A equals two and B equals nine. Displayed proposals represent the aligned columns the model saw. The last three columns report its answer when each displayed source was individually replaced by missing values.

| Task | Proposals | Gold | Reversed | Drop 1 | Drop 2 | Drop 3 |
|---|---|---|---|---|---|---|
| Records 057 | 12, 24, 49 | 29 | 49 | 29 | 49 | 24 |
| Slots 054 | 25, 53, 73 | 75 | 73 | 53 | 75 | 75 |
| Slots 076 | 48, 87, 78 | 47 | 78 | 76 | 48 | 47 |

### A closer look at records 057

A used desk L in room 2. B used desk Q in room 9. The second proposal had A right and the third had B right. Removing the first left the answer intact. Removing either of the other two broke it. Yet reversing all three yielded 49. Changing A’s desk made 49 correct and the model returned 12. Changing B’s desk made 22 correct and the model returned 29. Those edited questions kept the original proposals visible.

On slots 076, removing the irrelevant third proposal also preserved the answer while both donor deletions destroyed it. The model still returned 47 after the correct answer changed to 67 or 48. On slots 054, one donor could be removed without loss and the answer survived exchanging the columns.

### How many would a random reader get?

After reviewing Granite, we computed a descriptive baseline. Draw one displayed entry independently from each column, allowing both to come from the same source. The success probability for one set is the product of its two correct-entry frequencies. Across 30 split opportunities the expected count is 40/9, or 4.44. The central 95% range from exact convolution is one to eight. Granite’s three are inside that range. Across all 384 the random mean is 24.89, against 27 observed.

A stricter criterion required order stability, loss on deleting each unique donor, tolerance of distractor deletion, correct task edits and failure of three controls. Zero of 30 opportunities passed. The one-sided 95% binomial upper limit is 9.50% per opportunity or 0.78% per assigned task under exchangeability. The small conditional sample still permits occasional successes. Order sensitivity could obscure genuine use of evidence in one presentation.

---

## The reader and the proposals

We gave two additional models the same routed and ordinary Granite proposals. We also let each generate its own. Each comparison against hidden proposals charges three matched generation calls. When proposals come from Granite and the reader is another model, the pipeline uses two checkpoints. Such comparisons test transfer. The single-model question is addressed by each model reading its own outputs.

| Reader and source | Hidden | Shown | Vote | Full answer present | Split | Recovered |
|---|---|---|---|---|---|---|
| Granite, own routed | 19 | 27 | 27 | 54 | 30 | 3 |
| Qwen, Granite routed | 46 | 20 | 27 | 54 | 30 | 0 |
| Qwen, own ordinary | 46 | 69 | 83 | 110 | 3 | 0 |
| MiniMind, Granite routed | 14 | 12 | 27 | 54 | 30 | 1 |
| MiniMind, own routed | 14 | 9 | 9 | 20 | 14 | 3 |

Each row covers the same 384 tasks. Recovered counts exact solutions among split cases only. None of the listed split recoveries remained correct in both orders. The hidden readout for each reader is reused. Source generation costs vary across checkpoints.

### All 69 Qwen successes had a complete proposal

Qwen2.5-0.5B-Instruct solved 69 tasks with its own proposals and 46 with the guesses masked (34 wins, 11 losses). All 69 successes came from the 110 pools with an entire correct answer. On its other 274 pools the readout solved zero, against four masked. Voting by column solved 83 overall, using just the three proposal calls. Compared with voting, the model readout won five tasks and lost 19.

The net gain of 23 was concentrated in document lookup. That domain went from 30 to 56, while logic went from 12 to ten and scheduling from four to three. Reading Granite’s routed proposals instead reduced the total from 46 to 20 (seven wins, 33 losses). With ordinary Granite proposals Qwen scored 21. Proposal availability and content changed together, so these results cannot isolate an effect of model identity.

### A second MoE failed calibration

MiniMind2-MoE kept its strongest local expert, sampled the other of two routed experts and retained one shared expert. Membership changed at 5,931 of 12,288 targeted layer positions. Its own ordinary proposals yielded six correct, compared with nine after routing. But MiniMind copied only two of 24 unrelated pairs, far below the required 18. Qwen copied all 24. MiniMind contributes a technical routing check only. This small custom CPU implementation also lacks independent full-checkpoint parity verification.

---

## Can these readers follow a source instruction?

A negative result on a complex task means less if the model struggles with a simpler version. We added a short exploratory diagnostic after examining Granite and MiniMind and before inspecting the Qwen summary. The 24 inputs are unrelated to the 384 test items. They remove the underlying task entirely. For Qwen and MiniMind, direct copying replays the original calibration.

| Model | Direct copy | Repeated | Indexed | Switched | Both instructions |
|---|---|---|---|---|---|
| Granite | 24 | 3 | 7 | 5 | 2 |
| Qwen | 24 | 24 | 1 | 0 | 0 |
| MiniMind | 2 | 4 | 2 | 1 | 0 |

Direct copy gives the target pair explicitly. Repeated presents each requested number three times in its own row. Indexed shows three different digits per row and specifies one position in A and a different position in B. Switched exchanges the requested positions and keeps the entries fixed. Neither requested pair is a complete candidate. The last column requires solving both versions for the same entries.

### One positive example, with explicit instructions

For A containing 2, 8, 7 and B containing 5, 2, 9, we asked for the third A and the first B. Granite returned 75. Asked instead for the first A and the third B, it returned 29. Both were correct. Only two of 24 Granite cases passed this test. Correctly following two instructions is suggestive, but two cases give a weak basis for generalization.

On repeated rows, Granite gave the first requested digit twice in all 24 cases. This happened to be correct for three equal-digit pairs. In the main study only 34 of its 384 routed readouts had equal digits. Qwen copied repeated rows perfectly and still struggled with ordinals. Interpretation therefore depends on the wording and response format. Failure to select a specified entry can mask any benefit of generating more varied guesses.

### What one ordinary attempt costs

Single unpadded calls on the original task produced 26, 22 and 22 correct answers for Granite across the three ordinary seeds. Qwen scored 71, 78 and 78. The first call alone was close to Granite’s 27 and exceeded Qwen’s 69 with its own proposals. Seeds, prompt length and computation differ from the fourth call. This exploratory comparison cannot identify the cause of the gap. It gives no practical case for additional inference here.

An informative next study would first verify reliable selection of specified components on separate development tasks, then freeze the interface, sample fresh problems with verifiable intermediate steps and repeat the all-wrong comparison. A useful reader should also beat a simple vote and an ordinary solve.

---
## What this study adds

[Expert-Sample](https://arxiv.org/abs/2602.02443) already varies low-confidence expert choices to improve candidate coverage. [Risa](https://arxiv.org/abs/2608.22191) uses routing to steer software agents and select patches. [Beyond Consensus](https://arxiv.org/html/2605.29116v1) examines trace contributions under perturbation. We claim no priority for generating diverse paths, combining answers or changing router decisions.

[Farmanfarmaian](https://arxiv.org/html/2608.18379v2) provides the closest comparison. Constructed wrong candidates gave 76.7% accuracy in an additive test against zero for fresh solving. With four actual wrong candidates on competition mathematics, aggregation averaged 15.5% and fresh solving 27.7%. Those experiments motivate our distinction between a recovery and a net benefit. Here the intervention takes place inside the proposing model. We can count exactly when each required coordinate is available and challenge every such routed case, including failed readouts.

### Why test this without a hint?

In our [earlier study](EXPERIMENTS.md), each wrong source had one reliable value. The instruction said which kind of calculation to trust. Six of 96 cases passed the two-order deletion test under routing, against seven with ordinary proposals. A rule using the hint solved all 96. We removed that cue in the present study. Other task changes preclude attributing the difference to the cue alone.

We also [rechecked 630 existing GSM8K questions](../natural/README.md) across pilot, development and test splits. Of 17 correct syntheses after three errors in ordinary or routed conditions, 15 already had the numerical answer somewhere in the notes. Neither remaining case showed even a weak pattern of two separate new numbers. In six routed test successes a single-source control succeeded at least once across two prompt regimes. This retrospective screen can miss equivalent computations and does not establish copying. The original private generations are required to repeat it.

### Limits and reproducibility

Two independent coordinates are a narrow test of recombination. A two-digit output gives no direct access to an intermediate derivation. Masking a source also changes the visible text. The same 384 items across readers cannot count as three independent datasets. A stronger general claim would require capable models, independently sampled task families, verified intermediate steps and fresh external replication.

The [primary protocol](../blind/PROTOCOL.md), [reader protocol](../blind/TRANSFER.md), [full results](BLIND-TABLES.md), [literature notes](BLIND-LITERATURE.md) and [reproduction guide](REPRODUCE-BLIND.md) accompany this paper. A missing import interrupted validation of item one. We fixed it and restarted with unchanged assignments. The locks are public commits, without external registration. The second scoring implementation shares the model outputs. This working paper has not undergone peer review.

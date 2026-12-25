# The first two digits were often the start of an equation

On 25 December 2026, two independently written scoring programs agreed on all 1,056 development records. Development passed the progression rule in [DEV.md](../sprint/DEV.md). The measured effect is strongly dependent on the response boundary. Use the existing main lock without modification and explicitly test whether this finding persists.

Granite received 24 families with three neutral wordings, two orders for each of four value pairs, a distractor check and two omissions. Each frame used 264 calls, 15,392 prompt tokens and 4,488 constrained output positions. Six digits were sampled per output.

| Frame | Correct at two digits | Correct after continuation | Strict families at two digits | All eight complete presentations after continuation |
|---|---:|---:|---:|---:|
| Equation | 192/192 | 192/192 | 24/24 | 24/24 |
| Fields | 34/192 | 192/192 | 0/24 | 24/24 |
| Word plus | 192/192 | 192/192 | 24/24 | 24/24 |
| Bar | 189/192 | 190/192 | 21/24 | 22/24 |

For each wording the equation won all eight strict pairs at the original boundary. Every one of the 158 apparent field errors was a correct operand followed by the other operand and the correct result. For example, on family 0, cell 00, the field read `27` at cutoff and `27 + 69 = 96` after continuation. The explicit expression delivered the total at output position 17. These later field totals ended at position 25, excluding the line break. Letting both continue changes realized token use. The fields took 75.93 active seconds through the boundary and 113.19 including continuation. For equations the values were 78.24 and 83.11.

The strict full-line score including missing-input trials was 12/24 for equations and 23/24 for fields. The difference arose from unparsable responses when values were removed. The complete-operand arithmetic was perfect in both formats. A forced two-digit field followed by a greedy suffix is a controlled probe. It does not show what an entirely free decoder would do. There is also no unique advantage for the plus sign in this development set.

**Added sensitivity analysis before the main run.** Beyond the locked parser, run `python3 -m sprint.boundary main` to validate both operands and the arithmetic of each explicit completed line. Count exact complete answers by final content position and report invalid omission lines separately. The position curve uses eventual line termination as evidence of completion and must not be interpreted as an online stopping rule. This diagnostic was motivated by development. It changes no primary outcome.

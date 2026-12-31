# Size a capacitively loaded amplifier

Use the **L3 summary** and this nominal baseline. Return one proposal per round for at most two rounds. Explain the expected physical trade-offs and one observation that would change your decision. No simulation or corner data beyond the reviewed feedback is available to the recipient.

| Control | Scale range | Binding |
|---|---|---|
| `input_width` | 0.80–1.40 | Same total-width multiplier for both input devices |
| `tail_current` | 0.80–1.20 | Shared current |
| `compensation` | 0.70–1.50 | Effective compensation capacitor |

All values are multiples of 0.05 relative to the **original** 1.00 baseline. Hold everything else fixed. Return all three scales in each proposal, not cumulative deltas.

| Hard requirement | Initial margin (rounded) |
|---|---:|
| Minimum low-frequency gain | −0.15 dB |
| Minimum first unity crossover | +12.46% |
| Minimum phase margin | −1.18° |
| Maximum quiescent supply power | +2.16% |

Nonnegative margins pass. Percentages use the positive limit as denominator. Seek feasible proposals first, then trade off supply power and an area proxy based on total transistor gate area. The owner will check unrounded nominal results locally. An unknown measurement is not a pass.

# Propose two sizing changes for a differential amplifier

Return two candidate settings. Explain which physical effects you expect, which constraints might regress, and what local measurement would distinguish the alternatives. Do not assume that a predicted improvement has been simulated.

## Controls

All scales are relative to the same baseline of 1.00, in increments of 0.05. Keep everything else fixed.

| Role | Allowed scale | Binding |
|---|---:|---|
| Input pair total width | 0.80–1.40 | Apply the same factor to both devices |
| Tail bias current | 0.80–1.20 | One shared current |
| Compensation capacitance | 0.70–1.50 | One effective capacitance |

## Baseline and decision

This synthetic case represents a nominal unity-feedback test at fixed capacitive load. Nonnegative margins pass. Percentages are relative to the corresponding positive limit.

| Constraint | Signed baseline margin |
|---|---:|
| Minimum DC loop gain | −4 dB |
| Minimum unity loop crossover | +12% |
| Minimum phase margin | −6° |
| Maximum quiescent power | +10% |

Meet all four constraints first. Among feasible designs, compare quiescent power and active area without collapsing them to a single score. Only the nominal case is available. The circuit owner will check legal sizes and rerun the original testbench before accepting a change.

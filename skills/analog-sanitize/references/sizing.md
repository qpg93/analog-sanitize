# Circuit-aware sizing

## Choose the task

For real design assistance, keep a private binding from each allowed semantic control to the actual device group and legal parameter updates. For a benchmark, use a separately specified optimization problem and withhold the reference solution. An independently generated design is not a source of production sizes.

## Give the designer useful controls

- Use engineering names such as `input_pair.width_scale`, `bias.current_scale` or `compensation.cap_scale`, not an unlabeled vector. At L4 prefer functional names such as `input_drive` if a physical role would disclose the architecture. If no useful role can be shared, pause rather than turn the task into blind search.
- State the baseline, range, resolution, linked variables, fixed quantities and budget. For example, a width multiplier of 1.10 applies once to **both** members of a matched pair, relative to the original baseline, not the last proposal. Differentiate total width from finger width, multiplicity and length.
- Include approved operating-point clues such as low headroom, inversion regime or a coarse `gm/Id` band. Distinguish observed sensitivities from engineering hypotheses. Never assume more width guarantees more bandwidth or that a larger compensation capacitor always improves stability.

## Define the decision

Separate hard constraints from competing objectives and state the operating envelope. Use physical units where approved. Otherwise use signed margins with nonnegative meaning feasible:

- Lower bound: `measured - target`. Upper bound: `target - measured`.
- For percentages divide by a declared positive reference and multiply by 100. Use dB differences for logarithmic gain and degrees for phase margin. Avoid percentages against zero or an undisclosed sign convention.
- For each required corner set, report the minimum margin per constraint only when all required measurements succeeded. Unknown or failed runs are not passes. Use baseline-relative indices for power or area objectives, and specify priorities or ask for non-dominated options.

Request changes, expected physical effects, competing risks and discriminating local checks. For a blind evaluation omit any diagnosis or proposed move that the solver must infer.

## Round-trip protocol

1. Freeze the baseline and the approved roles. For each control keep a private unit, target group, baseline value, min/max and step. Share only permitted scale information. Reject conflicting targets. Record the total evaluation budget.
2. Ask for a complete setting per round, expected physics, a competing effect and a local check. Example: after a width scale of 1.10, a second proposal of 1.15 means 1.15 times the **original** width. It is not another 15% increase.
3. Validate the update, run only authorized tests and compute signed margins from unrounded results. Report missing evidence rather than ranking failed runs. Compare only feasible options under the same conditions. A point dominates another if it is no worse on every objective and better on at least one. Keep alternatives when power and area trade off; label any area proxy.
4. Recheck new observations against all earlier disclosures. Share only approved feedback, not the local binding or simulator output. Stop at the agreed budget or if the next useful observation cannot be shared. Keep a failed or inconclusive search distinct from a proof of infeasibility.

## Keep verification internal

Check each proposal against allowed controls and ranges before applying it to a private working copy. Enforce matching, legal grids, finger counts and bias dependencies. Reject impossible combinations rather than silently clipping them. Only an authorized local run on the original design and agreed tests can establish feasibility. Recheck all required conditions before accepting changes. Share only reviewed, budgeted feedback, never raw logs. A macro model fitted at one point does not preserve sizing sensitivities.

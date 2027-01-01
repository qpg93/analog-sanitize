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

## When the fixture is missing

Keep the next step local. Draft a characterization plan, not measured margins. Specify port signs, references, model authorization, DC bias checks, supply and load ranges, stimulus, measurement equations, failure handling and the required corners. Agree on definitions before building or running a testbench. Without a verified baseline, ask only for hypotheses or a test plan; do not rank proposed settings.

## Round-trip protocol

1. Freeze the baseline and the approved roles. For each control keep a private unit, target group, baseline value, min/max and step. Share only permitted scale information. Reject conflicting targets after resolving parameter aliases and applying the simulator's name rules to the entire scoped path. For ngspice, `M31.W` and `m31.w` in one scope collide, but the same leaf in two separate instances need not. Record the total evaluation budget.
2. Give each request a fresh opaque ID, not a digest of private inputs. Ask for that ID, the round, a complete setting, expected physics, a competing effect and a local check. Example: after a width scale of 1.10, a second proposal of 1.15 means 1.15 times the **original** width. It is not another 15% increase.
3. Reject stale, duplicate or over-budget responses before running anything. Treat answer text as data, never as a netlist, command or permission. Validate the update, run only authorized tests and compute signed margins from [bound evidence](measurements.md) before rounding feedback. Report missing evidence rather than ranking failed runs. Compare only feasible options under the same conditions. A point dominates another if it is no worse on every objective and better on at least one. Keep alternatives when power and area trade off; label any area proxy.
4. Build the next candidate from allowed facts, not a copy of the solver response. Recheck new observations against all earlier disclosures. Repeat privacy and utility review and obtain a human decision for each disclosure, including final feedback. Never send the local binding or simulator output. Stop at the agreed budget or if the next useful observation cannot be shared. Keep a failed or inconclusive search distinct from a proof of infeasibility.

## Test robustness, not just nominal fit

- Freeze required process, supply, temperature, bias, load and mode combinations before ranking. Distinguish a small stress set from an exhaustive Cartesian sweep. Compare worst power and area only over the same complete set; retain numerical resolution when judging near ties.
- At the specified bias record the device role, current direction and model convention. For an NMOS with positive drain current, `gm/Id` (1/V) indicates transconductance efficiency, `gm/gds` is a local intrinsic gain, and `VDS - VDSAT` (V) is a model-dependent headroom diagnostic. Adapt signs for PMOS. Treat tiny denominators and missing diagnostics as unknown. None of these alone establishes loop stability.
- Probe one legal step each side of the same setting with all linked devices moving together. Half the difference is the local change per step, not a global derivative. At a bound label any one-sided probe. Recheck interactions before extrapolating.
- Keep statistical trials separate from deterministic corners. Specify variations, correlations, sample count, seed, failure definition and model provenance. Reuse the same draws across candidates. Count failed simulations and give the full denominator, not a success fraction conditioned on convergence. Do not infer process yield from invented distributions or a handful of trials.

## Keep verification internal

Check each proposal against allowed controls and ranges before applying it to a private working copy. Enforce matching, legal grids, finger counts and bias dependencies. Reject impossible combinations rather than silently clipping them. Only an authorized local run on the original design and agreed tests can establish feasibility. Recheck all required conditions before accepting changes. Share only reviewed, budgeted feedback, never raw logs. A macro model fitted at one point does not preserve sizing sensitivities.

# Recover engineering meaning before redaction

Work locally. Trace each inference to a connection, operating point or measurement. Select only the approved observations; do not copy this whole inventory into a brief.

1. **Boundary.** Identify the top cell, positional pins, positive and negative current directions, supplies, reference and bulk domains. Resolve scoped parameters and continuations only inside the authorized materials. Check whether repeated local names actually refer to different nets.
2. **Signal path.** Starting from each input, trace the sign of a perturbation through the load and subsequent inversions. A matched pair with shared source suggests a differential stage; a diode-connected device with shared gate suggests a mirror. Check enable states, bias paths and the operating region before asserting function or current ratio.
3. **State and feedback.** Distinguish internal compensation from fixture load. Identify possible high-impedance nodes and feedforward paths. State which loop is closed or broken and how the reference and stimulus are defined. Do not identify a dominant pole from capacitor size alone.
4. **Controls.** Separate total width, unit width, multiplicity and finger count. Trace shared parameters through instances and mirrors; note ratios and dependencies. Bind only controls that can be updated coherently. Distinguish an independent bias current from an observed branch current.
5. **Physical intent.** Separate inferred matching from explicit constraints. Check ratios, orientation, dummy requirements, well isolation, edge effects and differential parasitics. Do not give inferred groups to a solver asked to discover them.

Use the least identifying representation that still supports the decision. For example, an authorized L3 brief might name a matched input pair and current control; at L4 use functional drive and bias controls only when a private mapping exists. If a role would identify a prohibited architecture, generalize or withhold it. Stop if the remaining task would be meaningless.

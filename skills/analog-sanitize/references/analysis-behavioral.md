# Circuit analysis and behavioral abstraction

## Read the interface first

Identify the DUT boundary, pin order, port directions, references, supply domains, bias inputs, polarity and loading. Check the dialect's terminal conventions, bulk connections, parameter scope, globals and subcircuit calls. If a missing model or ambiguous pin changes the conclusion, ask instead of guessing. Do not infer measured performance from CDL connectivity.

For L1/L2, use consistent aliases across definitions and uses. Preserve port order, local net scope, shared globals, primitive type prefixes, device multiplicities where permitted, and parameter relationships. Check references after renaming. Reserve disjoint alias namespaces for nodes, models, devices and parameters under the target dialect's case rules: `N1` as a model and `n1` as a node can break MOS terminal parsing. Check diagnostics and required measurements, not just a simulator's exit code. Call a fragment **illustrative** unless its dependencies and behavior have actually been tested. For L3/L4, describe only permitted relationships or terminal behavior; do not attach a flattened copy.

## Select an output

- **Analysis:** specify the question and what the evidence supports. For example, the topology may support reasoning about compliance but cannot establish an exact compliance voltage without device data. Do not annotate the answer into an evaluation input.
- **Behavioral:** give a port contract or a clearly marked comment-only description (`*` in SPICE, `//` in Spectre syntax). Include allowed supply, bias, stimulus, load, temperature, frequency and amplitude ranges. Define current direction, gain reference and units. Describe saturation, slew, noise or startup only if supported. Do not use an empty subcircuit as a functional replacement.

Distinguish **specified** targets, **observed** measurements under named conditions, **inferred** hypotheses and **unknown** behavior. A signed small-signal gain at one bias says nothing by itself about large-signal operation.

## When simulation is relevant

With an existing testbench, identify what belongs to the DUT versus its fixture. Keep external loads out of the extracted device model. Without a testbench, request the essential bias, loading and measurement definitions before proposing a local characterization plan. Do not run a simulator without authorization.

For an executable model request, define tolerances and independent validation points. Compare the candidate with the original under the same stimuli, including held-out loads or bias points. Report coverage and failures. If no comparison exists, label a proposed model unvalidated, not equivalent.

For a local fit, separate the port contract, calibration responses and held-out responses. Freeze coefficients and tolerances before validation. Compare signed DC behavior, AC magnitude and unwrapped phase on a shared grid, and transient errors after time alignment that preserves actual delay. Name the backend and version for each run. Missing samples, nonfinite results and unsupported constructs are not evidence of agreement. Check each implementation against the source, not just against another translation. Review fitted constants, validity ranges and response tables for disclosure risk before considering release.

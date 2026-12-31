# One synthetic OTA, four disclosure boundaries

This is a worked example, not an automatic conversion. Everything is invented, including names and model parameters. The complete example is public for learning; in actual use keep sources and reviewer files on the trusted side. **Never send the whole tree.**

Start with the [hierarchical source](source/circuit.sp), [fixture](source/testbench.sp), [measurement definitions](source/specifications.md) and [nominal observations](source/characterization.json). They use elementary MOS models rather than a PDK.

| View | What changes | Candidate to review |
|---|---|---|
| [L1](levels/L1.sp) | Rename cells, ports, models, scoped nets and parameters; keep permitted values. | Authorized connectivity review only. Both the actual graph and numerical model survive. |
| [L2](levels/L2.sp) | Replace technology and absolute values with generic classes and unbound symbols. | Send this view with the [analysis question](tasks/analysis.md). It is not a runnable deck. |
| [L3](levels/L3.md) | Describe selected stage relationships and coupled controls. | Send this view with the [sizing task](tasks/sizing.md). Retain the mapping locally. |
| [L4](levels/L4.md) | Describe only terminal semantics and coarse observations. | Send this view with the [behavioral task](tasks/behavioral.md). It is not a simulation model. |

For a different L4 objective, send the [independent placement task](tasks/layout.md) **alone**. It has a new circuit, not a transformed copy of the original graph. Do not combine levels or include the [owner review](review/disclosure-review.md) or [mapping notes](review/retained-semantics.md).

## Two sizing rounds

This example uses hand-selected [proposals](review/proposals.json), not model predictions. Keep the [bindings](review/controls.json) local. All multipliers apply to the initial design. The nearby [short sizing example](../sizing/input.md) is a different, fictional exercise with different specifications.

1. The initial point lacks gain and phase margin. Try a wider matched pair, slightly less current and a small compensation increase. Lower current may improve output resistance but cost bandwidth. **Reviewed feedback:** gain now passes, phase margin is still about one degree short, and crossover has about 10% headroom.
2. Trade more of that headroom for phase margin with a larger compensation scale. Reduce current and widen the pair further. **Reviewed feedback:** the second point passes all four nominal limits with little crossover headroom. Power fell while gate area rose relative to the baseline. This is not a PVT result, a global optimum or an area estimate for a full chip.

Run `python3 tools/replay_ota.py` from the repository root to replay the stored observations. The script reports **owner-side** bindings and metrics, not a handoff. To repeat the measurements on a trusted host, first inspect the example deck and then explicitly run `python3 tools/replay_ota.py --simulate`. This invokes `ngspice` on the bundled teaching fixture only, compares the original and L1 measurements, and checks the stored numbers. Tested with ngspice 44.2. No solver is run during an ordinary Skill invocation.

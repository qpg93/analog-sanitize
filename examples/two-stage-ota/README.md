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

To try one proposal at a time, follow the [owner-side exchange](../../docs/OTA-EXCHANGE.md). It produces a fresh request ID for each decision and keeps feedback separate from review records and raw measurements. Use the live mode for a legal setting that has no recorded evidence.

## Stress the nominal result

After inspecting the [lab](../../tools/robust_ota.py), run from the root with ngspice:

```sh
python3 -m tools.robust_ota --simulate --envelope loads --seed 17 --samples 8
python3 -m tools.robust_ota --simulate --envelope corners --seed 17 --samples 8
```

This separate exercise applies the same numeric limits beyond their nominal scope. It adds [three exploratory settings](review/load-probes.json) to the recorded rounds. The load sweep uses 1.8, 2.0 and 2.2 pF. The larger set adds two combined stresses: 90% of both KP values, 1.71 V, 85 °C, 2.2 pF; and 110%, 1.89 V, −20 °C, 1.8 pF. These are invented perturbations of level-1 models, not a process qualification.

On ngspice 47, round two has 57.08°, 55.59° and **54.18°** of phase margin as load rises. The last falls short by 0.82°. The slow/hot stress also loses 17.22% of required crossover. At nominal bias the input NMOS has `gm/Id` 10.37/V, `gm/gds` 269, `VDSAT` 0.193 V and 0.699 V of drain headroom. Centered one-step probes suggest extra compensation buys 0.70° but costs 0.77 MHz. It cannot be assumed to repair both failures.

The load-only front retains `narrow` and `lower_bias`: their gate areas are 159.2 and 160 µm², with worst power 239.9834 and 239.9823 µW. That power difference is too small to justify choosing a winner in practice. `higher_bias` is dominated. No sampled point clears the larger stress set; an empty front is not proof of infeasibility. The area proxy omits compensation capacitance and routing.

Each point also sees the same independent normal draws of load (2 ± 0.05 pF), rail (1.8 ± 0.015 V) and common KP multiplier (1 ± 0.025), at 27 °C; ± denotes one standard deviation. Round two passes 5 of 8 draws here. This is not mismatch or yield evidence. Trial misses do not redefine corner feasibility. A simulation failure stays in the requested count, disqualifies ranking and sets a nonzero exit status. A completed experiment with no feasible point exits zero.

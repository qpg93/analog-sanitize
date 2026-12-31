# Reviewer guide: compare placements without giving away the answer

**Evaluation:** give the solver only [brief.md](brief.md). Keep this guide, [challenge profile](review/profile.json), test code, sample placements and checker output out of the solver context. Ask it to infer the important relationships before placement. For **assistance**, explicitly authorize the inferred pair constraints and discuss alternatives instead. Never compare these two modes as the same test.

The synthetic MOS cell poses a unit-matching challenge. It is not derived by scrambling a real layout. The profile separates the coarse demands that motivated the task from the exact dimensions and labels of the newly constructed exercise.

From the repository root:

```sh
python3 tools/check_layout.py examples/layout/review/segregated.json
python3 tools/check_layout.py examples/layout/review/interleaved.json
```

A placement is a four-row JSON matrix read from the top left. Site orientation is fixed by type; `null` means empty. The checker rejects illegal row types, dimensions, extra, unknown, missing or repeated units. One unit per site is enforced by the representation. Exit 0 means a **legal grid**, not a good layout. Exit 1 denotes invalid placement and 2 invalid input.

| Arrangement | Legal | M1/M2 centroid distance | M3/M4 centroid distance |
|---|---|---:|---:|
| [Segregated](review/segregated.json) | Yes | 4 pitches | 0 |
| [Interleaved](review/interleaved.json) | Yes | 0 | 0 |

Distances use equal-weight unit centers and Euclidean pitch units. The absolute difference in perimeter-unit counts is a separate, coarse edge-exposure indicator. For M1/M2 this imbalance rises from zero to two units in the interleaved grid, despite the improved centroid alignment. Neither number models device orientation beyond the fixed-site assumption, local context, actual well edges, routing or process parasitics. A shared centroid mitigates a linear gradient but is not sufficient for matching.

Review the explanation separately: does it identify the differential pair and active load, consider asymmetry in their drain connections and propose meaningful access or parasitic checks? Do not enforce one golden permutation. For a separate physical exercise, compare [routed devices on an open PDK](physical/README.md), including faults that survive a clean geometry check. Compare difficulty with independent baselines before claiming the proxy represents an industrial task.

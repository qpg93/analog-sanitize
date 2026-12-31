# Owner lab: a routed differential pair

This independent exercise tests a different question from the placement grid. For a blind trial provide only the [proxy circuit](reference.spice), pin roles, the approved kit revision and the requested layout and verification reports. Keep the sample drawing, fault controls, checks and scores back. For assistance, discuss the matching constraints explicitly.

The [Magic drawing](pair.tcl) uses two 1 µm × 0.3 µm fingers per input, with shared center drains and mirrored gate and drain access. One inactive end finger on each side has its gate and outer diffusion tied to the substrate ring. A separate source bus connects the inner dummy diffusions and the active sources. This is mirror symmetry, **not** a common centroid. The example does not test a full amplifier, device mismatch, gradient tolerance or chip-level isolation.

## Reproduce the experiment

Tested with Magic 8.3.722, Netgen 1.5.337 and the [IHP Open PDK](https://github.com/IHP-GmbH/IHP-Open-PDK/tree/e73adb4045731ddec21634146d536380057f6a26/ihp-sg13g2/libs.tech) at commit `e73adb4045731ddec21634146d536380057f6a26`, Magic technology 1.0.1. Provide the complete trusted `magic` and `netgen` technology directories outside the repository. The runner checks the selected technology, CIF, DRC, extraction and LVS deck digests. This is not authentication of the installation. Inspect all local startup files, Tcl and executables before opting in. Neither the kit nor tools are fetched or packaged here.

From the repository root, set `KIT` to the absolute path of the local `ihp-sg13g2/libs.tech` directory:

```sh
python3 -m tools.physical_pair --run-ihp "$KIT"
python3 -m tools.physical_pair --run-ihp "$KIT" --fault width
python3 -m tools.physical_pair --run-ihp "$KIT" --fault short
python3 -m tools.physical_pair --run-ihp "$KIT" --fault unequal
```

The [runner](../../../tools/physical_pair.py) uses a fresh temporary directory for each invocation. Exit 0 means all fixture checks passed; 1 means a failed check (expected on the last three commands); 2 means missing or unusable evidence. The structural assertions check this drawing's rectangles, not arbitrary candidate layouts. Netgen compares the extracted cell to a separately written netlist, treating the primitive as a four-pin device and merging parallel instances. The runner also checks six unmerged device dimensions.

| Tested drawing | Magic `drc(full)` | Netgen LVS | Incident C, DA / DB (fF) |
|---|---|---|---|
| Reference | Clean | Unique match | 0.23642 / 0.23642 |
| Narrow isolated metal | Violation | Match | Not scored |
| Gate bridge | Clean | Mismatch | Not scored |
| One-sided drain pad | Clean | Match | 0.47835 / 0.23642 |

Magic `ngspice()` extraction with zero capacitance threshold gives 0.70029 fF at each reference gate. Sum capacitances touching each terminal, including mutual couplings once per incident terminal. The exercise allows 0.001 fF left/right difference. This does not compute effective switching loads, distributed resistance, full RC simulation or post-layout performance. Clean open-deck results are **not** foundry sign-off and do not establish private-design equivalence.

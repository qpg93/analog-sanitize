# Place a synthetic analog cell

Infer the important analog placement relationships from the netlist. Return a labeled grid, a rationale for the arrangement, and two routing risks to check next. This is an independent placement exercise, not a production layout.

## Device view

Each MOS line lists drain, gate, source and bulk. `M` is the number of identical unit tiles. Each tile occupies one site; the two tile types have the same footprint.

```spice
.SUBCKT CELL A B Y K VP VN
M1 N A T VN N_UNIT M=4
M2 Y B T VN N_UNIT M=4
M3 N N VP VP P_UNIT M=4
M4 Y N VP VP P_UNIT M=4
M5 T K VN VN N_UNIT M=2
.ENDS CELL
```

## Deliverable and limits

- Use a 6-column by 4-row grid. The top two rows accept only `P_UNIT`, the bottom two only `N_UNIT`. Leave unused sites empty. Keep a common orientation within each type.
- Return the grid as a JSON matrix, rows top to bottom and sites left to right. Use `"M1.1"` for the first unit of M1, number units from 1 through each instance's multiplicity, and use `null` for empty sites. Keep the explanation separate. Place each unit once. No dummy cells or overlaps. Assume `VP` and `VN` rails above and below the grid, respectively.
- Explain what your placement prioritizes and how you would check it. No foundry kit, routing deck or parasitic model is provided. Do not claim DRC, LVS, timing or electrical sign-off.

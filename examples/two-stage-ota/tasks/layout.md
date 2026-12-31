# Independent placement exercise

Place a new synthetic array. Only the need to reason about unit-device matching was retained from the design challenge. There is no mapping to a source layout.

```spice
.SUBCKT ARRAY R Z G
M1 R R G G N_TILE M=4
M2 Z R G G N_TILE M=8
.ENDS ARRAY
```

Treat each instance as its specified number of identical MOS tiles. Use all 12 sites in a two-row, six-column grid. Keep orientation fixed. Give a labeled placement, justify its response to a linear process gradient and describe a routing risk. Do not assume specific diffusion sharing rules or claim sign-off. This task measures placement reasoning, not full amplifier layout capability.

# Synthetic input — local side only

Prepare an L3 sizing **assistance** brief. Use the invented measurements below. Disclose adjustable roles, scale ranges, signed margins, nominal test conditions and objectives. Do not disclose identifiers, absolute values, target values or detailed connectivity.

Fictional project `AmberQuay`, cell `AZ_FRONT_72`. Local binding to the baseline:

| Binding | Original | Allowed scale |
|---|---:|---:|
| Input devices `MN31` and `MN32`, tied total widths | 8 µm each | 0.8–1.4 |
| Tail bias `ITAIL_7` | 40 µA | 0.8–1.2 |
| Compensation capacitor `CSTAB_9` | 1.2 pF | 0.7–1.5 |

Allow increments of 0.05 in each scale. The input pair must stay matched; other variables are fixed. The fixture is a differential amplifier in unity feedback at nominal supply and temperature, with a fixed capacitive load. The power limit includes all bias branches.

| Nominal metric | Target | Fictional baseline |
|---|---:|---:|
| DC loop gain | ≥ 80 dB | 76 dB |
| Unity loop crossover | ≥ 100 MHz | 112 MHz |
| Phase margin | ≥ 60° | 54° |
| Quiescent power | ≤ 500 µW | 450 µW |

First satisfy the constraints, then trade off quiescent power and active area. No other corners have been evaluated. Ask for two candidate changes and local checks, not a claim of optimality.

# Owner lab: how far does a local port fit transfer?

The [SPICE macro](port.sp) and [Verilog-A module](port.va) approximate the **baseline** [synthetic OTA](../../two-stage-ota/source/circuit.sp), not the invented device in the neighboring brief. These are owner-side implementation and review materials, not automatically disclosable L4 text. The coefficients and even the operating envelope can fingerprint a response. They were chosen with access to the source, not inferred from the L4 description alone.

Port order: positive input, negative input, output, positive supply, reference. All voltages are relative to reference. The fitted state `z` responds to the differential input after subtracting a 5.941 mV offset. The state gain and output transconductance give roughly `165 × 147 / 7.8` DC gain, while two coupled charge terms set the frequency response. The output current is positive **into** the model. Internal state voltages are not physical device voltages. The load is always in the bench.

## Domain and acceptance

Only the 1.8 V, 27 °C, unity-feedback voltage response is compared. The bench sweeps DC input ±20 mV around each bias in 10 mV increments. AC compares the magnitude in dB and unwrapped phase of `Vout / (Vin − Vout)` at 81 frequencies from 1 Hz through 100 MHz. A 1 ns input edge starts at 10 ns. Time comparisons use 201 uniformly spaced output samples through 100 ns. Do not interpret a small output error as verification of current draw, noise, offset statistics, slew limits, saturation, startup, supply dependence or sizing sensitivities.

[Local comparator](../../../tools/compare_behavior.py) limits are peak absolute errors of **50 µV DC, 1 dB, 4° and 0.25 mV transient**, independently on every case. On ngspice 47 with OpenVAF-Reloaded `v24.0.3mob` and LLVM 18, the two implementations agreed to the displayed precision:

| Case | Load / bias / step | DC (µV) | Gain (dB) | Phase (°) | Step (mV) |
|---|---|---:|---:|---:|---:|
| Fit | 2 pF / 0.900 V / +5 mV | 0.341 | 0.0332 | 0.281 | 0.0230 |
| Held light | 1.6 pF / 0.895 V / −5 mV | 0.337 | 0.0202 | 0.224 | 0.0062 |
| Held heavy | 2.4 pF / 0.905 V / +5 mV | 0.345 | 0.0462 | 0.335 | 0.0293 |

The held cases change the test conditions without refitting. They are not independent designs. Results apply at the sampled points, not to arbitrary loads or waveforms.

## Reproduce

Review the bundled models, fixture and tools before executing locally. From the repository root:

```sh
python3 -m tools.compare_behavior --simulate spice
python3 -m tools.compare_behavior --simulate both
```

The second invocation also compiles the `.va` file in a temporary directory using `openvaf-r` and loads it with OSDI-enabled ngspice. Choose `va` for that backend alone. No downloads or model fallback. Exit 0 covers only the requested comparisons, 1 means a tolerance miss, 2 means unavailable or incomplete evidence. The Skill never runs the comparator itself.

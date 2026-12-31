# Specify a behavioral replacement

Propose a small-signal model and a validation plan for the following synthetic port contract. Identify the data still needed to predict the response to a different load. Return assumptions separately from the model.

```spice
* DESCRIPTION ONLY. No executable device or subcircuit is supplied.
* P1, P2: differential voltage input, positive and negative.
* P3: single-ended output. P4: supply. P5: reference.
* Positive input difference increases current delivered out of P3.
* Specified: nominal bias, input common mode at mid-supply.
* Specified: low-frequency gain 55-65 dB with the stated load.
* Specified: unity-gain frequency 8-12 MHz with the stated load.
* Load: external 2 pF from P3 to P5, not part of the device.
* Unknown: output resistance, large-signal limits, noise and PVT.
```

These are targets, not measured results. Define a held-out load test. Do not infer a unique internal architecture or claim that the replacement has been validated.

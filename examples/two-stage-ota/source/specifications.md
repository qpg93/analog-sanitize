# Owner's synthetic test definition

This teaching fixture uses invented level-1 MOS models, ideal current sinks, explicit capacitances and no foundry data. It is distinct from the fictional short sizing exercise in `examples/sizing/`. Do not attach this file to a handoff.

- Temperature 27 °C, supply 1.8 V, input common-mode stimulus 0.9 V, unity feedback and 2 pF external load. One nominal condition only.
- At the DC operating point report total rail power `-V(vp) * I(Vrail)` in microwatts. The load is not part of the DUT.
- For this fixture, infer differential gain from `V(y)/(V(stim)-V(y))` about the follower operating point. Sweep 1 Hz to 10 GHz at 100 points/decade. Report gain at 1 Hz, first falling 0 dB crossing and 180° plus unwrapped phase there. This estimator assumes negligible common-mode response. It is not general loop breaking or a stability guarantee.
- Hard nominal limits: gain ≥ 70 dB, crossover ≥ 20 MHz, phase margin ≥ 55°, power ≤ 260 µW. Check all limits before trading power against total MOS gate area. Gate area omits capacitor area, routing and spacing; it is not layout area.
- Only input-pair total widths, the tail sink and compensation capacitor may change. Keep their baseline bindings private. Do not extrapolate to PVT, noise, transient operation or silicon.

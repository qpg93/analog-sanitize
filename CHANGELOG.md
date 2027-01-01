# Changelog

## Unreleased

- **v0.16 prototype:** Add an [owner-side two-round OTA exchange](docs/OTA-EXCHANGE.md) with per-request proposals, repeated review checks, local recorded or live verification and a plan-only stop when the fixture is absent. No autonomous agent evaluation or transmission.
- **v0.13:** Add `evidence-1` bound measurement exports with per-run identity and precision checks, `history-2` fact registries for cumulative review and case-insensitive ngspice binding checks. Retain the legacy coverage-only CSV and literal-key history formats. See [migration](docs/CONTRACTS.md).
- **v0.12:** Freeze local formats and validate clean Git snapshots in CI. Build a deterministic, allowlisted Skill ZIP including the MIT notice. **Incompatible change:** unversioned plans, ledgers, bound reviews and limit files require [manual migration](docs/CONTRACTS.md).
- **v0.11 tooling:** Define an owner-only pilot protocol. Reconcile planned trials, review roles and evidence receipts without publishing private identifiers. No industrial pilot has been completed.
- **v0.10:** Add a paired, two-seed decision benchmark with opt-in local model execution, provenance checks and separate identifier and utility counts. Reject empty generations. Report 64 completed synthetic responses from two local models, including low accuracy and choice bias.
- **v0.9:** Add corresponding SPICE and Verilog-A port models and measure peak DC, AC and transient errors against the transistor example at fit and held-out conditions.
- **v0.8:** Verify a six-finger physical proxy with Magic and Netgen on the IHP SG13G2 Open PDK. Distinguish narrow metal, a gate short and asymmetric capacitive loading.
- **v0.7:** Stress the OTA under multiple loads and invented process, rail and temperature perturbations. Compare complete corner sets, operating-point clues, local sensitivities and seeded trials.
- **v0.6:** Reject stale handoff reviews and OTA evidence. Bind exact draft bytes and declared history to review records. Replay and CSV checks share limits and explicit positive domains.
- Check local measurement definitions, units and condition coverage without executing a simulator.
- Calibrate review decisions with 16 isolated synthetic cases and an offline evaluator. Keep expected labels out of the reviewer packets.
- Separate solver and reviewer materials for the placement task. Check grid legality independently of centroid distance and edge exposure.
- Add a synthetic two-stage OTA with a transistor-level fixture, four disclosure views, four tasks and a two-round sizing replay. The optional ngspice check compares original and renamed measurements.
- Add deny-by-default field plans, separate privacy and utility reviews, local JSON checks and synthetic sizing records.
- Check known engineering quantities across common SI and SPICE spellings, including Unicode formatting controls.
- Document the [roadmap](docs/ROADMAP.md) and the difference between implemented checks and planned validation.
- Test Skill packaging, references and example availability from the repository root.
- Establish English-only public content and an MIT license.

# Roadmap

The goal is to let an outside designer use analog engineering knowledge without receiving unnecessary implementation details. We judge a handoff on **both** privacy and usefulness. A brief that removes the design problem fails even if it discloses nothing.

These are planning milestones, not release announcements. A checked box means the linked work is in the repository. An unchecked box is not a supported capability. Track shipped changes in the [changelog](../CHANGELOG.md). Keep the installed [Skill](../skills/analog-sanitize/SKILL.md) independent of this document and of repository-only tooling.

## v0.1 · Define and demonstrate the boundary

- [x] Publish an English-only repository with a license, contributor instructions, root test discovery and portable Skill checks.
- [x] [Enforce field-level disclosure limits](../skills/analog-sanitize/references/disclosure.md) under L1–L4. Explicit exclusions override levels; unknown fields and incompatible tasks must not silently relax the policy.
- [x] Show one [synthetic transistor-level two-stage OTA](../examples/two-stage-ota/) from source and fixture through L1, L2, L3 and L4. Include analysis, behavioral, sizing and layout tasks, with reviewer material separate from handoffs.

**Acceptance:** a user can compare all four outputs for one source, identify what changed and why, and distinguish an illustrative fragment or independent proxy from a verified substitute. A missing Skill reference and a known prohibited value must fail regression checks.

## v0.2 · Make sizing proposals transferable

- [x] Define [engineering roles](../skills/analog-sanitize/references/sizing.md), baseline-relative controls, grids, matching groups, fixed variables, objective priorities and evidence provenance.
- [x] [Demonstrate two rounds](../tools/replay_ota.py) of proposals, private mapping, local evaluation and reviewed feedback. Handle illegal settings, failed or missing corners and non-dominated options.

**Acceptance:** replay two rounds from the same baseline without compounding changes or breaking matching. Reject off-grid proposals. Never certify feasibility from estimated data, a single operating point or an unrelated proxy.

## v0.3 · Evaluate layout capability

- [x] Describe a [layout challenge](../examples/layout/README.md) using coarse placement, matching, routing and isolation demands. Build an independent proxy and separate assistance from inference tests.
- [x] [Compare legal placements](../tools/check_layout.py) with reviewer-only geometric metrics and document what the grid cannot measure.

**Acceptance:** distinguish coverage and overlap failures from matching quality. Demonstrate two legal arrangements with different centroid errors. Do not claim equivalent difficulty, physical sign-off or transferability without evidence.

## v0.4 · Check privacy and usefulness independently

- [x] Add separate [privacy](../skills/analog-sanitize/references/privacy-review.md) and [utility](../skills/analog-sanitize/references/utility-review.md) reviews with a local decision record. Check cumulative feedback, not just one message. Only a human may authorize release.
- [x] Build a [synthetic calibration suite](../calibration/README.md) with isolated packets, held-back labels, adverse cases and valid controls. Measure missed disclosures, unnecessary blocking and loss of essential semantics separately.

**Acceptance:** a clean but unusable brief and a useful but disclosing brief both require revision. Withheld evidence stays unresolved. A clean control can reach human review. Distinguish evaluator self-tests from actual model runs.

## v0.5 · Automate bounded checks

- [x] Improve [known-term matching](../skills/analog-sanitize/scripts/check_terms.py) for invisible separators and common engineering notation without echoing sensitive inputs.
- [x] Add an [opt-in adapter](../skills/analog-sanitize/references/measurements.md) for local characterization records with explicit measurement definitions, units, failed runs and coverage. Preserve the no-simulator path.

**Acceptance:** report unsupported formats explicitly. Cross-check parsed results against independent fixture expectations. Never execute supplied decks, fetch models or transmit logs automatically.

## v0.6 · Data integrity and traceability

- [x] [Bind review decisions](../skills/analog-sanitize/references/disclosure.md) to the policy, exact draft, recipient and prior disclosures. Check combinations across turns.
- [x] [Bind simulation records](../tools/replay_ota.py) to design inputs, controls, fixture and measurements. Use one limit contract for CSV and replay.

**Acceptance:** stale reviews and changed proposals fail closed. A stricter limit changes both scorers. Negative supply consumption cannot silently pass this fixture.

## v0.7 · Robust analog sizing

- [x] [Exercise load variation](../examples/two-stage-ota/README.md#stress-the-nominal-result), synthetic process/supply/temperature corners, semantic operating-point diagnostics and local sensitivity probes.
- [x] [Summarize seeded variation trials](../tools/robust_ota.py) and compare feasible power/area trade-offs. Keep failures in the denominator.

**Acceptance:** reproduce the nominal winner failing at 2.2 pF. Exclude incomplete or infeasible points from the Pareto set. Never interpret a synthetic distribution as foundry yield.

## v0.8 · Physical layout proxy

- [x] [Extend the grid exercise](../examples/layout/physical/pair.tcl) to a routed transistor-level proxy with unit fingers, matching, dummies, diffusion and isolation checks.
- [x] [Exercise independent geometry](../tools/physical_pair.py), connectivity and parasitic checks, including broken layouts.
- [x] [Validate a public PDK example](../examples/layout/physical/README.md) with versioned SG13G2 open DRC, LVS and capacitive extraction decks. No foundry approval or sign-off is implied.

**Acceptance:** distinguish teaching-rule checks from foundry verification. Record the kit and deck versions before claiming a physical verification result.

## v0.9 · Behavioral models

- [x] [Provide corresponding SPICE and Verilog-A representations](../examples/behavioral/review/README.md) with an explicit electrical domain.
- [x] [Compare DC, AC and transient response](../tools/compare_behavior.py) against the source at training and held-out conditions. Report errors against predeclared tolerances.

**Acceptance:** keep fixture loading external. A missing response, failed comparison or unavailable backend is not a pass.

## v0.10 · Cross-model benchmark

- [x] [Prepare isolated original and sanitized tasks](../calibration/PAIRED.md), score paired engineering utility and disclosure outcomes separately, and compare repeat runs across model IDs.
- [x] [Collect independent model responses and publish synthetic aggregates](../calibration/PAIRED.md#local-synthetic-run) from two local deployments. These public development questions are not industrial validation.

**Acceptance:** detect mismatched tasks, missing trials and inconsistent provenance. Artificial controls test the evaluator only.

## v0.11 · Industrial validation

- [x] [Define a local-only pilot protocol](PILOT.md), independent review gates and aggregate reporting without private artifacts.
- [ ] Complete a permissioned pilot on unseen designs with owner-side verification. Requires a participating owner, independent reviewers and signed evidence outside this repository.

**Acceptance:** a failed gate or missing evidence prevents a readiness claim. Do not publish real designs, secrets, raw reports or private identifiers.

## v0.12 · Policy stabilization

- [x] [Freeze and test versioned public contracts and document migration](CONTRACTS.md). [Check a clean snapshot and deterministic Skill ZIP](../tools/release_check.py) without publishing.

**Acceptance:** invalid or incompatible records are rejected. The installed Skill remains standalone; optional lab tools stay outside its runtime.

## v1.0 · Establish repeatability

- [ ] Evaluate unseen designs across circuit families, disclosure levels and multiple models with independent review and repeat runs.
- [ ] Document task-specific error rates, limitations and regression thresholds before tagging a stable release.

**Acceptance:** publish reproducible aggregate results from authorized material, including failures and false blocks. Do not treat public fixtures as blind holdouts or a high utility score as compensation for a privacy failure.

## Scope limits

Keep the project a portable Skill with optional local checks. Do not turn it into an anonymous black-box optimizer, a proprietary PDK bundle, a universal netlist parser or an automated release service. Keep mappings, source designs and real evaluation records outside this repository. Use synthetic fixtures for public tests.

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

## v1.0 · Establish repeatability

- [ ] Evaluate unseen designs across circuit families, disclosure levels and multiple models with independent review and repeat runs.
- [ ] Document task-specific error rates, limitations and regression thresholds before tagging a stable release.

**Acceptance:** publish reproducible aggregate results from authorized material, including failures and false blocks. Do not treat public fixtures as blind holdouts or a high utility score as compensation for a privacy failure.

## Scope limits

Keep the project a portable Skill with optional local checks. Do not turn it into an anonymous black-box optimizer, a proprietary PDK bundle, a universal netlist parser or an automated release service. Keep mappings, source designs and real evaluation records outside this repository. Use synthetic fixtures for public tests.

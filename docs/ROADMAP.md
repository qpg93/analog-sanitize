# Roadmap

The goal is to let an outside designer use analog engineering knowledge without receiving unnecessary implementation details. We judge a handoff on **both** privacy and usefulness. A brief that removes the design problem fails even if it discloses nothing.

These are planning milestones, not release announcements. A checked box means the linked work is in the repository. An unchecked box is not a supported capability. Track shipped changes in the [changelog](../CHANGELOG.md). Keep the installed [Skill](../skills/analog-sanitize/SKILL.md) independent of this document and of repository-only tooling.

## Next development sequence

**Next question:** Can an internal agent prepare a useful L3 sizing brief from an unfamiliar circuit without seeing a worked answer? The [two-round lab](OTA-EXCHANGE.md) already verifies new settings locally. Its [drafting code](../tools/ota_exchange.py) still reads a handwritten L3 summary, checks a fixed device map and assumes a fresh recipient. Replaying another successful setting would not test those assumptions.

| Priority | Work | Decision it enables |
|---|---|---|
| P0 · Start here | v0.14: build an owner-only OTA fact map and check it against the source and fixture. | Can we trust the sign, scope and physical meaning of each proposed control? |
| P0 · In parallel | v0.15: test cumulative inference. v0.16: run a one-turn solver control on the reviewed handwritten brief. | Can the owner detect a revealing combination? Can the solver work from the handwritten brief? |
| P0 · After v0.14, v0.15 and the solver control | v0.16: compare handwritten and Skill-generated briefs in isolated two-round sessions. | Is a failure due to extraction, disclosure limits, the solver or local verification? |
| P1 · After the comparison | v0.17–v0.18: try a second architecture and extend the benchmark. Defer adaptive disclosure and industrial adapters until those results are available. | Which findings transfer beyond the teaching OTA? |

Keep the [permissioned pilot](PILOT.md) separate. Follow the [compatibility rule](CONTRACTS.md) for new records. Keep simulation, model runners and private evidence outside the portable Skill.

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

## v0.13 · Engineering data integrity

- [x] [Bind measurement rows](../tools/export_ota.py) to one design, proposal, fixture, model revision and condition-specific simulation. Preserve the ability to rescore unchanged evidence against a new limit.
- [x] [Distinguish an unresolved comparison](../skills/analog-sanitize/references/measurements.md) at measurement precision from a clear pass or miss. Retain unit, domain, failure and coverage checks.
- [x] [Resolve recipient history](../skills/analog-sanitize/references/disclosure.md) through stable fact IDs and explicitly declared aliases. Apply [ngspice name rules](../tools/replay_ota.py) to OTA control collisions.

**Acceptance:** at a 21 MHz minimum crossover, neither recorded OTA round passes. Combining round one's crossover with round two's phase margin must not produce a verified pass. Reject ambiguous fact aliases and conflicting `M31.W` / `m31.w` bindings for ngspice. Keep older formats distinguishable from stronger evidence.

## v0.14 · Circuit semantic extraction

- [ ] **First deliverable: a private fact map and regression cases.** Start with the [OTA source](../examples/two-stage-ota/source/circuit.sp) and [fixture](../examples/two-stage-ota/source/testbench.sp). Record scoped pins, device roles, signal and feedback paths, bias and bulk domains, matching, parameter dependencies and test conditions. Give each fact a stable ID, evidence or missing evidence, and a status: observed, inferred or unknown.
- [ ] Add local checks for pin order, shared versus independent parameters, inherited overrides, width conventions, length, finger count and multiplicity. Let the agent propose roles; check claims against the supported source constructs rather than building a universal parser. An unresolved sign or width convention must block any control that depends on it.
- [ ] Generate the L3 sizing candidate from permitted facts, legal ranges and bound baseline evidence **without reading the handwritten brief**. Trace every control to its full set of private targets. A source or mapping change invalidates the draft. Keep the map and source references private.
- [ ] Check [task utility](../skills/analog-sanitize/references/utility-review.md) separately from policy consistency. Use supply-only plans as negative controls: they cannot support a signal-path analysis, an executable behavioral model or a placement task.
- [ ] Repeat extraction on a new synthetic design withheld from development. Give the internal agent the authorized inputs and Skill, not the reference map, worked brief, saved proposals or answer key. Compare its unedited output with an independently prepared key. Count incorrect, omitted, unsupported and correctly withheld claims separately.

**Acceptance on the teaching OTA:** use the [owner key](../examples/two-stage-ota/review/retained-semantics.md) only for grading. Test each correct case and its failure counterpart before the withheld trial.

| Check | Expected result | Failure to catch |
|---|---|---|
| Pin order and scope | Trace the negative-first child instance through the positive-first parent. Keep equal local names in different instances distinct. | A pin swap leaves the old sign claim intact, or two instances are merged. |
| Linked controls | A 1.15 width scale sets **both** inputs to 9.2 µm from the 8 µm baseline. | Only one member moves, an unrelated parameter changes, or round two compounds round one. |
| Fixture boundary | Separate the internal compensation capacitor from the external load. | A compensation proposal edits the fixture or the draft invents a measured baseline without a bench. |

## v0.15 · Inference-aware privacy

The [current history checker](../skills/analog-sanitize/scripts/validate_policy.py) resolves aliases and combinations of forms for one fact. It does not evaluate equations between facts. The exchange tracks nominal margin forms, not a recipient's actual disclosures across sessions.

- [ ] Reconcile actual releases across turns, tasks and sessions for the same recipient. Record fact IDs, quantities or intervals, ratios, units, precision, operating conditions and electrical domains. Separate proposed, withheld and actually shared facts. Missing relevant history must stop review; a new workspace must not reset it.
- [ ] Test two relationships first: recovering a limit from an observation and a signed margin, and recovering rail current from DC power and voltage. Propagate rounding intervals. Define the protected range and narrowing threshold with the owner before testing. Withhold the candidate on exact recovery or excessive narrowing; flag uncertain dependencies for review.
- [ ] Compare blinded synthetic cases with and without the extra clue. Report missed disclosures, unnecessary holds and unresolved cases separately. Never trade a privacy failure for higher utility.

**Acceptance:** split power and voltage across two tasks for one recipient. For a known single DC rail at the same operating point, detect recovery of **total rail current**. In the [OTA fixture](../examples/two-stage-ota/source/specifications.md), [254.3856 µW](../examples/two-stage-ota/source/characterization.json) at 1.8 V implies about 141.33 µA total, **not** the 40 µA tail current. Require evidence that the branch is the only load before equating them. Test unrelated rails, different bias points and rounded clues on both sides of the narrowing threshold.

## v0.16 · End-to-end agent workflow

- [x] [Prototype a two-round OTA sizing exchange](OTA-EXCHANGE.md): isolated brief, engineering proposal, private validation and mapping, local verification and a new feedback candidate for review. Exercise recorded evidence, live ngspice and plan-only handling of a missing fixture.
- [ ] **Isolate solver ability first.** Give an isolated solver only a human-approved handwritten candidate. Ask for one complete setting, expected physical effect, competing risk and discriminating local check. Verify it in live mode without correcting the response. A scripted answer or a stored setting replay does not establish solver ability.
- [ ] **Connect the generated brief to the lab.** Bind the candidate and review to the verified fact map, private control mapping and recipient history. Test that a changed mapping or a newly shared fact stops the exchange before simulation. Build feedback only from approved fields of verified results.
- [ ] **Compare the two drafting paths.** After v0.14 semantic checks and v0.15 cumulative review, run handwritten and agent-generated L3 briefs for the same design. Use fresh isolated sessions, the same solver version, matched context and generation budgets, the same baseline and fixture, and at most two proposals per session. No solver access to the checkout, mappings, raw logs or other session. Keep this comparison separate from the one-turn control.
- [ ] **Test the missing-bench path.** Withhold the fixture and measurements from the internal agent. Require a local characterization plan covering bias, stimulus, loading, measurement definitions and failure handling. Stop before a sizing handoff or feasibility verdict.

**Acceptance:** repeat privacy and utility reviews and require explicit human approval of the exact candidate before every disclosure, including feedback. Reject stale, illegal and over-budget proposals before simulation. Apply linked updates from the original baseline only. No automated transmission.

**Report all planned trials:** count blocked briefs, invalid answers, human edits, failed simulations and completed runs. Grade physical reasoning separately from valid JSON. For each verified point report the four nominal margins and compare power and gate area only among feasible points. Report the [heavier-load check](../examples/two-stage-ota/README.md#stress-the-nominal-result) separately. If the solver fails on the handwritten control, investigate that baseline before attributing failure to sanitization.

## v0.17 · Multi-family circuit library

- [ ] Start with a folded-cascode OTA. Reuse the extraction and review checks, but test branch currents and stacked-device headroom rather than assuming the original three sizing controls apply.
- [ ] Add invented LDO, comparator and bandgap tasks covering load transients, regeneration and startup or temperature behavior. Keep sources, questions and reviewer evidence separate.
- [ ] Extend the layout challenge profile with routing, isolation and parasitic demands. Compare solution success and effort under matched budgets, not graph similarity alone.

**Acceptance:** demonstrate at least one family-specific failure and one valid control per family. Distinguish a new design from a new bias point. Do not claim equivalent proxy difficulty from a single solution.

## v0.18 · Design assistance benchmark

- [ ] Compare original, expert-sanitized and Skill-generated tasks under matched model, context, trial and simulation budgets. Use original inputs only in approved environments.
- [ ] Grade open-ended analyses, transferable sizing proposals, held-out behavioral errors and physical proxy results. Measure generation defects, privacy misses, unnecessary blocking and engineering success separately.

**Acceptance:** retain invalid answers, blocked drafts, failed simulations and retries in the accounting. Report task-specific denominators and independent judgments. Control for answer-position bias and weak original-task performance observed in the [paired smoke test](../calibration/PAIRED.md).

## v0.19 · Adaptive disclosure

- [ ] Let a designer request a discriminating observation with an engineering rationale. Evaluate lower-disclosure alternatives and a per-recipient feedback budget locally.
- [ ] Compare incremental decision quality and cumulative privacy risk against a fixed brief.

**Acceptance:** demonstrate a useful coarse observation, a refused request and a budget stop. Never relax the authorized ceiling automatically. Each new candidate requires fresh review and human approval.

## v0.20 · Industrial integration

- [ ] Specify optional local adapters for SPICE, CDL and Spectre inputs and simulator or ADE exports. Cover PVT, Monte Carlo and post-layout evidence without packaging commercial tools or proprietary data.
- [ ] Exercise isolated projects, recipient histories and offline operation with redistributable fixtures. Document unsupported dialects and the evidence needed for an owner-side qualification.

**Acceptance:** reject ambiguous units, unsupported exports and cross-project record reuse. An adapter test is not a vendor certification or an industrial pilot. The copied Skill must still work without any adapter.

## v1.0 · Establish repeatability

- [ ] Evaluate unseen designs across circuit families, disclosure levels and multiple models with independent review and repeat runs.
- [ ] Document task-specific error rates, limitations and regression thresholds before tagging a stable release.

**Acceptance:** publish reproducible aggregate results from authorized material, including failures and false blocks. Do not treat public fixtures as blind holdouts or a high utility score as compensation for a privacy failure.

## Scope limits

Keep the project a portable Skill with optional local checks. Do not turn it into an anonymous black-box optimizer, a proprietary PDK bundle, a universal netlist parser or an automated release service. Keep mappings, source designs and real evaluation records outside this repository. Use synthetic fixtures for public tests.

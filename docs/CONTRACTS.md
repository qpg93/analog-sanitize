# Local contracts and migration

Contract versions are independent of roadmap milestones. The Skill uses Python 3.9+ and standard-library checks. The JSON Schemas are optional development aids for shape and basic types, not substitutes for cross-field checks, human review or the actual evidence.

| Record | Format | Validation |
|---|---|---|
| [Disclosure plan](../schemas/disclosure-policy.schema.json) | `policy-1` | Field ceilings, explicit vetoes and task requirements |
| [Recipient ledger](../schemas/disclosure-history-2.schema.json) | `history-2` | Recipient, registered fact IDs, unambiguous aliases and prohibited combinations across turns |
| [Bound handoff decision](../schemas/review-report.schema.json) | `review-1` | Exact binding, two findings lists and consistent release status |
| [Limit definitions](../schemas/measurements.schema.json) | `measurements-1` | Required coverage, units, domain and margin convention |
| [Bound measurement export](../schemas/measurement-evidence.schema.json) | `evidence-1` | Design, proposal, fixture and model revisions, simulation IDs, precision and exact CSV binding |
| [Semantic control map](../schemas/sizing-controls.schema.json) | `controls-1` | Existing keyed map; no reserved field. The replay checks exact entries, positive grid, bounds and target collisions. |

Use the listed string in `format` for the first five records. Missing, unknown and cross-type versions fail closed. The control map is selected by the caller and identified by its schema `$id`, not a new control named `format`. The [measurement CSV](../skills/analog-sanitize/references/measurements.md) retains its five-column header only in legacy coverage mode. The `--evidence` mode requires three additional identity columns. The OTA adapter compares full ngspice targets case-insensitively; this is not a global rule for every netlist dialect. The [calibration](../calibration/README.md) decisions remain detached label-only records and cannot be supplied as bound reviews. Repository-only labs have separate formats: `analog-pairs-1` and `pilot-1` are not handoff records.

The [two-round lab](OTA-EXCHANGE.md) accepts [`ota-proposal-1`](../schemas/ota-proposal.schema.json) answers as a single UTF-8 JSON object up to 32 KiB. Match the current request ID, integer round and exact two-decimal scale strings to the reviewed task. The private adapter also checks bounds, grid and linked targets. Recorded scale maps alone are not responses: obtain a fresh proposal with reasoning instead of relabeling a saved setting. Session files are local implementation details, not a reusable interchange format.

**Compatibility rule:** do not change the meaning, required fields, interpretation of units or acceptance of a frozen format in place. A new incompatible format requires a new ID, migration instructions and both valid and incompatible fixtures. Fail on duplicate keys, unsupported fields or ambiguous coverage rather than guessing. Treat the CLI's documented exit codes as the interface, not the wording of diagnostics.

## Migrating earlier local work

1. Make an approved private copy. Keep the earlier record for audit. Do not transform or transmit the source design. Check the original grant, level, task and explicit exclusions. Rebuild the plan as `policy-1`. Record the actual recipient and all relevant earlier disclosures as `history-2`. Legacy [history-1](../schemas/disclosure-history.schema.json) remains literal-key only. Reconcile the original aliases by fact and operating condition before registering them in `facts`. If the history is unavailable, stop.
2. Follow the [binding procedure](../skills/analog-sanitize/references/disclosure.md) on the exact candidate. Obtain new independent reviews. The old decision and its digest cannot be upgraded by relabeling. Store the new binding and `review-1` together. `human_review` remains a request for human judgment, not permission.
3. Verify condition aliases, signs, units and metric definitions. Mark physically positive metrics explicitly, add `measurements-1`, and rescore the complete point. Do not reuse simulated values for a changed circuit, proposal, fixture or condition. A numeric limit change alone can rescore the same raw evidence. For bound evidence re-export at the trusted source, not by assigning IDs to an old spreadsheet. Keep the expected revision IDs and original `evidence-1` record separate from the table.
4. Keep an unchanged keyed control map only after rechecking its semantics, linked targets and grid. Freeze new evidence for any changed mapping. Unknown future formats require an explicit migration; do not strip the version.

## Reproducible checks, not a release

Use a trusted checkout and install development dependencies `PyYAML>=6,<7` and `jsonschema>=4.18,<5`. From the root:

```sh
python3 -m tools.release_check
python3 -m tools.release_check --staged
python3 -m tools.release_check --output /tmp/analog-sanitize-check.zip
```

The [checker](../tools/release_check.py) tests an archive of committed `HEAD` by default or the exact staged tree with `--staged`. Unstaged and ignored files never fill gaps. It runs unit discovery and recorded OTA replay, rejects unexpected Skill contents and prints the Git tree and deterministic ZIP digest. Compare the digest from both supported CI Python versions. The optional new ZIP goes outside the checkout and includes only the allowlisted Skill files and MIT notice, with sorted entries and fixed timestamps. No network, simulator, model, PDK, Git tag, publication or disclosure is part of these checks. Review Git changes and package contents separately; a matching digest proves neither safety nor readiness.

# Local industrial pilot protocol

**No industrial result is claimed.** The following process belongs inside an approved owner environment. The repository contains no enrollment list, real example or permission to process one. A tool run cannot establish that permission exists.

## Before any access

1. Obtain written owner and security approval covering the named materials, people, model providers, retention, permitted outputs and stop conditions. Verify isolation of accounts, caches, logs and telemetry. Do not put the original on an external model to establish a baseline. If no approved baseline is available, narrow the evaluation and say so.
2. Pre-register unseen design families, tasks, levels, recipients, model builds, budgets, repeated trials, required test conditions, grading rubrics and failure thresholds. Freeze the enrollment list separately from the results. Include negative controls for identity leakage, accumulated feedback and loss of critical semantics. Track detected defects, false holds and unresolved cases even after remediation. Never drop a trial to improve a rate.
3. Keep original materials, kit, fixtures, approved reference results, bindings and keys in owner storage. Do not use public examples as unseen designs. Assign distinct people as preparer, privacy reviewer, utility reviewer and accountable owner. An agent self-check is not an independent review.

## For every trial

- Create the candidate and [bind its inputs](../skills/analog-sanitize/references/disclosure.md) locally. Freeze the trial's opaque ID, task and input digest before collecting judgments. Include failed drafts in the local audit trail. An amended draft requires fresh reviews and a new entry, not an overwritten outcome.
- The privacy reviewer checks the allowlist and cumulative releases; the utility reviewer first sees only recipient material. Keep findings independent. Compare both decisions against the original facts locally. Require explicit owner approval of the exact candidate **before** any handoff, even if both checks pass. Stop if credentials, authorization, context or review evidence are missing. A blocked draft never reaches the solver.
- Verify engineering outcomes locally. For analysis adjudicate individual claims against the source. For a behavioral fit compare held-out responses. For sizing apply legal changes to the original in a working copy and check all constraints. For layout compare the agreed proxy against its own netlist and rules. Do not report proxy results as production verification. Hash the unique signed trial audit bundle, including the original decision record, reviewer attestations, candidate binding, run identity, measurements and adverse outcomes, into `receipt`. Keep that bundle private.
- On suspected disclosure, stop the trial, restrict access to evidence and invoke the owner's incident procedure. Do not retry externally. Record unrun gates as `incomplete`, not `pass`.

## Local reconciliation

The following **artificial** records illustrate one incomplete case. A production plan and ledger must be separate files outside the checkout. IDs are opaque local codes, never names. The 64-character strings below are placeholders, not proof of review.

Plan:

```json
{"protocol":"pilot-1","trials":{"T1":{"task":"analysis","binding":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}}}
```

Ledger:

```json
{"protocol":"pilot-1","trials":{"T1":{
  "task":"analysis","binding":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "roles":{"author":"R1","privacy_reviewer":"R2","utility_reviewer":"R3","owner":"R4"},
  "gates":{"permission":"pass","unseen":"pass","privacy":"pass","utility":"incomplete","human_approval":"incomplete","owner_verification":"incomplete"},
  "receipt":null
}}}
```

Run `python3 -m tools.pilot /private/plan.json /private/ledger.json` from the repository root. The [checker](../tools/pilot.py) accepts `pass`, `fail` or `incomplete` per gate, counts missing trials against all gates and emits only local totals. It rejects stale bindings, mismatched tasks, unknown entries, identical role IDs and reused or absent success receipts. It does **not** authenticate people, inspect receipts, grade designs, verify signatures or establish chronology. Audit the underlying evidence independently.

Exit 1 means **withhold**, including this example. Exit 2 means invalid input; withhold. Exit 0 only means the declared evidence is ready for an owner audit. It does not mean industrial readiness or publication approval.

## Aggregate release is a separate decision

Keep even totals local by default. Have a separate reviewer check approved denominators, uncertainty, missingness, false blocks, privacy misses, utility defects and repeat variation against the frozen cohort. Suppress small groups, rare combinations and differences that identify a project. Publish only explicitly approved aggregates, never private identifiers, hashes, prompts, raw responses, files or per-project scores. Apply the approved evidence retention and deletion schedule. A failed or unresolved gate precludes a readiness claim.

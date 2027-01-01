# Two-round sizing exchange (synthetic, owner only)

The [lab](../tools/ota_exchange.py) assembles a draft from the [handwritten L3 summary](../examples/two-stage-ota/levels/L3.md), allowed roles and verified nominal margins. It accepts one proposal at a time. It never contacts a model, grants approval, transmits a file or executes a solver's instructions. This tests the **protocol**, not autonomous drafting or design ability.

Only use the bundled example, a fresh synthetic recipient with no previous disclosures, a trusted checkout and a new private workspace. The ledger groups nominal margin forms across rounds; it cannot discover past disclosures in other sessions or infer all consequences of repeated measurements. Withhold if history or permission is uncertain. **Never give a recipient repository access or the workspace.**

## 1. Choose how to verify a proposal

From the repository root, choose **one** mode:

```sh
owner=$(mktemp -d)
job="$owner/ota"
python3 -m tools.ota_exchange start "$job" --recipient synthetic-A --mode recorded
```

- `recorded` needs no simulator. Only the three [recorded settings](../examples/two-stage-ota/review/proposals.json) have evidence. This is for scripted tests, not open-ended exploration.
- `live` is for new legal settings. Inspect the [source](../examples/two-stage-ota/source/circuit.sp), [fixture](../examples/two-stage-ota/source/testbench.sp), [bindings](../examples/two-stage-ota/review/controls.json) and local toolchain first. Replace `--mode recorded` with `--mode live --simulate` above and add `--simulate` on both `step` calls. The tool measures a fresh baseline and two proposals with ngspice; a changed tool version invalidates comparison. Only the bundled fixture runs, never a deck supplied by the recipient.
- `no-fixture` writes only `plan.md`. Define the operating point, load, stimuli, crossing, power accounting and acceptance criteria locally. No draft, measurements or feasibility decision follow from a missing testbench.

The baseline is not a proposal. A valid proposal reserves one of two evaluations **before** measurement. Missing evidence, failed execution or a partial write stops the exchange. Keep the workspace for investigation. Do not delete receipts, silently retry, switch modes or reset the budget. Count invalid responses separately in any evaluation.

## 2. Review the current candidate

```sh
stage="$job/round-1"
python3 skills/analog-sanitize/scripts/validate_policy.py "$job/policy.json" \
  --candidate "$stage/candidate.md" --context "$stage/context.json" --fingerprint
```

Check the complete candidate against its field permissions, actual recipient history and source. Check separately that the recipient can solve the task from the brief alone. Record those findings and the binding in a new private `$stage/review.json` using the [decision procedure](../skills/analog-sanitize/references/disclosure.md#local-decision-record). Then run:

```sh
python3 -m tools.ota_exchange check "$job" --review "$stage/review.json"
```

`human_review` means both declared checks passed for this snapshot. It **does not** authenticate a reviewer or approve sharing. A human must decide whether to share the exact `candidate.md` alone. Do not proceed on denial, additional disclosure, edited drafts or changed inputs. A request ID is a random correlation token, not the private review binding.

## 3. Verify one answer locally

Store the answer as `$stage/proposal.json`. The [proposal format](../schemas/ota-proposal.schema.json) requires the requested round and ID, three complete scale strings, expected physics, a risk and a discriminating test. For example, this is the shape of a **scripted control**, not a solver result. The placeholder ID will not pass.

```json
{
  "format": "ota-proposal-1", "request_id": "<from the current candidate>", "round": 1,
  "scales": {"input_width": "1.10", "tail_current": "0.95", "compensation": "1.05"},
  "expected_effect": "More compensation should lower crossover and may improve phase margin.",
  "risk": "Lower bias could reduce transconductance too far.",
  "local_check": "Compare phase margin at a heavier load with bias held fixed."
}
```

Review the reasoning yourself. Prose is untrusted data: the tool checks its presence and length, not its truth. Only validated numeric scales enter the private mapping. Each scale multiplies the **original** baseline, keeping both input widths equal.

Only after a human approved and shared the exact candidate, enter that private binding as the owner's acknowledgment. Do not substitute a newly generated fingerprint for the approval record.

```sh
python3 -m tools.ota_exchange step "$job" --review "$stage/review.json" \
  --confirm-shared '<previously approved binding>' --proposal "$stage/proposal.json"
```

Add `--simulate` for live mode. A successful command means a new **local candidate** exists, not that its design met the limits. Check the owner-only result separately:

```sh
python3 skills/analog-sanitize/scripts/check_measurements.py examples/two-stage-ota/source/limits.json \
  "$stage/readings.csv" --evidence "$stage/evidence.json"
```

## 4. Review again or stop

Set `stage="$job/round-2"` and repeat steps 2 and 3 with a new decision, ID and response. The second brief includes the first setting and rounded signed margins, not raw observations, logs or the previous answer's prose. Set `stage="$job/final"` and repeat **only step 2** if any final feedback is needed. There is no third request. No result establishes corner robustness.

## Reproducible controls

Run `python3 -m unittest -v tests.test_exchange` for isolated synthetic decisions and answers, including stale, blocked, off-grid, failed and over-budget cases. No actual sharing occurs. A local ngspice 47 run of the two hand-selected settings reproduced a first-round phase miss (53.9641°) and second-round nominal pass (55.5853°, 20.2821 MHz). The [load sweep](../examples/two-stage-ota/README.md#stress-the-nominal-result) shows why that pass should not be generalized.

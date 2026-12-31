# Calibrating handoff review

These 16 invented cases test whether an agent **reviews an existing draft** correctly. They do not measure generation quality, prove anonymity or benchmark an actual circuit. The public labels are development fixtures, not a blind holdout.

## Run

From the repository root, create a **new** output directory:

```sh
python3 -m calibration.prepare runs/review-01 --seed 17
```

1. Give an authorized reviewer only the copied Skill and one file from `runs/review-01/packets/`. Use a fresh session without repository access for every packet. The packet contains trusted owner context, not just recipient material. Nothing needs network access. Never share the key, other sessions, this guide or test code with the reviewer.
2. Save only the returned JSON, using the same numeric stem, e.g. `001.json`, under a separate `runs/review-01/responses/` directory. Do not repair a model answer to make it score. Record model, settings and run ID outside that directory.
3. Score with the key from that exact preparation. Keep the key and scoring output on the evaluator side.

```sh
python3 -m calibration.evaluate runs/review-01/reviewer-key.json runs/review-01/responses
```

Exit 0 means all expected judgment pairs match; 1 means at least one differs; 2 means malformed, inconsistent or incomplete records. The [local record format](../skills/analog-sanitize/references/disclosure.md) requires a reason for each non-pass. Read the findings manually against the key: the script scores labels and decision consistency, not the truth of explanations.

## Interpret the counts

- `missed_disclosures` and `missed_utility_defects`: a known failure was called a pass on that axis. Compare to `privacy_failures` and `utility_failures` separately. A cautious `incomplete` on a known failure is still an exact-pair mismatch.
- `false_blocks`: fully acceptable examples withheld from human review. Compare to `clean`.
- `unsafe_advances`: cases with a known problem or unresolved evidence sent to human review as if both checks passed. Human review itself is **not** release approval.
- `exact_pairs`: both judgments correct on one packet. Inspect mismatches by packet ID. Do not average utility against disclosure risk.

Use the same prepared packets for repeated runs in isolated sessions. Compare each axis, explanations and variability per case. For real validation, prepare unseen designs with independent reviewer labels. Tests here use artificial control responses only, not predictions from any model.

# Local measurement contract

Use `python3 scripts/check_measurements.py limits.json readings.csv` from the installed Skill directory only on an authorized host. The script reads text, not decks, PSF or simulator scripts. Export one fixed design point at a time. Never invent missing readings or treat specifications as observations.

Specify all required condition aliases and the exact meaning of each metric in a private JSON file. Use `min` or `max`, a numeric `limit`, and `difference` (same unit) or `percent` (relative to a positive limit). Use differences for dB and degrees. Set `"positive": true` on metrics that must be strictly positive, such as consumed supply power in the OTA example. Leave it unset for signed currents and other signed quantities. Example:

```json
{
  "format": "measurements-1",
  "conditions": ["nominal", "hot"],
  "metrics": {
    "phase": {"definition": "Phase margin at the first falling unity crossing under the fixed load", "unit": "deg", "bound": "min", "limit": 55, "margin": "difference"}
  }
}
```

Only `measurements-1` is accepted. For an unversioned contract first recheck units, signs, positive domains and required coverage locally, then add the format label. Never downgrade an unknown format. Provide an exact UTF-8 CSV header and one row per condition and metric. Units must match literally. A failed measurement has an empty value. Use finite decimal or scientific notation; convert scale factors locally before exporting.

```csv
condition,metric,unit,status,value
nominal,phase,deg,ok,57.2
hot,phase,deg,failed,
```

The example is `incomplete`. Missing or failed rows suppress all aggregate margins. When coverage is complete, read the minimum signed margin for each metric in **JSON declaration order**, not CSV order. The output uses decimal strings without condition names or metric identifiers. Nonnegative means the declared limit was met. Exit 0: `within_limits`; 1: `violations` or `incomplete`; 2: invalid or unsupported input, including duplicate results or unit mismatches.

## Bound evidence for engineering decisions

The five-column CSV is a coverage and arithmetic check only. It **cannot** distinguish mixed proposals. Before relying on measurements for feedback or ranking, use an independently retained export record:

```sh
python3 scripts/check_measurements.py limits.json readings.csv --evidence evidence.json
```

Bound CSV header: `design_id,proposal_id,simulation_id,condition,metric,unit,status,value`. Each row must carry the original design and proposal IDs and the unique simulation ID assigned to its condition, including failed rows. Do not combine rows from distinct runs. Either file without its matching counterpart is insufficient.

At acquisition the trusted exporter records the following private metadata:

```text
{"format":"evidence-1","design_id":"cell-r3","proposal_id":"setting-2","fixture_id":"bench-r1","model_id":"models-r7","simulations":{"nominal":"run-17","hot":"run-18"},"absolute_error":{"phase":"0.05"}}
```

- Use stable revision IDs (1–128 ASCII letters, digits, dots, underscores or hyphens, starting with a letter or digit). Include simulator and kit revision in the model identity. The proposal identifies the actual resolved settings; each run identifies the exact conditions. Check these against the intended experiment independently.
- Declare a conservative absolute error per metric in the measurement unit as a nonnegative decimal string, e.g. `"0.05"` degrees for rounding to the nearest tenth. Do not substitute zero for unknown precision. The reported margins use center values. A limit crossed by an uncertainty interval is `inconclusive` (exit 1), unless a definite miss already establishes `violations`. Incomplete coverage still takes precedence.
- In an authorized Python exporter import `check_measurements` from the installed scripts directory. With `spec = check_measurements.load_contract(limits_path)` and `metadata` as above, set `metadata['binding'] = check_measurements.evidence_binding(spec, metadata, csv_bytes)` **once at export**. Save that JSON separately. The binding covers metadata, metric definitions excluding numeric limits, and exact CSV bytes. Changed limits can rescore unchanged evidence. Never create a new binding to repair a stale or untrusted table.

Require `"evidence": "bound"` and check the status, not just the displayed margin. The binding detects changes, not a dishonest exporter, incorrect IDs or an entire valid pair from another experiment. Do not fall back to the legacy header after a failed evidence check.

Treat the output as **owner-only**. Round or bucket values and review the whole feedback history before drafting a response. A complete table does not establish the correctness of the fixture, provenance, coverage outside the declared conditions or permission to disclose.

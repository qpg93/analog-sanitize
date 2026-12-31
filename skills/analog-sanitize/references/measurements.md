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

Treat the output as **owner-only**. Round or bucket values and review the whole feedback history before drafting a response. A complete table does not establish the correctness of the fixture, provenance, coverage outside the declared conditions or permission to disclose.

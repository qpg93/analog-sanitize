# Disclosure policy

## Limits on the original design

| Level | Most detail allowed with permission | Never expose |
|---|---|---|
| L1 · Identity | Connectivity, hierarchy and authorized values | Original identifiers, project metadata, paths, source comments |
| L2 · Technology | Connectivity, generic devices, symbolic sizes | Also withhold process, original models, precise dimensions and biases |
| L3 · Structure | Approved blocks, selected relationships, device groups and relative controls | Also withhold full connectivity, exact hierarchy and distinctive implementation |
| L4 · Semantics | Interface function, coarse behavior, functional knobs or a broad challenge | Also withhold original wiring, architecture and implementation-specific roles |

L1 and L2 reveal topology. Even L3 may reveal the architecture. A public proxy may have its own complete graph only when constructed independently. Permuting nodes, splitting devices and repartitioning a source do not make an independent proxy.

## Build a local allowlist

Name the recipient, purpose, intended decision, prior releases and necessary evidence. Keep maps to real devices, raw data, PDKs, testbenches and proprietary rules private. Use stable aliases within one task and fresh aliases between unrelated tasks. Separate **original facts** from independently generated replacements.

Use a plan like this on the trusted side (optional UTF-8 JSON):

```json
{
  "format": "policy-1", "task": "sizing", "purpose": "assistance", "level": "L3",
  "exclude": ["process", "supply", "architecture"],
  "requires": ["function", "controls", "specifications"],
  "fields": {
    "function": "generic", "controls": "device_roles", "dimensions": "relative",
    "operating_point": "qualitative", "specifications": "margin_only", "response": "normalized"
  }
}
```

Omitted fields mean `remove`. Intersect the user's explicit permission, field choices and level. **Exclusions always win.** Stop on conflicts, unknown fields, an empty plan or missing required information. Ask before any change of scope. `requires` lists fields necessary for this task, not a grant of permission. Sizing always requires semantic controls and specifications.

Each method below lists the **last** level where it is allowed; `remove` is always available. These limits do not authorize disclosure of a particular fact. In particular, round or bin L4 feedback and check combinations across turns.

| Field | Representation and last allowed level |
|---|---|
| `identity` | remove only |
| `function` | exact L3, generic L4 |
| `architecture` | exact L2, generalize L3 |
| `topology`, `hierarchy` | retain L2, abstract L3 |
| `process` | retain L1, generic L2 |
| `dimensions` | retain L1, symbolic L2, relative L3 |
| `supply` | retain L1, qualitative L4 |
| `controls` | device_roles L3, functional L4 |
| `operating_point` | retain L1, qualitative L4 |
| `specifications` | exact L3, margin_only L4, range L4 |
| `response` | measured L3, normalized L4, qualitative L4 |
| `layout` | groups L3, challenge L4 |

## Local decision record

Use separate privacy and utility findings. Do not include raw sensitive values. For example:

```json
{
  "privacy": {"status": "pass", "findings": []},
  "utility": {"status": "incomplete", "findings": ["missing_load_definition"]},
  "release_status": "needs_revision"
}
```

A privacy `fail` means `blocked`. Any other non-pass means `needs_revision`. Two passes mean `human_review`, never automatic release. Keep findings empty only for a pass. Repeat both reviews if the draft or relevant history changes.

For a real handoff, bind the decision to its inputs. Keep one private context per recipient. Use stable keys per fact and operating condition across turns. Example ledger:

```text
{"format":"history-2", "recipient":"team-A", "facts":{"power.nominal":["P_DC", "power"]}, "prior":{"power.nominal":["margin"]}, "proposed":{"P_DC":["observation"]}, "protected":{"power":["target"]}}
```

This combination is blocked: the prior margin and the proposed observation can reveal the hidden target. Register one stable fact ID per quantity and condition with all approved aliases (`[]` if none). IDs start with a lowercase ASCII letter and contain up to 96 lowercase letters, digits, dots, hyphens or underscores. Names are Unicode-normalized (NFKC), trimmed and case-folded before lookup. Unknown and ambiguous aliases are invalid. Never infer that two observations share a definition from their spelling alone. Reconcile the registry with previous releases before every review. Declare all relevant `margin`, `observation` and `target` forms, including those already shared. Do not reset the ledger to pass a check. Use `{}` for empty sections only when known empty. Manually review other relationships and uncertain history.

1. From the Skill directory run `python3 scripts/validate_policy.py policy.json --candidate brief.md --context context.json --fingerprint` on the **complete** candidate. The output is a private change detector, not a signature or approval.
2. Independently review those inputs. Add `"format": "review-1"` and the returned ID as `binding` in the local decision record before saving it. Never update an old decision by just replacing its ID. Calibration-only responses above are detached and cannot authorize a handoff.
3. Run the same command replacing `--fingerprint` with `--review review.json`. Changes to draft bytes, policy, recipient or declared history require fresh review. After actual disclosure carry the released facts into `prior` locally.

Use `policy-1`, `history-2` and `review-1` for new work. Legacy `history-1` uses literal fact keys only and cannot reconcile aliases. To migrate, reconcile actual names and conditions locally, add `facts`, change the history version and review again. Older unversioned inputs require manual migration: review the allowed fields, reconstruct actual history and obtain fresh decisions. Do not guess at new or missing fields or reuse an old binding. Without either mode check only the plan. Exit 0 means consistent inputs, 1 a conflict, stale or unresolved review, 2 invalid input. The checker cannot interpret the draft, infer missing permissions, authenticate a reviewer or prove safety.

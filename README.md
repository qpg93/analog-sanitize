# analog-sanitize

A portable Agent Skill for preparing analog IC design tasks for an external reviewer or AI. It keeps the circuit knowledge needed for the job and limits what the brief reveals about the original design.

For example, an outside designer can reason about **input-pair width, tail current and compensation** without seeing the real device names, absolute sizes or process. The owner maps proposed changes back to the original design and verifies them locally. See the [synthetic sizing input](examples/sizing/input.md) and [resulting brief](examples/sizing/brief.md).

## From a netlist to a task

The [two-stage OTA walkthrough](examples/two-stage-ota/) starts with seven MOS devices, two subcircuits and a local ngspice fixture. Compare one adjustment across the boundary:

| Owner only | L3 handoff |
|---|---|
| Both input widths start at 8 µm | Scale the matched pair together by 0.80–1.40 |
| Target phase margin 55°, observed 53.82° | Phase margin is 1.18° short |
| Map round two to 9.2 µm per device | Propose 1.15 times the original width |

[Source](examples/two-stage-ota/source/circuit.sp) → [L1](examples/two-stage-ota/levels/L1.sp) · [L2](examples/two-stage-ota/levels/L2.sp) · [L3](examples/two-stage-ota/levels/L3.md) · [L4](examples/two-stage-ota/levels/L4.md). Run `python3 tools/replay_ota.py` to replay two recorded rounds locally without a simulator. The numerical comparison checks the teaching fixture, not a production process. The [optional ngspice lab](examples/two-stage-ota/README.md#stress-the-nominal-result) shows why the nominal winner fails under heavier loading.

For an interactive exercise, [run the two-round sizing exchange](docs/OTA-EXCHANGE.md). The owner reviews each candidate, validates the returned engineering proposal and checks it against recorded evidence or a fresh local simulation. The lab does not contact a model or send files.

## Try it

1. Copy the entire [`skills/analog-sanitize/`](skills/analog-sanitize/) folder into a skills location supported by your agent. Keep its references and scripts together. The core workflow requires no simulator or Python packages.
2. Start with the synthetic example below. For real designs, use **only a host and model provider authorized to process the original material**. An external agent that reads the original file has already received it.
3. Review the candidate locally. Share only the approved brief, never the working directory, private mapping or original conversation.

From the repository root, ask your agent:

> Use `analog-sanitize` on `examples/sizing/input.md` to prepare an L3 sizing brief for design assistance. Keep the device roles, allowed scaling ranges and signed performance margins. Omit original identifiers, absolute sizes and target values.

## Choose the task, purpose and disclosure level

| Task | Example | What the recipient can do |
|---|---|---|
| Analysis | [L2 current mirror](examples/analysis/brief.md) | Reason about headroom from disclosed connectivity |
| Behavioral | [L4 port description](examples/behavioral/brief.md) | Propose a model and validation plan from a port contract |
| Sizing | [L3 amplifier](examples/sizing/brief.md) | Suggest physically meaningful changes under multiple constraints |
| Layout | [L4 placement proxy](examples/layout/brief.md) | Infer matching and placement requirements on an independent circuit |

The [behavioral model lab](examples/behavioral/review/README.md) compares SPICE and Verilog-A with the transistor OTA on DC, AC and transient tests at three loads. The executable fits stay on the owner side.

The [layout reviewer guide](examples/layout/README.md) compares two legal placements whose matched-pair centroids differ by four pitches versus zero. Give an evaluation solver only the brief, not the guide or its sample answers. A separate [SG13G2 lab](examples/layout/physical/README.md) demonstrates that a layout can pass DRC and LVS yet have unequal drain capacitances.

For **assistance**, include approved context that helps the designer. For **evaluation**, withhold what the solver must infer. A proxy can test a skill without producing a layout or sizes transferable to the original.

The [disclosure policy](skills/analog-sanitize/references/disclosure.md) limits what may come from the original: **L1** removes identity, **L2** also removes process and absolute parameter details, **L3** retains selected structural relationships, and **L4** retains approved semantics without the original graph. L1 and L2 still reveal topology. A full synthetic netlist at L4 is an independent exercise, not a renamed private circuit.

## Local review

Declare exactly which original facts may leave the trusted environment. In the [example policy](examples/sizing/policy.json), the input pair is named by role and width is a multiplier; source identifiers, connectivity, supply and process are excluded. Omitted fields are removed. The [privacy review](skills/analog-sanitize/references/privacy-review.md) checks combined disclosures across turns. The [utility review](skills/analog-sanitize/references/utility-review.md) asks whether a recipient can still do the job.

Keep the [review record](examples/sizing/review.json) separate from the recipient's brief. Two passes mean **human review**, not permission to send. A privacy failure blocks the draft. Other unresolved checks require revision. The optional [schemas](schemas/) describe file structure. Older unversioned files require [manual migration](docs/CONTRACTS.md). Use the local checker for cross-field conflicts:

```sh
python3 skills/analog-sanitize/scripts/validate_policy.py examples/sizing/policy.json \
  --candidate examples/sizing/brief.md --context examples/sizing/context.json \
  --review examples/sizing/review.json
```

For a new review, replace `--review examples/sizing/review.json` with `--fingerprint` before reviewing the exact inputs. A stale decision is rejected. See the [ledger and binding protocol](skills/analog-sanitize/references/disclosure.md). A fingerprint detects changes; it cannot interpret a brief or authenticate a decision.

## Optional measurement check

The [measurement adapter](skills/analog-sanitize/references/measurements.md) checks one design point without running a simulator. For the synthetic example, export a verified recorded point into a new private directory. A bound check rejects mixed rows and stale evidence; a comparison too close to call at the declared precision is `inconclusive`.

```sh
work=$(mktemp -d)
python3 -m tools.export_ota round_2 "$work/point"
python3 skills/analog-sanitize/scripts/check_measurements.py examples/two-stage-ota/source/limits.json \
  "$work/point/readings.csv" --evidence "$work/point/evidence.json"
```

Keep the expected run identities and evidence record on the owner side. Without `--evidence`, the old five-column format checks coverage and arithmetic only, not provenance. Missing or failed conditions suppress aggregate margins. Neither output is a release packet.

## Optional local term check

With Python 3.9+ and no third-party packages, check one UTF-8 draft against a private text file containing one literal per line:

```sh
python3 skills/analog-sanitize/scripts/check_terms.py --terms /private/terms.txt /candidate/brief.md
```

The checker reports line numbers, never the listed terms. It normalizes Unicode, removes formatting controls and matches case-insensitive substrings within each line. Standalone quantity entries such as `8 µm` also flag common engineering forms such as `8u` and `8e-6`. This conservative comparison ignores physical dimensions and may overmatch. It does not evaluate expressions, resolve parameters, detect structural disclosure or certify a release. Exit codes: `0` no listed hits, `1` matches, `2` invalid input.

This is a guided drafting and review workflow, not a netlist parser, simulator, optimizer or automatic anonymization guarantee. All examples are invented. Keep real designs outside the repository.

## Calibration

The [review calibration suite](calibration/README.md) prepares 16 synthetic cases with separate reviewer packets and evaluator labels. It checks disclosure misses, loss of engineering meaning, false blocks and unresolved evidence independently. The included tests use artificial controls, not model predictions. The separate [paired experiment](calibration/PAIRED.md) compares engineering decisions on original and sanitized contexts, using local model runs and separate identifier checks.

For nonpublic work start with the [owner-only pilot protocol](docs/PILOT.md). Its reconciliation tool checks declarations, not the underlying confidential evidence. No industrial validation is claimed.

## Project

[Roadmap and acceptance criteria](docs/ROADMAP.md) · [Changelog](CHANGELOG.md) · [Contributing notes](AGENTS.md) · [MIT license](LICENSE)

Run `python3 -m unittest discover -v` from the root. With development-only PyYAML and jsonschema installed, `python3 -m tools.release_check` tests a clean Git snapshot and verifies a deterministic standalone ZIP. See [local formats and packaging](docs/CONTRACTS.md) for the staged and optional file-output modes.

If you redistribute the Skill separately, include the copyright and permission notice.

# analog-sanitize

A portable Agent Skill for preparing analog IC design tasks for an external reviewer or AI. It keeps the circuit knowledge needed for the job and limits what the brief reveals about the original design.

For example, an outside designer can reason about **input-pair width, tail current and compensation** without seeing the real device names, absolute sizes or process. The owner maps proposed changes back to the original design and verifies them locally. See the [synthetic sizing input](examples/sizing/input.md) and [resulting brief](examples/sizing/brief.md).

## Try it

1. Copy the entire [`skills/analog-sanitize/`](skills/analog-sanitize/) folder into a skills location supported by your agent. Keep its references and scripts together. The core workflow requires no simulator or Python packages.
2. Start with the synthetic example below. For real designs, use **only a host and model provider authorized to process the original material**. An external agent that reads the original file has already received it.
3. Review the candidate locally. Share only the approved brief, never the working directory, private mapping or original conversation.

From this repository root:

> Use `analog-sanitize` on `examples/sizing/input.md`. Prepare an L3 sizing brief for design assistance. Keep the physical roles and signed margins. Do not include source names, absolute sizes or target values.

> 用 `analog-sanitize` 把 `examples/sizing/input.md` 整理成 L3 调参求助材料。保留器件作用、可调倍率和性能裕量，不暴露原始名称、尺寸和规格绝对值。

## Choose the task, purpose and disclosure level

| Task | Example | What the recipient can do |
|---|---|---|
| Analysis | [L2 current mirror](examples/analysis/brief.md) | Reason about headroom from disclosed connectivity |
| Behavioral | [L4 port description](examples/behavioral/brief.md) | Propose a model and validation plan from a port contract |
| Sizing | [L3 amplifier](examples/sizing/brief.md) | Suggest physically meaningful changes under multiple constraints |
| Layout | [L4 placement proxy](examples/layout/brief.md) | Infer matching and placement requirements on an independent circuit |

For **assistance**, include approved context that helps the designer. For **evaluation**, withhold what the solver must infer. A proxy can test a skill without producing a layout or sizes transferable to the original.

The [disclosure policy](skills/analog-sanitize/references/disclosure.md) limits what may come from the original: **L1** removes identity, **L2** also removes process and absolute parameter details, **L3** retains selected structural relationships, and **L4** retains approved semantics without the original graph. L1 and L2 still reveal topology. A full synthetic netlist at L4 is an independent exercise, not a renamed private circuit.

## Optional local check

With Python 3.9+ and no third-party packages, check one UTF-8 draft against a private text file containing one literal per line:

```sh
python3 skills/analog-sanitize/scripts/check_terms.py --terms /private/terms.txt /candidate/brief.md
```

The checker reports line numbers, never the listed terms. It uses Unicode normalization and case-insensitive substring matching within each line. Exit codes: `0` no listed hits, `1` matches, `2` invalid input. It cannot detect structural disclosure or certify a release. Run tests with `python3 -m unittest discover -s tests -v`.

This is a guided drafting and review workflow, not a netlist parser, simulator, optimizer or automatic anonymization guarantee. All examples are invented. Keep real designs outside the repository.

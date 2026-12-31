# Disclosure and review

## Select a ceiling for information about the original design

| Level | What may remain if authorized | What to withhold |
|---|---|---|
| L1 · Identity | Original connectivity, hierarchy and allowed electrical values | Project, customer, author, paths, original identifiers and comments |
| L2 · Technology | L1 connectivity with generic device classes and symbolic sizes or independent kit bindings | Foundry, process, proprietary models, exact original sizes and biases |
| L3 · Structure | Approved blocks, selected relationships, device groups and relative controls | Complete original connectivity, exact hierarchy, per-device tables and unique implementation details |
| L4 · Semantics | Function, interface roles, coarse behavior, approved semantic controls or a broad challenge description | Original graph, block wiring, hierarchy, distinctive architecture and private implementation |

These are disclosure limits, not a privacy guarantee. L1 and L2 expose topology. L3 may identify an architecture. At L4 an independent public circuit may have its own full topology; it must not encode the original graph. Do not obtain a proxy by permuting nodes, splitting devices or repartitioning the source.

## Build a local allowlist

1. Name the recipient, intended decision and actually needed evidence. Treat unapproved PDKs, model cards, proprietary rules and testbenches as private at every level.
2. For each needed fact choose **retain**, **generalize**, **replace independently** or **omit**. Do not assume that normalizing a value makes it safe. A ratio, pole pattern, unique corner or combination of hints can identify a design.
3. Keep any map to real names, controls and test cases on the trusted side, outside the candidate directory. Use fresh aliases per task and stable references within a task. Keep the output independent of private paths and files.

## Review before handoff

- Check prose, filenames, comments, continuations, model suffixes, expressions, paths, nested references, embedded results and metadata. Rebuild from permitted facts when a dialect or construct is unclear. Never pass through unknown statements.
- Compare against the source **as a whole**. Could the recipient reconstruct a withheld feature by combining the text, geometry, measurements, previous feedback or another brief? Coarsen or withhold it if so.
- Optional, only with permission on a trusted host: run `python3 scripts/check_terms.py --terms /private/terms.txt /candidate/brief.md` from the skill folder. Supply one literal per line. This checks known terms only; do not send the list or checker output. Investigate every hit locally.
- Check usefulness independently. Does the recipient have enough information to do the stated job without guessing a missing model, measurement or binding? If not, narrow the claim or stop. A natural-language description is not an executable netlist.
- For evaluation, remove solution hints and privileged reference data. For assistance, note which proposed changes still require local validation. Check all follow-up feedback under the same policy. Never label a draft safe for automatic publication.

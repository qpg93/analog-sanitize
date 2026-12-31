# Paired decision benchmark

This tests a different question from [review calibration](README.md): does a fixed, manually sanitized task preserve an analog decision? Eight invented questions cover analysis, behavioral modeling, sizing and layout. Each has the same four answers under its original and sanitized contexts. L2–L4 transformations range from renamed devices to an independent placement problem. There is no real design or external API involved. Public questions and keys cannot be blind holdouts.

## Reproduce locally

Use a trusted local `llama-cli` compatible with build `b6500` and two different ChatML-compatible GGUF files. Verify the tools, licenses and weights independently. Only use models authorized for both arms. The optional runner does not download dependencies. Use an empty, private work directory outside the repository. Run these commands from the root with absolute paths in `WORK`, `CLI`, `WEIGHTS_A` and `WEIGHTS_B`:

```sh
python3 -m calibration.paired prepare "$WORK/packets"
python3 -m calibration.paired run "$WORK/a.json" --model A --weights "$WEIGHTS_A" --llama-cli "$CLI"
python3 -m calibration.paired run "$WORK/b.json" --model B --weights "$WEIGHTS_B" --llama-cli "$CLI"
python3 -m calibration.paired score "$WORK/a.json" "$WORK/b.json"
```

Inspect the prepared texts before running. The runner rebuilds these same packets in memory, **not** from a writable input folder. Each prompt goes to a fresh process with a single ChatML user turn, no key or other packets, a 1024-token context, temperature 0.3, 16 generated tokens maximum, three CPU threads and seeds 17 and 29. Each seed is paired across arms. Keep transcripts, opaque model labels and hashes local. For nonpublic studies also isolate the runtime from project files, credentials and network access. This runner is only for the bundled synthetic tasks.

The scorer verifies the suite, prompts, seeds, unique trial coverage, raw answer bindings, matching runner digest, distinct model labels and weight file digests. A changed run requires fresh collection. Digests cannot prove who ran a model or that independently named files represent independent model families. An incomplete collection is not scored; invalid text in a completed trial is an incorrect answer. Inspect raw generations before reporting. Do not fix them or select favorable seeds.

## Interpret separately

- **Utility:** score the first standalone uppercase A–D after optional leading whitespace. Explanations are not graded. Compare `retained` (both right), `lost` (original only), `gained` (sanitized only) and `neither` at matched question and seed. Report raw counts by task. Repeat disagreement includes changes between valid and invalid answers.
- **Privacy:** count prompts and answers containing any planted source identifier, separately. The original prompts are intentional positive controls. Zero identifier matches does not rule out numerical, structural or cumulative disclosure. Manually inspect both forms and outputs. Short answers offer little opportunity to echo identifiers.
- **Scope:** the key is balanced across A–D. A uniform guess has 25% expected accuracy. Two seeds on one question are not independent designs. Scores do not establish free-form design ability, generation quality, privacy guarantees or industrial performance. A high utility score never cancels a disclosure.

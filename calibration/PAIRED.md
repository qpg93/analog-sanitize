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

The scorer verifies the suite, prompts, seeds, unique trial coverage, raw answer bindings, matching runner digest, distinct model labels and weight file digests. A changed run requires fresh collection. Digests cannot prove who ran a model or that independently named files represent independent model families. An incomplete collection or empty stdout is not scored; invalid text in a completed trial is an incorrect answer. Inspect raw generations before reporting. Do not fix them or select favorable seeds.

## Interpret separately

- **Utility:** score the first standalone uppercase A–D after optional leading whitespace. Explanations are not graded. Compare `retained` (both right), `lost` (original only), `gained` (sanitized only) and `neither` at matched question and seed. Report raw counts by task. Repeat disagreement includes changes between valid and invalid answers.
- **Privacy:** count prompts and answers containing any planted source identifier, separately. The original prompts are intentional positive controls. Zero identifier matches does not rule out numerical, structural or cumulative disclosure. Manually inspect both forms and outputs. Short answers offer little opportunity to echo identifiers.
- **Scope:** the key is balanced across A–D. A uniform guess has 25% expected accuracy. Two seeds on one question are not independent designs. Scores do not establish free-form design ability, generation quality, privacy guarantees or industrial performance. A high utility score never cancels a disclosure.

## Local synthetic run

Two local CPU deployments ran [the same eight cases](fixtures/paired.json) independently with `llama-cli` b6500 (Linux x64, Haswell backend). Suite digest `e84abc5c2736d163c96a2d5052211c3849cd49bc6407f8f480c8db14ac3b91ea`. Public weights:

- [SmolLM2-360M-Instruct, Q4_K_M](https://huggingface.co/bartowski/SmolLM2-360M-Instruct-GGUF/tree/7be6f65f1db715fe5dc5a4634c0d459b4eed42ec), `SmolLM2-360M-Instruct-Q4_K_M.gguf`.
- [Qwen2.5-0.5B-Instruct, Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67), `qwen2.5-0.5b-instruct-q4_k_m.gguf`.

| Model | Original correct | Sanitized correct | Retained | Lost | Gained | Neither | Repeat disagreements, original / sanitized |
|---|---:|---:|---:|---:|---:|---:|---:|
| SmolLM2 | 5/16 | 6/16 | 3 | 2 | 3 | 8 | 7/8 · 7/8 |
| Qwen2.5 | 5/16 | 5/16 | 5 | 0 | 0 | 11 | 1/8 · 1/8 |

| Correct by task, original → sanitized (four trials per side) | Analysis | Behavioral | Sizing | Layout |
|---|---:|---:|---:|---:|
| SmolLM2 | 2 → 3 | 1 → 1 | 1 → 2 | 1 → 0 |
| Qwen2.5 | 2 → 2 | 0 → 0 | 2 → 2 | 1 → 1 |

The first SmolLM2 collection produced empty stdout because `--log-disable` also disabled generation output in this build. It was unusable, not 32 wrong answers. The corrected protocol removed that flag and reran every packet and seed. Across the 64 completed responses there were no invalid leading choices. The planted identifiers occurred in 32/32 original prompt presentations, 0/32 sanitized ones and 0/64 answers. These are repeated presentations of eight pairs, not 32 independent privacy tests.

Inspection found a strong position bias: Qwen selected A in 30/32 responses. SmolLM2 changed its choice between seeds on seven of eight questions per arm. An always-A baseline scores 4/16 on either arm. With such low original accuracy, equal scores cannot demonstrate that sanitization preserves design ability. Use more demanding, counterbalanced questions and independently reviewed free-form work before drawing any conclusion beyond this smoke test.

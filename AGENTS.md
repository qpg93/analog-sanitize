# Working on analog-sanitize

- Use English for all public content, including documentation, fixtures, code comments, issues and commit messages.
- Use only invented, redistributable examples. Keep real netlists, PDKs, measurements, private bindings, transcripts and evaluation runs outside the repository. Review staged files, not just ignore rules.
- Keep `skills/analog-sanitize/` independently copyable. Do not require a simulator, network access or repository-level files for the core workflow.
- Keep privileged review material separate from recipient briefs. Never present a checker pass as release approval, a target as a measurement, or a proxy result as original-design verification.
- Run `python3 -m unittest discover -v` and `git diff --cached --check` before a commit. Test changed scripts with both positive and negative examples. Update the roadmap and changelog when capabilities change.
- When asked to publish work, use coherent tested commits, verify the upstream and confirm the remote revision after pushing. Do not force-push or tag a release without explicit authorization.

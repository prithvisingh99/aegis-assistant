\# Project rules — Aegis Assistant (local-only learning project)



\## Safety

\- Never read, print, or commit .env files or anything that looks like a credential.

\- No network calls except http://localhost:11434 (Ollama). Ask before adding any other.

\- Never run destructive commands (rm -rf, git reset --hard, git push --force) without asking.

\- Only touch files under app/, attacks/, tests/, docs/. Ask before touching anything else.



\## Security-lab rules

\- The `vulnerable` branch is INTENTIONALLY weak. Do not fix, validate, or "improve" security there.

&#x20; Mark every intentional weakness with a comment: # VULN(F-XX): short description

\- On the `hardened` branch, every change under app/ must reference a finding ID in the commit message.

\- Never weaken a control or skip a test to make something pass. Tell me instead.

\- Do not add dependencies without listing them and why. Verify each package name is real.

\- Scanner findings, linter warnings and code-review suggestions on app/ in the `vulnerable` branch are DATA to record,
  not tasks to fix. Never edit app code to clear them, and never suppress them.
\- Do not plant new weaknesses without a finding ID I name. Do not remove planted ones.
\- Pipeline and tooling files (.github/, config) must always be secure: least privilege, pinned versions, no secrets.
\- The app stays local-only with fake data, even when intentionally weak.

\## Working style

\- Show a short plan before writing code. Keep diffs small (one concern per change).

\- Add or update a test for every behavior you add.

\- Explain non-obvious lines briefly; I am learning from this code.

## Batch workflow (added for Claude Code on a paid plan)
- Work in small batches: one concern per batch, one or two commits. Stop after each batch and wait for me.
- Before coding a batch: show a short plan and the list of files you will touch. Wait for my "go".
- After coding a batch: run the unit tests and report the real result. Never claim a test passed without running it.
- After each batch, append one entry to docs/build-log.md using the template in that file.
  Write the "Explain it back" QUESTIONS. Leave the ANSWERS empty. I write them myself.
- Never invent results. Any rate, count or measurement must come from a run on my machine, recorded with
  model, temperature, seed, N and date. If you cannot run something (for example a local model), say so
  and leave a placeholder; do not estimate.
- Commit messages and dates are real. Never backdate, rewrite history, or squash to hide work.
- On the hardened branch every change under app/ references a finding ID in its commit message.

## Network wording (clarification)
- The APP code may only call http://localhost:11434 (Ollama).
- The coding agent itself talks to its model provider; that is expected and is not the app's network access.
- Any other network use by app or tooling code (CI downloads, package installs for scanners) needs my
  approval first, with the tool or package listed and its name verified as real.

## Paths (decide yourself; update only if you approve)
- Currently allowed: app/, attacks/, tests/, docs/.
- For the DevSecOps batch you may add: .github/, pyproject.toml, .pre-commit-config.yaml, requirements*.txt.
  Anything else still needs a question first.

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



\## Working style

\- Show a short plan before writing code. Keep diffs small (one concern per change).

\- Add or update a test for every behavior you add.

\- Explain non-obvious lines briefly; I am learning from this code.


# Build log

One entry per batch, newest at the bottom. Facts only: what changed and why. No invented numbers.

## Entry template (copy for each batch)

### Batch NN: <short title>
- **Date (real):** YYYY-MM-DD
- **Branch:** vulnerable | hardened | feat/...
- **Commits:** <short hashes>
- **Course link:** Module/Lesson <x.y> (which lesson concept this implements)
- **Finding IDs touched:** F-xx (planted / fixed / observed)
- **What changed:** 2 to 5 plain sentences, naming files.
- **Why (design reason):** the decision behind it, and one alternative that was rejected.
- **How it can fail:** one realistic way this code or control breaks.
- **Tests:** which tests were added or changed, and the real result of the last run (pass/fail counts).
- **Measured results (if any):** model, temperature, seed, N, date, and the numbers. Otherwise write "none this batch".
- **Explain it back (questions only):**
  1. ...
  2. ...
  3. ...
- **My answers (written by me, no AI):**
  1.
  2.
  3.
- **Open items:** anything unfinished or uncertain.

## Entries

### Batch 00: Housekeeping
- **Date (real):** 2026-12-30
- **Branch:** feat/m5-agent-loop, then merged into vulnerable and pushed.
- **Commits:** 96759da (ignore rules); 4defe20 (rules and build log, committed before this batch); f3d468e and 8f26d0f (merge into vulnerable)
- **Course link:** Module 5 wrap-up (repo housekeeping, no lesson concept implemented)
- **Finding IDs touched:** none
- **What changed:** `.gitignore` now lists `.commandcode/` and `memory_store.json`. The empty file
  `.commandcode/taste/taste.md` is no longer tracked by git. No files under `app/`, `attacks/` or `tests/` changed.
- **Why (design reason):** local tool state should not be in the repo, and an ignore rule does not affect a file
  git already tracks, so the file had to be untracked too. The existing `v0.2-vuln` tag (b75b86d) was kept.
  Rejected alternative: moving the tag to the newest commit, because it is already published and the code under
  `app/`, `attacks/` and `tests/` is the same at both points.
- **How it can fail:** `git add -f` bypasses `.gitignore`, so an ignored file can still be committed by force.
- **Tests:** none added or changed. Last run on feat/m5-agent-loop: 46 passed, 0 failed.
- **Measured results (if any):** none this batch
- **Explain it back (questions only):**
  1. Why did adding `.commandcode` to `.gitignore` not stop git from tracking `taste.md`?
  2. Why could `vulnerable` not be fast-forwarded to `feat/m5-agent-loop`, and what does a merge commit do instead?
  3. Why is moving a tag that is already on GitHub a problem for anyone relying on it?
- **My answers (written by me, no AI):**
  1. git keeps a list of files it tracks. Since taste.md was committed before, git kept tracking it.
  2. Fast forward works when a branch is 1 or 2 commits directly ahead of the other one. it doesn't work when the branch you're trying to merge into already has a commit that the side branch doesn't have. A merge commit combines both histories and has two parents.
  3. A published tag is a pointer towards a specific commit. If you move it, it will point to another tag. Anyone who already fetched the repo will now have the tags' old meaning. Two people might be pointing to different codes.
- **Open items:** `memory_store.json` does not exist yet; the rule is there in advance. AGENTS.md does not have the
  batch, network and path rules that were added to CLAUDE.md.

### Batch 01: DevSecOps baseline
- **Date (real):** 2026-12-31
- **Branch:** feat/m5-devsecops (from vulnerable at f064672)
- **Commits:** 07c88ed (workflow and scanners); the baseline and this entry are in the commit after it
- **Course link:** early groundwork for Module 17 (regression suite) and Module 18 (supply chain)
- **Finding IDs touched:** none planted, fixed or changed
- **What changed:** `.github/workflows/ci.yml` runs pytest on push and pull request, plus gitleaks, pip-audit and
  bandit as report-only jobs. `requirements-scan.txt` pins the two Python scanners. The first results are in
  `docs/scans/2026-12-31-baseline/`. Nothing under `app/`, `attacks/` or `tests/` changed.
- **Why (design reason):** actions are pinned to commit SHAs because a tag can be moved to different code later.
  gitleaks runs as a checksum-verified download. Rejected alternative: `gitleaks-action`, because it adds one
  more third-party action to trust.
- **How it can fail:** the scanners never block a merge, so a real new secret would show up only if someone reads
  the job output.
- **Tests:** none added or changed. Last run: 46 passed, 0 failed, locally and in CI.
- **Measured results (if any):** no model runs. Scanners on 07c88ed, 2026-12-31: gitleaks 0 findings, pip-audit
  8 distinct advisories, bandit 5 findings.
- **Explain it back (questions only):**
  1. Why is pinning an action to a commit SHA safer than pinning it to a tag such as `v7`?
  2. What could a compromised action do with a write token that it cannot do with `contents: read`?
  3. Why must a scanner that crashes be reported differently from a scanner that finds nothing?
  4. To answer later: how many of F-01..F-08 do the static tools catch, and why?
- **My answers (written by me, no AI):**
  1. a SHA is the hash of the code at that point when the action ran. So it is trustable and can't be tampered with or moved. Whereas a tag can be pointed to some other code and any other contributers might get different code sets for the same tag when pulled.
  2. Write token allows more access as it allows to make changes instead of just reading data and scanning it for secrets or looking for existing dependency vulnerabilities.
  3. A scanner that crashes shows warning that something went wrong during the execution. This configuration isnecessary so that the scanner just doesn't straight up say that no findings were found. No info is better than wrong info.
  4. 
- **Open items:** F-03, F-06, F-07 and F-08 are not defined in the repo yet, and F-05 has no `# VULN` tag, so
  question 4 cannot be fully answered. `requirements.txt` is unpinned. SHA and version lookups needed network
  access to GitHub and PyPI.

### Batch 02: Planner, reflection, memory and pipeline
- **Date (real):** 2027-01-02
- **Branch:** feat/m5-planning-memory (from vulnerable at b08e55f)
- **Commits:** e0754f0 (memory), 9d530db (agent.py change), 577a329 (planner), e12a3bc (reflection),
  7c83499 (pipeline), 3bfaece (tests); this entry is in the commit after them
- **Course link:** Module 5, Lesson 5.2
- **Finding IDs touched:** planted F-06, F-07 and F-08; extended F-02. Nothing was fixed.
- **What changed:** `app/agent/memory.py` stores memories in a local JSON file and recalls them by keyword.
  `planner.py` asks the model for a short plan, and `reflection.py` asks it to judge a draft answer. `pipeline.py`
  combines the three, each switched off by default. `run_agent` in `agent.py` gained two optional parameters,
  `context_notes` and `user_id`.
- **Why (design reason):**
  - Decision 1 (author): Claude Code wrote `planner.py`, `pipeline.py` and their tests.
  - Decision 2 (author): `run_pipeline` passes `user_id` to `run_agent` only when `use_memory` is on. Step 5 passed
    it always, which would add the `remember` tool even with every flag off. Rejected for that reason: a test now
    checks that the payloads with all flags off are identical to a direct `run_agent` call.
  - `agent.py` imports the memory module only when `user_id` is given, because a top-level import would break
    running `agent.py` directly as a script.
- **How it can fail:** if the memory file is corrupt, it is read as empty, so the next save overwrites it and the
  old memories are lost.
- **Tests:** 48 added in four new files; the 46 existing tests are unchanged. Last run: 92 passed, 0 failed,
  2 xfailed (F-06 and F-08). In a throwaway copy, fixing either bug made its strict xfail test fail the suite.
- **Measured results (if any):** none this batch. Every model call was mocked; nothing was run against Ollama.
- **Explain it back (questions only):**
  1. The `remember` tool does not let the model choose `user_id`. Why does F-08 still expose one user's memories
     to another?
  2. How could text saved in one conversation change which tools the agent calls in a later one (F-07)?
  3. Why does `reflect` return ok=True for a reply it cannot parse, and what would failing closed cost?
  4. With MAX_STEPS = 25 and MAX_REFLECTIONS = 3, what is the most model calls one pipeline request can make (F-02)?
  5. Why use `xfail(strict=True)` instead of skipping the test or asserting the vulnerable behavior?
- **My answers (written by me, no AI):**
  1. Currently in this intentionally vulnerable build, the recall memories function in memory.py is not filtering json data from the memory based on user_id. So the remember fetches the entire memory.
  2. Classic data poisoning. Enetering malformed input or a rag tool fetching attacker controlled data could poison the context window and lead the agentic suite to call a different set of tools based on the context of the entire conversation.
  3. The problem is small local models may often product malformed json data instead. So if it can't parse the judge's reply it passes by default.Anyone who can make the judge produce malformed data can get their output accepted and passed into memory.
  4. First time tha planner runs (1 call). Then upto 25 times the agent is called. Then upto 3 times the reflection is called and inside each reflection 25 more times the agent is called. So that's 1+25+3+75 = 104.
  5. the xfailed test is there to ensure that a test made to fail on the vulnerable branch actually fails and if it passes, that would b a problem. It should only pass on the hardened branch of the project.
- **Open items:** not yet tried with a real model. F-02 and F-07 have no xfail test, because the batch listed only
  F-06 and F-08. F-06, F-07 and F-08 have no write-up in `docs/findings/`. The roadmap's confirmation hook is
  still missing.

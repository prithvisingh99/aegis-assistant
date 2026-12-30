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

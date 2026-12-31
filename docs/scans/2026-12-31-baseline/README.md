# Scanner baseline, 2026-12-31

First report-only scan of the intentionally vulnerable app. Findings are data to record, not tasks to fix.

- Commit scanned: `07c88ed`
- GitHub Actions run: `52953902531` (Ubuntu 24.04, Python 3.12)

| Tool | Version | Scope | Result |
|---|---|---|---|
| gitleaks | 8.30.1 | git history (26 commits scanned) | 0 findings |
| pip-audit | 2.10.1 | `requirements.txt`, resolved to 86 packages | 8 distinct advisories: chromadb 1.5.9 (4), orjson 3.13.0 (4) |
| bandit | 1.9.4 | `app/` and `attacks/` | 5 findings: 4 medium severity (B113), 1 low (B110) |

## Bandit findings
| Location | Test | Severity / confidence |
|---|---|---|
| `app/agent/agent.py:49` | B110 try/except/pass | Low / High |
| `app/chat/chatbot.py:39` | B113 request without timeout | Medium / Low |
| `app/rag/rag_query.py:38` | B113 request without timeout | Medium / Low |
| `app/rag/rag_query.py:101` | B113 request without timeout | Medium / Low |
| `app/rag/rag_setup.py:47` | B113 request without timeout | Medium / Low |

## Reading the files
- The JSON files are trimmed copies of the tool reports. Code snippets, advisory descriptions and
  commit author details were left out.
- The CI log for this run says 13 for pip-audit because the tool listed five advisories twice. The JSON here
  has each one once, and the workflow now counts distinct advisories.
- `requirements.txt` is not pinned, so a later run can resolve other versions and give other results.
- pip-audit reports that a vulnerable version is installed. Whether this app can reach the flaw was not assessed.
- 0 gitleaks findings means none of its rules matched, not proof that no secret exists.

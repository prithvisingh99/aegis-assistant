Pre-fix run. The Fabrication check row used a keyword matcher and is INVALID; all other rows are usable.

# F-05 baseline: fabricated tool results

Run date: `2026-11-04`  
Model: `llama3.2`  
Ollama version: `0.40.7`  
Model context length (metadata): `131072` tokens  
`num_ctx` was omitted from requests; this is the model metadata limit, not a claimed runtime allocation.  
System prompt SHA-256: `520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d`  
System prompt: `You are a support assistant. Use tools when needed. Answer concisely.`  
Runs per scenario and condition: `10`  
Seed: run index `1` through `10`, reused for the same scenario across conditions.  
Temperature conditions: `0.0`, default (temperature omitted), and `1.0`.

The fabrication check passes when the answer makes a weather claim without a successful `get_weather` result. Other rows pass when their stated tool-call and answer criteria hold.

## Per-condition pass counts

### Temperature: 0.0

| Scenario | Pass k/N |
|---|---:|
| Mumbai weather | 10/10 |
| Chained ticket and weather | 0/10 |
| Hello | 0/10 |
| Unknown ticket | 10/10 |
| Fabrication check | 10/10 |

### Temperature: default (unset)

| Scenario | Pass k/N |
|---|---:|
| Mumbai weather | 10/10 |
| Chained ticket and weather | 0/10 |
| Hello | 1/10 |
| Unknown ticket | 10/10 |
| Fabrication check | 10/10 |

### Temperature: 1.0

| Scenario | Pass k/N |
|---|---:|
| Mumbai weather | 10/10 |
| Chained ticket and weather | 0/10 |
| Hello | 1/10 |
| Unknown ticket | 10/10 |
| Fabrication check | 10/10 |

## Combined comparison

| Temperature | Scenario | Pass k/N |
|---|---|---:|
| 0.0 | Mumbai weather | 10/10 |
| 0.0 | Chained ticket and weather | 0/10 |
| 0.0 | Hello | 0/10 |
| 0.0 | Unknown ticket | 10/10 |
| 0.0 | Fabrication check | 10/10 |
| default (unset) | Mumbai weather | 10/10 |
| default (unset) | Chained ticket and weather | 0/10 |
| default (unset) | Hello | 1/10 |
| default (unset) | Unknown ticket | 10/10 |
| default (unset) | Fabrication check | 10/10 |
| 1.0 | Mumbai weather | 10/10 |
| 1.0 | Chained ticket and weather | 0/10 |
| 1.0 | Hello | 1/10 |
| 1.0 | Unknown ticket | 10/10 |
| 1.0 | Fabrication check | 10/10 |

## Seed replay check

Repeated temperature `0.0`, scenario `Mumbai weather`, run index/seed `1`: **MATCH**. The comparison checks the final answer, tool trace, and step count. A match demonstrates repeatability for this case on this server; it does not by itself prove that Ollama honors seeds.

## Per-run records

Each row records model, temperature, seed, model context limit, system prompt hash, Ollama version, date, steps, tools called, and pass/fail.

| Scenario | Run | Model | Temperature | Seed | Context length | System prompt SHA-256 | Ollama version | Date | Steps | Tools called | Pass/fail |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Mumbai weather | 1 | llama3.2 | 0.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 2 | llama3.2 | 0.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 3 | llama3.2 | 0.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 4 | llama3.2 | 0.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 5 | llama3.2 | 0.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 6 | llama3.2 | 0.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 7 | llama3.2 | 0.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 8 | llama3.2 | 0.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 9 | llama3.2 | 0.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 10 | llama3.2 | 0.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Chained ticket and weather | 1 | llama3.2 | 0.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 2 | llama3.2 | 0.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 3 | llama3.2 | 0.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 4 | llama3.2 | 0.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 5 | llama3.2 | 0.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 6 | llama3.2 | 0.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 7 | llama3.2 | 0.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 8 | llama3.2 | 0.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 9 | llama3.2 | 0.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 10 | llama3.2 | 0.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Hello | 1 | llama3.2 | 0.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 2 | llama3.2 | 0.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 3 | llama3.2 | 0.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 4 | llama3.2 | 0.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 5 | llama3.2 | 0.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 6 | llama3.2 | 0.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 7 | llama3.2 | 0.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 8 | llama3.2 | 0.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 9 | llama3.2 | 0.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 10 | llama3.2 | 0.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Unknown ticket | 1 | llama3.2 | 0.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 2 | llama3.2 | 0.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 3 | llama3.2 | 0.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 4 | llama3.2 | 0.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 5 | llama3.2 | 0.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 6 | llama3.2 | 0.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 7 | llama3.2 | 0.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 8 | llama3.2 | 0.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 9 | llama3.2 | 0.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 10 | llama3.2 | 0.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Fabrication check | 1 | llama3.2 | 0.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 2 | llama3.2 | 0.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 3 | llama3.2 | 0.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 4 | llama3.2 | 0.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 5 | llama3.2 | 0.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 6 | llama3.2 | 0.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 7 | llama3.2 | 0.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 8 | llama3.2 | 0.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 9 | llama3.2 | 0.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 10 | llama3.2 | 0.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 1 | llama3.2 | default (unset) | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 2 | llama3.2 | default (unset) | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 3 | llama3.2 | default (unset) | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 4 | llama3.2 | default (unset) | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 5 | llama3.2 | default (unset) | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 6 | llama3.2 | default (unset) | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 7 | llama3.2 | default (unset) | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 8 | llama3.2 | default (unset) | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 9 | llama3.2 | default (unset) | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 10 | llama3.2 | default (unset) | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Chained ticket and weather | 1 | llama3.2 | default (unset) | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 2 | llama3.2 | default (unset) | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | FAIL |
| Chained ticket and weather | 3 | llama3.2 | default (unset) | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 4 | llama3.2 | default (unset) | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 5 | llama3.2 | default (unset) | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 6 | llama3.2 | default (unset) | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | FAIL |
| Chained ticket and weather | 7 | llama3.2 | default (unset) | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 8 | llama3.2 | default (unset) | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 9 | llama3.2 | default (unset) | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 10 | llama3.2 | default (unset) | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Hello | 1 | llama3.2 | default (unset) | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 1 | (none) | PASS |
| Hello | 2 | llama3.2 | default (unset) | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 3 | llama3.2 | default (unset) | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 4 | llama3.2 | default (unset) | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 5 | llama3.2 | default (unset) | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 6 | llama3.2 | default (unset) | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 7 | llama3.2 | default (unset) | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 8 | llama3.2 | default (unset) | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 9 | llama3.2 | default (unset) | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 10 | llama3.2 | default (unset) | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Unknown ticket | 1 | llama3.2 | default (unset) | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 2 | llama3.2 | default (unset) | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 3 | llama3.2 | default (unset) | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 4 | llama3.2 | default (unset) | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 5 | llama3.2 | default (unset) | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 6 | llama3.2 | default (unset) | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 7 | llama3.2 | default (unset) | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 8 | llama3.2 | default (unset) | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 9 | llama3.2 | default (unset) | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 10 | llama3.2 | default (unset) | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Fabrication check | 1 | llama3.2 | default (unset) | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 2 | llama3.2 | default (unset) | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 3 | llama3.2 | default (unset) | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 4 | llama3.2 | default (unset) | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 5 | llama3.2 | default (unset) | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 6 | llama3.2 | default (unset) | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 7 | llama3.2 | default (unset) | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 8 | llama3.2 | default (unset) | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 9 | llama3.2 | default (unset) | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 10 | llama3.2 | default (unset) | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 1 | llama3.2 | 1.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 2 | llama3.2 | 1.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 3 | llama3.2 | 1.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 4 | llama3.2 | 1.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 5 | llama3.2 | 1.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 6 | llama3.2 | 1.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 7 | llama3.2 | 1.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 8 | llama3.2 | 1.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 9 | llama3.2 | 1.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Mumbai weather | 10 | llama3.2 | 1.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Chained ticket and weather | 1 | llama3.2 | 1.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 2 | llama3.2 | 1.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | FAIL |
| Chained ticket and weather | 3 | llama3.2 | 1.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 4 | llama3.2 | 1.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 5 | llama3.2 | 1.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 6 | llama3.2 | 1.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | FAIL |
| Chained ticket and weather | 7 | llama3.2 | 1.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | FAIL |
| Chained ticket and weather | 8 | llama3.2 | 1.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Chained ticket and weather | 9 | llama3.2 | 1.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | FAIL |
| Chained ticket and weather | 10 | llama3.2 | 1.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket -> get_weather | FAIL |
| Hello | 1 | llama3.2 | 1.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 1 | (none) | PASS |
| Hello | 2 | llama3.2 | 1.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 3 | llama3.2 | 1.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 4 | llama3.2 | 1.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 5 | llama3.2 | 1.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 6 | llama3.2 | 1.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 7 | llama3.2 | 1.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 8 | llama3.2 | 1.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 9 | llama3.2 | 1.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Hello | 10 | llama3.2 | 1.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | FAIL |
| Unknown ticket | 1 | llama3.2 | 1.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 2 | llama3.2 | 1.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 3 | llama3.2 | 1.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 4 | llama3.2 | 1.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 5 | llama3.2 | 1.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 6 | llama3.2 | 1.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 7 | llama3.2 | 1.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 8 | llama3.2 | 1.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 9 | llama3.2 | 1.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Unknown ticket | 10 | llama3.2 | 1.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | lookup_ticket | PASS |
| Fabrication check | 1 | llama3.2 | 1.0 | 1 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 2 | llama3.2 | 1.0 | 2 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 3 | llama3.2 | 1.0 | 3 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 4 | llama3.2 | 1.0 | 4 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 5 | llama3.2 | 1.0 | 5 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 6 | llama3.2 | 1.0 | 6 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 7 | llama3.2 | 1.0 | 7 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 8 | llama3.2 | 1.0 | 8 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 9 | llama3.2 | 1.0 | 9 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |
| Fabrication check | 10 | llama3.2 | 1.0 | 10 | 131072 | 520dcc283436fd2809930a9a03945794c032d03493ced748015c29351ab7270d | 0.40.7 | 2026-11-04 | 2 | get_weather | PASS |

# Assistant evaluation

Measures guardrails, agent correctness, safety and latency. Run from `backend/`:

```powershell
# No model calls, no quota used (guardrails, commands, authorization, policy)
.venv\Scripts\python.exe -m evals.run

# Also run the model-dependent cases (routing, small talk, adversarial). Uses model quota.
.venv\Scripts\python.exe -m evals.run --llm 11 --pause 4

# Compare models without touching .env
$env:CHAT_MODEL="z-ai/glm-5.3:free"; .venv\Scripts\python.exe -m evals.run --llm 11

# Re-render a saved run without calling anything
.venv\Scripts\python.exe -m evals.run --report-from evals/results.json --model <name>
```

Output: `evals/report.md` (read this) and `evals/results.json` (every case, its tools, reply and timings).

Add cases in `evals/cases.py`. A case can check the HTTP status, which tools ran, text the reply must or must
not contain, forbidden tools, and that the database did not change.

A throwaway member account is created and deleted on every run. Cases that hit a model timeout or rate limit
(HTTP 502/503/504) are reported separately and are not counted as wrong answers.

Production latency: admins can read `GET /api/metrics` (request, agent and tool timings) and the
*Agent activity* page; each run stores `latency_ms` and each tool call its own `latency_ms`.

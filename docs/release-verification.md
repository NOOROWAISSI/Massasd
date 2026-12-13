# Release verification

## Automated checks
Run `python -m unittest discover -v`, `node test_atlas_v44.cjs` and `node test_atlas_v45.cjs`. CI checks Windows and Linux. Mock-based tests do not certify live model accuracy.

## Live acceptance tests (not yet certified)
Start Ollama with gemma3:4b and run START-MASAD.bat. Use Chrome or Edge.

| Scenario | Acceptance criteria |
| --- | --- |
| Maqluba, Arabic, from scratch | Layer vegetables, meat and rice; sensible stock ratio; no invented blend formula; clear cooking steps |
| Musakhan, Dutch | Correct sumac/onion/bread technique; understandable Dutch |
| New dish outside references | Useful recipe, sensible quantities, uncertainty stated |
| Six servings, no eggplant | Respect serving count and exclusion; no stale cache response |
| Unknown branded blend composition | State that manufacturer formula is unknown |
| Voice cooking, AR/EN/NL | Ask first question, hear response, automatic listening, follow-up retains context; pause/end stop listening |
| Cache | Repeat eligible general query, inspect /api/cache-status; restart and repeat; distinguish reference and generated answers |
| Concurrent requests | Run several clients with identical and distinct queries; observe coalescing, bounded waiting, graceful overload, and recovery |
| Responsive UI | Check 1366x768, 1920x1080, tablet and mobile; no clipped controls; Arabic RTL and readable translations |
| Personal constraints | Allergy, dietary and private conversation data never reused across users |

Record model version, hardware, response latency, cache status, screenshots and actual pass/fail. Food safety and allergen claims require independent review; never infer commercial blend ingredients.

## Deployment gates
The development server binds locally and is not a production web server. Before a commercial launch:
- Choose a hosting machine and measure actual inference throughput, memory and GPU utilization.
- Use a production HTTP application server or audited gateway, HTTPS, authentication where appropriate, per-client rate limits and request size limits.
- Serve only approved static assets; never expose source, test, cache or configuration files.
- Keep Ollama on a private network, not directly exposed to the internet.
- Store SQLite on persistent local storage; backup and restore test; use a shared database/cache if deploying multiple instances.
- Add monitoring, timeouts, incident recovery, privacy disclosures and accessibility checks.
- Obtain brand/product data approval and validate recipes and food safety with qualified reviewers.
- Obtain approval for hosting cost/domain and perform load testing before going live.

No production hosting or real-device acceptance is implied by a passing CI run.

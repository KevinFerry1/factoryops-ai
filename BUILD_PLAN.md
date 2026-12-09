# Implementation plan

## Phase 0 — First working Python AI feature (1–2 focused sessions)
1. Create a local Python virtual environment; initialize Git and `.gitignore`.
2. Use Ollama locally and check its API and hardware requirements.
3. Install Ollama, download a local model, and add a tiny CLI that submits a synthetic maintenance note.
4. Define a Pydantic response schema (machine ID, observations, candidate causes, cited IDs, caveats).
5. Validate output. Add one failure case and a mock-based unit test.
**Done when:** A model analyzes a fake record into validated JSON. Can explain every line.

## Phase 1 — Backend and synthetic data
1. Start Django and DRF; use SQLite initially or PostgreSQL immediately if convenient.
2. Define Machine, MaintenanceEvent, and AnalysisRun models.
3. Add 3–5 machines, 20–30 events, and a few seeded failure patterns.
4. Build GET /api/equipment/{id}/history and POST /api/analysis endpoints.
5. Enforce read-only access and validated machine IDs.
**Done when:** An API can return authorized maintenance history for a specific machine.

## Phase 2 — Controlled tool calling
1. Expose an approved `get_maintenance_history(machine_id)` application function.
2. Register its schema with the LLM tool interface.
3. Validate arguments, authorize retrieval, cap tool calls, and return sanitized records.
4. Add tests for missing equipment, invalid arguments and repeated tool calls.
**Done when:** A question can trigger a controlled lookup and grounded response.

## Phase 3 — RAG with technical manuals
1. Add 2–3 synthetic maintenance manuals as plain text first, then PDF if useful.
2. Parse/chunk records; retain document/page/chunk IDs.
3. Implement basic text search before embeddings; then add embedding search with pgvector if warranted.
4. Retrieve small relevant excerpts and attach source IDs to the answer.
5. Verify evidence IDs exist; warn when evidence is weak or absent.
**Done when:** Answers reference actual retrieved synthetic records, not invented citations.

## Phase 4 — Angular UX
1. Simple machine picker, history view, and question box.
2. Show answer, evidence links, caveats, loading and error states.
3. Keep UI understandable rather than focusing on visual polish.
**Done when:** Demo works end-to-end for a newcomer.

## Phase 5 — Reliability and portfolio
1. Create 15–25 evaluation questions (answerable, unanswerable, misleading and adversarial).
2. Test retrieval accuracy, unsupported claims, citation correctness, latency and cost.
3. Add logging without secrets/sensitive payloads, bounded retries, rate limits and authorization.
4. Docker Compose; automated tests; deployment guide; demo video; architecture diagram.
5. Document design tradeoffs and what you'd improve for true industrial production.
**Done when:** Can defend how it fails safely, not just show a successful demo.

## Scope guardrails
- Build one vertical slice first. Don't spend days scaffolding a large repo before making an API call.
- Never claim real production experience from this portfolio exercise.
- No automatic changes to physical equipment. Any suggested maintenance action requires human review.
- Don't rely on LLM-generated claims about failure causes without evidence.
- Compare LLM spend and reserve a small testing budget before enabling batch processing.

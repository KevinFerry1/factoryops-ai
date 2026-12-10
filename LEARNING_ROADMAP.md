# Learning roadmap

Check items as you can explain AND demonstrate them, not merely recognize the term.

## Priority A — Before adding complexity
- [ ] LLM API request/response, system/developer/user messages, tokens, context windows, token-based costs
- [ ] Temperature / nondeterminism and limits of model factual reliability
- [ ] Structured Outputs (JSON Schema) and application-side validation
- [ ] Tool/function calling: model requests a tool, application validates and executes it, model uses the result
- [ ] Environment variables, API key protection, bounded requests and timeouts
- [ ] Error handling, refusal, malformed data, retry/backoff and rate limits

## Priority B — Real-world data integration
- [ ] Modeling equipment, failures, maintenance events and data provenance in SQL
- [ ] RAG: ingestion, parsing, chunking, embedding, retrieval, citations
- [ ] Lexical vs semantic search; hybrid search; ranking relevance
- [ ] Grounding: distinguish source facts from inference and unsupported claims
- [ ] Token budgeting and limiting retrieved context
- [ ] Prompt injection, authorization, tenant separation and untrusted documents

## Priority C — Production-oriented engineering
- [ ] Orchestration / agent loops with strict limits and approved tools
- [ ] Evaluation dataset with pass/fail rubrics, accuracy and citation checks
- [ ] Structured observability: request ID, latency, tool failures, token usage and approximate cost
- [ ] Security: authentication, RBAC, document permissions, rate limits, secrets, upload limits
- [ ] Unit tests, integration tests, mocked LLM calls and end-to-end smoke tests
- [ ] Docker Compose, CI, deployments and operating documentation

## Priority D — Optional extras after MVP
- [ ] pgvector and approximate nearest neighbor search
- [ ] Async ingestion and background jobs
- [ ] Neo4j graph relationships between parts, machines, failures, inspections
- [ ] Evaluate a React/Next.js frontend variant for interview familiarity
- [ ] Cloud deployment with monitoring and spending safeguards

## Suggested reading
- https://docs.ollama.com/api/chat
- https://docs.ollama.com/capabilities/structured-outputs
- https://developers.openai.com/api/reference/responses/overview
- https://developers.openai.com/api/docs/guides/structured-outputs
- https://developers.openai.com/api/docs/guides/function-calling
- https://www.django-rest-framework.org/tutorial/quickstart/

API endpoints, model names and framework versions evolve. Always check current official docs before implementation.

## Phase 0 progress

### Implementation

- [x] Inspect starter documents and save the learning-first workflow in `AGENTS.md`.
- [x] Set up Python 3.12, pinned dependencies, and local Git ignores in this project.
- [x] Implement the one-note CLI, response schema, and equipment and evidence ID checks.
- [x] Switch the CLI to the local Ollama chat API and document Windows setup.
- [x] Verify the prototype from the project directory.

### Verification

- [x] Run all 11 offline tests covering request construction, CPU mode, schema validation, equipment and evidence checks, empty or incomplete output, and HTTP failures.
- [x] Check dependency compatibility and verify the CLI exits clearly when Ollama is unavailable.
- [x] Install Ollama and download `qwen3.5:4b-q4_K_M`.
- [x] Run one live request against the local model and verify its JSON against the synthetic note. On Windows, `--cpu` returned all five fields and cited `ME-001` for `M-204`. The model left possible causes and caveats empty on the verified run.
- [x] Verify GPU inference on the GTX 1060 after updating the NVIDIA driver to 582.78. Ollama logged a 60-second cold run. A repeat with the model loaded and most of the prompt cached took 3.8 seconds and returned the expected equipment and evidence IDs.

### Learning milestone

- [x] Review the CLI and tests.
- [x] Explain why one unknown evidence ID invalidates a response even when another ID matches the source.
- [x] Add and run an offline test for a well-formed response containing the wrong equipment ID.
- [x] Explain the difference between requesting a JSON schema and validating the returned analysis.
- [x] Distinguish observations in the source note from possible causes inferred from it.
- [x] Explain what a passing mocked HTTP test and a live request each establish.

#### Checkpoint questions

1. What does the `format` field tell Ollama, what does `model_validate_json` validate, and why does the application still check the evidence IDs?
2. Why does restricted airflow belong in `possible_causes` while dust on the grille belongs in `observations`?
3. What does the mocked HTTP test verify, and what can only a live request verify?

**Phase 0 complete.** The live Ollama run and offline suite passed. The learning checkpoint included a retest on mocked HTTP and an independently written equipment-ID test.

## Phase 1 progress

### December 9 implementation

- [x] Add Django and DRF settings, a SQLite migration, and the `Machine` and `MaintenanceEvent` models.
- [x] Seed two machines. Three M-204 events record overheating and the checks already performed. M-305 has two overheating records after the checkpoint exercise.
- [x] Serve `GET /api/equipment/{id}/history` with equipment ID validation, stable evidence IDs, and Django's maintenance-event view permission.

### Verification

- [x] Apply migrations and run the original seed command twice against the local SQLite database. The final counts were two machines and four events before the checkpoint exercise.
- [x] Run all eight backend tests, including machine isolation, ordering, empty history, error status codes, and repeat seeding. Rerun the backend suite with the fifth event and expanded assertions. Run all 11 Phase 0 CLI tests.
- [x] Send loopback HTTP requests through Django. Verify `401` without credentials, `200` with the three M-204 record IDs, and `404` for M-999 with reader access.
- [x] Apply the `AnalysisRun` migration and seed five machines and 24 events. Run the seed command twice and verify the final counts.
- [x] Pass all 16 backend tests and 11 Phase 0 CLI tests after adding the analysis route.
- [x] Send both demo questions over HTTP to Django with real local Ollama inference. Compare the three cited checks with `ME-003`, `ME-002`, and `ME-001`. Verify that the missing unloaded-current question returns insufficient evidence and that both outcomes persist.
- [x] Repeat backend verification in the project virtual environment with the exact dependency pins. Django 5.2.20 and Django REST Framework 3.18.3 passed all 16 backend tests. Django detected no pending model changes.

### Learning checkpoint

- [x] Trace the request through the view, machine relationship, and response fields. Verify the order of the event IDs and dates in the returned JSON.
- [x] Explain how the machine relationship keeps the M-305 records out of M-204 history even though both machines overheated.
- [x] Explain why permission gates the history lookup and distinguish a malformed ID (`400`) from a valid ID for an unknown machine (`404`).
- [x] Add `ME-005` to the seed data and verify in the test database that M-305 returns `ME-004` and `ME-005` while M-204 still returns its original three IDs.

### Analysis and dataset implementation

- [x] Connect `POST /api/analysis` to the authorized machine lookup and the local Ollama client. Retrieve three recent records and validate the model's record and field selections.
- [x] Save completed outcomes as `AnalysisRun` rows. Seed 24 records across five machines, including repeated overheating, vibration, pressure, and label-placement faults.

### Analysis learning checkpoint

- [x] Explain how the retrieval query and citation check keep a real record from another machine out of the answer.
- [x] Explain what `insufficient_evidence` and `502` communicate and which one is saved as a completed run.
- [x] Run the checks question for M-204, open its history, and match each returned finding to the recorded check with the same ID.

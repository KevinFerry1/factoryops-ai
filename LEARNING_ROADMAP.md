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

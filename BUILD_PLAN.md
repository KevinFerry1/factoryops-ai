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

### December 9, 2026 kickoff

#### First 48 hours

- **December 9** — Start Phase 1 with `Machine` and `MaintenanceEvent`. Seed three synthetic M-204 overheating incidents and one record from another machine. Include dates, observations, and checks already performed. Get the read-only history endpoint returning the right records for M-204 and a clear response for an unknown machine. Start outreach to a few UMD alumni in parallel.
- **December 10** — Connect one question about M-204 to the history lookup and the existing Ollama API. Extend the Phase 0 schema and citation checks to accept multiple retrieved records. Test a question the records can answer and one with insufficient evidence. Check source IDs in code and read the cited records to verify that they support the demo’s claims. Demo through the API first, then add a simple screen if time allows.
- The first demo can use an explicit machine selection and a backend lookup. Add model-selected tools, manual retrieval, and a fuller UI after that flow works. Reuse the local model for the first pass and evaluate a hosted API as a follow-up if it helps the demo or learning goals.

#### Talk to people who work in maintenance

- Search UMD’s alumni network and LinkedIn for people who work at manufacturing plants, packaging lines, or automated warehouses. Start with maintenance supervisors, lead technicians, maintenance planners, and reliability engineers. Ask for a 15-minute conversation or an introduction to someone who handles recurring faults. [UMD Terrapins Connect](https://alumni.umd.edu/resources/terrapins-connect)
- Open with “Can you walk me through the last time the same machine had a fault twice? Where did you look to see what had already been checked, and what was hard to find?” Ask who investigated first, which records they relied on, and what evidence they would need to trust an answer. Capture the steps, sources, and one point of friction. Recreate the workflow with synthetic records.
- Use Axilon’s public role description as an example of how this project relates to customer discovery, data onboarding, and operator workflows. Ask industry contacts what makes maintenance history difficult for operators to use. [Axilon’s forward-deployed role](https://axilon.com/careers/member-of-technical-staff-forward-deployed/)

**Outreach draft**

> Hi [Name], I’m a UMD alum and software engineer building a prototype around recurring equipment faults. I’d love to understand what happens when a machine has the same problem twice. Would you have 15 minutes to talk about how you find out what was already tried? A general example is plenty.

#### Turn the feedback into a demo

- Build around the question “What did maintenance already check the last three times M-204 overheated?” Show an answer drawn from multiple work orders, open the source records, and show what the app says when the records can’t establish a cause.
- Ask a maintenance practitioner to try the same task with the original notes and with the prototype. Observe whether they can find and verify the relevant records, then make one change based on what you see.
- Record a demo under a minute once that workflow works. Lead the X post with the recurring fault and show the records behind the answer. Label the data as synthetic. In a reply, mention that you’re exploring forward-deployed AI roles at startups and share one thing practitioner feedback changed, if available. Adapt the post for LinkedIn if useful. Describe discovery conversations and prototype walkthroughs in those terms.
- Prepare a short interview walkthrough. Explain the production ownership and integration work at Aegis, then walk through the prototype’s data lookup, model request, citation checks, and handling of missing evidence. Be ready to explain each design decision and what you’d evaluate before a production rollout.

Industrial maintenance gives the project a specific workflow to investigate. Maintenance software already draws on work orders, manuals, and notes for troubleshooting. The portfolio story applies across industries because it shows how to learn a user’s workflow, connect the records they rely on, and make the AI’s answer easy to verify. [MaintainX Assist](https://help.getmaintainx.com/maintainx-assist)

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

# Prompt for Codex

You're helping me build **FactoryOps AI**, a portfolio-quality industrial maintenance intelligence application. Read `README.md`, `LEARNING_ROADMAP.md`, and `BUILD_PLAN.md` before coding.

## Working style
Be a senior engineer and teacher. I want to understand the architecture, API contracts and security implications, not just receive generated code. Start with the smallest working feature and iterate. For each stage, explain the concept, propose a small implementation, implement it, run meaningful tests, and tell me what I should be able to explain in an interview. Ask for approval before expensive external calls or major scope changes.

## Technical guidelines
Favor a Django REST backend, Angular frontend, PostgreSQL, schema-validated model outputs, explicit tool calling, and later RAG. Avoid unnecessary agent frameworks. Use current official API and SDK documentation. Keep secrets out of Git. Use synthetic factory records only. Enforce authorization and never allow model-generated arbitrary SQL or commands. Every answer should distinguish evidence from inference and refuse to invent source citations.

## First assignment
1. Inspect the current repository and report what exists.
2. Propose minimal folder structure and initial milestones.
3. Help me create a virtual environment, install only necessary dependencies, set up Ollama locally, and make one local HTTP request with a small fake maintenance note.
4. Return schema-validated JSON with `equipment_id`, `observations`, `possible_causes`, `evidence_ids`, and `caveats`.
5. Include a mocked unit test so I can run it without spending API credits.
6. Explain the request/response flow and give me three short comprehension questions.
Do not scaffold the entire full-stack application on the first turn.

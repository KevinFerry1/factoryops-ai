# Phase 0 prototype

## Read the code in order

1. In [analyze_maintenance.py](analyze_maintenance.py), read `SAMPLE_NOTE` and `MaintenanceAnalysis` to see the input and the required output fields.
2. Follow `analyze_note`. Find the `format` field we send to Ollama, the check for a completed reply, and the call that validates the JSON inside `message.content`. Then look at the checks against the original note.
3. In [test_analyze_maintenance.py](tests/test_analyze_maintenance.py), start with `client_for` to see what the mock replaces. Compare the success test with the invented-evidence test. Then read the incomplete-response test to see why partial output is discarded.
4. Skim `main` for routine client setup, the `OLLAMA_MODEL` setting, timeouts, and terminal output.

The starter originally contained four planning documents. The CLI, tests, dependency pins, Git ignore rules, and collaboration instructions were added in Phase 0.

## Setup and progress

- [Run the prototype and offline tests](README.md#run-the-phase-0-prototype)
- [Phase 0 checklist](LEARNING_ROADMAP.md#phase-0-progress)

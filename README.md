# FactoryOps AI — Industrial Maintenance Intelligence Assistant

FactoryOps AI is a portfolio project for exploring how an LLM can analyze industrial maintenance records and cite the source of its observations. It uses synthetic data and is designed for human decision support.

**Current status** is Phase 1. The Django API serves synthetic equipment history and answers questions using evidence selected by local Ollama. See the [learning roadmap](LEARNING_ROADMAP.md#phase-1-progress) for verification and the [build plan](BUILD_PLAN.md) for the next steps.

## Run the Phase 1 history API

From the repository root in PowerShell, use the existing Python environment. Run the [Python setup](#set-up-python-and-run-the-offline-tests) first if you need to create `.venv`.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\manage.py migrate
.\.venv\Scripts\python.exe .\manage.py seed_maintenance
.\.venv\Scripts\python.exe .\manage.py test maintenance
```

Create a local reader with Django's maintenance-event view permission and set its password when prompted.

```powershell
$readerSetup = @'
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission

reader, _ = get_user_model().objects.get_or_create(username="factoryops-reader")
permission = Permission.objects.get(
    content_type__app_label="maintenance", codename="view_maintenanceevent"
)
reader.user_permissions.add(permission)
'@
.\.venv\Scripts\python.exe .\manage.py shell -c $readerSetup
.\.venv\Scripts\python.exe .\manage.py changepassword factoryops-reader
.\.venv\Scripts\python.exe .\manage.py runserver 127.0.0.1:8765
```

In another PowerShell window, run these requests. `curl.exe` prompts for the reader's password. Keep the development server on loopback because HTTP Basic sends credentials on every request. [DRF authentication](https://www.django-rest-framework.org/api-guide/authentication/#basicauthentication)

```powershell
curl.exe --include --user factoryops-reader http://127.0.0.1:8765/api/equipment/M-204/history
curl.exe --include --user factoryops-reader http://127.0.0.1:8765/api/equipment/M-999/history
```

The API checks the reader's permission, validates the equipment ID, and uses the Django ORM to fetch the machine and its linked events from SQLite. The serializer returns the equipment ID, machine name, and events newest first. Each event includes a stable record ID, date, fault, observations, and checks already performed. The history request runs without Ollama. The reader permission grants access to the whole synthetic dataset.

| Request | Result |
| --- | --- |
| `GET` for `M-204` with reader access | `200` with `ME-003`, `ME-002`, and `ME-001` |
| `GET` for a known machine with no events | `200` with an empty event list |
| `GET` for a malformed equipment ID with reader access | `400` |
| `GET` for `M-999` with reader access | `404` with a machine lookup error |
| `GET` without credentials | `401` |
| `GET` with valid credentials but without view permission | `403` |
| `POST`, `PUT`, `PATCH`, or `DELETE` with reader access | `405` |

## Ask a question about a machine

Start Ollama with the local model installed, then use the reader account and Django server from the history setup. Both examples use `POST /api/analysis`.

```powershell
@{
  equipment_id = 'M-204'
  question = 'What did maintenance already check the last three times M-204 overheated?'
} | ConvertTo-Json -Compress | curl.exe --silent --show-error --user factoryops-reader --header 'Content-Type: application/json' --data-binary '@-' http://127.0.0.1:8765/api/analysis

@{
  equipment_id = 'M-204'
  question = 'What was the unloaded motor current during the December 8 incident?'
} | ConvertTo-Json -Compress | curl.exe --silent --show-error --user factoryops-reader --header 'Content-Type: application/json' --data-binary '@-' http://127.0.0.1:8765/api/analysis
```

Django authorizes the reader and validates the equipment ID and question, then retrieves the selected machine's three newest events. Ollama returns a structured list of record and field selections. The backend checks the returned equipment ID and validates each selection against the retrieved records and the two allowed fields. It reads the finding text from the database. A valid citation points to real source text, and the reader can judge whether that text answers the question.

Each completed request returns `201` and saves an `AnalysisRun` with the requester, machine, question, outcome, and evidence shown. An `answered` result lists the cited findings. An `insufficient_evidence` result has an empty findings list and a caveat. Empty history returns this result without calling Ollama. Invalid or unavailable model replies return `502`, and a model timeout returns `504`. The API gives the local reader permission to view history and request an analysis. Only run records are written during analysis.

The seed command loads 24 synthetic events across five machines, including recurring overheating, gearbox vibration, pressure drops, and label drift. The analysis window is the three newest events for the selected machine. The history endpoint returns the full timeline.

## Run the Phase 0 prototype

The CLI sends one synthetic maintenance note to a local Ollama model. A live run needs Ollama and downloaded model weights. The offline tests use a mocked HTTP response and can run before installing Ollama.

### Set up Ollama on Windows

1. On the [official Windows download page](https://ollama.com/download/windows), choose **Download manually**, then run `OllamaSetup.exe`. It installs for your Windows account without administrator rights. Allow about 4 GB for Ollama and another 3.3 GB for the model, plus space for temporary files. [Ollama Windows requirements](https://docs.ollama.com/windows)
2. For local-only mode, quit Ollama from the Windows notification area. In the Start menu, search for **Edit environment variables for your account**. Under **User variables**, add `OLLAMA_NO_CLOUD` with a value of `1`. Save, then launch Ollama from the Start menu. Leave the server on its default loopback address. [Ollama local-only mode](https://docs.ollama.com/faq#how-do-i-disable-ollamas-cloud-features)
3. Open a **new PowerShell window** so it sees the installer's PATH update. Check the CLI, download the model, and confirm it appears in the local model list.

   ```powershell
   ollama --version
   ollama pull qwen3.5:4b-q4_K_M
   ollama list
   ```

4. Leave Ollama running. Complete the [Python setup](#set-up-python-and-run-the-offline-tests), then run the prototype from the repository root.

   ```powershell
   .\.venv\Scripts\python.exe .\analyze_maintenance.py
   ```

   A successful run prints JSON containing `equipment_id`, `observations`, `possible_causes`, `evidence_ids`, and `caveats`. Check that the equipment ID is `M-204` and that any evidence IDs refer to `ME-001`. The first request may take longer while Ollama loads the model. Run `ollama ps` immediately afterward to see whether the model loaded onto the GPU, CPU, or both. [Ollama GPU checks](https://docs.ollama.com/faq#how-can-i-tell-if-my-model-was-loaded-onto-the-gpu)

If PowerShell cannot find `ollama`, reopen the terminal after installation. If the CLI cannot reach Ollama, open the app from Start. If Ollama reports HTTP 404, check the exact model tag in `ollama list`. You can set `OLLAMA_MODEL` in your terminal to try another installed local model that supports structured outputs.

For an HTTP 500, check `%LOCALAPPDATA%\Ollama\server.log`. If it reports a CUDA error, run the same model on the CPU for this request. CPU mode limits the context to 2,048 tokens and allows up to 180 seconds for a reply.

```powershell
.\.venv\Scripts\python.exe .\analyze_maintenance.py --cpu
```

### Set up Python and run the offline tests

From the project directory in PowerShell, use Python 3.12. If `.venv` already exists, start with the dependency command.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The CLI sends instructions and the serialized note as separate messages to `POST /api/chat`. It sends the schema generated by Pydantic so Ollama can constrain the output. The CLI checks that generation finished, then validates the JSON inside Ollama's `message.content`. Finally it compares the equipment and evidence IDs with the source note. A valid citation ID identifies a record. Whether the record supports a particular hypothesis still requires review. [Ollama chat API](https://docs.ollama.com/api/chat)

The default model is `qwen3.5:4b-q4_K_M`. The CLI uses a three-second connection timeout, a 120-second read timeout for model loading and generation, and a 400-token output cap. It sends synthetic data over loopback with no API key or tools. Connection failures, HTTP errors, truncated output, malformed JSON, or mismatched IDs cause a nonzero exit with an error on stderr.

## Target user story
An operations engineer asks: *"Why did conveyor motor M-204 overheat three times this month?"* The application retrieves authorized maintenance records and manual passages, analyzes them with an LLM, and returns an evidence-backed explanation with citations, limitations, and recommended human checks.

## Stack (start small)
- Python, Django, Django REST Framework
- PostgreSQL (SQLite permitted for the first prototype)
- Angular and TypeScript
- Local Ollama chat API for model inference
- Pydantic / JSON Schema validation
- Docker Compose, pytest, GitHub Actions
- Later: pgvector for RAG, optional Neo4j graph, cloud deployment

## Planned architecture
Angular UI -> Django REST API -> access-controlled data retrieval -> LLM orchestration -> schema validation / grounding checks -> Django API response -> UI. PostgreSQL stores machines, maintenance events, documents, chunks, and analysis history. No LLM-generated SQL or shell commands should execute directly.

## MVP scope
1. Seed 3–5 synthetic machines and 20–30 believable maintenance events.
2. Ask a question about a machine and retrieve its relevant events.
3. Call an LLM with only the retrieved evidence.
4. Return validated structured fields: equipment ID, possible causes, evidence record IDs, caveats, and suggested human checks.
5. Show result and clickable evidence in a simple UI.
6. Test missing evidence, wrong IDs, tool failures, and prompt-injection attempts.

## Non-goals for v1
No real factory integration, no physical actuation, no autonomous maintenance decisions, no need to learn every listed startup stack, and no requirement to use an elaborate agent framework.

## Completion criteria
- Can demo one end-to-end question with a traceable source record.
- No claims when evidence is absent.
- Tests run and results are documented accurately.
- Hosted integrations, if introduced, keep credentials in ignored environment files.
- README explains system design, setup, cost limits, threat model, and limitations.
- Can explain code and engineering decisions without assistance.

See `LEARNING_ROADMAP.md`, `BUILD_PLAN.md`, and `CODEX_START_HERE.md`.

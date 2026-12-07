# Local AI Agent: ARES

A.R.E.S. stands for Artificial Research and Engineering System. It is a local FastAPI application that connects to Ollama, stores chat and task data in SQLite, retrieves relevant memories with TF-IDF scoring, and routes each request to an installed local model.

This is the **Local AI Agent** project on my resume. It is in development. The public implementation supports local chat, saved memory, notes, and tasks. Automated web research and a general document-ingestion pipeline are not implemented here.

## Current capabilities

- Browser-based chat interface
- Local Ollama model discovery and generation
- SQLite storage for chats, tasks, notes, memories, and routing outcomes
- TF-IDF memory retrieval with cosine similarity
- Rule-based tool commands for tasks, notes, and memory
- Model selection based on request traits and recorded outcomes
- Health endpoint for the application and Ollama connection
- Optional local override modules, disabled by default

## Architecture

```text
browser -> FastAPI -> command router -> tools or model optimizer
                                      -> memory retrieval -> Ollama
                                      -> SQLite persistence
```

The application separates command routing, memory retrieval, model selection, and persistence. Explicit task and note commands run through deterministic handlers. Other messages use retrieved memory and recent conversation as context for Ollama.

## Requirements

- Python 3.11 or newer
- [Ollama](https://ollama.com) running locally
- At least one supported model, such as `phi3:mini`

## Run it

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
ollama pull phi3:mini
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`.

On Windows, activate the virtual environment with `.venv\Scripts\activate` instead of the `source` command above.

Windows users can run `BOOT_ARES_ONLINE.bat` after installing the requirements and Ollama model.

## Try a memory workflow

With the server running, send these messages in the browser chat:

```text
remember Release reviews need a checklist
recall release reviews
add task Review the release checklist
list tasks
```

The first command saves a memory in SQLite. The second retrieves matching memory with a relevance score. The remaining commands create and list a task. These explicit commands work without a running language model.

The same chat endpoint accepts JSON:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"add task Review the release checklist"}'
```

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Ollama API address |
| `ARES_DB_PATH` | `ares.db` | SQLite database path |
| `ARES_DEFAULT_MODEL` | `phi3:mini` | Preferred fallback model |
| `ARES_ENABLE_PRIVATE_OVERRIDES` | `false` | Load local Python overrides when explicitly enabled |

Keep the service bound to localhost unless you add authentication and network controls. Chat history and saved memories are stored in the configured SQLite database.

## Test it

```bash
python -m pip install --require-hashes -r requirements-dev.txt
pytest -q
```

The test suite does not require a running Ollama instance. It exercises the browser page and static script, API validation, and a memory/task workflow with a temporary SQLite database. General chat still requires a real local model.

## Dependency maintenance

`requirements.in` lists direct runtime dependencies. `requirements.txt` and `requirements-dev.txt` pin the complete runtime and test dependency sets with package hashes. They are generated with universal platform markers for Python 3.11 and newer, including Windows-only and Unix-only dependencies. The development resolution is constrained to the runtime lock.

To update dependencies, edit the `.in` files and regenerate both locks with [uv](https://docs.astral.sh/uv/) 0.13.13 from the repository root:

```bash
uv pip compile requirements.in --universal --python-version 3.11 --generate-hashes -o requirements.txt
uv pip compile requirements-dev.in -c requirements.txt --universal --python-version 3.11 --generate-hashes -o requirements-dev.txt
```

Use a clean virtual environment to install and test the new locks. Scan the installed environment with `pip-audit`; package advisory matches alone do not establish that an exploit is reachable in this application. The FastAPI/Starlette updates also replace older static-file and request-parsing implementations covered by upstream advisories. Windows execution and real Ollama generation require separate verification on those environments.

## Project layout

| Path | Responsibility |
| --- | --- |
| `app/main.py` | Browser interface, chat API, and health endpoint |
| `app/core/agent.py` | Tool dispatch and model-backed conversation |
| `app/core/memory.py` | Saved memory and TF-IDF context retrieval |
| `app/core/optimizer.py` | Model routing and recorded outcomes |
| `app/db/schema.py` | SQLite schema and transactions |
| `tests/` | Command, database, validation, and API checks |

## Limits

- General chat needs a running Ollama service and an installed supported model. `/health` reports degraded status when Ollama is unavailable.
- Memory retrieval is lexical TF-IDF matching, not embedding-based semantic search.
- Model routing uses rules and recorded outcomes. This repository does not establish a benchmarked improvement in model quality.
- The application has no user authentication. Run it on localhost and keep its database private.

## Author

Khyri Williams, preferred name Kai

## License

MIT

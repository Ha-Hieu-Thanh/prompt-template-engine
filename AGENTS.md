# prompt-template-engine — Agent Guide

## OpenCode Behavior Rules

1. **Dev server must run in background** — When launching `uv run -m streamlit run app.py`, always use `Start-Process` (PowerShell) or equivalent to run it as a non-blocking background process. Never let the dev server block the chat.
2. **Long-running commands go to background** — Any command expected to run indefinitely (dev servers, watchers, etc.) must be spawned in a background process, not executed synchronously.
3. **Clean up background processes on session end** — Before the chat session ends (final answer, completion, or handoff), kill all background processes that were spawned during this session. Use `Stop-Process` to terminate them. Never leave dangling processes behind.

   *PowerShell 5.1 note*: `Get-Process` does NOT expose `CommandLine`. To find and kill processes by port or pattern, use `netstat -ano` to get PIDs, then `Stop-Process -Id <PID>` directly.

## Quick start

```bash
uv sync                        # install dependencies
# Launch in background (non-blocking):
Start-Process -WindowStyle Hidden -FilePath "uv" -ArgumentList "run -m streamlit run app.py"
```

`.env` requires `API_KEY`. Optional `APP_PASSWORD` gates the entire app.

## Stack

| Layer | Choice |
|-------|--------|
| Language | Python 3.11 |
| Web framework | Streamlit (multi-page via `pages/` dir, `st.navigation()`) |
| Package manager | `uv` |
| LLM SDK | `google-genai` v2+, `openai` v1+, `dashscope` v1.25+ (3 providers) |
| Database | SQLite via stdlib `sqlite3` — no ORM |
| File storage | Local `uploads/` directory |
| Audio | PCM→WAV via stdlib `wave` module |

## Project structure

```
app.py                              ← entry point + auth gate + responsive CSS
pages/
  00_home.py                        ← template list, CRUD, pagination
  01_create.py                      ← create/edit template + dynamic field builder
  02_run.py                         ← select template → dynamic form → LLM → result
  03_history.py                     ← execution history viewer
src/prompt_template/                ← Python package (import as `prompt_template`)
  __init__.py                       ← empty
  database.py                       ← SQLite connection, schema, migration
  template_store.py                 ← template CRUD (create/get/list/update/delete)
  history_store.py                  ← execution history CRUD
  llm_client.py                     ← unified facade routing to 3 providers
  gemini_client.py                  ← Gemini API wrapper + video/image/audio/TTS
  gemini_mock.py                    ← mock Gemini for offline testing (same interface)
  dashscope_client.py               ← DashScope native SDK (text/image/video/TTS)
  openai_client.py                  ← OpenAI-compatible wrapper
  audio_utils.py                    ← audio save/load helpers (PCM→WAV, URL download, base64)
  logger.py                         ← API call logging to logs/api.log
  pages/                            ← empty (refactor artifact)
tests/                              ← standalone test scripts (no pytest)
  test_full_flow.py                 ← full e2e: CRUD → mock run → history
  test_variable_replacement.py      ← {{key}} placeholder tests
  test_error_handling.py            ← error states and edge cases
  test_auth_verify.py               ← auth page smoke test (needs running server)
  test_dashscope_client.py          ← DashScope client unit tests (991 lines)
  test_tts_flow.py                  ← TTS routing + audio output tests
.venv/                              ← virtual env (gitignored)
templates.db                        ← SQLite DB (auto-created, gitignored)
uploads/                            ← uploaded files land here (gitignored)
logs/                               ← API call logs (gitignored)
```

## Architecture notes

- **LLM routing**: `llm_client.py` merges model lists from all 3 providers (Gemini, DashScope, OpenAI). `AVAILABLE_MODELS` has ~40+ entries. The `SDK` env var selects the active provider. Each provider's `generate()` returns a uniform dict: `{text, type, response_data, candidates}`.
- **Output types**: text, image, video, audio — detected from model ID via `get_output_type()`. Run page shows different UI for each (display vs image vs video player vs audio player + download).
- **Video generation**: Veo (Gemini) uses async polling (`client.operations.get`). Wan (DashScope) uses `VideoSynthesis.call()`. Both support image→video with reference images.
- **TTS**: Gemini (`gemini-3.1-flash-tts-preview`) and DashScope (`qwen3-tts-flash-2025-11-27`). Voice/language configurable. Audio saved as WAV in `uploads/`.
- **Auth**: `app.py` checks `APP_PASSWORD`. If set, login form blocks all pages via `st.stop()`. Sidebar hidden via CSS injection.
- **Navigation**: `st.Page()` + `st.navigation()` in `app.py`. Pages navigate via `st.switch_page("pages/02_run.py")`.
- **Edit mode**: `st.session_state._edit_tid` set by home page edit button, read by `01_create.py`.
- **Variable replacement**: `{{key}}` → `re.sub(r"\{\{\s*(\w+)\s*\}\}", replacer, prompt)`. Missing keys left as-is.
- **7 input field types**: TEXT, TEXTAREA, IMAGE, FILE, NUMBER, BOOLEAN, SELECT.
- **Database**: `templates` + `template_inputs` + `execution_history` tables, all with `ON DELETE CASCADE`. `templates` has `output_type` column. `migrate_db()` handles schema migration.

## Database

`templates.db` — 3 tables with indexes.

- `get_connection()` uses `sqlite3.Row` factory, WAL journal mode, foreign keys ON.
- `init_db()` creates all tables + indexes + runs `migrate_db()`. **NOT called from production code** — DB is expected to pre-exist or be created manually.
- `migrate_db()` adds columns for backward compat (e.g., `output_type`).
- In tests: override `database.DATABASE_PATH` to `"file:name?mode=memory&cache=shared"` + monkey-patch `get_connection()` for `uri=True`. Keep a persistent "keeper" connection open (see `test_full_flow.py`).

## Testing

Tests are **standalone Python scripts** — no test runner, no pytest. Run with:

```bash
uv run python tests/test_full_flow.py
uv run python tests/test_variable_replacement.py
uv run python tests/test_error_handling.py
uv run python tests/test_dashscope_client.py
uv run python tests/test_tts_flow.py
```

- Tests exit with code 0 (pass) or 1 (fail).
- Custom `check()` harness (not `assert`) — each file redefines its own with local `passed`/`failed` globals.
- Two mocking strategies: `gemini_mock` (custom single-use queue) and `unittest.mock.patch` (for DashScope SDK).
- In-memory SQLite with "keeper" connection pattern for DB-dependent tests.
- Evidence output saved to `.sisyphus/evidence/` automatically.
- `test_auth_verify.py` requires Streamlit server running on port 8591.
- `test_dashscope_client.py` (991 lines) is the most comprehensive test with 22 test groups.

## Key conventions

- **Imports**: `from prompt_template.module import func` — the package is `prompt_template`, not `src.prompt_template`. Tests and `app.py` do `sys.path.insert(0, "src")`.
- **Naming**: `snake_case` for functions/variables. `UPPER_SNAKE` for constants. `_leading_underscore` for "private" functions and Streamlit session state keys.
- **No classes** — entire codebase uses module-level functions only. No dataclasses, no enums, no TypedDicts.
- **No type hints** in production code (`src/`). One exception: `replace_variables()` in `pages/02_run.py`.
- **Error handling**: `ValueError` for missing API key/config, `RuntimeError` for API failures, generic `Exception` catch-all in UI only.
- **No print statements** in production code — use `st.error()` / `st.warning()` for UI, and `logger.py` (`get_api_logger()`) for API call logging.
- **Connection lifecycle**: `conn = get_connection()` → execute → `conn.commit()` → `conn.close()` — manual, no context manager.
- **Streamlit state**: template editing state stored with `_` prefix keys (`_edit_tid`, `_loaded`, `_name`). Clean up after save.
- **Pagination**: Home page uses `st.session_state.page` with `PAGE_SIZE=5`.
- **Response contract**: All `generate()` functions return dict: `{text, type, response_data, candidates}`.

## Health notes

- **Critical**: `init_db()` never called in production — app crashes on first run if `templates.db` doesn't already exist.
- `dotenv.load_dotenv()` called redundantly in 5 files (app.py + 4 client modules).
- `gemini_mock.py` lives in production package (should be in `tests/`).
- Empty `src/prompt_template/pages/` directory — refactor artifact.
- No CI/CD, no linter config, no type checker, no build-system in pyproject.toml.

## Git

- 46 commits on `master` — uses conventional commits (`feat:`, `fix:`, `chore:`, `refactor:`, `test:`).
- `.sisyphus/` is in `.gitignore`.

# prompt-template-engine — Agent Guide

## Quick start

```bash
uv sync                        # install dependencies
uv run -m streamlit run app.py    # launch the app
```

`.env` requires `GEMINI_API_KEY`. Optional `APP_PASSWORD` gates the entire app.

## Stack

| Layer | Choice |
|-------|--------|
| Language | Python 3.11 |
| Web framework | Streamlit (multi-page via `pages/` dir) |
| Package manager | `uv` |
| LLM SDK | `google-genai` v2+ (not the deprecated `google-generativeai`) |
| Database | SQLite via stdlib `sqlite3` — no ORM |
| File storage | Local `uploads/` directory |

## Project structure

```
app.py                              ← entry point + optional auth gate
pages/
  00_home.py                        ← template list, CRUD, pagination
  01_create.py                      ← create/edit template + dynamic field builder
  02_run.py                         ← select template → dynamic form → Gemini → result
  03_history.py                     ← execution history viewer
src/prompt_template/                ← Python package (import as `prompt_template`)
  database.py                       ← SQLite connection, schema (3 tables + indexes)
  template_store.py                 ← template CRUD (create/get/list/update/delete)
  history_store.py                  ← execution history CRUD
  gemini_client.py                  ← real Gemini API wrapper + model list
  gemini_mock.py                    ← mock Gemini for offline testing (same interface)
tests/                              ← standalone test scripts (no pytest)
  test_full_flow.py                 ← full e2e: CRUD → mock run → history
  test_variable_replacement.py      ← {{key}} placeholder tests
  test_error_handling.py            ← error states and edge cases
  test_auth_verify.py               ← auth page smoke test (needs running server)
.venv/                              ← virtual env (gitignored)
templates.db                        ← SQLite DB (auto-created, gitignored)
uploads/                            ← uploaded files land here (gitignored contents)
```

## Architecture notes

- `app.py` checks `APP_PASSWORD` before any page renders. If set, shows a login page and hides sidebar. If unset, no auth.
- Streamlit pages use the `pages/` convention — `st.navigation()` in `app.py` defines the order.
- Navigation between pages uses `st.switch_page("pages/02_run.py")`.
- Edit mode in create page: `st.session_state._edit_tid` is set by home page's edit button. Not a query param.
- Template CRUD uses separate `templates` and `template_inputs` tables (not JSON blobs). `ON DELETE CASCADE`.
- `execution_history` also has `ON DELETE CASCADE` from `templates`.
- Variable replacement pattern: `{{key}}` → `re.sub(r"\{\{\s*(\w+)\s*\}\}", replacer, prompt)`. Missing keys are left as-is.
- 7 input field types: TEXT, TEXTAREA, IMAGE, FILE, NUMBER, BOOLEAN, SELECT.
- 6 Gemini models in `AVAILABLE_MODELS` (4 stable + 2 preview, updated May 2026).
- Gemini client supports text, image (PIL), and arbitrary file uploads (bytes + MIME).
- Mock Gemini provides `set_next_response()`, `set_next_error()`, `reset()` — single-use queue per call.
- Uploaded images/files go to `uploads/` with the original filename from `st.file_uploader`.

## Database

`templates.db` — 3 tables: `templates`, `template_inputs`, `execution_history`.

- `get_connection()` uses `sqlite3.Row` factory, WAL journal mode, foreign keys ON.
- `init_db()` runs the full `CREATE TABLE IF NOT EXISTS` script. Safe to call on every app start.
- In tests, override `database.DATABASE_PATH` to `"file:name?mode=memory&cache=shared"` and monkey-patch `get_connection()` to pass `uri=True`. Keep a persistent "keeper" connection open (see `test_full_flow.py` lines 29-51 for the pattern).

## Testing

Tests are **standalone Python scripts** — no test runner, no pytest. Run with:

```bash
uv run python tests/test_full_flow.py
uv run python tests/test_variable_replacement.py
uv run python tests/test_error_handling.py
```

- Tests exit with code 0 (pass) or 1 (fail).
- Tests use `gemini_mock` for offline API simulation.
- Evidence output is saved to `.sisyphus/evidence/` automatically.
- `test_auth_verify.py` requires the Streamlit server running on port 8591.

## Key conventions

- **Imports**: `from prompt_template.module import func` — the package is `prompt_template`, not `src.prompt_template`. Tests and `app.py` do `sys.path.insert(0, "src")` to make this work.
- **Naming**: `snake_case` for functions and variables.
- **Error handling**: `ValueError` for missing API key, `RuntimeError` for API failures, generic `Exception` catch-all in UI.
- **No print statements** in production code — use `st.error()` / `st.warning()`.
- **Streamlit state**: template editing state is stored in `st.session_state` with `_` prefix (e.g., `_edit_tid`, `_loaded`, `_name`). Clean up after save.
- **Pagination**: Home page uses `st.session_state.page` with `PAGE_SIZE=5`.

## Git

- 30 commits on `master` — uses conventional commits (`feat:`, `fix:`, `chore:`, `refactor:`, `test:`).
- `.sisyphus/` is in `.gitignore`.

# Prompt Template MVP — Streamlit + Gemini

## TL;DR

> **Quick Summary**: Build a minimal MVP Python + Streamlit application that allows a personal user to create, manage, and run reusable AI Prompt Templates against the Gemini API (google-genai SDK). Templates define models, prompts, and dynamic input fields. The app renders forms dynamically, handles file uploads, performs variable replacement (`{{key}}`), and saves execution history to SQLite.
>
> **Deliverables**:
> - Complete Streamlit multi-page app (4 pages)
> - SQLite-backed template CRUD (create, read, update, delete)
> - Dynamic form rendering from template config (7 input types)
> - Gemini API integration with text/image/file inputs
> - Multi-format output rendering (text, image, video, etc.)
> - Execution history with replay capability
> - `pyproject.toml`, `.env.example`, `.gitignore`
>
> **Estimated Effort**: Medium (~12 files)
> **Parallel Execution**: YES — 3 waves
> **Critical Path**: database.py → template_store.py → app.py + pages/

---

## Context

### Original Request
Build a minimal MVP Python + Streamlit application for creating and running reusable AI Prompt Templates. The app uses Gemini API, SQLite, local file storage, and uv for dependency management. Key features: template CRUD, dynamic form rendering, variable replacement, execution history, multi-format Gemini output support (text, image, video, etc.).

### Interview Summary
- **Gemini SDK**: Use `google-genai` (current official SDK, v2.x) — not the deprecated `google-generativeai`
- **CRUD Scope**: Full Create, Edit, Delete for templates (not just Create)
- **Navigation**: Streamlit `pages/` directory approach (automatic sidebar)
- **Output types**: Gemini can return text, image, video, etc. — response rendering must be flexible
- **Design philosophy**: Simple, readable code. No overengineering. No enterprise patterns.

### Key Design Decisions
| Decision | Choice | Rationale |
|----------|--------|-----------|
| Gemini SDK | `google-genai` | Current official SDK (2025+), not deprecated legacy |
| DB layer | Raw `sqlite3` | Stdlib, no ORM overhead for MVP |
| Navigation | `pages/` directory | Simplest Streamlit multi-page approach |
| File storage | Local `uploads/` directory | No cloud services, user's requirement |
| Template format | SQLite rows (not JSON blob) | Queryable, migratable, clean schema |
| State management | `st.session_state` + DB | No React-like state library needed |

---

## Work Objectives

### Core Objective
Build a fully functional MVP Streamlit application for creating and running reusable AI Prompt Templates with Gemini API integration.

### Concrete Deliverables
1. `app.py` — Home page with template list + CRUD actions
2. `pages/01_create.py` — Create/Edit template form with dynamic input field builder
3. `pages/02_run.py` — Run template with dynamic form + Gemini call + result display
4. `pages/03_history.py` — Execution history viewer
5. `database.py` — SQLite initialization and connection management
6. `template_store.py` — Template CRUD operations
7. `history_store.py` — Execution history persistence
8. `gemini_client.py` — Gemini API wrapper for text/image/file generation
9. `pyproject.toml` — Project configuration and dependency management
10. `.env.example` — Environment variable template
11. `.gitignore` — Git ignore rules
12. `uploads/` — Temporary file storage directory

### Definition of Done
- [ ] `uv run streamlit run app.py` starts the app without errors
- [ ] User can create a template with inputs → persists in SQLite
- [ ] Template list page shows all templates with run/edit/delete actions
- [ ] Run page dynamically renders the correct form fields for a selected template
- [ ] File uploads (IMAGE, FILE) are saved locally and sent to Gemini
- [ ] Placeholder variables (`{{key}}`) are replaced with user input before API call
- [ ] Gemini API returns and renders response (text, image, video, or other)
- [ ] Execution is saved to history
- [ ] History page shows past executions with details
- [ ] All pages navigate correctly via sidebar

### Must Have
- Template CRUD: create, read, update, delete
- Dynamic form rendering based on template input config
- Gemini API call with text, image, and file inputs
- Variable replacement with `{{key}}` syntax
- Execution history with replay
- Multi-format response rendering (text, image, video, file content)
- SQLite persistence for all data

### Must NOT Have
- User authentication / multi-user
- Cloud storage (S3, GCS, etc.)
- Docker containerization
- CI/CD pipelines
- Unit / integration tests (MVP skip)
- Async / queue-based execution
- WebSocket or real-time features
- Template import/export

---

## Verification Strategy

> **ZERO HUMAN INTERVENTION** — ALL verification is agent-executed.
> Acceptance criteria requiring "user manually tests/confirms" are FORBIDDEN.

### Test Decision
- **Infrastructure exists**: NO (greenfield project)
- **Automated tests**: NO (MVP skip — no test infra setup requested)
- **Agent-Executed QA**: ALWAYS (every task has runnable QA scenarios)

### QA Policy
Every task MUST include agent-executed QA scenarios. Evidence saved as text output.

- **Streamlit UI**: The app is a Streamlit web app. QA scenarios verify the app launches, pages render, and core interactions work via Playwright browser automation.
- **API/Backend**: Direct Python execution via `uv run python -c "..."` for DB operations and Gemini client calls.
- **File/DB**: Verify file existence, DB content via `sqlite3` CLI or Python queries.

---

## Execution Strategy

### Parallel Execution Waves
```
Wave 1 (Foundation — all parallel):
├── Task 1: pyproject.toml + project scaffolding
├── Task 2: .env.example + .gitignore + uploads/
├── Task 3: database.py — SQLite init + schema
├── Task 4: template_store.py — CRUD operations
├── Task 5: history_store.py — history persistence
└── Task 6: gemini_client.py — Gemini API wrapper

Wave 2 (Pages — all parallel):
├── Task 7: app.py — Home / Template List page
├── Task 8: pages/01_create.py — Create/Edit template
├── Task 9: pages/02_run.py — Run template
└── Task 10: pages/03_history.py — History page

Wave FINAL (Integration verification):
├── Task F1: Full app smoke test — all pages and workflows
├── Task F2: Edge case verification — empty states, errors, file handling
└── Task F3: Code quality + consistency check
```

Critical Path: Task 3 → Task 4 → Task 7,8,9,10 → F1+F2+F3
Parallel Speedup: ~60% faster than sequential
Max Concurrent: 6 (Wave 1)

---

## TODOs

- [x] 1. Project Scaffolding

  **What to do**:
  - Run `git init` to initialize the repository
  - Create `pyproject.toml` with project metadata and all dependencies
  - Dependencies: `streamlit>=1.53.0`, `google-genai>=2.0.0`, `python-dotenv>=1.0.0`, `Pillow>=10.0.0`
  - Create `.python-version` with `3.11` or `3.12`
  - Project name: `prompt-template`
  - Use `[project.scripts]` or just document `uv run streamlit run app.py`

  **pyproject.toml structure**:
  ```toml
  [project]
  name = "prompt-template"
  version = "0.1.0"
  description = "MVP Prompt Template app with Streamlit + Gemini"
  requires-python = ">=3.11"
  dependencies = [
      "streamlit>=1.53.0",
      "google-genai>=2.0.0",
      "python-dotenv>=1.0.0",
      "Pillow>=10.0.0",
  ]
  ```

  **Must NOT do**:
  - Don't add test dependencies (pytest, etc.)
  - Don't add build-system config unless needed

  **Parallelization**:
  - **Can Run In Parallel**: YES
  - **Parallel Group**: Wave 1 (with Tasks 2, 3, 4, 5, 6)
  - **Blocks**: All later tasks
  - **Blocked By**: None

  **Acceptance Criteria**:
  - [ ] `git init` executed — `.git` directory exists
  - [ ] `pyproject.toml` exists with correct content
  - [ ] `uv sync` completes without errors
  - [ ] `uv run python -c "import streamlit; import google.genai; import dotenv; from PIL import Image; print('OK')"` → prints "OK"

  **QA Scenarios**:
  ```
  Scenario: Git repo and dependencies initialized
    Tool: Bash
    Preconditions: uv is installed
    Steps:
      1. Test-Path -LiteralPath ".git" -PathType Container → True
      2. uv sync
      3. uv run python -c "import streamlit; import google.genai; import dotenv; from PIL import Image; print('OK')"
    Expected Result: .git/ exists, uv sync succeeds, all imports work
    Evidence: .sisyphus/evidence/task-1-scaffolding.txt
  ```

  **Commit**: YES — Group 1
  - Message: `chore: initialize project with uv, git, and dependencies`
  - Files: `pyproject.toml`, `.python-version`, `uv.lock`
  - Pre-commit: `uv sync --frozen` (verify lockfile is fresh)

---

- [x] 2. Config and Support Files

  **What to do**:
  - Create `.env.example`:
    ```
    GEMINI_API_KEY=your_gemini_api_key_here
    ```
  - Create `.gitignore`:
    ```
    .venv/
    __pycache__/
    *.pyc
    .env
    uploads/*.tmp
    uploads/*.png
    uploads/*.jpg
    *.db
    .DS_Store
    .sisyphus/evidence/
    ```
  - Create `uploads/` directory (empty, with `.gitkeep`)
  - Create `.sisyphus/evidence/` directory (empty, with `.gitkeep`) — used by QA scenarios across all tasks

  **Parallelization**:
  - **Can Run In Parallel**: YES (Wave 1 with Tasks 1, 3, 4, 5, 6)
  - **Blocks**: None
  - **Blocked By**: None

  **Acceptance Criteria**:
  - [ ] `.env.example` exists with `GEMINI_API_KEY` placeholder
  - [ ] `.gitignore` exists with appropriate rules
  - [ ] `uploads/` directory exists with `.gitkeep`
  - [ ] `.sisyphus/evidence/` directory exists with `.gitkeep`

  **QA Scenarios**:
  ```
  Scenario: Files exist in correct locations
    Tool: Bash
    Preconditions: Files created
    Steps:
      1. Test-Path -LiteralPath ".env.example" → True
      2. Test-Path -LiteralPath ".gitignore" → True
      3. Test-Path -LiteralPath "uploads/.gitkeep" → True
      4. Test-Path -LiteralPath ".sisyphus/evidence/.gitkeep" → True
    Expected Result: All four files/directories exist
    Evidence: .sisyphus/evidence/task-2-config-files.txt
  ```

  **Commit**: YES — Group 1
  - Message: `chore: add gitignore, env template, uploads, and evidence directories`
  - Files: `.env.example`, `.gitignore`, `uploads/.gitkeep`, `.sisyphus/evidence/.gitkeep`

---

- [x] 3. database.py — SQLite Layer

  **What to do**:
  Create `database.py` with:
  - `get_connection()` — returns a sqlite3 connection to `templates.db` with `row_factory = sqlite3.Row`
  - `init_db()` — creates all tables if they don't exist

  **Schema**:
  ```sql
  CREATE TABLE IF NOT EXISTS templates (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      description TEXT DEFAULT '',
      system_prompt TEXT DEFAULT '',
      model TEXT NOT NULL DEFAULT 'gemini-2.5-pro',
      temperature REAL NOT NULL DEFAULT 0.7,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
  );

  CREATE TABLE IF NOT EXISTS template_inputs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      template_id INTEGER NOT NULL,
      key TEXT NOT NULL,
      label TEXT NOT NULL,
      type TEXT NOT NULL DEFAULT 'TEXT',
      required INTEGER NOT NULL DEFAULT 0,
      placeholder TEXT DEFAULT '',
      select_options TEXT DEFAULT '',  -- JSON array for SELECT type
      sort_order INTEGER NOT NULL DEFAULT 0,
      FOREIGN KEY (template_id) REFERENCES templates(id) ON DELETE CASCADE
  );

  CREATE TABLE IF NOT EXISTS execution_history (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      template_id INTEGER NOT NULL,
      template_name TEXT NOT NULL,
      inputs_json TEXT NOT NULL,
      response_type TEXT DEFAULT 'text',
      response_text TEXT,
      response_data TEXT,
      model TEXT NOT NULL,
      temperature REAL NOT NULL,
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (template_id) REFERENCES templates(id)
  );

  CREATE INDEX IF NOT EXISTS idx_template_inputs_template ON template_inputs(template_id);
  CREATE INDEX IF NOT EXISTS idx_history_template ON execution_history(template_id);
  CREATE INDEX IF NOT EXISTS idx_history_created ON execution_history(created_at);
  ```

  Use `PRAGMA journal_mode=WAL` and `PRAGMA foreign_keys=ON` for robustness.

  **Must NOT do**:
  - Don't wrap in a class or ORM
  - Don't add connection pooling
  - Don't use an async approach

  **Parallelization**:
  - **Can Run In Parallel**: YES (Wave 1 with Tasks 1, 2, 4, 5, 6)
  - **Blocks**: Tasks 4, 5, 7, 8, 9, 10
  - **Blocked By**: None (stdlib only)

  **Acceptance Criteria**:
  - [ ] `database.py` exists with `get_connection()` and `init_db()`
  - [ ] Running `uv run python -c "from database import init_db; init_db(); print('OK')"` succeeds
  - [ ] `templates.db` file created with all 3 tables
  - [ ] Schema verified: correct columns and types

  **QA Scenarios**:
  ```
  Scenario: Database initializes correctly
    Tool: Bash
    Preconditions: templates.db does not exist
    Steps:
      1. Remove-Item -LiteralPath "templates.db" -ErrorAction SilentlyContinue
      2. uv run python -c "from database import get_connection, init_db; init_db(); print('DB OK')"
      3. uv run python -c "
  import sqlite3
  conn = sqlite3.connect('templates.db')
  cursor = conn.execute(\"SELECT name FROM sqlite_master WHERE type='table' ORDER BY name\")
  tables = [row[0] for row in cursor.fetchall()]
  print(f'Tables: {tables}')
  for t in tables:
      cursor = conn.execute(f'PRAGMA table_info({t})')
      cols = [(row[1], row[2]) for row in cursor.fetchall()]
      print(f'{t}: {cols}')
  "
    Expected Result: All 3 tables exist with correct columns
    Evidence: .sisyphus/evidence/task-3-db-schema.txt
  ```

  **Commit**: YES — Group 2
  - Message: `feat: add SQLite database layer with schema`
  - Files: `database.py`

---

- [ ] 4. template_store.py — Template CRUD

  **What to do**:
  Create `template_store.py` with these functions:

  - `create_template(name, description, system_prompt, model, temperature, inputs)` -> int
    - Inserts into `templates` table
    - Inserts each input into `template_inputs` table
    - Returns new template ID
    - `inputs` is a list of dicts: `[{key, label, type, required, placeholder, select_options, sort_order}]`

  - `get_template(template_id)` -> dict or None
    - Returns template with nested `inputs` list
    - Joins `template_inputs` sorted by `sort_order`

  - `list_templates()` -> list of dicts
    - Returns all templates (without inputs for listing efficiency)
    - Ordered by `updated_at DESC`

  - `update_template(template_id, name, description, system_prompt, model, temperature, inputs)`
    - Updates template row
    - Deletes old inputs, inserts new inputs
    - Updates `updated_at` timestamp

  - `delete_template(template_id)`
    - Deletes template (CASCADE deletes inputs and history)

  Use `get_connection()` from `database.py`.
  Return dicts from sqlite3.Row objects for easy consumption by Streamlit.

  **Must NOT do**:
  - Don't use an ORM
  - Don't add validation beyond required fields
  - Don't add caching

  **Parallelization**:
  - **Can Run In Parallel**: YES (Wave 1 with Tasks 1, 2, 3, 5, 6)
  - **Blocks**: Tasks 7, 8, 9, 10
  - **Blocked By**: Task 3 (database.py)

  **Acceptance Criteria**:
  - [ ] All CRUD functions work correctly
  - [ ] Creating a template with inputs saves correctly
  - [ ] Getting a template returns nested inputs
  - [ ] Updating replaces inputs
  - [ ] Deleting removes template and cascades

  **QA Scenarios**:
  ```
  Scenario: Full CRUD cycle
    Tool: Bash
    Preconditions: Database initialized
    Steps:
      1. uv run python -c "
  from database import init_db; init_db()
  from template_store import create_template, get_template, list_templates, update_template, delete_template

  # Create
  tid = create_template('Test', 'Desc', 'System prompt', 'gemini-2.5-pro', 0.7, [
      {'key': 'topic', 'label': 'Topic', 'type': 'TEXT', 'required': True, 'placeholder': 'Enter topic', 'select_options': '', 'sort_order': 0}
  ])
  print(f'Created template id={tid}')

  # Get
  t = get_template(tid)
  print(f'Got template: {t[\"name\"]}, inputs={len(t[\"inputs\"])}')

  # List
  templates = list_templates()
  print(f'List contains {len(templates)} templates')

  # Update
  update_template(tid, 'Updated', 'Desc2', 'SP2', 'gemini-2.5-flash', 0.3, [
      {'key': 'q', 'label': 'Question', 'type': 'TEXTAREA', 'required': False, 'placeholder': '', 'select_options': '', 'sort_order': 0}
  ])
  t2 = get_template(tid)
  print(f'Updated: name={t2[\"name\"]}, model={t2[\"model\"]}, inputs={len(t2[\"inputs\"])}')

  # Delete
  delete_template(tid)
  t3 = get_template(tid)
  print(f'After delete: {t3}')
  "
    Expected Result: Full CRUD cycle completes without errors
    Evidence: .sisyphus/evidence/task-4-crud-cycle.txt
  ```

  **Commit**: YES — Group 2
  - Message: `feat: add template CRUD with SQLite persistence`
  - Files: `template_store.py`

---

- [ ] 5. history_store.py — Execution History

  **What to do**:
  Create `history_store.py` with:

  - `save_execution(template_id, template_name, inputs_dict, response_text, response_type, response_data, model, temperature)` -> int
    - Serializes `inputs_dict` to JSON
    - Stores all execution metadata
    - Returns history entry ID

  - `list_history(limit=50)` -> list of dicts
    - Ordered by `created_at DESC`
    - Returns recent executions with metadata

  - `get_history_entry(entry_id)` -> dict
    - Returns full execution details

  - `delete_history(entry_id)`
    - Removes a history entry

  **Must NOT do**:
  - Don't add pagination (limit is fine for MVP)
  - Don't add export functionality

  **Parallelization**:
  - **Can Run In Parallel**: YES (Wave 1 with Tasks 1, 2, 3, 4, 6)
  - **Blocks**: Tasks 9, 10
  - **Blocked By**: Task 3 (database.py)

  **Acceptance Criteria**:
  - [ ] Saving execution persists correctly
  - [ ] Listing history returns entries ordered by time
  - [ ] Getting a single entry returns full details

  **QA Scenarios**:
  ```
  Scenario: Save and retrieve execution history
    Tool: Bash
    Preconditions: Database initialized
    Steps:
      1. uv run python -c "
  from database import init_db; init_db()
  from history_store import save_execution, list_history, get_history_entry

  eid = save_execution(1, 'Test Template', {'topic': 'AI'}, 'Response text', 'text', '', 'gemini-2.5-pro', 0.7)
  print(f'Saved execution id={eid}')

  entries = list_history()
  print(f'History entries: {len(entries)}')

  entry = get_history_entry(eid)
  print(f'Entry: template={entry[\"template_name\"]}, response_type={entry[\"response_type\"]}')
  "
    Expected Result: History save and retrieve works correctly
    Evidence: .sisyphus/evidence/task-5-history-store.txt
  ```

  **Commit**: YES — Group 2
  - Message: `feat: add execution history persistence`
  - Files: `history_store.py`

---

- [x] 6. gemini_client.py — Gemini API Wrapper

  **What to do**:
  Create `gemini_client.py` with:

  - `get_client()` -> `genai.Client`
    - Reads `GEMINI_API_KEY` from environment (via `dotenv.load_dotenv()`)
    - Returns configured client

  - `AVAILABLE_MODELS` — list of model dicts (current as of May 2026):
    ```python
    AVAILABLE_MODELS = [
        # Stable production models
        {"id": "gemini-2.5-pro",       "label": "Gemini 2.5 Pro — most advanced, complex reasoning (Stable)"},
        {"id": "gemini-2.5-flash",     "label": "Gemini 2.5 Flash — best price-performance (Stable)"},
        {"id": "gemini-2.5-flash-lite","label": "Gemini 2.5 Flash-Lite — fastest, cheapest (Stable)"},
        {"id": "gemini-3.1-flash-lite","label": "Gemini 3.1 Flash-Lite — next-gen budget (Stable)"},
        # Preview models
        {"id": "gemini-3.1-pro-preview","label": "Gemini 3.1 Pro Preview — next-gen advanced reasoning"},
        {"id": "gemini-3-flash-preview","label": "Gemini 3 Flash Preview — next-gen frontier performance"},
    ]
    ```

  - `generate(template_name, system_prompt, user_prompt, model, temperature, files=None)` -> dict
    - `system_prompt`: the system instruction
    - `user_prompt`: the merged user message (after variable replacement)
    - `files`: optional list of file paths for IMAGE/FILE inputs
    - Builds the contents list:
      - Start with text prompt
      - For each file, detect if image or other and add as appropriate Part
    - Calls `client.models.generate_content()`
    - Uses `google.genai.types` for configuring content parts
    - Returns dict:
      ```python
      {
          "text": response.text,  # The text portion
          "candidates": response.candidates,  # Full response for inspection
          "type": "text",  # or "image", "video", etc. based on response
          "raw": response  # Full response object
      }
      ```

  - Handle errors gracefully (API key missing, network errors, rate limiting)
  - Use `load_dotenv()` at module import time

  **Image/File handling**:
  ```python
  from google.genai import types
  from PIL import Image

  # For image files
  image = Image.open(file_path)
  content_parts.append(image)

  # For other files
  with open(file_path, 'rb') as f:
      content_parts.append(types.Part.from_bytes(
          data=f.read(),
          mime_type=guess_mime_type(file_path)
      ))
  ```

  **Must NOT do**:
  - Don't implement retry logic beyond basic try/except
  - Don't add streaming (keep simple for MVP)
  - Don't cache responses

  **Parallelization**:
  - **Can Run In Parallel**: YES (Wave 1 with Tasks 1, 2, 3, 4, 5)
  - **Blocks**: Task 9
  - **Blocked By**: None (stdlib + google-genai only)

  **Acceptance Criteria**:
  - [ ] `get_client()` creates a client without error when GEMINI_API_KEY is set
  - [ ] `generate()` function correctly builds prompt with files
  - [ ] Function handles missing API key gracefully with helpful error message
  - [ ] Model list is accurate and has at least 3 options

  **QA Scenarios**:
  ```
  Scenario: Client creation without API key shows helpful error
    Tool: Bash
    Preconditions: GEMINI_API_KEY is NOT set in .env, database is initialized
    Steps:
      1. uv run python -c "
  import os
  # Ensure no key is set
  if 'GEMINI_API_KEY' in os.environ:
      del os.environ['GEMINI_API_KEY']
  from gemini_client import get_client
  try:
      client = get_client()
      print('ERROR: Should have failed')
  except Exception as e:
      print(f'Got expected error: {type(e).__name__}')
  "
    Expected Result: Error raised about missing API key
    Evidence: .sisyphus/evidence/task-6-client-error-handling.txt
  ```

  **Commit**: YES — Group 2
  - Message: `feat: add Gemini API client with text/image/file support`
  - Files: `gemini_client.py`

---

- [ ] 7. app.py — Home / Template List Page

  **What to do**:
  Create `app.py` as the Streamlit entrypoint and home page.

  - `st.set_page_config(page_title="Prompt Templates", layout="wide")`
  - Show page title and app description
  - Display all templates in a styled table/list using `st.container()` or `st.dataframe()`
  - For each template, show:
    - Name
    - Description (truncated)
    - Model
    - Input count
    - Action buttons: **Run** (→ `/02_run`), **Edit** (→ `/01_create?id=X`), **Delete** (with confirmation)
  - Delete action: use `st.dialog()` or `st.popover()` for confirmation, or a two-step with session state
  - "Create New Template" button → `/01_create`
  - Handle empty state: "No templates yet. Create your first template!"
  - Use `template_store.list_templates()` and `template_store.delete_template()`

  **For navigation**: Since the user chose `pages/` directory approach, Streamlit auto-shows navigation. Use `st.switch_page()` for programmatic navigation:
  ```python
  st.switch_page("pages/02_run.py")
  ```

  **Must NOT do**:
  - Don't add pagination
  - Don't add search/filter (MVP)
  - Don't use complex CSS

  **Parallelization**:
  - **Can Run In Parallel**: YES (Wave 2 with Tasks 8, 9, 10)
  - **Blocks**: Task F1, F2, F3
  - **Blocked By**: Tasks 3, 4 (database + template store)

  **Acceptance Criteria**:
  - [ ] App starts with `uv run streamlit run app.py` without errors
  - [ ] Home page shows all templates or empty state
  - [ ] Run, Edit, Delete buttons are present for each template
  - [ ] Delete works with confirmation
  - [ ] Create New button navigates to create page

  **QA Scenarios**:
  ```
  Scenario: Home page loads without errors
    Tool: Browser automation / Python native
    Preconditions: Streamlit app running, database initialized with one template
    Steps:
      1. uv run streamlit run app.py &
      2. Wait for server to start
      3. curl http://localhost:8501/ 2>/dev/null | Select-String -Pattern "Prompt Templates" | ForEach-Object { "Home page loaded" }
    Expected Result: Home page renders with template list
    Evidence: .sisyphus/evidence/task-7-home-page.txt
  ```

  **Commit**: YES — Group 3
  - Message: `feat: add home page with template list and CRUD actions`
  - Files: `app.py`

---

- [ ] 8. pages/01_create.py — Create/Edit Template

  **What to do**:
  Create `pages/01_create.py` with a full template form.

  **Page logic**:
  - Read query param: `template_id = st.query_params.get("id")`
  - If `id` is set → Edit mode: load template via `template_store.get_template(template_id)`
  - If `id` not set → Create mode: empty form

  **Form fields** (always visible):
  - `st.text_input("Template Name")` — required
  - `st.text_area("Description")`
  - `st.text_area("System Prompt", height=200)` — with hint about placeholder variables
  - `st.selectbox("Model", options=AVAILABLE_MODELS, format_func=lambda m: m["label"])`
  - `st.slider("Temperature", min_value=0.0, max_value=2.0, value=0.7, step=0.05)`

  **Dynamic Input Fields Builder**:
  - Section heading: "Input Fields"
  - Button: "Add Input Field"
  - Each input field stored in `st.session_state.input_fields` — a list of dicts
  - Each field has:
    - `st.text_input("Key (variable name)")` — e.g. `topic`, `document_text`
    - `st.text_input("Label")` — e.g. "Topic", "Document Text"
    - `st.selectbox("Type")` — TEXT, TEXTAREA, IMAGE, FILE, NUMBER, BOOLEAN, SELECT
    - `st.checkbox("Required")`
    - `st.text_input("Placeholder")` — shown only for TEXT, TEXTAREA
    - `st.text_area("Options (one per line)")` — shown only for SELECT type
    - "Remove" button to delete the field
  - Use `st.expander()` or `st.container(border=True)` for each input field card
  - Show field number / key as the expander title

  **Session state management**:
  ```python
  if "input_fields" not in st.session_state:
      st.session_state.input_fields = []

  if st.button("Add Input Field"):
      st.session_state.input_fields.append({"key": "", "label": "", "type": "TEXT", "required": False, "placeholder": "", "options": "", "sort_order": len(st.session_state.input_fields)})
  ```

  **Save logic**:
  - On "Save Template" button click:
    - Validate name is not empty
    - Validate all fields have unique keys
    - Call `create_template()` or `update_template()`
    - Show success message
    - Navigate to home page after short delay
  - Handle Edit mode correctly (pre-fill all fields)

  **Must NOT do**:
  - Don't add real-time validation
  - Don't add drag-and-drop reordering
  - Don't use forms library (raw st.form is fine)

  **Parallelization**:
  - **Can Run In Parallel**: YES (Wave 2 with Tasks 7, 9, 10)
  - **Blocks**: None
  - **Blocked By**: Tasks 3, 4 (database + template store)

  **Acceptance Criteria**:
  - [ ] Create mode shows empty form
  - [ ] Edit mode pre-fills form with existing template data
  - [ ] Can add multiple input fields of different types
  - [ ] Can remove input fields
  - [ ] Save creates/updates template correctly in DB
  - [ ] Validation: empty name shows error
  - [ ] Validation: duplicate keys show error
  - [ ] After save, navigates to home page

  **QA Scenarios**:
  ```
  Scenario: Create template with all input types
    Tool: Streamlit app test (via Python)
    Preconditions: Database initialized, app running
    Steps:
      1. Create template programmatically via template_store
      2. Verify it appears in list_templates
    (UI testing via Playwright for full end-to-end)
    Expected Result: Template created with all fields
    Evidence: .sisyphus/evidence/task-8-create-template.txt
  ```

  **Commit**: YES — Group 3
  - Message: `feat: add create/edit template page with dynamic input field builder`
  - Files: `pages/01_create.py`

---

- [ ] 9. pages/02_run.py — Run Template

  **What to do**:
  Create `pages/02_run.py` — the core execution page.

  **Page flow**:
  1. **Template selector**: `st.selectbox("Select Template", options=list_templates(), format_func=lambda t: t["name"])`
     - On template change, store selected ID in `st.session_state.selected_template_id`
     - When no templates exist: show message "Create a template first" with link to create page

  2. **Dynamic form rendering**: For each input in the selected template's `inputs` list:
     ```python
     for field in template["inputs"]:
         field_key = f"field_{field['id']}"
         if field["type"] == "TEXT":
             st.text_input(field["label"], key=field_key, placeholder=field.get("placeholder", ""))
         elif field["type"] == "TEXTAREA":
             st.text_area(field["label"], key=field_key, placeholder=field.get("placeholder", ""))
         elif field["type"] == "IMAGE":
             st.file_uploader(field["label"], key=field_key, type=["png", "jpg", "jpeg", "gif", "webp"])
         elif field["type"] == "FILE":
             st.file_uploader(field["label"], key=field_key)
         elif field["type"] == "NUMBER":
             st.number_input(field["label"], key=field_key)
         elif field["type"] == "BOOLEAN":
             st.checkbox(field["label"], key=field_key)
         elif field["type"] == "SELECT":
             options = json.loads(field.get("select_options", "[]")) if field.get("select_options") else []
             st.selectbox(field["label"], options, key=field_key)
     ```

  3. **Prompt preview**: Show the system prompt in a read-only expander with placeholder variables highlighted

  4. **Run button**: `st.button("Run", type="primary")`
     - Validate required fields are filled
     - Build user prompt by replacing `{{key}}` with actual values
     - Save uploaded files to `uploads/` directory
     - Call `gemini_client.generate()`
     - Display results

  5. **Result display**:
     - Show loading spinner during API call
     - Based on `response_type`:
       - `text`: `st.markdown()` or `st.code()`
       - `image`: `st.image()`
       - `video`: `st.video()` (streamlit supports video from bytes/file)
       - Other: `st.text()` for the raw response
     - Show model used, temperature, response time
     - Option to copy response

  6. **Error handling**:
     - Missing API key → show error with link to `.env` setup
     - API errors → show error message from Gemini
     - Validation errors → show inline

  **Variable replacement**:
  ```python
  import re

  def replace_variables(prompt, values):
      def replacer(match):
          key = match.group(1).strip()
          return str(values.get(key, match.group(0)))
      return re.sub(r'\{\{(\w+)\}\}', replacer, prompt)
  ```

  **File upload handling**:
  ```python
  import tempfile
  import os

  def save_uploaded_file(uploaded_file):
      file_path = os.path.join("uploads", uploaded_file.name)
      with open(file_path, "wb") as f:
          f.write(uploaded_file.getbuffer())
      return file_path
  ```

  **Must NOT do**:
  - Don't implement streaming response (keep simple)
  - Don't add conversation history within a session
  - Don't add response comparison features

  **Parallelization**:
  - **Can Run In Parallel**: YES (Wave 2 with Tasks 7, 8, 10)
  - **Blocks**: Task F1, F2, F3
  - **Blocked By**: Tasks 3, 4, 5, 6 (database + template store + history + gemini client)

  **Acceptance Criteria**:
  - [ ] Template selector shows all templates
  - [ ] Dynamic form renders correct fields for selected template
  - [ ] All 7 input types render correctly
  - [ ] File uploads save to `uploads/` directory
  - [ ] Variable replacement works for all `{{key}}` patterns
  - [ ] Run button calls Gemini API (or shows API key missing error gracefully)
  - [ ] Response displays correctly based on type
  - [ ] Execution is saved to history
  - [ ] Loading state shown during API call
  - [ ] Required field validation works

  **QA Scenarios**:
  ```
  Scenario: Run template with text-only fields
    Tool: Python native test (without actual API key)
    Preconditions: Database has a template with TEXT inputs
    Steps:
      1. Create template with name="Test", system_prompt="Answer about {{topic}}", one TEXT input (key="topic")
      2. Test variable replacement logic:
         import re
         prompt = "Answer about {{topic}}"
         values = {"topic": "AI safety"}
         result = re.sub(r'\{\{(\w+)\}\}', lambda m: str(values.get(m.group(1), m.group(0))), prompt)
         assert result == "Answer about AI safety", f"Expected 'Answer about AI safety', got '{result}'"
      3. Test that required field validation catches empty value
    Expected Result: Variable replacement works, validation catches empty required fields
    Evidence: .sisyphus/evidence/task-9-variable-replacement.txt
  ```

  **Commit**: YES — Group 3
  - Message: `feat: add run template page with dynamic form and Gemini integration`
  - Files: `pages/02_run.py`

---

- [ ] 10. pages/03_history.py — Execution History

  **What to do**:
  Create `pages/03_history.py` to display past executions.

  **Page layout**:
  - Show list of past executions in reverse chronological order
  - Use `st.dataframe()` or custom `st.container()` layout
  - Each entry shows:
    - Timestamp (formatted)
    - Template name
    - Model used
    - Input summary (truncated JSON keys)
    - Response preview (first 100 chars)
    - "View Details" expander or button

  **Detail view**:
  - Show full inputs as formatted JSON or key-value pairs
  - Show full response (markdown for text, image for image responses, etc.)
  - Show metadata: model, temperature, timestamp

  **Delete individual history entry**: Button with confirmation

  **Clear all history**: Optional button with confirmation

  **Empty state**: "No execution history yet. Run a template to see results here."

  **Must NOT do**:
  - Don't add filtering or search
  - Don't add export/CSV download
  - Don't add pagination beyond limit

  **Parallelization**:
  - **Can Run In Parallel**: YES (Wave 2 with Tasks 7, 8, 9)
  - **Blocks**: Task F1, F2, F3
  - **Blocked By**: Tasks 3, 5 (database + history store)

  **Acceptance Criteria**:
  - [ ] History page shows all past executions
  - [ ] Detail view shows full execution data
  - [ ] Delete works with confirmation
  - [ ] Empty state shown when no history exists
  - [ ] Entries ordered by most recent first

  **QA Scenarios**:
  ```
  Scenario: History page displays saved executions
    Tool: Python native test
    Preconditions: Database has some execution history entries
    Steps:
      1. Save 2 execution entries via history_store
      2. Query list_history()
      3. Verify entries are ordered by created_at DESC
      4. Verify detail view returns full data
    Expected Result: History displays correctly, ordered by most recent
    Evidence: .sisyphus/evidence/task-10-history-display.txt
  ```

  **Commit**: YES — Group 3
  - Message: `feat: add execution history page with detail view`
  - Files: `pages/03_history.py`

---

## Final Verification Wave

- [ ] F1. **Full App Smoke Test**
  Launch Streamlit app, verify:
  - [ ] All 4 pages render without errors
  - [ ] Navigation sidebar shows all pages
  - [ ] Template CRUD cycle works (create → list → edit → delete)
  - [ ] Dynamic form renders all 7 input types
  - [ ] Variable replacement works correctly
  - [ ] File upload saves to disk
  - [ ] History saves and displays

  **Commands**:
  ```bash
  uv run streamlit run app.py
  ```

  **Git verification**:
  - [ ] `git log --oneline` — should show 3+ commits with clear messages
  - [ ] `git status` — working tree is clean (no dirty/uncommitted files)
  - [ ] `git diff --stat` — no unstaged changes remaining

- [ ] F2. **Edge Case Verification**
  - [ ] Empty state: no templates → "Create your first template"
  - [ ] Empty state: no history → "No execution history"
  - [ ] Missing API key → graceful error message (not a crash)
  - [ ] Duplicate input field keys → validation error
  - [ ] Required fields empty → validation stops submission
  - [ ] Very long text in textarea → handled
  - [ ] Delete template with history → cascade works

- [ ] F3. **Code Quality + Consistency**
  - [ ] All imports are used (no unused imports)
  - [ ] Consistent naming: snake_case for functions/variables, PascalCase rarely
  - [ ] No `print()` statements in production code (use `st.error()` / `st.warning()` instead)
  - [ ] No hardcoded secrets or API keys in code
  - [ ] `.env` file is in `.gitignore`
  - [ ] Streamlit patterns follow best practices (no anti-patterns)
  - [ ] `git log` — verify 3+ meaningful commits with clear messages
  - [ ] `git status` — clean working tree (no uncommitted changes)

---

## Commit Strategy

The project uses **incremental git commits** per logical grouping. Each commit is made immediately after its tasks complete, before starting the next group. This creates a meaningful git history.

### Commit Group 1 — Project scaffolding
**When**: After Tasks 1 + 2 complete (Wave 1 start)
**Files**: `pyproject.toml`, `.python-version`, `uv.lock`, `.env.example`, `.gitignore`, `uploads/.gitkeep`, `.sisyphus/evidence/.gitkeep`
```
git add pyproject.toml .python-version uv.lock .env.example .gitignore uploads/ .sisyphus/
git commit -m "chore: initialize project scaffolding

- git init + uv project setup with pyproject.toml
- Gitignore for Python, uv, DB, uploads, and env files
- .env.example with GEMINI_API_KEY placeholder
- Directories: uploads/ (temp files), .sisyphus/evidence/ (QA output)"
```

### Commit Group 2 — Backend foundation
**When**: After Tasks 3 + 4 + 5 + 6 complete (Wave 1 end)
**Files**: `database.py`, `template_store.py`, `history_store.py`, `gemini_client.py`
```
git add database.py template_store.py history_store.py gemini_client.py
git commit -m "feat: add backend foundation — DB, template CRUD, history, Gemini client

- SQLite database layer with 3 tables (templates, template_inputs, execution_history)
- Template CRUD: create, read, update, delete with cascading inputs
- Execution history: save, list, get with metadata
- Gemini client: text/image/file generation with google-genai SDK
- 6 available models from current Gemini lineup"
```

### Commit Group 3 — Streamlit pages
**When**: After Tasks 7 + 8 + 9 + 10 complete (Wave 2 end)
**Files**: `app.py`, `pages/01_create.py`, `pages/02_run.py`, `pages/03_history.py`
```
git add app.py pages/
git commit -m "feat: add Streamlit UI pages — list, create, run, history

- Template list home page with run/edit/delete actions
- Create/edit template page with dynamic input field builder (7 types)
- Run page with dynamic form rendering and Gemini API integration
- Variable replacement with {{key}} syntax in prompts
- Execution history page with detail view
- Multi-format response rendering (text, image, video)"
```

### Commit Group 4 (optional) — Final polish
**When**: After Final Verification (F1+F2+F3)
**Files**: Any fixes from verification
```
git add -A
git commit -m "chore: final fixes from verification review"
```

**Commit workflow rule**: Each commit is made **immediately** after its group's tasks complete. Never batch commits at the end. This ensures:
- Each commit is a coherent, reviewable unit
- If something breaks, `git bisect` works precisely
- Progress is tracked in git history, not just in memory
- Rollback is surgical (revert one group, not the whole MVP)

---

## Success Criteria

### Verification Commands
```bash
# Install dependencies
uv sync

# Run the app
uv run streamlit run app.py

# Quick sanity check (no Streamlit needed)
uv run python -c "
from database import init_db; init_db()
from template_store import create_template, list_templates, get_template, delete_template
from history_store import save_execution, list_history
import os, json

# Verify DB tables
import sqlite3
conn = sqlite3.connect('templates.db')
tables = [r[0] for r in conn.execute(\"SELECT name FROM sqlite_master WHERE type='table'\").fetchall()]
assert 'templates' in tables, 'templates table missing'
assert 'template_inputs' in tables, 'template_inputs table missing'
assert 'execution_history' in tables, 'execution_history table missing'
print(f'✓ DB tables: {tables}')

# Verify template CRUD
tid = create_template('Sanity Check', 'Test template', 'You are a {{role}}', 'gemini-2.5-pro', 0.5, [
    {'key': 'role', 'label': 'Role', 'type': 'TEXT', 'required': True, 'placeholder': 'e.g. assistant', 'select_options': '', 'sort_order': 0}
])
t = get_template(tid)
assert t['name'] == 'Sanity Check'
assert len(t['inputs']) == 1
assert t['inputs'][0]['key'] == 'role'
print(f'✓ Template CRUD: create, get, list')

# Verify history
eid = save_execution(tid, 'Sanity Check', {'role': 'assistant'}, 'Hello!', 'text', '', 'gemini-2.5-pro', 0.5)
entries = list_history()
assert len(entries) >= 1
print(f'✓ History: save, list')

# Verify variable replacement
import re
prompt = 'You are a {{role}}'
result = re.sub(r'\{\{(\w+)\}\}', lambda m: str({'role': 'doctor'}.get(m.group(1), m.group(0))), prompt)
assert result == 'You are a doctor'
print(f'✓ Variable replacement: {{role}} → doctor')

# Clean up
delete_template(tid)
print(f'✓ Template delete: cascaded')

print()
print('All sanity checks passed!')
"
```

### Final Checklist
- [ ] All tasks complete and verified
- [ ] App starts with `uv run streamlit run app.py`
- [ ] Template CRUD works end-to-end
- [ ] Dynamic forms render correctly
- [ ] Variable replacement works
- [ ] File uploads handled correctly
- [ ] Gemini API integration works (with valid key)
- [ ] Execution history is persisted and viewable
- [ ] Multi-format responses displayed correctly
- [ ] `.gitignore` includes all necessary patterns

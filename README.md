# Prompt Template Engine

Create, manage, and run reusable AI prompt templates against Gemini, DashScope, or OpenAI APIs — all through a Streamlit UI.

## Quick start

```bash
uv sync
uv run -m streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## Prerequisites

- Python 3.11+
- `uv` package manager ([install guide](https://docs.astral.sh/uv/#installation))
- API keys for at least one provider (Gemini, DashScope, or OpenAI)

## Setup

1. Clone the repo and install dependencies:
   ```bash
   git clone <repo-url>
   cd prompt-template-engine
   uv sync
   ```

2. Create a `.env` file from the template:
   ```bash
   cp .env.example .env
   ```

3. Add your API key(s) to `.env`:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   DASHCOPE_API_KEY=your_dashscope_api_key_here
   OPENAI_API_KEY=your_openai_api_key_here
   ```

   Optionally set an `APP_PASSWORD` to password-protect the entire app.

4. Start the app:
   ```bash
   uv run -m streamlit run app.py
   ```

## Features

- **Template CRUD** — Create, edit, list, and delete prompt templates
- **Dynamic input fields** — 7 field types: text, textarea, image, file, number, boolean, select
- **Variable replacement** — Use `{{variable_name}}` placeholders in prompts, filled via dynamic forms
- **Multi-provider support** — 40+ models from Gemini, DashScope, and OpenAI
- **Execution history** — All runs are saved with full input/output metadata for review
- **Optional auth** — Password-gate the entire app with `APP_PASSWORD`

## Project structure

```
app.py                     → Entry point + optional login gate
pages/                     → Streamlit page files
  ├── 00_home.py           → Template list, CRUD actions, pagination
  ├── 01_create.py         → Create/edit templates with dynamic field builder
  ├── 02_run.py            → Select template → fill form → run → see results
  └── 03_history.py        → View and delete past executions
src/prompt_template/       → Python package (backend logic)
  ├── database.py          → SQLite connection and schema
  ├── template_store.py    → Template CRUD operations
  ├── history_store.py     → Execution history persistence
  ├── gemini_client.py     → Real Gemini API wrapper
  └── gemini_mock.py       → Mock client for offline testing
tests/                     → Standalone test scripts (no test runner needed)
uploads/                   → Uploaded images/files during runtime
```

## Usage

1. **Create a template** — Define a system prompt with `{{placeholders}}`, choose a model and temperature, and add input fields matching each placeholder.
2. **Run a template** — Select a template, fill in the form fields, and hit Run. The placeholders are replaced with your values before the API call.
3. **Review history** — Past executions are saved with full input/output details, filterable by template.

## Running tests

```bash
uv run python tests/test_variable_replacement.py
uv run python tests/test_full_flow.py
uv run python tests/test_error_handling.py
```

Tests are standalone scripts — no pytest required. Exit code 0 means all passed.

## Tech stack

| Layer | Choice |
|-------|--------|
| Language | Python 3.11 |
| Web framework | Streamlit |
| Package manager | uv |
| LLM SDK | google-genai v2+, dashscope, openai |
| Database | SQLite (stdlib sqlite3) |
| File storage | Local `uploads/` directory |

## 2026-05-12: Task 3 - database.py created

- Created database.py with DATABASE_PATH, get_connection(), and init_db()
- Schema: 3 tables (templates, template_inputs, execution_history) + 3 indexes
- get_connection() enables WAL mode and foreign keys, uses sqlite3.Row factory
- Verified: uv run python -c imports and init_db works
- Evidence: .sisyphus/evidence/task-3-db-schema.txt

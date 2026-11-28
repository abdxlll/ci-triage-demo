# ci-triage-demo

Demo repository for **ci-triage-agent**, a GitHub App that diagnoses failed CI runs
and comments on the pull request with the likely cause and fix.

The code here is a small task-manager REST API (FastAPI + SQLite + Pydantic v2) with
a pytest suite that runs on every pull request. `main` stays green. The open pull
requests contain deliberately broken changes (a real bug, a syntax error, a bad
dependency, a flaky test, a timeout, ...) so the bot has realistic failures to
diagnose. They are intentionally never merged.

## Run

```bash
python -m venv .venv
.venv/Scripts/activate      # Windows; use `source .venv/bin/activate` elsewhere
pip install -r requirements.txt
pytest -v
uvicorn app.main:app --reload
```

## Endpoints

| Method | Path | Notes |
|---|---|---|
| GET | `/health` | |
| POST | `/tasks` | `title` required, `priority` 1-5 (1 = most urgent), `due_date` accepts `"tomorrow"`, `"in 3 days"`, `"2026-12-01"` |
| GET | `/tasks` | `?status=todo\|in_progress\|done`, `?sort=created\|priority\|due_date`, `?q=keyword` |
| GET | `/tasks/{id}` | |
| PATCH | `/tasks/{id}` | partial update |
| DELETE | `/tasks/{id}` | |

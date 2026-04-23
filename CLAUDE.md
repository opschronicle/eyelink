# CLAUDE.md
We are building an app described in @SPEC.MD. Read that file for general architectural tasks or to double-check the exact database structure, tech stack or application architecture.

Keep your replies extremely concise and focus on conveying the key information. No uncessacary fluff, no long code snippets.

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

**Eyelink** — a chat-style Troubleshooting Assistant (Phase 1 POC). Full product spec is in `SPEC.MD`.

## Commands

```bash
# Install / sync dependencies
uv sync

# Start dev server (PORT=3008, hot-reload)
./dev.sh

# Run tests
uv run pytest

# Run a single test file
uv run pytest tests/test_auth.py

# Run a single test by name
uv run pytest tests/test_auth.py::test_login_succeeds

# Compile Tailwind CSS (once standalone CLI binary is added)
./tailwind -i app/static/src/input.css -o app/static/css/output.css --watch
```

## Architecture

The app uses the **Flask application factory** pattern. `run.py` is the `FLASK_APP` entry point; it calls `create_app()` from `app/__init__.py` and exposes the `app` instance for `flask run`.

The intended layered structure (per SPEC.MD) is:

```
Flask blueprints  →  service layer  →  repositories  →  SQLAlchemy / SQLite
```

- **`app/__init__.py`** — `create_app()` factory; registers blueprints, extensions, and config
- **`app/extensions.py`** — shared extension instances (`db`, `security`) initialized separately to avoid circular imports
- **`app/models/`** — SQLAlchemy models; `user.py` defines the Flask-Security-Too `User` and `Role` models (must include `fs_uniquifier`, `active`, and the `roles` relationship)
- **`app/blueprints/`** — thin route handlers; one blueprint per domain (`me`, `sessions`, `messages`)
- **`app/services/`** — business logic called by blueprints
- **`app/repositories/`** — all direct SQLAlchemy queries live here; blueprints and services never query the DB directly

## Key conventions

**Authentication** is fully delegated to Flask-Security-Too. Never hand-roll login/logout/registration logic. Use `@auth_required` for protected routes and `@roles_required("Admin")` for admin-only routes. `current_user` (Flask-Login) is the source of truth for the authenticated user — never trust a client-supplied `user_id`.

**API responses** follow a consistent envelope:
- Success: `{"data": {...}}`
- Error: `{"error": {"code": "SCREAMING_SNAKE", "message": "..."}}`

**Database writes that touch more than one table** (e.g., inserting both the user message and the assistant reply) must be wrapped in a single SQLAlchemy transaction so partial writes cannot occur.

**Session ownership** must be verified on every chat-session and message route: `session.user_id == current_user.id`. Return 404 (not 403) when a session is not found or not owned by the caller — do not reveal that another user's session exists.

## Environment

All config comes from `.env` (loaded by `python-dotenv` inside `create_app()`). Required variables:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Flask session signing |
| `SECURITY_PASSWORD_SALT` | Flask-Security-Too password hashing |
| `DATABASE_URL` | SQLAlchemy DB URI (`sqlite:///instance/app.db`) |
| `PORT` | Dev server port (default `3008`) |

## Tailwind CSS

The project uses the **standalone Tailwind CLI binary** — no Node.js. The binary (`./tailwind`) must be downloaded separately. Source: `app/static/src/input.css` → compiled output: `app/static/css/output.css`. Templates link only to `output.css`; never edit it by hand.

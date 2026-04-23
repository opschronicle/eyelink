# Technical Design Document
## Troubleshooting Assistant — Phase 1

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12+ |
| Web Framework | Flask |
| Package Manager | [uv](https://docs.astral.sh/uv/) |
| Authentication | [Flask-Security-Too](https://flask-security-too.readthedocs.io/en/stable/) |
| Roles | Admin, User |
| Database | SQLite |
| ORM | Flask-SQLAlchemy |
| CSS Framework | Tailwind CSS (standalone CLI) |

**Package management:** `uv` is used for all dependency management. The project uses `pyproject.toml` and `uv.lock` instead of `requirements.txt`.

**Authentication:** Flask-Security-Too handles registration, login, logout, password hashing, session management, and role-based access control (RBAC). Two roles are defined: `Admin` and `User`.

**Tailwind CSS:** The standalone Tailwind CLI binary is used — no Node.js required. CSS is compiled from `app/static/src/input.css` to `app/static/css/output.css`.

---

## 1. Executive Summary

This document defines the Phase 1 technical design for a simple chat-style Troubleshooting Assistant.

Phase 1 delivers only the core product shell:

- User registration and secure login/logout (via Flask-Security-Too)
- Chat session list in a left sidebar
- Message persistence per user and per session
- Fixed assistant reply of `"Message received"`
- Restore prior sessions and message history after logout/login

This phase does not include any real troubleshooting logic, LLM integration, search, admin features, or advanced workflows. The purpose is to create a clean, secure, implementation-ready base that behaves like a lightweight ChatGPT-style application.

This design is opinionated and practical for Phase 1:

- Flask serves both pages and JSON APIs
- Flask-Security-Too manages all auth and session lifecycle
- SQLite is the single database for this phase
- REST-style JSON endpoints are used for chat operations
- Tailwind CSS (standalone CLI) is used for fast, clean UI delivery

---

## 2. Goals and Non-Goals

### 2.1 Goals

Phase 1 must provide:

- **User registration** with name, email, and password
- **Secure login and logout**
- **Chat-style UI** with:
  - Left sidebar for sessions
  - Main chat window
  - Input box and send action
- **Persistent storage** for users, chat sessions, chat messages, and login sessions
- **Per-user data isolation** — users only see their own sessions and messages
- **Message flow** — user sends message → stored → assistant replies `"Message received"` → stored → both shown in chat
- **History restoration** — after login, previous sessions are listed and selecting one loads prior messages

### 2.2 Non-Goals

Phase 1 does not include:

- Troubleshooting engine
- LLM/AI integration
- Advanced search
- Streaming responses
- Attachments
- Session sharing
- Admin dashboards
- Multi-tenant enterprise controls
- Analytics
- Message editing/deleting

---

## 3. Functional Requirements

### 3.1 Authentication

- User can register with name, email, and password (handled by Flask-Security-Too)
- User can log in with email and password
- User can log out
- Authenticated session persists across page refresh
- After login, chat screen shows welcome message with the user's name
- Roles: new users are assigned the `User` role by default; `Admin` role is reserved for administrators

### 3.2 Session Management

- Authenticated user can view their own chat sessions
- Sessions are ordered by most recently updated
- User can create a new chat session
- User can select an existing session
- User cannot access another user's session

### 3.3 Messaging

- User can send a message in a selected session
- If no session exists, app may create one automatically
- User message is stored in SQLite
- Assistant reply `"Message received"` is stored in the same session
- Messages are returned in chronological order

### 3.4 Persistence

- Sessions persist across logout/login
- Messages persist across logout/login
- User can see previous history after logging back in
- Only the owner can access the data

---

## 4. Non-Functional Requirements

| Category | Requirement |
|---|---|
| Simplicity | Easy to build and debug |
| Maintainability | Clear route/service/data separation |
| Security | Password hashing (Flask-Security-Too), secure sessions, auth checks |
| Performance | Responsive for Phase 1 use |
| Reliability | DB transactions for message writes |
| Portability | Easy local setup with `uv` |
| Testability | Flask routes and DB logic should be easy to test |
| UX | Clean chat-like interface with empty/loading/error states |

---

## 5. User Stories and Acceptance Criteria

### 5.1 Registration

**User story:** As a new user, I want to create an account so I can use the application and have my own chat history.

**Acceptance criteria:**

- Valid name, email, and password create an account
- Duplicate email is rejected
- Password is never stored in plain text (Flask-Security-Too handles hashing)
- User is assigned the `User` role automatically
- User is either redirected to login or auto-logged in

### 5.2 Login

**User story:** As a registered user, I want to log in securely so I can access my chat history.

**Acceptance criteria:**

- Valid credentials create an authenticated session
- Invalid credentials return a generic error
- On login success, user sees chat UI and welcome message with name
- Refreshing the page preserves login session until logout or expiry

### 5.3 Logout

**User story:** As a logged-in user, I want to log out securely.

**Acceptance criteria:**

- Logout invalidates the active session
- Session cookie is cleared
- User is redirected to login
- Refresh does not restore old session after logout

### 5.4 Sessions

**User story:** As a logged-in user, I want to create and select chat sessions.

**Acceptance criteria:**

- User can create a new session
- User sees only their sessions
- Sessions are ordered by latest activity
- Existing session can be selected and loaded

### 5.5 Send Message

**User story:** As a logged-in user, I want to send a message and receive a reply so the application behaves like a chat system.

**Acceptance criteria:**

- User message is stored
- Assistant reply `"Message received"` is stored
- Both messages appear in the UI
- Refresh keeps the conversation intact

### 5.6 Restore History

**User story:** As a returning user, I want my earlier sessions and messages restored when I log back in.

**Acceptance criteria:**

- Sessions load after login
- Selecting a session loads stored messages
- Messages appear in correct order
- Other users' sessions are not visible

---

## 6. System Architecture

### 6.1 High-Level Architecture

```
+-----------------------+
| Browser               |
| Tailwind UI           |
| Chat + Sidebar        |
+-----------+-----------+
            |
            | HTTPS / JSON / HTML
            v
+-----------------------+
| Flask Application     |
|-----------------------|
| Flask-Security-Too    |
| Auth Routes           |
| Session Routes        |
| Message Routes        |
| Services              |
| Validation            |
| Authorization         |
| Templates / Static    |
+-----------+-----------+
            |
            | SQL (SQLAlchemy)
            v
+-----------------------+
| SQLite Database       |
|-----------------------|
| user                  |
| role                  |
| user_roles            |
| chat_sessions         |
| chat_messages         |
+-----------------------+
```

### 6.2 Architecture Style

```
Flask blueprints/routes
 -> service layer
   -> repository / DB helpers
     -> SQLite (via SQLAlchemy)
```

This keeps route handlers thin and makes testing easier.

---

## 7. Frontend Design

### 7.1 Main Screens

**Unauthenticated:**
- Login page
- Registration page

**Authenticated:**
- Chat shell: header, left sidebar, main chat area, message composer

### 7.2 Authenticated Layout

```
+---------------------------------------------------------------+
| Header: Welcome, John                             Logout      |
+--------------------------+------------------------------------+
| Sidebar                  | Chat Window                        |
|--------------------------|------------------------------------|
| + New Session            | [message list]                     |
|                          |                                    |
| Session 1                | User: Hello                        |
| Session 2                | Assistant: Message received        |
| Session 3                |                                    |
|                          |                                    |
|                          |------------------------------------|
|                          | [ Type a message...          ][Send]|
+--------------------------+------------------------------------+
```

### 7.3 Sidebar Behavior

Sidebar includes:

- New Session button
- Session list
- Selected session highlight

**Session title strategy:**

- Default title: `"New Chat"`
- After first user message, if title is still `"New Chat"`, rename it to a truncated version of the first message (first 50 characters)

### 7.4 Main Chat Area

The main area includes:

- Welcome state if no session is selected
- Empty session prompt if session has no messages
- Message history when loaded
- Text input and send button at bottom

**Message layout:**

- User messages aligned right
- Assistant messages aligned left

### 7.5 UI States

**Empty state** — when no sessions exist:
- Show: `"No chats yet"`
- Button: `"Start New Chat"`

**Empty session state** — when a session exists but has no messages:
- Show: `"Send your first message"`

**Loading state:**
- Loading placeholder for sessions
- Loading state for message history
- Send button disabled while request is in flight

**Error state** — inline friendly errors:
- `"Unable to load sessions"`
- `"Unable to load messages"`
- `"Unable to send message"`
- `"Your session expired. Please log in again."`

---

## 8. Backend/API Design

### 8.1 API Style

REST-style JSON API endpoints under `/api`, with Flask handling both HTML pages and API routes.

API prefixes:

```
/api/auth/*        (Flask-Security-Too handles /login, /logout, /register)
/api/me
/api/sessions
/api/sessions/<id>/messages
```

> **Note:** Flask-Security-Too provides `/login`, `/logout`, and `/register` routes by default. These are configured and extended as needed. The `/api/me` and session/message routes are custom Flask blueprints.

### 8.2 Response Conventions

**Success:**

```json
{
  "data": {}
}
```

**Error:**

```json
{
  "error": {
    "code": "INVALID_CREDENTIALS",
    "message": "Invalid email or password"
  }
}
```

### 8.3 Project Structure

```
troubleshooting-assistant/
├─ pyproject.toml          # uv-managed dependencies
├─ uv.lock
├─ run.py
├─ tailwind                # Tailwind standalone CLI binary
├─ tailwind.config.js
├─ app/
│  ├─ __init__.py          # Flask app factory
│  ├─ config.py
│  ├─ extensions.py        # db, security, mail
│  ├─ models/
│  │  ├─ user.py           # Flask-Security-Too User + Role models
│  │  ├─ chat_session.py
│  │  └─ chat_message.py
│  ├─ repositories/
│  │  ├─ chat_session_repository.py
│  │  └─ chat_message_repository.py
│  ├─ services/
│  │  ├─ session_service.py
│  │  └─ message_service.py
│  ├─ blueprints/
│  │  ├─ me.py
│  │  ├─ sessions.py
│  │  └─ messages.py
│  ├─ templates/
│  │  ├─ base.html
│  │  ├─ security/         # Flask-Security-Too template overrides
│  │  │  ├─ login_user.html
│  │  │  └─ register_user.html
│  │  └─ chat.html
│  ├─ static/
│  │  ├─ css/
│  │  │  └─ output.css     # compiled Tailwind output
│  │  ├─ js/
│  │  │  └─ app.js
│  │  └─ src/
│  │     └─ input.css      # Tailwind source
│  └─ utils/
│     ├─ validators.py
│     └─ time.py
├─ migrations/
├─ tests/
│  ├─ conftest.py
│  ├─ test_auth.py
│  ├─ test_sessions.py
│  ├─ test_messages.py
│  └─ test_e2e.py
└─ instance/
   └─ app.db
```

---

## 9. Database Schema Design

### 9.1 Tables

Flask-Security-Too requires:

- `user`
- `role`
- `user_roles` (many-to-many join)

Application tables:

- `chat_sessions`
- `chat_messages`

> The `auth_sessions` / `user_sessions` table from the Flask-Security-Too `SECURITY_TRACKABLE` feature is optional for Phase 1. Flask manages session cookies natively; no custom auth session table is needed.

### 9.2 Schema Overview

```
user (1) ----- (many) chat_sessions
chat_sessions (1) ----- (many) chat_messages
user (many) ----- (many) role  [via user_roles]
```

### 9.3 `user` Table

> Defined as a SQLAlchemy model inheriting from Flask-Security-Too's `UserMixin`.

| Field | Type | Constraints | Notes |
|---|---|---|---|
| id | INTEGER | PK autoincrement | |
| email | TEXT | NOT NULL UNIQUE | lowercase |
| password | TEXT | NOT NULL | hashed by Flask-Security-Too |
| name | TEXT | NOT NULL | display name |
| active | BOOLEAN | NOT NULL DEFAULT 1 | required by Flask-Security-Too |
| fs_uniquifier | TEXT | NOT NULL UNIQUE | required by Flask-Security-Too |
| created_at | TEXT | NOT NULL | ISO timestamp |
| updated_at | TEXT | NOT NULL | ISO timestamp |

### 9.4 `role` Table

> Defined as a SQLAlchemy model inheriting from Flask-Security-Too's `RoleMixin`.

| Field | Type | Constraints | Notes |
|---|---|---|---|
| id | INTEGER | PK autoincrement | |
| name | TEXT | NOT NULL UNIQUE | `"Admin"` or `"User"` |
| description | TEXT | | optional |

### 9.5 `user_roles` Table

Many-to-many join between `user` and `role`, managed by SQLAlchemy.

| Field | Type | Notes |
|---|---|---|
| user_id | INTEGER FK | references `user.id` |
| role_id | INTEGER FK | references `role.id` |

### 9.6 `chat_sessions` Table

| Field | Type | Constraints | Notes |
|---|---|---|---|
| id | TEXT | PK | UUID/ULID |
| user_id | INTEGER | NOT NULL FK | owner |
| title | TEXT | NOT NULL | default `"New Chat"` |
| created_at | TEXT | NOT NULL | ISO timestamp |
| updated_at | TEXT | NOT NULL | changes on activity |

```sql
CREATE TABLE chat_sessions (
  id TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL,
  title TEXT NOT NULL DEFAULT 'New Chat',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
);

CREATE INDEX idx_chat_sessions_user_updated
  ON chat_sessions(user_id, updated_at DESC);
```

### 9.7 `chat_messages` Table

| Field | Type | Constraints | Notes |
|---|---|---|---|
| id | TEXT | PK | UUID/ULID |
| session_id | TEXT | NOT NULL FK | parent session |
| user_id | INTEGER | NOT NULL FK | owner (for access control) |
| role | TEXT | NOT NULL | `"user"` or `"assistant"` |
| content | TEXT | NOT NULL | message body |
| sequence_no | INTEGER | NOT NULL | order in chat |
| created_at | TEXT | NOT NULL | ISO timestamp |

```sql
CREATE TABLE chat_messages (
  id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL,
  user_id INTEGER NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
  content TEXT NOT NULL,
  sequence_no INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
  UNIQUE(session_id, sequence_no)
);

CREATE INDEX idx_chat_messages_session_sequence
  ON chat_messages(session_id, sequence_no);

CREATE INDEX idx_chat_messages_user_created
  ON chat_messages(user_id, created_at);
```

---

## 10. Authentication Design

### 10.1 Flask-Security-Too

All authentication is delegated to [Flask-Security-Too](https://flask-security-too.readthedocs.io/en/stable/). This library provides:

- Registration with password hashing (bcrypt by default)
- Login / logout
- Session management via secure cookie (`SESSION_COOKIE_HTTPONLY`, `SESSION_COOKIE_SECURE`)
- Role-based access control (`@roles_required`, `@auth_required`)
- CSRF protection

Two roles are seeded on startup:

| Role | Description |
|---|---|
| `User` | Default role for all registered users |
| `Admin` | Reserved for administrators |

### 10.2 Flask-Security-Too Configuration

Key `app/config.py` settings:

```python
SECURITY_PASSWORD_SALT = "..."          # required
SECURITY_REGISTERABLE = True
SECURITY_SEND_REGISTER_EMAIL = False    # no email for Phase 1
SECURITY_LOGIN_USER_TEMPLATE = "security/login_user.html"
SECURITY_REGISTER_USER_TEMPLATE = "security/register_user.html"
SECURITY_POST_LOGIN_VIEW = "/chat"
SECURITY_POST_LOGOUT_VIEW = "/login"
SECURITY_POST_REGISTER_VIEW = "/chat"
```

### 10.3 Auth Flow

**Register:**

1. Flask-Security-Too validates input
2. Hashes password
3. Inserts user record
4. Assigns `User` role
5. Auto-logs in and redirects to chat

**Login:**

1. Flask-Security-Too looks up user by email
2. Verifies password hash
3. Creates server-side session via Flask
4. Sets secure session cookie

**Logout:**

1. Flask-Security-Too invalidates session
2. Clears session cookie
3. Redirects to login

**Authenticated Request:**

1. Flask reads session cookie
2. Flask-Security-Too loads current user via `current_user`
3. Route decorators (`@auth_required`) block unauthenticated access

### 10.4 Authorization Rules

Every protected route must verify:

- The user is authenticated (`@auth_required`)
- The chat session belongs to the authenticated user
- The messages being fetched belong to that session and user

Never trust a client-supplied `user_id`. Always use `current_user.id`.

---

## 11. Session and Message Lifecycle

### 11.1 Session Creation

Recommended behavior:

- Explicit session creation using the **New Session** button
- Optional implicit creation if user sends a message with no active session

Best Phase 1 UX: clicking **New Session** creates an empty session and selects it.

### 11.2 Session Lifecycle

```
User clicks "New Session"
 -> POST /api/sessions
 -> insert chat_sessions row with title = "New Chat"
 -> return new session
 -> frontend selects session
 -> chat area shows empty session prompt
```

### 11.3 Message Lifecycle

```
User enters message and clicks Send
 -> frontend POST /api/sessions/<id>/messages
 -> backend verifies ownership (current_user.id == session.user_id)
 -> begin SQLite transaction
 -> determine next sequence_no
 -> insert user message
 -> insert assistant message: "Message received"
 -> update chat_sessions.updated_at
 -> if title == "New Chat", rename from first user message (first 50 chars)
 -> commit transaction
 -> return inserted messages
 -> frontend renders both messages
```

This must be atomic.

### 11.4 History Restoration After Login

```
After login or page refresh:

GET /api/me
 -> confirm user is authenticated
GET /api/sessions
 -> load user sessions in sidebar
Select most recent session if one exists
GET /api/sessions/<id>/messages
 -> load message history
```

This creates the ChatGPT-style restore behavior.

---

## 12. API Endpoints

All endpoints are prefixed with `/api`.

> **Note:** `/login`, `/logout`, and `/register` are served by Flask-Security-Too at their default paths (`/login`, `/logout`, `/register`), not under `/api`. Custom JSON endpoints may wrap these if needed.

### 12.1 `GET /api/me`

**Success (200):**
```json
{
  "data": {
    "user": {
      "id": 1,
      "name": "John Doe",
      "email": "john@example.com",
      "roles": ["User"]
    }
  }
}
```

**Unauthenticated (401):**
```json
{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Authentication required"
  }
}
```

### 12.2 `GET /api/sessions`

**Success (200):**
```json
{
  "data": {
    "sessions": [
      {
        "id": "ses_001",
        "title": "How do I reset my router?",
        "created_at": "2026-04-22T15:00:00Z",
        "updated_at": "2026-04-22T15:05:00Z"
      },
      {
        "id": "ses_002",
        "title": "New Chat",
        "created_at": "2026-04-21T13:00:00Z",
        "updated_at": "2026-04-21T13:00:00Z"
      }
    ]
  }
}
```

### 12.3 `POST /api/sessions`

**Request:**
```json
{
  "title": "New Chat"
}
```

**Success (201):**
```json
{
  "data": {
    "session": {
      "id": "ses_003",
      "title": "New Chat",
      "created_at": "2026-04-22T16:00:00Z",
      "updated_at": "2026-04-22T16:00:00Z"
    }
  }
}
```

### 12.4 `GET /api/sessions/<session_id>/messages`

**Success (200):**
```json
{
  "data": {
    "session": {
      "id": "ses_001",
      "title": "How do I reset my router?"
    },
    "messages": [
      {
        "id": "msg_001",
        "role": "user",
        "content": "How do I reset my router?",
        "sequence_no": 1,
        "created_at": "2026-04-22T15:00:00Z"
      },
      {
        "id": "msg_002",
        "role": "assistant",
        "content": "Message received",
        "sequence_no": 2,
        "created_at": "2026-04-22T15:00:01Z"
      }
    ]
  }
}
```

**Error (404):**
```json
{
  "error": {
    "code": "SESSION_NOT_FOUND",
    "message": "Chat session not found"
  }
}
```

### 12.5 `POST /api/sessions/<session_id>/messages`

**Request:**
```json
{
  "content": "Hello there"
}
```

**Success (201):**
```json
{
  "data": {
    "messages": [
      {
        "id": "msg_101",
        "role": "user",
        "content": "Hello there",
        "sequence_no": 1,
        "created_at": "2026-04-22T16:10:00Z"
      },
      {
        "id": "msg_102",
        "role": "assistant",
        "content": "Message received",
        "sequence_no": 2,
        "created_at": "2026-04-22T16:10:00Z"
      }
    ]
  }
}
```

---

## 13. Validation Rules and Error Handling

### 13.1 Validation Rules

**Registration** (enforced by Flask-Security-Too + custom validators):

- `name`: required, trimmed, 1–100 chars
- `email`: required, valid format, lowercase
- `password`: required, minimum 8 chars

**Login** (enforced by Flask-Security-Too):

- `email`: required
- `password`: required

**New Session:**

- `title`: optional; max 120 chars; defaults to `"New Chat"`

**Send Message:**

- `content`: required; trim whitespace; must not be empty after trim; max 4000 chars

### 13.2 HTTP Status Codes

| Status | Use |
|---|---|
| 200 | Successful GET/POST |
| 201 | Created resource |
| 400 | Invalid input |
| 401 | Unauthenticated |
| 404 | Missing session |
| 409 | Duplicate email |
| 500 | Unexpected error |

**Guidelines:**

- Return structured JSON errors
- Do not expose stack traces
- Log server-side exceptions
- Return generic auth errors for bad credentials

---

## 14. Security Considerations

### 14.1 Password Security

- Flask-Security-Too hashes passwords with bcrypt by default
- Never log passwords
- Never expose the password hash

### 14.2 Session Security

- Flask-Security-Too sets `SESSION_COOKIE_HTTPONLY = True`
- `SESSION_COOKIE_SECURE = True` in production
- `SESSION_COOKIE_SAMESITE = "Lax"`
- Session TTL configured via `PERMANENT_SESSION_LIFETIME`

### 14.3 Authorization

- Every protected route uses `@auth_required` from Flask-Security-Too
- Admin routes use `@roles_required("Admin")`
- Do not expose whether another user's session exists
- Use SQLAlchemy parameterized queries — never raw string-built SQL

### 14.4 Frontend Safety

- Escape message content in templates
- Do not render raw HTML from messages

### 14.5 SQLite Safety

- Enable foreign keys: `PRAGMA foreign_keys = ON`
- Use transactions for multi-step writes
- All queries go through SQLAlchemy

---

## 15. Testing Strategy

### 15.1 Test Layers

**Unit Tests:**

- Validators
- Session title logic
- Sequence number calculation

**Integration Tests** (Flask test client + test SQLite DB):

- Register
- Login
- Create session
- Send message
- Load sessions
- Load messages
- Logout
- Cross-user access protection

**End-to-End Tests:**

- Register → login → create session → send message → see `"Message received"` → logout → login → history restored

### 15.2 Core Test Cases

**Auth:**

- Register succeeds
- Duplicate email fails
- Login succeeds
- Login fails with bad password
- Logout invalidates session

**Sessions:**

- Authenticated user creates session
- User sees only their sessions
- Sessions sorted by `updated_at`

**Messages:**

- Sending a message stores both messages
- Assistant reply is always `"Message received"`
- Sequence numbers increment correctly
- Transaction avoids partial writes

**Authorization:**

- User A cannot view user B's session
- User A cannot post to user B's session

**Persistence:**

- Sessions/messages remain after logout/login

---

## 16. Deployment Considerations

### 16.1 Configuration

Suggested environment variables:

```
FLASK_ENV=development
SECRET_KEY=replace-me
SECURITY_PASSWORD_SALT=replace-me
DATABASE_URL=sqlite:///instance/app.db
SESSION_COOKIE_NAME=tsa_session
PERMANENT_SESSION_LIFETIME=604800   # 7 days in seconds
```

### 16.2 Local Development

```bash
# Install dependencies
uv sync

# Compile Tailwind CSS (watch mode)
./tailwind -i app/static/src/input.css -o app/static/css/output.css --watch

# Run Flask
uv run flask run
```

SQLite DB is stored at `instance/app.db`. Run migrations or the DB init script to create tables and seed roles.

### 16.3 Production Notes

For initial deployment:

- Run Flask behind Gunicorn: `uv run gunicorn "app:create_app()"`
- Place behind Nginx or another reverse proxy
- Enable HTTPS and set `SESSION_COOKIE_SECURE = True`
- Persist SQLite file on durable disk
- Back up DB regularly

SQLite is appropriate for Phase 1, but later scaling may require Postgres.

### 16.4 Logging

**Log:**

- Registration success/failure
- Login success/failure
- Logout
- Session creation
- Message creation
- Server exceptions

**Do not log:**

- Passwords
- Raw session tokens
- Cookies

---

## 17. Risks and Open Questions

### 17.1 Risks

| Risk | Notes |
|---|---|
| SQLite concurrency | Fine for Phase 1; limited at larger scale |
| Auth implementation quality | Flask-Security-Too mitigates this significantly |
| Session title behavior | Need clear rule for default title vs. first-message rename |
| Partial writes | Must use transactions so user message and assistant reply are always consistent |

### 17.2 Open Questions

| Question | Recommendation |
|---|---|
| Should registration auto-login the user? | Yes — configure `SECURITY_POST_REGISTER_VIEW` |
| Should the app auto-create a session when sending the first message? | Yes |
| Should session titles be editable in Phase 1? | No |
| Should messages be paginated? | No for Phase 1 |

---

## 18. Suggested Phase 2 Extensions

- Real troubleshooting engine
- LLM integration
- Streaming responses
- Search across sessions/messages
- Rename/delete sessions
- Attachments and log uploads
- Structured troubleshooting forms
- Observability and audit logs
- Team sharing and roles
- Migrate from SQLite to Postgres

---

## Appendix A — Request Lifecycle

### App Startup

```
Browser loads app
 -> GET /api/me
    -> if 401: redirect to /login
    -> if 200: render chat shell
 -> GET /api/sessions
 -> if sessions exist:
      select most recent
      GET /api/sessions/<id>/messages
```

### Message Send

```
User types message
 -> POST /api/sessions/<id>/messages
 -> backend transaction:
      insert user message
      insert assistant message
      update session.updated_at
      optionally rename title
 -> return inserted messages
 -> frontend updates chat
```

---

## Appendix B — Full SQL DDL

```sql
PRAGMA foreign_keys = ON;

-- Managed by SQLAlchemy / Flask-Security-Too
CREATE TABLE role (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  description TEXT
);

CREATE TABLE user (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT NOT NULL UNIQUE,
  password TEXT NOT NULL,
  name TEXT NOT NULL,
  active BOOLEAN NOT NULL DEFAULT 1,
  fs_uniquifier TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE user_roles (
  user_id INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
  role_id INTEGER NOT NULL REFERENCES role(id) ON DELETE CASCADE,
  PRIMARY KEY (user_id, role_id)
);

CREATE TABLE chat_sessions (
  id TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL,
  title TEXT NOT NULL DEFAULT 'New Chat',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
);

CREATE INDEX idx_chat_sessions_user_updated
  ON chat_sessions(user_id, updated_at DESC);

CREATE TABLE chat_messages (
  id TEXT PRIMARY KEY,
  session_id TEXT NOT NULL,
  user_id INTEGER NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
  content TEXT NOT NULL,
  sequence_no INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY (session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
  UNIQUE(session_id, sequence_no)
);

CREATE INDEX idx_chat_messages_session_sequence
  ON chat_messages(session_id, sequence_no);

CREATE INDEX idx_chat_messages_user_created
  ON chat_messages(user_id, created_at);
```

---

## Appendix C — Build Order

1. Create Flask app factory (`app/__init__.py`) and `config.py`
2. Set up `uv` project (`pyproject.toml`) and install Flask, Flask-Security-Too, Flask-SQLAlchemy
3. Configure Flask-Security-Too with `User`, `Role`, and `user_roles` models
4. Create SQLite schema and DB init script; seed `Admin` and `User` roles
5. Override Flask-Security-Too templates for login and registration (Tailwind-styled)
6. Implement `/api/me`
7. Implement create/list sessions (`/api/sessions`)
8. Implement create/list messages (`/api/sessions/<id>/messages`)
9. Build chat shell UI (Tailwind CSS)
10. Compile Tailwind CSS via standalone CLI
11. Test persistence after logout/login
12. Add automated tests

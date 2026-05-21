# FastAPI Web Application Implementation Plan (plan.md)

This document is a phased implementation plan that satisfies both the requirements in `docs/subject.md` and the coding/structure rules in the repository `.cursorrules`. Following the **Minimal-First / YAGNI** principle (.cursorrules §4) and **Lightweight Plans** (.cursorrules §2), we start with the **minimum structure that meets requirements**; bonus tasks (subject §5) are separated into a later phase after the core assignment is done.

---

## 1. Goal Summary

- Build **one FastAPI web application** that walks the full path **browser → router → service → repository → DB → template → browser** (subject §1, §2).
- Provide **single-domain CRUD** for one entity (`memo`) — create, list, detail, update, delete — with screens rendered server-side via **Jinja2** (subject §2.2, §4.5).
- Apply the **PRG (Post-Redirect-Get)** pattern after every write so refreshing a confirmation page never re-submits a form (subject §2.3, §4.7).
- Enforce clean **layer separation** — `routers/` for HTTP, `services/` for business rules, `repositories/` for DB access — so each module has one responsibility (subject §2.4, §4.8, .cursorrules §5 SRP).
- Persist data in **SQLite** through **SQLAlchemy** ORM with sessions injected via FastAPI `Depends` (subject §2.5, §4.9).
- Ship a runnable project with `README.md`, a frozen dependency list, and reproducible local-run instructions (subject §4.1, §4.10).

---

## 2. Locked Decisions

Decisions for items left open in subject ("learner picks one entity", "topic & field examples", etc.) and other choices that are costly to reverse later. Specific function names, attribute names, and template filenames are decided during implementation (.cursorrules §2).

| Item | Decision | Rationale (subject / .cursorrules) |
| ---- | -------- | ---------------------------------- |
| Python version | **Python 3.11+** (`python -m venv .venv`) | Native `StrEnum`, modern typing; aligns with current FastAPI/SQLAlchemy 2.x |
| Web framework | **FastAPI** with `uvicorn` (reload in dev) | Subject §4.1 |
| ORM | **SQLAlchemy 2.x** (Declarative `Mapped[]` style) | Subject §4.9; modern typed API |
| Templating | **Jinja2** via `fastapi.templating.Jinja2Templates` | Subject §4.3 SSR |
| Form parsing | **`python-multipart`** + FastAPI `Form()` parameters | Subject §4.1, §4.6 |
| Database | **SQLite** file `database.db` at project root | Subject §4.9; visible file, no server needed |
| Dependency manifest | **`requirements.txt`** | Subject §4.2; simplest reproducible install |
| Core domain | **`memo`** (`id`, `title`, `body`, `created_at`, `updated_at`) | Subject §4.5 lists Memo as the first example; minimal field set |
| Folder layout | `routers/`, `services/`, `repositories/`, `models/`, `templates/`, `schemas/`, `core/` | Mirrors subject §4.2 minimum split |
| Session lifecycle | One `Session` per request via `Depends(get_db)`; `try/finally close()` in the dependency | Subject §4.9 |
| Schema migration | **`Base.metadata.create_all()`** on app startup (no Alembic) | YAGNI for single-table CRUD; subject does not require migrations |
| ID strategy | **Auto-increment integer PK** | Simpler URLs (`/memos/1`); SQLite handles `INTEGER PRIMARY KEY` natively |
| URL conventions | **Plural resource paths** (`/memos`, `/memos/{id}`); REST-ish but render HTML, not JSON | Industry convention; subject §4.5 uses list/detail terminology |
| Redirect status code | **`303 See Other`** on every successful POST | Subject §4.7 explicitly requires `status_code=303` |
| Missing id handling | Repository returns `None`; service raises a typed `NotFound`; router catches it and renders `templates/errors/not_found.html` with HTTP 404 | Subject §4.5 ("Data not found") + .cursorrules §5 contextual error |
| Validation | **Pydantic `BaseModel`** schemas for create/update payloads; service trusts them; repository trusts service | .cursorrules §5 validation boundaries |
| Datetime handling | UTC `datetime.utcnow()` at write time; display formatted in templates | Avoid timezone surprises; SQLite stores ISO strings |
| Static assets | None in core scope (no CSS framework); a tiny `static/style.css` if needed | YAGNI; subject does not require styling |
| Code style | **PEP 8**, 4-space indent, `snake_case`, type hints on all public signatures | .cursorrules §3, §5 |
| Server entry | `uvicorn main:app --reload` (default `http://localhost:8000`) | Subject §4.1 |

---

## 3. Directory / File Layout

Follows subject §4.2 minimum split. Each folder owns one responsibility (.cursorrules §5 SRP); we add subfolders only after a pattern repeats meaningfully (.cursorrules §4 "split after evidence").

```
05-2.fastAPI_web/
├── README.md                       # intro · stack · setup · run · feature walkthrough · subject mapping
├── docs/
│   ├── subject.md
│   ├── plan.md                     # (this document)
│   └── bonus_plan.md
├── requirements.txt                # fastapi, uvicorn, sqlalchemy, jinja2, python-multipart, pydantic
├── database.db                     # SQLite file (gitignored; created on first run)
├── .gitignore                      # .venv/, database.db, __pycache__/
├── main.py                         # FastAPI app, lifespan (create_all), router includes, static mount
└── app/
    ├── __init__.py
    ├── core/
    │   ├── __init__.py
    │   ├── config.py               # DATABASE_URL, TEMPLATES_DIR constants
    │   └── database.py             # engine, SessionLocal, Base, get_db dependency
    ├── models/
    │   ├── __init__.py
    │   └── memo.py                 # SQLAlchemy Memo ORM model
    ├── schemas/
    │   ├── __init__.py
    │   └── memo.py                 # Pydantic MemoCreate, MemoUpdate (server-side validation)
    ├── repositories/
    │   ├── __init__.py
    │   └── memo_repository.py      # list_all, get_by_id, create, update, delete (DB only)
    ├── services/
    │   ├── __init__.py
    │   ├── exceptions.py           # NotFound (raised by service, caught by router)
    │   └── memo_service.py         # business rules + orchestration over repository
    ├── routers/
    │   ├── __init__.py
    │   ├── home.py                 # GET /
    │   └── memos.py                # GET/POST routes for /memos*
    └── templates/
        ├── base.html               # layout (header, nav, {% block content %})
        ├── home.html               # GET / landing
        ├── memos/
        │   ├── list.html           # list view
        │   ├── detail.html         # detail view + edit/delete buttons
        │   ├── new.html            # create form
        │   └── edit.html           # update form
        └── errors/
            └── not_found.html      # 404 page
```

**Split rationale (.cursorrules §4·§5 SRP)**

- `routers/` is split into `home.py` and `memos.py` because they own different URL trees; both are mounted in `main.py` via `app.include_router(...)`.
- `services/memo_service.py` and `repositories/memo_repository.py` are separate even for one domain because the assignment explicitly requires the boundary (subject §2.4, §4.8); collapsing them would defeat the learning objective.
- `schemas/` exists for Pydantic models so router functions stay slim and service inputs stay typed; one file matches one domain (.cursorrules §4 "split after evidence").
- `core/database.py` centralizes engine/session wiring so every layer imports `get_db` from one place — no duplicated session boilerplate.
- A single `base.html` plus four memo templates avoid copy-pasting nav/footer markup between pages.

---

## 4. Architecture Overview

### 4.1 Route Map (subject §4.4–§4.7 — five flows + redirects)

| Method | Path | Purpose | Renders / Redirects |
| ------ | ---- | ------- | ------------------- |
| GET | `/` | Home — app purpose + navigation | `home.html` |
| GET | `/memos` | List all memos | `memos/list.html` |
| GET | `/memos/new` | Show create form | `memos/new.html` |
| POST | `/memos` | Create memo | `303 → /memos/{id}` |
| GET | `/memos/{id}` | Detail of one memo | `memos/detail.html` |
| GET | `/memos/{id}/edit` | Show edit form pre-filled | `memos/edit.html` |
| POST | `/memos/{id}/edit` | Apply update | `303 → /memos/{id}` |
| POST | `/memos/{id}/delete` | Delete memo | `303 → /memos` |

- The home page (`/`) contains **at least two links** — "All memos" and "Write a memo" — satisfying subject §4.4.
- Update and delete use **POST** (HTML forms cannot natively issue PUT/DELETE without JS), which keeps the assignment within "form + Form()" scope.
- Missing-id (`/memos/9999`) → service raises `NotFound` → router returns `templates.TemplateResponse("errors/not_found.html", ..., status_code=404)`; subject §4.5 allows either a message page or a redirect, and a dedicated 404 page is clearer for screenshots.

### 4.2 Layer Boundaries (subject §2.4, §4.8)

```
┌────────────────────────────────────────────────────────────────┐
│ Browser  ──HTTP──▶  routers/ (FastAPI Router)                  │
│                       │   parse Form() / path params            │
│                       │   call service                          │
│                       ▼                                         │
│                    services/ (business logic)                   │
│                       │   call repository                       │
│                       │   raise NotFound / domain errors        │
│                       ▼                                         │
│                    repositories/ (SQLAlchemy queries)           │
│                       │   session.execute / add / delete        │
│                       ▼                                         │
│                    SQLite (database.db)                         │
└────────────────────────────────────────────────────────────────┘
```

| Layer | Owns | Forbidden |
| ----- | ---- | --------- |
| Router | request parsing, HTML rendering, redirects, HTTP status codes, dependency wiring | direct ORM calls, business decisions |
| Service | business rules, orchestrating multiple repository calls, raising domain errors (`NotFound`) | `Request`, `Response`, template strings, raw SQL |
| Repository | CRUD against `Memo` via `Session`, returning ORM objects or `None` | business rules, HTTP concerns, raising domain errors (returns `None` instead) |

This mirrors `.cursorrules §5` "validation boundaries": HTTP-level checks (CSRF/format) live at the entry point; business rules (e.g. "title cannot be empty") live in the service via Pydantic schemas; persistence raises only DB-level errors.

### 4.3 PRG (Post-Redirect-Get) Flow (subject §4.7)

Every write follows the same shape:

```
Browser ── POST /memos (Form data) ────────▶ Router
                                              │ parse Form() → MemoCreate
                                              │ service.create(...)
                                              ▼
                                            Service
                                              │ repository.create(...)
                                              ▼
                                            Repository (INSERT, commit)
                                              │ returns Memo with new id
                                              ▼
                                            Router
                                              │ RedirectResponse(url=f"/memos/{new.id}",
                                              │                  status_code=303)
                                              ▼
Browser ── follows 303 ──── GET /memos/{id} ─▶ Router (renders detail)
```

- **Why 303 not 302**: `303 See Other` explicitly tells the browser to switch to GET for the redirect target, even if the original method was POST. Some clients keep POST on 302; 303 is the safe choice for PRG (subject §4.7 requires it).
- **Refresh test**: After landing on the detail page via redirect, hitting F5 issues `GET /memos/{id}`, not the original POST — no duplicate insert.

### 4.4 Request → Render Examples (subject §3 learning objectives)

| Flow | Router action | Service action | Repository action | Render |
| ---- | ------------- | -------------- | ----------------- | ------ |
| Create | parse `title`, `body` via `Form()` → build `MemoCreate` → call service | validate via Pydantic → call `repo.create` | `session.add(Memo(...)); commit(); refresh()` | `303 → /memos/{id}` |
| List | call `service.list_all()` | call `repo.list_all()` (newest first) | `session.execute(select(Memo).order_by(Memo.created_at.desc()))` | `memos/list.html` |
| Detail | parse `id` from path → call `service.get(id)` | `memo = repo.get(id); if memo is None: raise NotFound` | `session.get(Memo, id)` | `memos/detail.html` or 404 |
| Update | parse form → `MemoUpdate` → call `service.update(id, data)` | fetch (or NotFound) → mutate → `repo.update(memo)` | `commit()` (memo already in session) | `303 → /memos/{id}` |
| Delete | call `service.delete(id)` | fetch (or NotFound) → `repo.delete(memo)` | `session.delete(memo); commit()` | `303 → /memos` |

---

## 5. Database & Data Access (subject §4.9)

### 5.1 Model (`app/models/memo.py`)

```
class Memo(Base):
    __tablename__ = "memos"

    id:         Mapped[int]      = mapped_column(primary_key=True)
    title:      Mapped[str]      = mapped_column(String(120), nullable=False)
    body:       Mapped[str]      = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow,
                                                onupdate=datetime.utcnow, nullable=False)
```

- Three to six fields per subject §4.5; this picks four to keep the form small and the detail page meaningful.
- `title` capped at 120 chars (form-level + DB-level) so error messaging is consistent.
- `updated_at` makes the edit flow visibly distinct from the create flow on the detail page.

### 5.2 Session wiring (`app/core/database.py`)

```
engine = create_engine("sqlite:///./database.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- `check_same_thread=False` is the standard SQLite + FastAPI incantation (uvicorn workers can re-enter).
- One session per request; routes declare `db: Session = Depends(get_db)` and pass it through to the service (which passes it to the repository) — no global session.

### 5.3 Schema bootstrap (`main.py`)

```
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)
```

- Single-table CRUD does not need Alembic; `create_all` is idempotent and the right tool here (.cursorrules §4 YAGNI).
- README documents how to inspect the file with `sqlite3 database.db` or DB Browser.

---

## 6. Phased Implementation Plan

Each phase = **one logical change = one commit** (.cursorrules §6 Logical Commit Unit), with Conventional Commits prefixes. (.cursorrules §2 "coarse steps: 3–7")

### Phase 0 — Scaffolding & DB Wiring

- Create `requirements.txt`, `.gitignore`, `main.py`, `app/core/{config,database}.py`, `app/models/memo.py`.
- Wire FastAPI app with lifespan that runs `Base.metadata.create_all`.
- Add a minimal `home.py` router rendering `home.html` so `uvicorn` boot can be verified end-to-end.
- Commit: `chore: scaffold fastapi app with sqlite engine and memo model`

### Phase 1 — Read Path (List + Detail)

- Implement `memo_repository.list_all`, `memo_repository.get`.
- Implement `memo_service.list_all`, `memo_service.get` with `NotFound` handling.
- Implement `routers/memos.py` for `GET /memos` and `GET /memos/{id}`.
- Build `base.html`, `memos/list.html`, `memos/detail.html`, `errors/not_found.html`.
- Seed a couple of rows by hand via `sqlite3` for visual verification.
- Commit: `feat: render memo list and detail with template inheritance`

### Phase 2 — Write Path (Create) + PRG

- Add `MemoCreate` Pydantic schema; `memo_repository.create`; `memo_service.create`.
- Add `GET /memos/new` (form) and `POST /memos` (handler returning `RedirectResponse(..., status_code=303)`).
- Build `memos/new.html` with form + Cancel link back to `/memos`.
- Manually verify: refresh after create stays on detail page, no duplicate insert.
- Commit: `feat: add memo create flow with post-redirect-get`

### Phase 3 — Update & Delete

- Add `MemoUpdate` schema; `memo_repository.update` / `delete`; `memo_service.update` / `delete`.
- Add `GET /memos/{id}/edit`, `POST /memos/{id}/edit`, `POST /memos/{id}/delete`.
- Build `memos/edit.html`; add Delete `<form method="post">` button on detail page (no JS confirm in core; documented).
- Verify both flows: edit refresh, delete refresh — all stay PRG-safe.
- Commit: `feat: add memo update and delete flows`

### Phase 4 — Polishing & README

- Minimal `static/style.css` for legibility (optional; conditional on visual review).
- Confirm 404 page renders for unknown ids and unknown paths (`app.exception_handler(StarletteHTTPException, ...)` or per-route catch).
- `README.md`: intro, stack, setup steps (venv, `pip install -r requirements.txt`, `uvicorn main:app --reload`), feature walkthrough with screenshots, layer-responsibility table, subject mapping.
- Commit: `docs: add readme with setup, run instructions, and screenshots`

### Phase 5 (Optional) — Bonus (subject §5)

- Only after core passes, in separate commits (.cursorrules §4 YAGNI).
- See `docs/bonus_plan.md` for the search / validation / UX phases.

---

## 7. Verification Strategy

This assignment has no mandatory automated test suite; use a **manual verification checklist** for acceptance. If a tests folder is added later, follow .cursorrules §6 (stdlib `unittest`, temp DB, mirror `app/` ↔ `tests/`).

Checklist:

- [ ] `python -m venv .venv && pip install -r requirements.txt && uvicorn main:app --reload` boots cleanly; visiting `http://localhost:8000` shows the home page.
- [ ] Home page: two visible navigation links — "All memos" and "Write a memo".
- [ ] List page: empty DB renders an empty-state message ("No memos yet — write one"); after inserts, newest memo shows first.
- [ ] Detail page: every field from the model is visible; buttons/links for **Edit**, **Delete**, **Back to list** all work.
- [ ] Unknown id (`/memos/9999`): renders `errors/not_found.html` with HTTP 404 (verify in DevTools network tab).
- [ ] Create: form has title, body, Save, Cancel; submitting redirects to detail; **F5 on detail does NOT create a duplicate** (count rows in DB).
- [ ] Update: edit form pre-fills current values; submitting redirects to detail; `updated_at` changes, `created_at` does not.
- [ ] Delete: clicking Delete (POST) redirects to `/memos`; the row is gone from `database.db` (`sqlite3 database.db "select * from memos;"`).
- [ ] Layer boundary: `routers/memos.py` does **not** import from `app.models.memo` or `sqlalchemy` directly (only via service); search the file to confirm.
- [ ] Layer boundary: `repositories/memo_repository.py` does **not** import from `fastapi` (only `Session` and `Memo`); search to confirm.
- [ ] Session lifecycle: every route declares `db: Session = Depends(get_db)`; no module-level session.
- [ ] DB file: `database.db` exists at project root; openable in DB Browser for SQLite, schema matches `Memo`.
- [ ] PRG: every POST handler returns `RedirectResponse(..., status_code=303)`; grep the codebase to confirm.

---

## 8. Risks / Deferred Decisions

| Item | Risk | Mitigation |
| ---- | ---- | ---------- |
| SQLite thread safety | Default `check_same_thread=True` raises with uvicorn workers | Set `connect_args={"check_same_thread": False}` and one session per request via `Depends(get_db)` |
| `create_all` drift | Adding a column later silently no-ops on existing tables | Document in README that core scope uses `create_all`; drop `database.db` between schema changes; bonus phase may introduce Alembic if needed |
| Empty form fields | HTML-side `required` is bypassable; subject §5 makes validation explicit | Core scope uses Pydantic schema validation in the service; bonus phase adds friendlier per-field error rendering |
| Delete without confirmation | A misclick on the detail Delete button destroys the row | Core scope documents the limitation; bonus phase (UX) adds a `confirm()` step or a separate confirm screen |
| Datetime display | Naive UTC may confuse local-time readers | Format in templates with a Jinja filter; document that storage is UTC |
| `database.db` checked into git | Leaks user data, bloats repo | `.gitignore` from Phase 0; README documents that the file is created on first run |
| 404 page consistency | Some FastAPI errors bypass `errors/not_found.html` (e.g. `404` from path parsing) | Add a single `exception_handler` for `StarletteHTTPException` that renders the same template for any 404 |
| Bonus vs plan drift | Later choices may diverge from §2 | Update §2 table when starting bonus; note plan changes in commit message |

---

## 9. Definition of Done

- All five deliverables in subject §2 are met (home / CRUD / PRG / layer separation / SQLite + SQLAlchemy).
- Eight HTTP endpoints (one `GET /`, plus six memo routes for list/detail/new/create/edit-form/edit-apply/delete) work end-to-end (subject §4.4, §4.5).
- Every POST handler returns `RedirectResponse(..., status_code=303)` and refreshing the redirect target never repeats the write (subject §4.7).
- `routers/`, `services/`, `repositories/`, `models/`, `templates/` exist as separate packages, and each module respects the layer rules in §4.2 (subject §4.8).
- CRUD persists in `database.db` via SQLAlchemy ORM with sessions injected via `Depends(get_db)`; no module-level session, no in-memory dict (subject §4.9).
- `README.md` documents the stack, setup (`venv`, `pip install`, `uvicorn`), each feature, and the subject-mapping table (subject §4.10).
- All five learning objectives in subject §3 are explainable from this plan §3–§5 plus the running code.

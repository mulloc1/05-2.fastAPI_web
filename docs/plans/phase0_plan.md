# Phase 0 — Scaffolding & DB Wiring

> Parent plan: [`docs/plan.md`](../plan.md) §6 Phase 0
> Subject reference: [`docs/subject.md`](../subject.md) §4.1, §4.2, §4.9

This phase lays the **bare-minimum FastAPI project skeleton** so every later phase has a stable place to drop business code. No CRUD yet — only enough wiring for `uvicorn main:app --reload` to boot, render a placeholder home page, and create `database.db` on startup. Following `.cursorrules` §4 (Minimal-First / YAGNI), nothing more is added than what is needed to scaffold.

---

## 1. Goal

- Create the exact directory / file layout locked in `plan.md` §3.
- Pin dependencies in `requirements.txt` (subject §4.1).
- Wire one SQLAlchemy `engine` + `SessionLocal` + `get_db` dependency, plus the `Memo` ORM model, in `app/core/database.py` and `app/models/memo.py`.
- Boot FastAPI with a `lifespan` handler that runs `Base.metadata.create_all` so `database.db` appears on first launch.
- Render a minimal `home.html` via `Jinja2Templates` so the end-to-end path **router → template → browser** is verified before any domain logic is written.
- Result: `uvicorn main:app --reload` starts cleanly, `http://localhost:8000/` renders the home page, `database.db` is created, no console errors.

---

## 2. Scope (In / Out)

**In scope**
- `requirements.txt`, `.gitignore`, `README.md` placeholder (one line is fine — full README is Phase 4).
- `main.py` with `FastAPI(lifespan=...)`, `Jinja2Templates(directory=...)`, and router includes.
- `app/core/config.py` constants (`DATABASE_URL`, `TEMPLATES_DIR`).
- `app/core/database.py`: `engine`, `SessionLocal`, `Base`, `get_db`.
- `app/models/memo.py`: `Memo` ORM model (subject §4.5 fields).
- `app/routers/home.py`: `GET /` that returns `TemplateResponse("home.html", ...)`.
- `app/templates/base.html` (layout shell) and `home.html` (placeholder content + nav links to `/memos` and `/memos/new`).
- Empty package `__init__.py` files for every `app/...` subpackage so imports resolve.

**Out of scope**
- Memo list / detail / create / update / delete routes (Phases 1–3).
- Pydantic schemas (Phase 2 / 3).
- Service & repository implementations (Phases 1–3) — files can be left as empty `__init__.py` packages or skipped entirely until needed (`.cursorrules` §4 "split after evidence").
- 404 template + exception handler (Phase 4).
- Styling / static assets.

---

## 3. Tasks

### 3.1 Project root files
- `requirements.txt` with **exact** version pins (look up latest stable at the time of install):
  - `fastapi`, `uvicorn[standard]`, `sqlalchemy`, `jinja2`, `python-multipart`, `pydantic`.
- `.gitignore` covering `.venv/`, `__pycache__/`, `*.pyc`, `database.db`, `.DS_Store`.
- `README.md`: one-paragraph placeholder ("FastAPI memo CRUD — full README arrives in Phase 4") so the project root is never empty.

### 3.2 `app/core/config.py`
- Single module of constants — no logic.
- Exports: `DATABASE_URL = "sqlite:///./database.db"`, `TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"`.
- Anything later phases need (e.g. `STATIC_DIR`) is added when that phase needs it, not pre-emptively.

### 3.3 `app/core/database.py`
- Create `engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})` (the SQLite + FastAPI incantation; see `plan.md` §5.2 / §8 risks).
- `SessionLocal = sessionmaker(autoflush=False, autocommit=False, bind=engine)`.
- `class Base(DeclarativeBase): ...` (SQLAlchemy 2.x style).
- `def get_db() -> Generator[Session, None, None]:` yields one session per request, closes in `finally`.
- **No** module-level session instance; every consumer goes through `Depends(get_db)`.

### 3.4 `app/models/memo.py`
- Import `Base` from `app.core.database`.
- Declare `class Memo(Base)` with `__tablename__ = "memos"` and the four fields from `plan.md` §5.1 (`id`, `title`, `body`, `created_at`, `updated_at`) using `Mapped[]` / `mapped_column(...)`.
- `created_at` default `datetime.utcnow`; `updated_at` default + `onupdate=datetime.utcnow`.
- Re-export `Memo` from `app/models/__init__.py` only if the import shape benefits — otherwise leave `__init__.py` empty.

### 3.5 `main.py`
- Async `lifespan` context manager that calls `Base.metadata.create_all(bind=engine)` on enter (subject §4.9).
- `app = FastAPI(lifespan=lifespan, title="Memo App")`.
- Mount `Jinja2Templates(directory=TEMPLATES_DIR)` and store on `app.state.templates` (or pass via a small helper in `app/core/`).
- `app.include_router(home.router)` — the memos router is added in later phases (do **not** import it yet to keep Phase 0 commit minimal).

### 3.6 `app/routers/home.py`
- `router = APIRouter()`.
- `@router.get("/", response_class=HTMLResponse)` returning `templates.TemplateResponse("home.html", {"request": request})`.
- Templates are reached either via `request.app.state.templates` or by importing a small `templates` accessor — pick one convention and use it consistently across phases.

### 3.7 `app/templates/base.html` + `home.html`
- `base.html`: `<!doctype html>`, `<head>` (charset, viewport, title block), `<body>` with `<header><nav>…</nav></header>`, `{% block content %}{% endblock %}`, `<footer>` with a small copyright line.
- `home.html`: `{% extends "base.html" %}` + a `{% block content %}` containing:
  - A 1–2 sentence description of the app (subject §4.4).
  - **At least two** anchor links: `<a href="/memos">All memos</a>` and `<a href="/memos/new">Write a memo</a>`.
- Both links will 404 until later phases — that's fine and expected for Phase 0.

---

## 4. Files Touched

| File | Action |
| ---- | ------ |
| `requirements.txt` | create (pinned deps) |
| `.gitignore` | create |
| `README.md` | create (placeholder) |
| `main.py` | create (FastAPI app + lifespan + router include) |
| `app/__init__.py` | create (empty) |
| `app/core/__init__.py` | create (empty) |
| `app/core/config.py` | create (constants) |
| `app/core/database.py` | create (engine, SessionLocal, Base, get_db) |
| `app/models/__init__.py` | create (empty) |
| `app/models/memo.py` | create (Memo ORM model) |
| `app/routers/__init__.py` | create (empty) |
| `app/routers/home.py` | create (`GET /`) |
| `app/templates/base.html` | create (layout shell) |
| `app/templates/home.html` | create (placeholder content + nav links) |

Files for `schemas/`, `services/`, `repositories/`, and `memos.py` router are **not** created in this phase — they appear with the phase that first needs them, per `.cursorrules` §4 "split after evidence".

---

## 5. Acceptance Criteria

- [ ] `python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` completes without errors on Python 3.11+.
- [ ] `uvicorn main:app --reload` boots without warnings; terminal log shows `Uvicorn running on http://127.0.0.1:8000`.
- [ ] Visiting `http://localhost:8000/` returns HTTP 200 and renders the home page (1–2 sentence description + two nav links).
- [ ] `database.db` appears in the project root after first boot; `sqlite3 database.db ".schema memos"` shows the `Memo` table with all four columns.
- [ ] Visiting `/memos` returns 404 (route not added yet) — confirms the home page is **not** wired to non-existent routes silently.
- [ ] No FastAPI/SQLAlchemy deprecation warnings in the boot log.
- [ ] `git status` is clean except for the new files in §4; `database.db` is **not** tracked thanks to `.gitignore`.

---

## 6. Commit

```
chore: scaffold fastapi app with sqlite engine and memo model
```

One commit covers the whole scaffold per `.cursorrules` §6 Logical Commit Unit.

---

## 7. Risks / Notes

- `check_same_thread=False` is mandatory for SQLite + Uvicorn; forgetting it surfaces only under concurrent requests (Phase 2 onward). Add it in Phase 0 to avoid backfill.
- `Base.metadata.create_all` is **idempotent for new tables only** — adding a column later silently no-ops. Document in README (Phase 4) that schema changes during development require deleting `database.db`.
- Resist creating `services/` and `repositories/` packages here. They appear with the phase that first justifies them, keeping each commit focused on one logical change.
- Templates rely on `Jinja2Templates(directory=TEMPLATES_DIR)`. If you choose `app.state.templates`, every router in later phases must consistently fetch via `request.app.state.templates` — pick a single convention now.

---

## 8. Definition of Done

- All files in `plan.md` §3 directory tree that this phase owns exist with the minimal contents above.
- `uvicorn main:app --reload` boots cleanly, home page renders, and `database.db` is created with the `memos` table.
- Phase 1 can start by writing repository / service / router code without restructuring scaffold.

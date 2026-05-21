# Memo App (FastAPI)

FastAPI memo CRUD demonstrating **router / service / repository** separation and the **Post-Redirect-Get (PRG)** pattern. The browser talks to Jinja2-rendered HTML pages; writes go through form POST, then redirect with HTTP 303 so refresh never repeats a create, update, or delete.

## Stack

- **Python** 3.11+
- **FastAPI** + **Uvicorn**
- **SQLAlchemy** 2.x (declarative `Mapped[]` models)
- **SQLite** (`database.db` at project root)
- **Jinja2** templates (server-side rendering)
- **Pydantic** schemas for create/update payloads

## Project structure

```
05-2.fastAPI_web/
├── README.md
├── docs/
│   ├── subject.md
│   ├── plan.md
│   ├── bonus_plan.md
│   └── screenshots/          # UI captures for this README
├── requirements.txt
├── database.db               # created on first run (gitignored)
├── .gitignore
├── main.py                   # app, lifespan, static mount, 404 handler
└── app/
    ├── core/
    │   ├── config.py
    │   └── database.py       # engine, SessionLocal, Base, get_db
    ├── models/
    │   └── memo.py
    ├── schemas/
    │   └── memo.py           # MemoCreate, MemoUpdate
    ├── repositories/
    │   └── memo_repository.py
    ├── services/
    │   ├── exceptions.py
    │   └── memo_service.py
    ├── routers/
    │   ├── home.py
    │   └── memos.py
    ├── static/
    │   └── style.css
    └── templates/
        ├── base.html
        ├── home.html
        ├── memos/
        │   ├── list.html
        │   ├── detail.html
        │   ├── new.html
        │   └── edit.html
        └── errors/
            └── not_found.html
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open [http://localhost:8000/](http://localhost:8000/). The first boot creates `database.db` and the `memos` table via `Base.metadata.create_all()` in the app lifespan.

## Feature walkthrough

### Home

Landing page with a short app description and links to the memo list and create form.

![Home](docs/screenshots/01-home.png)

### List

All memos, newest first. Empty database shows a one-line message and a link to write the first memo.

![List](docs/screenshots/02-list.png)

### Detail

Every model field (title, body, created_at, updated_at) plus Edit, Delete, and Back to list.

![Detail](docs/screenshots/03-detail.png)

### Create

`GET /memos/new` shows a form; `POST /memos` validates input, saves, then **303** redirects to the new detail page. Refreshing the detail page does not insert again (PRG).

![Create form](docs/screenshots/04-new.png)

### Edit

`GET /memos/{id}/edit` pre-fills the form; `POST /memos/{id}/edit` applies changes and **303** redirects back to detail. `updated_at` advances; `created_at` stays the same.

![Edit form](docs/screenshots/05-edit.png)

### Delete

Detail page posts to `/memos/{id}/delete`; success **303** redirects to the list. The row is removed from SQLite.

### Not found

Missing memo IDs and unknown paths render the same `errors/not_found.html` template with HTTP 404.

![Not found](docs/screenshots/06-not-found.png)

## Layer responsibility

| Layer | Owns | Forbidden |
| ----- | ---- | --------- |
| Router | request parsing, HTML rendering, redirects, HTTP status codes, dependency wiring | direct ORM calls, business decisions |
| Service | business rules, orchestrating repository calls, raising domain errors (`NotFound`) | `Request`, `Response`, template strings, raw SQL |
| Repository | CRUD against `Memo` via `Session`, returning ORM objects or `None` | business rules, HTTP concerns, raising domain errors (returns `None` instead) |

**Request flow:** `Browser → routers/ → services/ → repositories/ → SQLite → Jinja2 template → Browser`

Example entry points:

- Router: `app/routers/memos.py` — `POST /memos` parses `Form()`, builds `MemoCreate`, calls service, returns `RedirectResponse(..., status_code=303)`.
- Service: `app/services/memo_service.py` — `get()` raises `NotFound` when the repository returns `None`.
- Repository: `app/repositories/memo_repository.py` — `list_all()` runs `select(Memo).order_by(Memo.created_at.desc())`.
- Model: `app/models/memo.py` — SQLAlchemy `Memo` table definition.
- Template: `app/templates/memos/list.html` — extends `base.html`, renders the memo list.

## Subject requirement mapping

| Subject item | How it is met |
| ------------ | ------------- |
| §2.1 GET / home + links | `app/routers/home.py`, `app/templates/home.html` |
| §2.2 Single-domain CRUD (memo) | `app/routers/memos.py` + service + repository + templates under `memos/` |
| §2.3 PRG after writes | All POST handlers return `RedirectResponse(..., status_code=303)` — grep `status_code=303` in `app/routers/` |
| §2.4 Layer separation | `routers/`, `services/`, `repositories/` packages |
| §2.5 SQLite + SQLAlchemy | `app/core/database.py`, `app/models/memo.py`, `database.db` |
| §4.1 Server run | `requirements.txt`, `uvicorn main:app --reload` |
| §4.2 Project structure | Folders under `app/` per table above |
| §4.3 SSR | `Jinja2Templates` in `main.py`, `TemplateResponse` in routers |
| §4.4 Home content + 2 links | `home.html` |
| §4.5 Five flows + all fields on detail | Routes in `memos.py`; `detail.html` |
| §4.6 Forms + `Form()` | `new.html`, `edit.html`; `Form(...)` in `memos.py` |
| §4.7 Redirect 303 | Create / edit / delete POST handlers |
| §4.8 Router / service / repository roles | See layer table |
| §4.9 Session via `Depends(get_db)` | `app/core/database.py` |
| §4.10 README + reproducible run | This file |

## Known limitations

- **No authentication** — single-user local assignment scope.
- **No CSRF tokens** — forms are plain POST; acceptable for local demo only.
- **No delete confirmation** — Delete on the detail page removes the row immediately (bonus UX would add confirm).
- **No Alembic** — schema changes during development require deleting `database.db` and restarting so `create_all` can recreate tables.
- **UTC timestamps** — `created_at` / `updated_at` use `datetime.utcnow()`; displayed as stored without timezone conversion.

## Inspect the database

```bash
sqlite3 database.db ".schema memos"
sqlite3 database.db "SELECT * FROM memos LIMIT 5;"
```

## Screenshots (optional regeneration)

With the server running on port 8000 and seed data present:

```bash
pip install playwright   # dev-only; not in requirements.txt
playwright install chromium
python scripts/capture_screenshots.py
```

## Verification checklist

Manual checks from `docs/plan.md` §7:

- [x] `uvicorn main:app --reload` boots; home page loads
- [x] Home: links to All memos and Write a memo
- [x] List: empty state or newest-first rows
- [x] Detail: all fields; Edit, Delete, Back to list
- [x] `/memos/9999` and unknown paths → `errors/not_found.html` (404)
- [x] Create: form + 303 redirect; F5 on detail does not duplicate
- [x] Update: pre-filled form; 303 redirect; `updated_at` changes
- [x] Delete: 303 to list; row removed from DB
- [x] Router does not import `app.models` or `sqlalchemy` directly
- [x] Repository does not import `fastapi`
- [x] Every route uses `Depends(get_db)`; no module-level session
- [x] `database.db` at project root with `memos` schema
- [x] Three POST handlers use `status_code=303`

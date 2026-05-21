# Phase 1 — Read Path (List + Detail)

> Parent plan: [`docs/plan.md`](../plan.md) §6 Phase 1
> Subject reference: [`docs/subject.md`](../subject.md) §2.2, §4.3, §4.5

This phase implements the **read half of CRUD** — `GET /memos` and `GET /memos/{id}` — through every layer (`router → service → repository → DB → template → browser`). No writes yet; rows are seeded by hand via `sqlite3` so the read paths can be visually verified before forms enter the picture. By the end, the request-flow learning objective (subject §3.1) is demonstrable on screen.

---

## 1. Goal

- Implement `memo_repository.list_all` and `memo_repository.get` against the `Memo` ORM model.
- Implement `memo_service.list_all` and `memo_service.get`, with `NotFound` raised by the service when a row is missing (subject §4.5).
- Add `app/routers/memos.py` with `GET /memos` and `GET /memos/{id}`; mount it in `main.py`.
- Build `memos/list.html`, `memos/detail.html`, and `errors/not_found.html`; extend `base.html` only if needed for shared nav.
- Seed 2–3 memo rows via `sqlite3` so both screens render with real data.
- Result: list page shows seeded memos newest-first; detail page shows every field; `/memos/9999` renders the 404 template with HTTP 404.

---

## 2. Scope (In / Out)

**In scope**
- `app/repositories/memo_repository.py` with `list_all(db)` and `get(db, id)`.
- `app/services/exceptions.py` with a `NotFound` exception class.
- `app/services/memo_service.py` with `list_all(db)` and `get(db, id)`.
- `app/routers/memos.py` with the two read routes and dependency wiring (`db: Session = Depends(get_db)`).
- Templates: `memos/list.html`, `memos/detail.html`, `errors/not_found.html`.
- Link wiring: list rows link to detail; detail has a "Back to list" link (Edit / Delete buttons arrive in later phases).

**Out of scope**
- Any write routes (`POST /memos`, edit form, delete) — Phases 2 & 3.
- Pydantic schemas — Phase 2 introduces `MemoCreate`.
- Global 404 exception handler — Phase 4 (this phase catches `NotFound` per-route).
- Pagination / search — explicitly out (subject bonus is excluded per instructions).
- Empty-state polish beyond a one-line message ("No memos yet — write one").

---

## 3. Tasks

### 3.1 `app/repositories/memo_repository.py`
- Pure data-access functions; **no FastAPI imports**, only `Session` and `Memo`.
- `def list_all(db: Session) -> list[Memo]:` returns rows ordered by `Memo.created_at.desc()` via `session.execute(select(Memo).order_by(...)).scalars().all()`.
- `def get(db: Session, memo_id: int) -> Memo | None:` returns `session.get(Memo, memo_id)`.
- Return `None` for missing rows — do **not** raise. Domain errors live in the service (`plan.md` §4.2 layer rules).

### 3.2 `app/services/exceptions.py`
- `class NotFound(Exception):` with a minimal `__init__(self, resource: str, identifier: int)` so the message can read `"Memo 9999 not found"` when caught.
- Importable from `app.services.exceptions` (one shared module so future domains can reuse the type).

### 3.3 `app/services/memo_service.py`
- **No FastAPI / template imports** — services own business rules only.
- `def list_all(db: Session) -> list[Memo]:` delegates to repository.
- `def get(db: Session, memo_id: int) -> Memo:` calls `memo_repository.get`; if `None`, raises `NotFound("memo", memo_id)`.

### 3.4 `app/routers/memos.py`
- `router = APIRouter(prefix="/memos", tags=["memos"])`.
- `GET ""` (= `/memos`) → call `memo_service.list_all(db)` → render `memos/list.html` with `memos=...`.
- `GET "/{memo_id}"` → wrap `memo_service.get(...)` in `try/except NotFound` → on hit render `memos/detail.html`; on miss render `errors/not_found.html` with `status_code=404`.
- Both routes inject `db: Session = Depends(get_db)` and `request: Request` (templates need it).

### 3.5 `main.py`
- Import and `app.include_router(memos.router)` alongside the existing `home.router`.
- No other changes — lifespan / templates wiring already exists from Phase 0.

### 3.6 Templates

**`base.html` (extend if needed)**
- Header `<nav>` links: Home (`/`), All memos (`/memos`), Write a memo (`/memos/new`). The last link 404s until Phase 2 — that's acceptable for this phase.

**`memos/list.html`**
- `{% extends "base.html" %}`.
- If `memos` is empty: render `<p>No memos yet — write one</p>` + a link to `/memos/new`.
- Otherwise: `<ul>` of memos, each `<li>` linking to `/memos/{{ memo.id }}` with title + a small `<time>` showing `created_at` (template Jinja filter or `.strftime` in template).

**`memos/detail.html`**
- Shows **every field** in the model: title (h1), body (preserve newlines with `| replace("\n", "<br>") | safe` or `<pre>` styled minimally), `created_at`, `updated_at`.
- Links: "Back to list" → `/memos`, "Edit" → `/memos/{{ memo.id }}/edit`, "Delete" → posted form (both real-only in later phases — the markup for Edit/Delete can either be added now as dead links or deferred to Phase 3; recommend deferring so each phase touches one concern).

**`errors/not_found.html`**
- `{% extends "base.html" %}` + short message ("Memo not found") and a link back to `/memos`.

### 3.7 Manual seed
- Use `sqlite3 database.db` to insert 2–3 rows, e.g.:
  ```
  INSERT INTO memos (title, body, created_at, updated_at)
  VALUES ('First note', 'Hello world', datetime('now'), datetime('now'));
  ```
- The seed is one-off scaffolding for verification; do **not** check it into a migration or seed script for this phase.

---

## 4. Files Touched

| File | Action |
| ---- | ------ |
| `app/repositories/__init__.py` | create (empty) |
| `app/repositories/memo_repository.py` | create (`list_all`, `get`) |
| `app/services/__init__.py` | create (empty) |
| `app/services/exceptions.py` | create (`NotFound`) |
| `app/services/memo_service.py` | create (`list_all`, `get`) |
| `app/routers/memos.py` | create (`GET /memos`, `GET /memos/{id}`) |
| `main.py` | edit (include `memos.router`) |
| `app/templates/base.html` | edit (nav links if not already wired) |
| `app/templates/memos/list.html` | create |
| `app/templates/memos/detail.html` | create |
| `app/templates/errors/not_found.html` | create |

---

## 5. Acceptance Criteria

- [ ] After seeding two rows, `GET /memos` renders both, **newest first** (verify by `created_at`).
- [ ] `GET /memos/{id}` for a seeded row renders title, body, `created_at`, `updated_at` — every model field is visible (subject §4.5).
- [ ] `GET /memos/9999` returns HTTP **404** (verify in DevTools Network tab) and renders `errors/not_found.html`.
- [ ] List with **zero** rows renders the empty-state message + a link to `/memos/new` (link can 404 until Phase 2).
- [ ] `app/routers/memos.py` does **not** import from `app.models.memo` or `sqlalchemy` (only through service). Verify with `rg "from sqlalchemy" app/routers/` and `rg "from app.models" app/routers/`.
- [ ] `app/repositories/memo_repository.py` does **not** import from `fastapi`. Verify with `rg "fastapi" app/repositories/`.
- [ ] Every route declares `db: Session = Depends(get_db)`; no module-level session anywhere.
- [ ] `uvicorn` reload still boots without warnings; no template-resolution errors in the log.

---

## 6. Commit

```
feat: render memo list and detail with template inheritance
```

---

## 7. Risks / Notes

- Catching `NotFound` per-route now means Phase 4 will add a global `exception_handler` to deduplicate; the per-route `try/except` is acceptable scaffolding (`.cursorrules` §4 "split after evidence").
- Re-using `base.html` for the 404 page keeps nav consistent and avoids markup drift; do not create a separate `error_base.html`.
- The detail page's Edit/Delete controls are intentionally deferred to Phase 3 so this phase ships only the read path; if you add dead links now, mark them with a `<!-- Phase 3 -->` comment to signal intent.
- Ordering by `created_at DESC` requires `created_at` to be populated by SQLAlchemy defaults (set in Phase 0). If seeded rows have `NULL` timestamps, the `ORDER BY` is non-deterministic — always include `datetime('now')` in seed inserts.

---

## 8. Definition of Done

- List, detail, and 404 templates render correctly against seeded data.
- Layer rules pass the boundary greps in §5.
- The "router → service → repository → template" learning objective (subject §3.1) is demonstrable end-to-end via the running app.
- Phase 2 can build the create flow by adding (not modifying) repository, service, and router functions.

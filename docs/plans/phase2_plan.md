# Phase 2 — Write Path (Create) + PRG

> Parent plan: [`docs/plan.md`](../plan.md) §6 Phase 2
> Subject reference: [`docs/subject.md`](../subject.md) §2.3, §4.6, §4.7

This phase adds the **first write flow** and locks in the **Post-Redirect-Get** convention every subsequent write will follow. Manual seeds from Phase 1 can now be retired — memos are created from the browser through the form and persisted via the full `router → service → repository → DB` chain. Refreshing the resulting detail page must **not** create duplicates (subject §4.7).

---

## 1. Goal

- Introduce `MemoCreate` Pydantic schema as the typed contract from router to service.
- Add `memo_repository.create` and `memo_service.create`.
- Add `GET /memos/new` (render form) and `POST /memos` (persist + redirect).
- Build `memos/new.html` with a server-side form (no JS), Save + Cancel controls.
- Every successful POST returns `RedirectResponse(url=..., status_code=303)` to the detail page.
- Result: visiting `/memos/new`, submitting the form, and pressing F5 on the resulting detail page **does not** create a duplicate row.

---

## 2. Scope (In / Out)

**In scope**
- `app/schemas/__init__.py` + `app/schemas/memo.py` with `MemoCreate` (`title`, `body`) — both `str`, non-empty.
- `memo_repository.create(db, data)` — inserts, commits, refreshes, returns the persisted `Memo`.
- `memo_service.create(db, payload)` — accepts validated `MemoCreate`, delegates to repository, returns the new memo.
- `GET /memos/new` → render `memos/new.html` (empty form).
- `POST /memos` → parse `title: str = Form(...)`, `body: str = Form(...)` → build `MemoCreate(...)` → call service → `return RedirectResponse(f"/memos/{new.id}", status_code=303)`.
- `memos/new.html` with `<form method="post" action="/memos">`, both inputs, Save submit, Cancel link to `/memos`.
- The "Write a memo" link on `home.html` and `base.html` nav (from Phase 0/1) now reaches a real page.

**Out of scope**
- Edit and delete flows (Phase 3).
- Friendly per-field error messages — Phase 2 surfaces validation failures via a simple full-form error block; field-level messaging is out (would normally be the "Validation" bonus item which is excluded).
- CSRF tokens — explicitly out for the in-memory single-user assignment scope (`.cursorrules` §4 YAGNI; document in README in Phase 4).
- Any flash-message middleware — keep PRG plain; success cue is the destination page itself.

---

## 3. Tasks

### 3.1 `app/schemas/memo.py`
- `from pydantic import BaseModel, Field, constr` (or `Annotated[str, StringConstraints(...)]` for Pydantic v2).
- `class MemoCreate(BaseModel):`
  - `title: str` with `min_length=1`, `max_length=120` (matches the DB column from Phase 0).
  - `body: str` with `min_length=1`.
- Trim whitespace via a `@field_validator("title", "body")` that returns `value.strip()` and re-validates non-empty.
- Pydantic v2 `model_config = ConfigDict(str_strip_whitespace=True)` is an acceptable alternative — pick one and stay consistent across schemas added in later phases.

### 3.2 `app/repositories/memo_repository.py`
- Add `def create(db: Session, data: MemoCreate) -> Memo:`.
- `memo = Memo(title=data.title, body=data.body)` (timestamps default via the model from Phase 0).
- `db.add(memo); db.commit(); db.refresh(memo); return memo`.
- No FastAPI imports; the function takes the Pydantic schema directly to keep the boundary clean (schema is a plain dataclass-like object — importing it from `app.schemas.memo` is fine since the repository depends downward, not upward).

### 3.3 `app/services/memo_service.py`
- Add `def create(db: Session, payload: MemoCreate) -> Memo:` that calls `memo_repository.create(db, payload)` and returns the result.
- Future business rules (e.g. duplicate-title check) belong here; for Phase 2 the function is a thin pass-through that establishes the seam.

### 3.4 `app/routers/memos.py`
- Import `RedirectResponse`, `Form`, `MemoCreate`, `ValidationError` (`from pydantic import ValidationError`).
- `@router.get("/new")` → render `memos/new.html` with `{"request": request, "values": {}, "error": None}` so the template can re-use the same context shape on re-render.
- `@router.post("")` (= `POST /memos`):
  ```
  try:
      payload = MemoCreate(title=title, body=body)
  except ValidationError as exc:
      return templates.TemplateResponse(
          "memos/new.html",
          {"request": request, "values": {"title": title, "body": body},
           "error": "Title and body are required."},
          status_code=422,
      )
  new = memo_service.create(db, payload)
  return RedirectResponse(url=f"/memos/{new.id}", status_code=303)
  ```
- **Always** use `status_code=303` after successful POST (subject §4.7); do **not** rely on FastAPI's default 307.

### 3.5 `app/templates/memos/new.html`
- `{% extends "base.html" %}`.
- `<h1>Write a memo</h1>`.
- Optional error block: `{% if error %}<p class="error" role="alert">{{ error }}</p>{% endif %}`.
- `<form method="post" action="/memos">`:
  - `<label for="title">Title</label><input id="title" name="title" required maxlength="120" value="{{ values.title or '' }}">`
  - `<label for="body">Body</label><textarea id="body" name="body" required>{{ values.body or '' }}</textarea>`
  - `<button type="submit">Save</button>`
  - `<a href="/memos">Cancel</a>`
- `required` and `maxlength` are convenience for browsers; **server-side validation** in §3.1 is the real gate.

### 3.6 Detail page link-back (optional)
- After redirect lands on `/memos/{id}`, the existing detail page from Phase 1 already shows the new row — no template changes required unless you opted to add the (still-pending) Edit/Delete dead links here; defer those to Phase 3.

---

## 4. Files Touched

| File | Action |
| ---- | ------ |
| `app/schemas/__init__.py` | create (empty) |
| `app/schemas/memo.py` | create (`MemoCreate`) |
| `app/repositories/memo_repository.py` | edit (add `create`) |
| `app/services/memo_service.py` | edit (add `create`) |
| `app/routers/memos.py` | edit (add `GET /memos/new`, `POST /memos`) |
| `app/templates/memos/new.html` | create |

`requirements.txt` is **not** changed — `pydantic` was already pinned in Phase 0.

---

## 5. Acceptance Criteria

- [ ] `GET /memos/new` renders the form with Title + Body inputs, Save button, and Cancel link to `/memos`.
- [ ] Submitting valid input redirects to `/memos/{new.id}` with HTTP **303** (verify in DevTools Network tab — the response status, not the followed GET).
- [ ] The new memo appears at the top of `/memos` (newest first ordering from Phase 1).
- [ ] **F5 on the detail page after creation does NOT create a duplicate** — verify by row count: `sqlite3 database.db "select count(*) from memos;"` before and after refresh.
- [ ] Submitting an empty title (or empty body, after the browser `required` is bypassed via DevTools) re-renders `new.html` with the error block + previously typed values preserved, and HTTP **422**.
- [ ] `app/routers/memos.py` still does not import from `app.models.memo` or `sqlalchemy` (only via service + schema). Verify with `rg "from sqlalchemy" app/routers/`.
- [ ] `app/repositories/memo_repository.py` still does not import from `fastapi`. Verify with `rg "fastapi" app/repositories/`.
- [ ] `grep -R "status_code=303" app/routers/` lists at least one match (the POST handler) — extra matches will appear in Phase 3.

---

## 6. Commit

```
feat: add memo create flow with post-redirect-get
```

---

## 7. Risks / Notes

- Forgetting `status_code=303` lets some clients keep POST on the redirect — duplicate inserts on refresh. The PRG learning objective (subject §3.4) hinges on this; pin it in code review.
- Re-rendering the form on validation failure must preserve user input (`values=...`) — otherwise users retype everything, which is the classic UX trap subject §5 calls out (validation bonus). The non-bonus version here keeps it functional but plain.
- `python-multipart` must be installed for `Form()` to work; it's already pinned in `requirements.txt` from Phase 0. If the POST handler fails with `ImportError: python_multipart`, re-run `pip install -r requirements.txt`.
- Do **not** add a flash / session middleware to show a "Memo created" toast — that requires session storage and is beyond core scope.
- Long bodies in a `<textarea>` should render in detail with newlines preserved; if you've used `<pre>` in Phase 1's detail template, this is already handled.

---

## 8. Definition of Done

- A user can write a memo from the browser, land on its detail page, and refresh without creating a duplicate.
- All write code obeys layer boundaries (router uses service; service uses repository; repository uses ORM session).
- The PRG learning objective (subject §3.4) is demonstrable in the running app.
- Phase 3 can mirror this shape to add update and delete handlers.

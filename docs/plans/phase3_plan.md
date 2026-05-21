# Phase 3 — Update & Delete

> Parent plan: [`docs/plan.md`](../plan.md) §6 Phase 3
> Subject reference: [`docs/subject.md`](../subject.md) §2.2, §2.3, §4.5, §4.7

This phase completes CRUD by adding the remaining two write flows — **update** and **delete** — both following the PRG pattern established in Phase 2. The detail page from Phase 1 finally gets its Edit and Delete controls. Every POST in the app now redirects with `303`, every refresh after a redirect is a safe GET, and the missing-id path is exercised end-to-end (edit / delete on `/memos/9999`).

---

## 1. Goal

- Introduce `MemoUpdate` Pydantic schema (same shape as `MemoCreate`; reuse via inheritance or copy — pick one and stay consistent).
- Add `memo_repository.update` and `memo_repository.delete`.
- Add `memo_service.update` and `memo_service.delete`, both fetching first (raising `NotFound` if absent) before mutating.
- Add three router handlers: `GET /memos/{id}/edit`, `POST /memos/{id}/edit`, `POST /memos/{id}/delete`.
- Build `memos/edit.html` (pre-filled form) and a Delete `<form method="post">` button block on the detail page.
- Result: full CRUD is browser-driven; refreshing after edit or delete never replays the write; `updated_at` advances on edit while `created_at` does not.

---

## 2. Scope (In / Out)

**In scope**
- `MemoUpdate` schema with the same validation rules as `MemoCreate`.
- Repository methods `update(db, memo)` (commits an already-mutated attached instance) and `delete(db, memo)` (deletes + commits).
- Service methods `update(db, id, payload)` and `delete(db, id)`, each calling `memo_service.get` first so the `NotFound` path stays in one place.
- Edit form route + handler, delete handler, and corresponding 303 redirects.
- Detail page gains real Edit link and Delete form button (replacing any Phase-1 dead links).
- Edit re-renders the form with input + error block on validation failure (same shape as Phase 2's `new.html`).

**Out of scope**
- Confirm-before-delete UX (would belong to the UX bonus item; excluded).
- Soft-delete / archive — `delete` is a hard DB delete per subject §2.2.
- Bulk operations (delete-many, batch edit) — explicit out.
- Audit log of who edited what — no auth in scope.
- Global exception handler for `NotFound` — Phase 4.

---

## 3. Tasks

### 3.1 `app/schemas/memo.py`
- Add `class MemoUpdate(BaseModel):` with the same `title` and `body` constraints as `MemoCreate`.
- If your project style prefers DRY, declare a shared `_MemoBase` and have both `MemoCreate(_MemoBase)` and `MemoUpdate(_MemoBase)` inherit from it. Either approach is acceptable for two fields — do not over-engineer.

### 3.2 `app/repositories/memo_repository.py`
- `def update(db: Session, memo: Memo) -> Memo:`
  - The memo is already attached; the service has mutated its attributes.
  - `db.commit(); db.refresh(memo); return memo`.
  - **Do not** accept a `MemoUpdate` payload here — the boundary is "service applies the change; repository persists". Keeps the repository ignorant of update field names.
- `def delete(db: Session, memo: Memo) -> None:`
  - `db.delete(memo); db.commit()`.

### 3.3 `app/services/memo_service.py`
- `def update(db: Session, memo_id: int, payload: MemoUpdate) -> Memo:`
  - `memo = get(db, memo_id)` (raises `NotFound` if absent — reuse Phase 1 logic).
  - Mutate: `memo.title = payload.title; memo.body = payload.body`. The model's `onupdate=datetime.utcnow` (Phase 0) advances `updated_at` on `commit()`.
  - `return memo_repository.update(db, memo)`.
- `def delete(db: Session, memo_id: int) -> None:`
  - `memo = get(db, memo_id)`.
  - `memo_repository.delete(db, memo)`.

### 3.4 `app/routers/memos.py`
- `GET "/{memo_id}/edit"`:
  - Fetch via `memo_service.get(db, memo_id)` inside `try/except NotFound` → on miss render `errors/not_found.html` with 404.
  - On hit render `memos/edit.html` with `{"request": request, "memo": memo, "values": {"title": memo.title, "body": memo.body}, "error": None}`.
- `POST "/{memo_id}/edit"`:
  - Parse `title: str = Form(...)`, `body: str = Form(...)`.
  - Build `MemoUpdate(...)` inside `try/except ValidationError` → on failure re-render `edit.html` with `error` + preserved values + status 422.
  - Call `memo_service.update(db, memo_id, payload)`; wrap in `try/except NotFound` for safety (someone could delete the row mid-edit) → 404 page.
  - On success: `return RedirectResponse(f"/memos/{memo_id}", status_code=303)`.
- `POST "/{memo_id}/delete"`:
  - Wrap `memo_service.delete(db, memo_id)` in `try/except NotFound` → 404.
  - On success: `return RedirectResponse("/memos", status_code=303)`.

### 3.5 `app/templates/memos/edit.html`
- `{% extends "base.html" %}`.
- `<h1>Edit memo</h1>`.
- Error block (same pattern as `new.html`).
- `<form method="post" action="/memos/{{ memo.id }}/edit">` with `title` + `body` inputs pre-filled from `values`, Save submit, Cancel link to `/memos/{{ memo.id }}` (detail, not list).

### 3.6 `app/templates/memos/detail.html` (edit)
- Replace any Phase-1 placeholder links with real controls:
  - `<a href="/memos/{{ memo.id }}/edit">Edit</a>`
  - Inline delete `<form method="post" action="/memos/{{ memo.id }}/delete" style="display:inline">
       <button type="submit">Delete</button>
     </form>` (HTML forms can't issue DELETE without JS; POST + dedicated `/delete` path is the documented pattern in `plan.md` §4.1).
  - `<a href="/memos">Back to list</a>` already present from Phase 1.

---

## 4. Files Touched

| File | Action |
| ---- | ------ |
| `app/schemas/memo.py` | edit (add `MemoUpdate`) |
| `app/repositories/memo_repository.py` | edit (add `update`, `delete`) |
| `app/services/memo_service.py` | edit (add `update`, `delete`) |
| `app/routers/memos.py` | edit (add edit-form + edit-apply + delete handlers) |
| `app/templates/memos/edit.html` | create |
| `app/templates/memos/detail.html` | edit (real Edit link + Delete form button) |

---

## 5. Acceptance Criteria

- [ ] `GET /memos/{id}/edit` renders the edit form pre-filled with the current `title` and `body`.
- [ ] Submitting valid edits redirects to `/memos/{id}` with HTTP **303**; the detail page shows the new values; `updated_at` is **later** than `created_at` (verify by reading both in the template or via `sqlite3`).
- [ ] **F5 on the detail page after edit does NOT re-apply the edit** — `updated_at` does not advance on refresh.
- [ ] Submitting an empty edit re-renders `edit.html` with the error block + previously typed values + HTTP 422.
- [ ] Clicking Delete on the detail page redirects to `/memos` with HTTP **303** and the row is gone (`sqlite3 database.db "select count(*) from memos where id=...;"` returns 0).
- [ ] **F5 on `/memos` after delete does NOT throw** — refresh is a plain GET; no duplicate delete attempted.
- [ ] `GET /memos/9999/edit`, `POST /memos/9999/edit`, and `POST /memos/9999/delete` all render `errors/not_found.html` with HTTP 404.
- [ ] `app/routers/memos.py` still does not import from `app.models.memo` or `sqlalchemy` (verify with `rg`).
- [ ] `grep -R "status_code=303" app/routers/` lists **three** matches (create, edit-apply, delete).

---

## 6. Commit

```
feat: add memo update and delete flows
```

---

## 7. Risks / Notes

- `updated_at` only advances when SQLAlchemy detects an attribute change and you call `commit()`. Mutating attributes on the attached instance before `commit()` is enough — but if you accidentally do `setattr` after `commit()`, the timestamp will not change. Keep mutation **inside** the service, **before** delegating to the repository.
- HTML forms cannot natively send DELETE; that's why delete uses POST against a dedicated `/delete` path. Document this in README (Phase 4) so reviewers understand the choice.
- A misclick on Delete destroys the row — the confirm-before-delete UX belongs to the bonus track (excluded). Add a short note in README listing this as a known core-scope limitation.
- Two routes now race for `/memos/{id}/edit`: the GET (form) and the POST (apply). They share the same path; FastAPI dispatches by method.
- The detail page's Delete button uses `<form method="post">`; ensure no surrounding `<form>` wraps it (no nested forms allowed in HTML5).

---

## 8. Definition of Done

- All five CRUD flows (subject §4.5) work end-to-end from the browser.
- Every POST handler returns `RedirectResponse(..., status_code=303)`; refresh on any redirect target never replays the write.
- Layer-boundary grep checks still pass (router stays out of ORM; repository stays out of FastAPI).
- The "five flows" learning objective (subject §3.1, §3.5) is demonstrable end-to-end.
- Phase 4 only has to add polish (404 consistency, README, optional CSS) — no new domain code is required to satisfy the assignment.

# FastAPI Web Application Bonus Implementation Plan (bonus_plan.md)

This document plans the **bonus tasks** in `docs/subject.md` §5. It assumes the core mission (`docs/plan.md` Phases 0–4) is **done and running**, and starts a new phase on top of the working FastAPI app. Per `.cursorrules` §4 (YAGNI), we keep additions **minimal** and only extend modules where the existing responsibility already fits.

Subject §5 lists three optional items:

| Item | Subject text |
| ---- | ------------ |
| **Search** | Filter list (e.g. title contains) — query params, `filter` / `like` |
| **Validation** | Block save on empty required + message — server-side validation, Pydantic validator or manual |
| **UX** | Smooth links from detail to edit/delete — navigation & UX design |

---

## 1. Goal Summary

- Add the three bonus features **without breaking** the PRG flow, the layer boundaries, or the CRUD round-trips locked in `plan.md` §2 / §4.
- Introduce a **search input** on the list page that filters memos by title substring through a `q` query parameter; the new query path threads through router → service → repository, reinforcing the layer story rather than bypassing it.
- Centralize **server-side validation** in the existing Pydantic schemas (`MemoCreate`, `MemoUpdate`) using `field_validator`; render per-field error messages in the same form template so users see what went wrong **without losing typed input**.
- Tighten **UX** around destructive and navigational actions: a confirm step before delete, breadcrumbs/links from every screen to the next reasonable destination, and a transient flash message after each PRG redirect so users know what happened.
- Bonus features ship as a **separate set of commits** so the core grading scope is untouched (.cursorrules §6 Logical Commit Unit).
- Keep the **same URL surface** — no new resource paths — by reusing `GET /memos?q=...` for search and adding only one small confirmation page for delete.

---

## 2. Locked Decisions

Decisions for items left free by subject §5 (which validation API, how search is parameterized, how UX is improved) and for choices that would be expensive to reverse later.

| Item | Decision | Rationale |
| ---- | -------- | --------- |
| Search parameter name | **`q`** (single query string parameter on `GET /memos`) | Industry convention (`?q=foo`); short and bookmarkable |
| Search match semantics | **Case-insensitive substring** match on `title` only (not body) | Subject §5 example explicitly says "title contains"; keeps index needs trivial |
| Search SQL technique | **SQLAlchemy `Memo.title.ilike(f"%{q}%")`** filter applied in the repository | One method per task; reuses the existing `list_all` pathway with an optional argument |
| Empty `q` handling | `?q=` or no `q` → return all memos (same behavior as core list page) | Predictable; no special-case error |
| Zero results UI | Render the existing list template with a friendly **"No memos match \"<q>\""** empty-state plus a "Clear search" link back to `/memos` | Reuses the list template; no fifth screen |
| Search input placement | A simple `<form method="get" action="/memos">` with one text input on the list page header; `GET` so the URL stays shareable | Subject §4.4 already covers `Form()` for POST; GET form is the right tool for search |
| Validation framework | **Pydantic v2 `field_validator`** on `MemoCreate` / `MemoUpdate` | Same module already lives in `schemas/memo.py`; no new dependency |
| Validation rules | `title`: trimmed length 1–120; `body`: trimmed length 1–2000 | Matches the DB column caps in `plan.md` §5.1; symmetric with HTML form attrs |
| Where errors are caught | Routers wrap `service.create` / `service.update` in `try/except ValidationError`, then re-render the form with `errors` dict and the user's submitted values | Keeps service free of HTTP concerns; user does not lose input on a typo |
| Validation error rendering | Inline `<p class="field-error">` under each field; aggregated banner at the top of the form for non-field errors | Standard accessible pattern; no JS needed |
| Delete confirmation | A dedicated **GET `/memos/{id}/delete`** confirmation page with the memo summary + two buttons (`Cancel` ⇄ `Confirm delete` as a `POST /memos/{id}/delete`) | More obvious and accessible than a JS `confirm()` dialog; works without JavaScript |
| Flash messages | Single-shot, **cookie-based** flash (`response.set_cookie("flash", value, max_age=5)`; template reads + clears) | No need for `SessionMiddleware`/secret-key infra; small and removable |
| Breadcrumb / nav links | "← All memos" link on detail, new, edit, and delete-confirm pages; primary CTA in `<header>` always points to `/memos/new` | Subject §5 ("smooth links from detail to edit/delete") |
| Active nav highlight | A small Jinja macro `{{ nav_link("/memos", "All memos", request) }}` that compares `request.url.path` and adds an `aria-current="page"` attribute | Reuses `request` already passed to `TemplateResponse`; zero JS |
| Out of scope (this phase) | Pagination, full-text search (FTS5), tag/category filters, server-rendered toasts via JS | YAGNI; the assignment evaluates pattern, not feature breadth |

> All other free choices follow `docs/plan.md` §2 (Python 3.11, FastAPI, SQLAlchemy 2.x ORM, SQLite, Jinja2, 303 PRG, etc.). This file does **not** override any decision locked there.

---

## 3. Affected Files (Minimal Footprint)

Edit existing modules rather than introduce new layers. New files appear only when an existing one cannot own the new responsibility.

| File | Change |
| ---- | ------ |
| `app/repositories/memo_repository.py` | Extend `list_all` with optional `q: str \| None = None`; when set, append `where(Memo.title.ilike(...))` |
| `app/services/memo_service.py` | `list_all(q=None)` passes `q` straight through; trims whitespace; ignores empty strings |
| `app/routers/memos.py` | `GET /memos` reads optional `q: str \| None = Query(default=None)`; forwards to service; passes `q` to template for the empty-state message; renders form-validation errors on `POST /memos` and `POST /memos/{id}/edit`; adds `GET /memos/{id}/delete` confirmation handler |
| `app/schemas/memo.py` | Add `field_validator` for `title` and `body` (trim + length); raise `ValueError` so Pydantic builds a `ValidationError` |
| `app/templates/base.html` | Add active-link macro; render a single flash banner (`{{ request.cookies.get('flash') }}` + JS-free auto-clear via response cookie) |
| `app/templates/memos/list.html` | Search form in the header; zero-results empty state with "Clear search" link |
| `app/templates/memos/new.html` | Render per-field errors next to each field; preserve submitted values via the template context |
| `app/templates/memos/edit.html` | Same error-rendering pattern as `new.html` |
| `app/templates/memos/detail.html` | Replace the inline Delete form with a link to `/memos/{id}/delete` (the confirmation page) |
| `app/templates/memos/delete_confirm.html` *(new)* | Shows memo summary + Cancel link + a POST form confirming the delete |
| `app/core/flash.py` *(new)* | `set_flash(response, message)` / `consume_flash(request, response)` helpers; thin wrapper around `set_cookie` / `delete_cookie` so routers stay readable |
| `main.py` | Wire `consume_flash` into the template-rendering helper (or as a Jinja context processor via `templates.env.globals`) |
| `README.md` | Append a "Bonus Features" section: search query param, validation messages, delete-confirm flow, flash messages |

> Two new files (`app/templates/memos/delete_confirm.html`, `app/core/flash.py`) are justified because (a) the confirm page is a brand-new screen with no existing template to extend, and (b) the flash-cookie helper centralizes header juggling so routers do not repeat the same two `set_cookie` / `delete_cookie` lines (.cursorrules §5 SRP).

---

## 4. Search (subject §5 — Search)

### 4.1 Query parameter

```
GET /memos?q=hello
```

- `q` is parsed via FastAPI: `q: str | None = Query(default=None, max_length=120)`.
- The router trims whitespace and treats `""` as "no filter", normalizing the call into `service.list_all(q=q or None)`.

### 4.2 Service & repository contract

`memo_service.list_all(q: str | None = None) -> list[Memo]` passes `q` to the repository unchanged after trimming.

`memo_repository.list_all(db, q: str | None = None) -> list[Memo]`:

```
stmt = select(Memo).order_by(Memo.created_at.desc())
if q:
    stmt = stmt.where(Memo.title.ilike(f"%{q}%"))
return list(db.execute(stmt).scalars())
```

- Uses `ilike` for case-insensitive matching (subject §5 says "title contains").
- The `%` wildcards are bound by SQLAlchemy as parameters, so user input cannot escape the LIKE pattern semantically (no SQL injection risk).

### 4.3 UI

- The list page header shows: `<form method="get" action="/memos"><input name="q" value="{{ q or '' }}" placeholder="Search by title…"/><button>Search</button></form>`.
- When the result is empty **and** `q` is set, render: "No memos match \"<q>\". [Clear search]" — the link points to `/memos`.
- When the result is empty **and** `q` is unset, render the existing "No memos yet — write one" copy.

### 4.4 Acceptance

- Visiting `/memos?q=fo` returns memos whose title contains `fo` (any case), newest first.
- Visiting `/memos?q=` behaves identically to `/memos`.
- The search input keeps the current query visible after submit so users see what they searched.
- The URL is shareable: copy/paste reproduces the filtered view.

---

## 5. Validation (subject §5 — Validation)

### 5.1 Pydantic schemas

```python
class MemoBase(BaseModel):
    title: str
    body: str

    @field_validator("title", "body")
    @classmethod
    def _strip(cls, value: str) -> str:
        return value.strip()

    @field_validator("title")
    @classmethod
    def _title_length(cls, value: str) -> str:
        if not (1 <= len(value) <= 120):
            raise ValueError("Title must be 1–120 characters.")
        return value

    @field_validator("body")
    @classmethod
    def _body_length(cls, value: str) -> str:
        if not (1 <= len(value) <= 2000):
            raise ValueError("Body must be 1–2000 characters.")
        return value
```

- `MemoCreate` and `MemoUpdate` both extend `MemoBase` and inherit the validators. (Update can be split if optional updates appear later; YAGNI in this phase.)
- Error messages are human-readable and end up directly in the form UI.

### 5.2 Router error rendering

```
try:
    payload = MemoCreate(title=title, body=body)
    memo = service.create(db, payload)
except ValidationError as exc:
    errors = {err["loc"][0]: err["msg"] for err in exc.errors()}
    return templates.TemplateResponse(
        "memos/new.html",
        {"request": request, "errors": errors, "values": {"title": title, "body": body}},
        status_code=400,
    )
return RedirectResponse(url=f"/memos/{memo.id}", status_code=303)
```

- The form template reads `errors.title` / `errors.body` (default to empty string) and renders an inline message.
- `values` is repopulated so the user's input survives a validation failure.
- Status code is `400` on re-render so it is visible in DevTools but the user only sees the page.

### 5.3 Why not rely on HTML `required`

- The browser-level `required` attribute is bypassable (`curl`, disabling validation in DevTools). Subject §5 explicitly says **server-side validation**.
- Pydantic in the service layer is the canonical place (.cursorrules §5 validation boundaries — domain/service layer).

### 5.4 Acceptance

- Submitting the create form with an empty title → page re-renders with "Title must be 1–120 characters." under the title field, body value preserved, no row inserted.
- Submitting with only whitespace → same result (post-trim length 0).
- Submitting a 200-character title → same error pattern.
- A successful submit still PRG-redirects to detail; refresh does not re-insert.

---

## 6. UX — Navigation, Confirmation, Feedback (subject §5 — UX)

### 6.1 Delete confirmation flow

- Detail page Delete becomes a **link** (`<a href="/memos/{id}/delete">Delete</a>`) instead of a form button.
- `GET /memos/{id}/delete` renders `delete_confirm.html`:
  - Shows the memo title and a truncated body preview.
  - Two actions: `Cancel` (link back to `/memos/{id}`) and a `<form method="post" action="/memos/{id}/delete">` with a single `Confirm delete` button.
- `POST /memos/{id}/delete` (unchanged from core) performs the deletion and `303 → /memos`, plus a flash message (§6.3).

### 6.2 Cross-screen navigation

| Screen | Required links |
| ------ | -------------- |
| `/` (Home) | `All memos`, `Write a memo` |
| `/memos` | `Home`, `Write a memo`, per-card `Detail` link |
| `/memos/{id}` | `← All memos`, `Edit`, `Delete` |
| `/memos/new` | `← All memos`, `Cancel` (back to list) |
| `/memos/{id}/edit` | `← Detail`, `Cancel` (back to detail) |
| `/memos/{id}/delete` | `← Detail`, `Cancel` |

- A `nav_link` Jinja macro in `base.html` applies `aria-current="page"` to the active link by comparing `request.url.path`.

### 6.3 Flash messages (`app/core/flash.py`)

```python
FLASH_COOKIE = "flash"
FLASH_MAX_AGE = 5  # seconds

def set_flash(response: Response, message: str) -> None:
    response.set_cookie(FLASH_COOKIE, message, max_age=FLASH_MAX_AGE, httponly=True)

def consume_flash(request: Request, response: Response) -> str | None:
    message = request.cookies.get(FLASH_COOKIE)
    if message:
        response.delete_cookie(FLASH_COOKIE)
    return message
```

- POST handlers call `set_flash(response, "Saved.")` or `set_flash(response, "Deleted.")` before returning the `RedirectResponse`.
- `base.html` renders the flash inside a `<div role="status">` block; the template-rendering helper calls `consume_flash` so the cookie is dropped after one read.
- Why cookie, not session: avoids adding `SessionMiddleware` + a secret key for one-bit-of-state — YAGNI (.cursorrules §4).

### 6.4 Acceptance

- After create: detail page loads with a top banner "Saved."; reload removes the banner.
- After update: detail page banner "Saved."; reload removes it.
- After delete: list page banner "Deleted."; reload removes it.
- Clicking Delete from detail leads to a confirmation page (not an immediate destructive action); Cancel returns to detail; Confirm performs the delete.
- Every secondary page has a one-click path back to the list.

---

## 7. Phased Plan

Each phase = **one logical change = one commit** (.cursorrules §6). Conventional Commits prefix.

### Phase B0 — Branch off & docs

- Branch off (e.g. `bonus`) from the finished core.
- Add this file as `docs/bonus_plan.md`.
- Commit: `docs: plan bonus tasks (search, validation, ux)`

### Phase B1 — Search by title

- Extend repository / service / router with optional `q`.
- Add the search form to `memos/list.html`; render the empty-state for zero results.
- Manual check: `?q=` and missing `q` both return all memos.
- Commit: `feat: filter memos by title with q query parameter`

### Phase B2 — Server-side validation with friendly errors

- Add Pydantic `field_validator` rules to `schemas/memo.py`.
- Catch `ValidationError` in create / update routers and re-render the form with `errors` and `values`.
- Add per-field error markup to `new.html` and `edit.html`.
- Commit: `feat: validate memo input with pydantic and inline error messages`

### Phase B3 — UX polish (confirm + nav + flash)

- Add `app/core/flash.py`; expose `consume_flash` through Jinja `templates.env.globals`.
- Add `memos/delete_confirm.html` and the `GET /memos/{id}/delete` handler; change the detail-page Delete to a link.
- Add `nav_link` macro to `base.html`; sprinkle "← Back" links per §6.2.
- Wire flash messages after create / update / delete.
- Commit: `feat: add delete confirmation, navigation links, and flash messages`

### Phase B4 — README sync

- Append a "Bonus Features" section to `README.md` describing the search query param, validation behavior, delete-confirm flow, and flash messages.
- Add screenshots for `/memos?q=…`, an invalid form submit, and the delete-confirm page.
- Commit: `docs: document bonus features (search, validation, ux)`

---

## 8. Verification Strategy

Same posture as `plan.md` §7 (no automated suite required; manual checklist). New checks layered on top of the core checklist:

- [ ] **Search round-trip**: `/memos?q=hello` filters by case-insensitive substring; `?q=` and missing `q` return all rows; zero matches show the empty-state with a "Clear search" link.
- [ ] **Search URL persistence**: the search input stays populated after submit; reloading preserves the filter.
- [ ] **Search safety**: searching `";--` returns zero matches and does not error (parameter binding works).
- [ ] **Validation — empty title**: create form with empty title re-renders with the field error, body value preserved, no row in `database.db`.
- [ ] **Validation — too long**: title with 200 chars triggers the length error.
- [ ] **Validation — bypassed browser required**: a `curl -X POST` to `/memos` with empty fields returns the same form re-rendered (status 400), not a 500.
- [ ] **Validation — update**: edit form with empty title behaves like create; original row in DB is unchanged.
- [ ] **Delete confirm**: clicking Delete from detail navigates to `/memos/{id}/delete`; Cancel returns to detail; Confirm deletes the row and redirects to `/memos`.
- [ ] **Flash — create**: after PRG to detail, the banner "Saved." is visible; reloading the page removes it.
- [ ] **Flash — delete**: list page shows "Deleted." after a successful delete; reload removes it.
- [ ] **Active nav**: the current page's nav link has `aria-current="page"` (visible in DevTools).
- [ ] **Regressions**: all core checklist items in `plan.md` §7 still pass (PRG, layer separation, 404, SQLite persistence).

---

## 9. Risks / Open Points

| Risk | Mitigation |
| ---- | ---------- |
| `ilike` on a large table without an index | Document in README; for the assignment scale (≤ a few thousand rows) this is fine; the bonus README mentions adding `CREATE INDEX` if data grows |
| Pydantic v1 vs v2 API drift | Pin the version in `requirements.txt`; `field_validator` is v2; if upstream changes, schemas/memo.py is the single point of update |
| Flash cookie clobbered across tabs | The `max_age=5` and immediate delete-on-read keep the window small; document the trade-off |
| Flash cookie not cleared if exception happens before delete | `consume_flash` is called from a Jinja global; rendering the template is the trigger — if rendering fails we have bigger problems than a stale flash |
| Confirmation page bypass | A user with `curl` can still POST to `/memos/{id}/delete` directly; this is fine because the confirmation is UX, not security; document explicitly |
| Validation errors leak DB column limits to UI | Validator messages are human-phrased ("Title must be 1–120 characters."), not raw SQLAlchemy errors |
| Cross-flow flash collision | One key (`flash`) is enough; if multiple are needed later, prefix per concern (`flash:success`, `flash:error`) — deferred |
| Bonus features make grading scope ambiguous | All bonus commits live behind a clear `feat(bonus):` prefix or on a dedicated branch; README "Bonus Features" section is the single source of truth |

---

## 10. Definition of Done

- `GET /memos?q=…` filters by case-insensitive title substring through router → service → repository; empty result renders the search-aware empty state; URL is shareable.
- `MemoCreate` and `MemoUpdate` enforce trimmed length on `title` (1–120) and `body` (1–2000); the create and edit forms re-render with per-field error messages and preserved input on validation failure.
- Delete from the detail page leads to a confirmation screen with Cancel / Confirm; only the explicit Confirm POST deletes the row and triggers the redirect + flash.
- Every secondary page (detail, new, edit, delete-confirm) has a one-click link back to the list (or back to detail where appropriate); the active nav link carries `aria-current="page"`.
- After every successful PRG redirect, a single-shot flash message ("Saved." / "Deleted.") is visible on the destination page and disappears on reload.
- All three bonus features work on the same local server as the core; no regressions against `plan.md` §7 checklist.
- `README.md` documents the search query param, the validation contract, the delete-confirm flow, and the flash-message convention.
- No new external libraries beyond what core already pinned in `requirements.txt`.

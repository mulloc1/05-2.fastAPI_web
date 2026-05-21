# Phase 4 — Polishing & README

> Parent plan: [`docs/plan.md`](../plan.md) §6 Phase 4
> Subject reference: [`docs/subject.md`](../subject.md) §4.1, §4.8, §4.10

CRUD already works end-to-end after Phase 3. This phase **finalizes the deliverable** so a stranger can clone, install, and run the project, and so the assignment's submission checklist (subject §4.10) is satisfied. Two cleanups (global 404 handler + optional minimal CSS) close gaps from earlier phases; the rest is documentation.

---

## 1. Goal

- Add a **single** `StarletteHTTPException` handler so every 404 — including FastAPI's own "no route matched" — renders `errors/not_found.html` consistently.
- Decide on and (optionally) ship a tiny `static/style.css` for legibility, mounted under `/static`.
- Write `README.md` covering: project intro, stack, setup, run, feature walkthrough, layer-responsibility table, subject mapping, and known limitations.
- Walk the **Verification Strategy** checklist (plan §7) end-to-end and capture screenshots referenced in README.
- Result: a fresh `git clone` + `python -m venv .venv && pip install -r requirements.txt && uvicorn main:app --reload` reproduces the running app with no extra steps; README explains every choice that subject §3 expects the learner to articulate.

---

## 2. Scope (In / Out)

**In scope**
- One exception handler in `main.py` for `StarletteHTTPException` (or `HTTPException`) → renders `errors/not_found.html` with the original status code (specifically 404 for missing pages).
- Optional `app/static/style.css` + `app.mount("/static", StaticFiles(directory=...))` if visual review shows the default-browser look is unreadable; skip otherwise (`.cursorrules` §4 YAGNI).
- `README.md` (project root) with the sections in §3.3 below.
- Screenshots saved under `docs/screenshots/` and referenced from README (path-relative).
- Verification pass: run the checklist in `plan.md` §7 and confirm every item; fix any regressions inline (small fixes only — large issues open a new phase).

**Out of scope**
- Any new feature (search, filters, validation messages per field, animations) — bonus, excluded.
- CI configuration / GitHub Actions — out of subject scope.
- Test suite — none required by subject; if added later, follow `.cursorrules` §6 (stdlib `unittest`, mirror `app/` ↔ `tests/`).
- Deployment (Docker, Heroku, fly.io) — out of subject scope.

---

## 3. Tasks

### 3.1 Global 404 handler (`main.py`)
- Add:
  ```
  from starlette.exceptions import HTTPException as StarletteHTTPException

  @app.exception_handler(StarletteHTTPException)
  async def http_exception_handler(request: Request, exc: StarletteHTTPException):
      if exc.status_code == 404:
          return templates.TemplateResponse(
              "errors/not_found.html",
              {"request": request},
              status_code=404,
          )
      raise exc
  ```
- This subsumes the per-route `try/except NotFound` blocks added in Phases 1 and 3. You may now **either**:
  - Leave the per-route handlers in place (they already work; do not change what works), or
  - Refactor them to let `NotFound` propagate and convert to `HTTPException(status_code=404)` in a service-layer wrapper.
- Pick one and stay consistent; do not mix.

### 3.2 Optional CSS polish (`app/static/style.css`)
- Only add if the default-browser look hurts demo screenshots. Stay minimal:
  - Container max-width (`max-inline-size: 720px; margin-inline: auto`).
  - Comfortable line-height + slight base font size bump.
  - Soft borders on form inputs, padding on buttons.
- Mount in `main.py`:
  ```
  from fastapi.staticfiles import StaticFiles
  app.mount("/static", StaticFiles(directory=Path(__file__).parent / "app" / "static"), name="static")
  ```
- Link from `base.html`: `<link rel="stylesheet" href="/static/style.css">`.
- **Do not** introduce a CSS framework (Tailwind / Bootstrap) — out of scope.

### 3.3 `README.md` (project root)
Sections (in order):

1. **Title + one-paragraph intro** — "FastAPI memo CRUD demonstrating router/service/repository separation and the PRG pattern."
2. **Stack** — Python 3.11+, FastAPI, SQLAlchemy 2.x, SQLite, Jinja2.
3. **Project structure** — copy the tree from `plan.md` §3 (only the directories that exist).
4. **Setup** — exact commands:
   ```
   python -m venv .venv
   source .venv/bin/activate    # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```
5. **Feature walkthrough** — 5 short subsections (Home / List / Detail / Create / Edit / Delete) each with one screenshot.
6. **Layer responsibility table** — copy the table from `plan.md` §4.2 (Router / Service / Repository owns / forbids).
7. **Subject requirement mapping** — table of subject §2 / §4 items → file or commit, demonstrating each requirement is met.
8. **Known limitations** — no auth, no CSRF, no delete-confirmation (acceptable for assignment scope; document why).
9. **Inspect the database** — `sqlite3 database.db ".schema memos"` and `select * from memos limit 5;`.

### 3.4 Screenshots
- Capture each of: Home, List (with rows), Detail, Create form, Edit form, 404 page.
- Save as `docs/screenshots/01-home.png`, `02-list.png`, etc.
- Reference from README with relative paths: `![Home](docs/screenshots/01-home.png)`.

### 3.5 Verification pass
- Walk every checkbox in `plan.md` §7.
- Any failure → small fix here (e.g. missing `alt` text, an unhandled empty body) **only if** the fix is < 10 lines. Larger fixes → open a follow-up phase rather than balloon this commit.
- Re-run `rg "from sqlalchemy" app/routers/` and `rg "fastapi" app/repositories/` to re-confirm layer boundaries.

---

## 4. Files Touched

| File | Action |
| ---- | ------ |
| `main.py` | edit (add `StarletteHTTPException` handler; optional `StaticFiles` mount) |
| `app/static/style.css` | create (only if §3.2 chosen) |
| `app/templates/base.html` | edit (link to `/static/style.css` if §3.2 chosen) |
| `README.md` | rewrite (replace Phase-0 placeholder with full content) |
| `docs/screenshots/*.png` | create (binary assets; do not commit if larger than ~500 KB each — compress first) |

---

## 5. Acceptance Criteria

- [ ] Visiting an unknown path (e.g. `/totally-not-a-page`) renders `errors/not_found.html` with HTTP **404** — same template used for missing-memo IDs (consistency).
- [ ] All eight checklist items in `plan.md` §7 pass — paste the results into the PR description or a short verification log.
- [ ] A teammate can follow `README.md` setup section verbatim on a clean machine and reach `http://localhost:8000/` in < 2 minutes.
- [ ] README walkthrough shows one screenshot per major flow; broken links are zero (`rg -o "\!\[[^\]]+\]\(([^)]+)\)" README.md` → each path exists in `docs/screenshots/`).
- [ ] README's layer-responsibility table matches `plan.md` §4.2 verbatim (or links to it) — no drift.
- [ ] Subject §3 learning objectives are explainable by reading README + one source file each (router, service, repository, model, template).
- [ ] No new dependencies appear in `requirements.txt` (this phase only documents and polishes).

---

## 6. Commit

```
docs: add readme with setup, run instructions, and screenshots
```

If optional CSS / 404 handler land in the same phase, split into two commits to keep each focused (`.cursorrules` §6 Logical Commit Unit):

```
fix: render 404 template for any unknown path
docs: add readme with setup, run instructions, and screenshots
```

---

## 7. Risks / Notes

- The global `StarletteHTTPException` handler **must** check `status_code == 404` before rendering the not-found template — otherwise a future `HTTPException(status_code=400, detail="...")` would silently render the same page. Re-raise everything else.
- Screenshots become stale the moment markup changes. Re-take them whenever templates change in later (post-core) work; do **not** check in screenshots from an old layout.
- If the optional `style.css` introduces a flash-of-unstyled-content because of large image assets, defer adding images and ship plainer screenshots instead of fighting load order.
- README is the deliverable subject §4.10 calls out by name. Don't ship the project with the Phase-0 placeholder still in place — that's a graded item.

---

## 8. Definition of Done

- A fresh clone reproduces the running app following only the README.
- Every subject §2 deliverable, §3 learning objective, and §4 functional requirement has a clear pointer in README (file, section, or screenshot).
- `plan.md` §9 Definition of Done is satisfied; no items remain unchecked.
- The repository is ready for submission per subject §4.10.

# FastAPI Web Application Mission

---

## 1. Mission Overview

FastAPI’s growth is not only about speed. Understanding why roles split into **router · service · repository** lets you approach other frameworks the same way. You will implement the **full path from browser request to DB and back to the screen**.

FastAPI is a **modern Python web framework**. It handles requests, rendering, and persistence in a straightforward way.

In this mission you build a web app from scratch with **FastAPI** and **SQLAlchemy**: **router → service → repository**, **PRG pattern**, and **ORM CRUD** so you see why maintainable structure matters. It becomes a base for auth, associations, and more.

---

## 2. Final Deliverable

Complete **one FastAPI web application** where the following work correctly.

### 2.1 GET / (Home)

- Briefly explain **what the app does** in the browser
- **Links** to the feature screens below

### 2.2 Single-Domain CRUD (e.g. Memo/Note/Task)

- **Create, list, detail, update, delete** from the browser
- Screens use **Jinja2 template SSR**

### 2.3 POST → Redirect → GET (PRG)

- After create/update/delete, **no duplicate submit on refresh** via redirect flow

### 2.4 Layer Separation

- **Router** (request/response), **service** (business), **repository** (data access) roles separated

### 2.5 SQLite + SQLAlchemy

- CRUD persisted in **SQLite**, not in-memory list/dict
- ORM save/load for **one model**

---

## 3. Learning Objectives

After completing this assignment, learners should be able to explain the following on their own.

1. Request flow **router → service → repository → template** in words.
2. Role and separation of **GET** vs **POST**.
3. How form values reach the server as **Pydantic** or **Form** parameters.
4. Why **PRG (Post-Redirect-Get)** is applied.
5. How single-model CRUD works with SQLAlchemy ORM, citing **their own code**.

---

## 4. Functional Requirements

You must satisfy **all** of the following.

### 4.1 Server Run

| Item | Requirement |
|------|-------------|
| **Environment** | Python venv, package install |
| **Required packages** | `fastapi`, `uvicorn`, `sqlalchemy`, `jinja2`, `python-multipart` |
| **URL** | Works at `http://localhost:8000` |
| **Check** | Confirm startup in terminal logs |

### 4.2 Project Structure

| Path | Role |
|------|------|
| `routers/` | Request/response — FastAPI Router |
| `services/` | Business logic |
| `repositories/` | Data access |
| `models/` | SQLAlchemy ORM models |
| `templates/` | Jinja2 templates |

- Dependencies in `requirements.txt` or `pyproject.toml`

### 4.3 Screen Rendering (SSR)

- Main screens via **`TemplateResponse`** (Jinja2)

### 4.4 Home Screen

| Item | Requirement |
|------|-------------|
| **URL** | `GET /` |
| **Content** | **1–2 sentences** on app purpose |
| **Links** | At least **2** (e.g. list, create) |

### 4.5 Domain CRUD (One Model)

- Learner picks **one entity** to manage (single-model CRUD)

**Topic & field examples**

| Topic | Example fields |
|-------|----------------|
| Memo | title, body, created_at |
| Todo | title, done, due date |
| Book | title, author, year |
| Diary | title, body, date, mood |
| Vocabulary | word, meaning, example |

- **3–6 fields** recommended. Screens: at least home, list, detail, create form, edit form (**5 flows**)
- **List, detail, create, update, delete** all work
- Detail shows **all fields**; links/buttons for edit, delete, list
- Missing id: message (e.g. “Data not found”) or redirect to list

### 4.6 Form Input & Edit

| Item | Requirement |
|------|-------------|
| **Form** | HTML form, fields, save button, **cancel** (list) link |
| **Method** | Create/update use **POST** |
| **Receive** | FastAPI **`Form()`** parameters |

### 4.7 Redirect

- After create/update/delete, **redirect** to another path, not immediate render
- **`RedirectResponse`**, **`status_code=303`** after POST
- **F5** must **not** repeat the same create/update/delete

### 4.8 Layer Separation

| Layer | Responsibility |
|-------|----------------|
| Router | Request/response, navigation |
| Service | Business logic |
| Repository | DB access |

### 4.9 SQLite + SQLAlchemy

| Item | Requirement |
|------|-------------|
| **Storage** | **No** in-memory-only management |
| **DB** | SQLite connection; CRUD against **DB** |
| **Session** | SQLAlchemy `Session`, FastAPI **`Depends`** injection |
| **File** | e.g. `database.db` visible (DB Browser, script, etc.) |

### 4.10 Submission

- Full source (GitHub link or archive)
- **`README.md`**: venv, install, server run steps
- **(Optional)** Screenshots of main screens

---

## 5. Bonus (Optional)

| Item | Content | Learning point |
|------|---------|----------------|
| **Search** | Filter list (e.g. title contains) | Query params, `filter`/`like` |
| **Validation** | Block save on empty required + message | Server-side validation, Pydantic validator or manual |
| **UX** | Smooth links from detail to edit/delete | Navigation & UX design |

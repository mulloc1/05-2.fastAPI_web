from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import TEMPLATES_DIR
from app.core.database import Base, engine
from app.models import memo  # noqa: F401 — register Memo with Base.metadata
from app.routers import home, memos

STATIC_DIR = Path(__file__).resolve().parent / "app" / "static"
templates = Jinja2Templates(directory=TEMPLATES_DIR)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan, title="Memo App")
app.state.templates = templates
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.include_router(home.router)
app.include_router(memos.router)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return templates.TemplateResponse(
            request,
            "errors/not_found.html",
            {"request": request},
            status_code=404,
        )
    raise exc

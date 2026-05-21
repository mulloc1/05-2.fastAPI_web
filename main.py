from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.templating import Jinja2Templates

from app.core.config import TEMPLATES_DIR
from app.core.database import Base, engine
from app.models import memo  # noqa: F401 — register Memo with Base.metadata
from app.routers import home, memos

templates = Jinja2Templates(directory=TEMPLATES_DIR)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(lifespan=lifespan, title="Memo App")
app.state.templates = templates
app.include_router(home.router)
app.include_router(memos.router)

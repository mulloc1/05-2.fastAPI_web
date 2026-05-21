from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError

from app.core.database import Session, get_db
from app.schemas.memo import MemoCreate, MemoUpdate
from app.services import memo_service
from app.services.exceptions import NotFound

router = APIRouter(prefix="/memos", tags=["memos"])


def _not_found(request: Request) -> HTMLResponse:
    templates = request.app.state.templates
    return templates.TemplateResponse(
        request,
        "errors/not_found.html",
        {"request": request},
        status_code=404,
    )


@router.get("", response_class=HTMLResponse)
def list_memos(
    request: Request,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    templates = request.app.state.templates
    memos = memo_service.list_all(db)
    return templates.TemplateResponse(
        request,
        "memos/list.html",
        {"request": request, "memos": memos},
    )


@router.get("/new", response_class=HTMLResponse)
def new_memo_form(request: Request) -> HTMLResponse:
    templates = request.app.state.templates
    return templates.TemplateResponse(
        request,
        "memos/new.html",
        {"request": request, "values": {}, "error": None},
    )


@router.post("", response_model=None)
def create_memo(
    request: Request,
    title: str = Form(...),
    body: str = Form(...),
    db: Session = Depends(get_db),
):
    templates = request.app.state.templates
    try:
        payload = MemoCreate(title=title, body=body)
    except ValidationError:
        return templates.TemplateResponse(
            request,
            "memos/new.html",
            {
                "request": request,
                "values": {"title": title, "body": body},
                "error": "Title and body are required.",
            },
            status_code=422,
        )
    new = memo_service.create(db, payload)
    return RedirectResponse(url=f"/memos/{new.id}", status_code=303)


@router.get("/{memo_id}/edit", response_class=HTMLResponse)
def edit_memo_form(
    memo_id: int,
    request: Request,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    templates = request.app.state.templates
    try:
        memo = memo_service.get(db, memo_id)
    except NotFound:
        return _not_found(request)
    return templates.TemplateResponse(
        request,
        "memos/edit.html",
        {
            "request": request,
            "memo": memo,
            "values": {"title": memo.title, "body": memo.body},
            "error": None,
        },
    )


@router.post("/{memo_id}/edit", response_model=None)
def apply_memo_edit(
    memo_id: int,
    request: Request,
    title: str = Form(...),
    body: str = Form(...),
    db: Session = Depends(get_db),
):
    templates = request.app.state.templates
    try:
        payload = MemoUpdate(title=title, body=body)
    except ValidationError:
        try:
            memo = memo_service.get(db, memo_id)
        except NotFound:
            return _not_found(request)
        return templates.TemplateResponse(
            request,
            "memos/edit.html",
            {
                "request": request,
                "memo": memo,
                "values": {"title": title, "body": body},
                "error": "Title and body are required.",
            },
            status_code=422,
        )
    try:
        memo_service.update(db, memo_id, payload)
    except NotFound:
        return _not_found(request)
    return RedirectResponse(url=f"/memos/{memo_id}", status_code=303)


@router.post("/{memo_id}/delete", response_model=None)
def delete_memo(
    memo_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    try:
        memo_service.delete(db, memo_id)
    except NotFound:
        return _not_found(request)
    return RedirectResponse(url="/memos", status_code=303)


@router.get("/{memo_id}", response_class=HTMLResponse)
def memo_detail(
    memo_id: int,
    request: Request,
    db: Session = Depends(get_db),
) -> HTMLResponse:
    templates = request.app.state.templates
    try:
        memo = memo_service.get(db, memo_id)
    except NotFound:
        return _not_found(request)
    return templates.TemplateResponse(
        request,
        "memos/detail.html",
        {"request": request, "memo": memo},
    )

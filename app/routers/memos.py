from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.core.database import Session, get_db
from app.services import memo_service
from app.services.exceptions import NotFound

router = APIRouter(prefix="/memos", tags=["memos"])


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
        return templates.TemplateResponse(
            request,
            "errors/not_found.html",
            {"request": request},
            status_code=404,
        )
    return templates.TemplateResponse(
        request,
        "memos/detail.html",
        {"request": request, "memo": memo},
    )

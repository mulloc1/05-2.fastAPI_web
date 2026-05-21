from sqlalchemy.orm import Session

from app.models.memo import Memo
from app.repositories import memo_repository
from app.schemas.memo import MemoCreate
from app.services.exceptions import NotFound


def list_all(db: Session) -> list[Memo]:
    return memo_repository.list_all(db)


def get(db: Session, memo_id: int) -> Memo:
    memo = memo_repository.get(db, memo_id)
    if memo is None:
        raise NotFound("memo", memo_id)
    return memo


def create(db: Session, payload: MemoCreate) -> Memo:
    return memo_repository.create(db, payload)

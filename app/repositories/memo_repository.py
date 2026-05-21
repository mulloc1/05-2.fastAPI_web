from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.memo import Memo


def list_all(db: Session) -> list[Memo]:
    stmt = select(Memo).order_by(Memo.created_at.desc())
    return list(db.execute(stmt).scalars().all())


def get(db: Session, memo_id: int) -> Memo | None:
    return db.get(Memo, memo_id)

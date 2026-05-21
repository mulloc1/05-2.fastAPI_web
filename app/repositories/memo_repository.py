from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.memo import Memo
from app.schemas.memo import MemoCreate


def list_all(db: Session) -> list[Memo]:
    stmt = select(Memo).order_by(Memo.created_at.desc())
    return list(db.execute(stmt).scalars().all())


def get(db: Session, memo_id: int) -> Memo | None:
    return db.get(Memo, memo_id)


def create(db: Session, data: MemoCreate) -> Memo:
    memo = Memo(title=data.title, body=data.body)
    db.add(memo)
    db.commit()
    db.refresh(memo)
    return memo


def update(db: Session, memo: Memo) -> Memo:
    db.commit()
    db.refresh(memo)
    return memo


def delete(db: Session, memo: Memo) -> None:
    db.delete(memo)
    db.commit()

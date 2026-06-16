"""Database query helpers."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Rock


def get_rocks(
    db: Session,
    *,
    search: str | None = None,
    sort: str = "created_at",
    order: str = "desc",
) -> list[Rock]:
    stmt = select(Rock)

    if search:
        stmt = stmt.where(Rock.name.ilike(f"%{search}%"))

    sort_column = Rock.name if sort == "name" else Rock.created_at
    if order == "asc":
        stmt = stmt.order_by(sort_column.asc())
    else:
        stmt = stmt.order_by(sort_column.desc())

    return list(db.scalars(stmt).all())


def get_rock(db: Session, rock_id: int) -> Rock | None:
    return db.get(Rock, rock_id)


def create_rock(db: Session, data: dict) -> Rock:
    rock = Rock(**data)
    db.add(rock)
    db.commit()
    db.refresh(rock)
    return rock


def update_rock(db: Session, rock: Rock, data: dict) -> Rock:
    for key, value in data.items():
        setattr(rock, key, value)
    db.commit()
    db.refresh(rock)
    return rock


def delete_rock(db: Session, rock: Rock) -> None:
    db.delete(rock)
    db.commit()

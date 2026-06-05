from typing import TypeVar, Generic, Type

from sqlalchemy.orm import Session

from app.models.base import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    model: Type[T]

    def __init__(self, db: Session):
        self.db = db

    def get(self, id: int) -> T | None:
        return self.db.get(self.model, id)

    def list(self, offset: int = 0, limit: int = 20) -> list[T]:
        return self.db.query(self.model).order_by(self.model.created_at.desc()).offset(offset).limit(limit).all()

    def create(self, **kwargs) -> T:
        obj = self.model(**kwargs)
        self.db.add(obj)
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, id: int) -> bool:
        obj = self.get(id)
        if obj:
            self.db.delete(obj)
            self.db.commit()
            return True
        return False

    def update(self, id: int, **kwargs) -> T | None:
        obj = self.get(id)
        if obj:
            for key, value in kwargs.items():
                setattr(obj, key, value)
            self.db.commit()
            self.db.refresh(obj)
        return obj

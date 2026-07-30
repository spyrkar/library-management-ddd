from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.entities.book_copy import BookCopy
from app.domain.enums import BookCopyStatus
from app.repositories.interfaces.book_copy_repository import BookCopyRepository
from app.repositories.sqlalchemy.mappers import book_copy_to_domain, book_copy_to_model
from app.repositories.sqlalchemy.models import BookCopyModel


class SqlAlchemyBookCopyRepository(BookCopyRepository):
    def __init__(self, db: Session):
        self.db = db

    def add(self, copy: BookCopy) -> BookCopy:
        model = book_copy_to_model(copy)
        self.db.add(model)
        self.db.flush()
        return book_copy_to_domain(model)

    def get_by_id(self, copy_id: int) -> Optional[BookCopy]:
        model = self.db.get(BookCopyModel, copy_id)
        return book_copy_to_domain(model) if model else None

    def list_by_book(self, book_id: int) -> List[BookCopy]:
        models = self.db.scalars(select(BookCopyModel).where(BookCopyModel.book_id == book_id)).all()
        return [book_copy_to_domain(m) for m in models]

    def find_available_for_book(self, book_id: int) -> Optional[BookCopy]:
        model = self.db.scalar(
            select(BookCopyModel).where(
                BookCopyModel.book_id == book_id,
                BookCopyModel.status == BookCopyStatus.AVAILABLE.value,
            )
        )
        return book_copy_to_domain(model) if model else None

    def count_available_for_book(self, book_id: int) -> int:
        return self.db.scalar(
            select(func.count()).select_from(BookCopyModel).where(
                BookCopyModel.book_id == book_id,
                BookCopyModel.status == BookCopyStatus.AVAILABLE.value,
            )
        )

    def update(self, copy: BookCopy) -> BookCopy:
        model = self.db.get(BookCopyModel, copy.id)
        book_copy_to_model(copy, model)
        self.db.flush()
        return book_copy_to_domain(model)

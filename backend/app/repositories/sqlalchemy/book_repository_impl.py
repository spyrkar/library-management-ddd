from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities.book import Book
from app.repositories.interfaces.book_repository import BookRepository
from app.repositories.sqlalchemy.mappers import book_to_domain, book_to_model
from app.repositories.sqlalchemy.models import BookModel


class SqlAlchemyBookRepository(BookRepository):
    def __init__(self, db: Session):
        self.db = db

    def add(self, book: Book) -> Book:
        model = book_to_model(book)
        self.db.add(model)
        self.db.flush()
        return book_to_domain(model)

    def get_by_id(self, book_id: int) -> Optional[Book]:
        model = self.db.get(BookModel, book_id)
        return book_to_domain(model) if model else None

    def update(self, book: Book) -> Book:
        model = self.db.get(BookModel, book.id)
        book_to_model(book, model)
        self.db.flush()
        return book_to_domain(model)

    def delete(self, book_id: int) -> None:
        model = self.db.get(BookModel, book_id)
        if model:
            self.db.delete(model)
            self.db.flush()

    def search(
        self,
        title: Optional[str] = None,
        author_id: Optional[int] = None,
        category_id: Optional[int] = None,
    ) -> List[Book]:
        stmt = select(BookModel)
        if title:
            stmt = stmt.where(BookModel.title.ilike(f"%{title}%"))
        if author_id:
            stmt = stmt.where(BookModel.author_id == author_id)
        if category_id:
            stmt = stmt.where(BookModel.category_id == category_id)
        models = self.db.scalars(stmt).all()
        return [book_to_domain(m) for m in models]

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.domain.entities.book import Book
from app.domain.entities.book_copy import BookCopy
from app.domain.enums import BookCopyStatus
from app.domain.value_objects.isbn import ISBN
from app.repositories.sqlalchemy.author_repository_impl import SqlAlchemyAuthorRepository
from app.repositories.sqlalchemy.book_copy_repository_impl import SqlAlchemyBookCopyRepository
from app.repositories.sqlalchemy.book_repository_impl import SqlAlchemyBookRepository
from app.repositories.sqlalchemy.category_repository_impl import SqlAlchemyCategoryRepository
from app.services.exceptions import ApplicationError, NotFoundError


class BookService:
    def __init__(self, db: Session):
        self.db = db
        self.books = SqlAlchemyBookRepository(db)
        self.copies = SqlAlchemyBookCopyRepository(db)
        self.authors = SqlAlchemyAuthorRepository(db)
        self.categories = SqlAlchemyCategoryRepository(db)

    def _to_summary(self, book: Book) -> Dict[str, Any]:
        author = self.authors.get_by_id(book.author_id)
        category = self.categories.get_by_id(book.category_id)
        available = self.copies.count_available_for_book(book.id)
        return {
            "id": book.id,
            "title": book.title,
            "isbn": str(book.isbn),
            "author_id": book.author_id,
            "author_name": author.name if author else None,
            "category_id": book.category_id,
            "category_name": category.name if category else None,
            "total_copies": book.total_copies,
            "available_copies": available,
            "description": book.description,
            "published_year": book.published_year,
        }

    def list_books(
        self,
        title: Optional[str] = None,
        author_id: Optional[int] = None,
        category_id: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        books = self.books.search(title=title, author_id=author_id, category_id=category_id)
        return [self._to_summary(b) for b in books]

    def get_book(self, book_id: int) -> Dict[str, Any]:
        book = self.books.get_by_id(book_id)
        if not book:
            raise NotFoundError(f"Book {book_id} not found")
        return self._to_summary(book)

    def create_book(
        self,
        title: str,
        isbn: str,
        author_id: int,
        category_id: int,
        total_copies: int = 1,
        description: Optional[str] = None,
        published_year: Optional[int] = None,
    ) -> Dict[str, Any]:
        if not self.authors.get_by_id(author_id):
            raise NotFoundError(f"Author {author_id} not found")
        if not self.categories.get_by_id(category_id):
            raise NotFoundError(f"Category {category_id} not found")

        book = Book(
            title=title,
            isbn=ISBN(isbn),
            author_id=author_id,
            category_id=category_id,
            total_copies=total_copies,
            description=description,
            published_year=published_year,
        )
        try:
            created = self.books.add(book)
            for copy_number in range(1, total_copies + 1):
                self.copies.add(BookCopy(book_id=created.id, copy_number=copy_number))
            self.db.commit()
            return self._to_summary(created)
        except Exception:
            self.db.rollback()
            raise

    def update_book(self, book_id: int, **fields: Any) -> Dict[str, Any]:
        book = self.books.get_by_id(book_id)
        if not book:
            raise NotFoundError(f"Book {book_id} not found")

        if "isbn" in fields and fields["isbn"] is not None:
            book.isbn = ISBN(fields["isbn"])
        for field_name in ("title", "author_id", "category_id", "description", "published_year"):
            if field_name in fields and fields[field_name] is not None:
                setattr(book, field_name, fields[field_name])

        if "total_copies" in fields and fields["total_copies"] is not None:
            new_total = fields["total_copies"]
            existing_copies = self.copies.list_by_book(book_id)
            if new_total < len(existing_copies):
                raise ApplicationError(
                    f"Cannot reduce total_copies below the {len(existing_copies)} copies already on record"
                )
            book.total_copies = new_total
            for copy_number in range(len(existing_copies) + 1, new_total + 1):
                self.copies.add(BookCopy(book_id=book_id, copy_number=copy_number))

        try:
            updated = self.books.update(book)
            self.db.commit()
            return self._to_summary(updated)
        except Exception:
            self.db.rollback()
            raise

    def delete_book(self, book_id: int) -> None:
        book = self.books.get_by_id(book_id)
        if not book:
            raise NotFoundError(f"Book {book_id} not found")

        copies = self.copies.list_by_book(book_id)
        if any(c.status is BookCopyStatus.LOANED for c in copies):
            raise ApplicationError("Cannot delete a book that currently has copies on loan")

        try:
            self.books.delete(book_id)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

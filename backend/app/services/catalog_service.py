from typing import List

from sqlalchemy.orm import Session

from app.domain.entities.author import Author
from app.domain.entities.category import Category
from app.repositories.sqlalchemy.author_repository_impl import SqlAlchemyAuthorRepository
from app.repositories.sqlalchemy.category_repository_impl import SqlAlchemyCategoryRepository


class CatalogService:
    """Application service for the supporting catalog entities (authors, categories)."""

    def __init__(self, db: Session):
        self.db = db
        self.authors = SqlAlchemyAuthorRepository(db)
        self.categories = SqlAlchemyCategoryRepository(db)

    def list_authors(self) -> List[Author]:
        return self.authors.list_all()

    def create_author(self, name: str, bio: str | None = None) -> Author:
        try:
            created = self.authors.add(Author(name=name, bio=bio))
            self.db.commit()
            return created
        except Exception:
            self.db.rollback()
            raise

    def list_categories(self) -> List[Category]:
        return self.categories.list_all()

    def create_category(self, name: str) -> Category:
        try:
            created = self.categories.add(Category(name=name))
            self.db.commit()
            return created
        except Exception:
            self.db.rollback()
            raise

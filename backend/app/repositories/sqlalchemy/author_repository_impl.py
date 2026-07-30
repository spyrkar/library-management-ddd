from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities.author import Author
from app.repositories.interfaces.author_repository import AuthorRepository
from app.repositories.sqlalchemy.mappers import author_to_domain, author_to_model
from app.repositories.sqlalchemy.models import AuthorModel


class SqlAlchemyAuthorRepository(AuthorRepository):
    def __init__(self, db: Session):
        self.db = db

    def add(self, author: Author) -> Author:
        model = author_to_model(author)
        self.db.add(model)
        self.db.flush()
        return author_to_domain(model)

    def get_by_id(self, author_id: int) -> Optional[Author]:
        model = self.db.get(AuthorModel, author_id)
        return author_to_domain(model) if model else None

    def list_all(self) -> List[Author]:
        models = self.db.scalars(select(AuthorModel)).all()
        return [author_to_domain(m) for m in models]

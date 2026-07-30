from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities.category import Category
from app.repositories.interfaces.category_repository import CategoryRepository
from app.repositories.sqlalchemy.mappers import category_to_domain, category_to_model
from app.repositories.sqlalchemy.models import CategoryModel


class SqlAlchemyCategoryRepository(CategoryRepository):
    def __init__(self, db: Session):
        self.db = db

    def add(self, category: Category) -> Category:
        model = category_to_model(category)
        self.db.add(model)
        self.db.flush()
        return category_to_domain(model)

    def get_by_id(self, category_id: int) -> Optional[Category]:
        model = self.db.get(CategoryModel, category_id)
        return category_to_domain(model) if model else None

    def list_all(self) -> List[Category]:
        models = self.db.scalars(select(CategoryModel)).all()
        return [category_to_domain(m) for m in models]

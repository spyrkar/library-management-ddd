from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.category import Category


class CategoryRepository(ABC):
    @abstractmethod
    def add(self, category: Category) -> Category: ...

    @abstractmethod
    def get_by_id(self, category_id: int) -> Optional[Category]: ...

    @abstractmethod
    def list_all(self) -> List[Category]: ...

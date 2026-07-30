from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.author import Author


class AuthorRepository(ABC):
    @abstractmethod
    def add(self, author: Author) -> Author: ...

    @abstractmethod
    def get_by_id(self, author_id: int) -> Optional[Author]: ...

    @abstractmethod
    def list_all(self) -> List[Author]: ...

from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.book import Book


class BookRepository(ABC):
    @abstractmethod
    def add(self, book: Book) -> Book: ...

    @abstractmethod
    def get_by_id(self, book_id: int) -> Optional[Book]: ...

    @abstractmethod
    def update(self, book: Book) -> Book: ...

    @abstractmethod
    def delete(self, book_id: int) -> None: ...

    @abstractmethod
    def search(
        self,
        title: Optional[str] = None,
        author_id: Optional[int] = None,
        category_id: Optional[int] = None,
    ) -> List[Book]: ...

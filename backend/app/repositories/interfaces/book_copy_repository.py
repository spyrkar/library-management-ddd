from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.book_copy import BookCopy


class BookCopyRepository(ABC):
    @abstractmethod
    def add(self, copy: BookCopy) -> BookCopy: ...

    @abstractmethod
    def get_by_id(self, copy_id: int) -> Optional[BookCopy]: ...

    @abstractmethod
    def list_by_book(self, book_id: int) -> List[BookCopy]: ...

    @abstractmethod
    def find_available_for_book(self, book_id: int) -> Optional[BookCopy]: ...

    @abstractmethod
    def count_available_for_book(self, book_id: int) -> int: ...

    @abstractmethod
    def update(self, copy: BookCopy) -> BookCopy: ...

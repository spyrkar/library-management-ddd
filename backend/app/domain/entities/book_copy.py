from dataclasses import dataclass
from typing import Optional

from app.domain.enums import BookCopyStatus
from app.domain.exceptions import BookCopyUnavailableError


@dataclass
class BookCopy:
    """A single physical copy of a Book, tracked individually for loan purposes."""

    book_id: int
    copy_number: int
    status: BookCopyStatus = BookCopyStatus.AVAILABLE
    id: Optional[int] = None

    def mark_loaned(self) -> None:
        if self.status is not BookCopyStatus.AVAILABLE:
            raise BookCopyUnavailableError(f"Copy {self.id} is not available (status={self.status})")
        self.status = BookCopyStatus.LOANED

    def mark_returned(self) -> None:
        self.status = BookCopyStatus.AVAILABLE

    def is_available(self) -> bool:
        return self.status is BookCopyStatus.AVAILABLE

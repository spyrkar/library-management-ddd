from dataclasses import dataclass, field
from typing import Optional

from app.domain.value_objects.isbn import ISBN


@dataclass
class Book:
    """Aggregate root: the catalog entry for a title. Individual physical units are BookCopy."""

    title: str
    isbn: ISBN
    author_id: int
    category_id: int
    total_copies: int = 1
    description: Optional[str] = None
    published_year: Optional[int] = None
    id: Optional[int] = None

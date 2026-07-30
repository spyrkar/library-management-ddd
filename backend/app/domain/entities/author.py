from dataclasses import dataclass
from typing import Optional


@dataclass
class Author:
    name: str
    bio: Optional[str] = None
    id: Optional[int] = None

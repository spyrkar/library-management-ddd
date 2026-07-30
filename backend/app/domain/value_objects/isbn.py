import re
from dataclasses import dataclass

from app.domain.exceptions import InvalidISBNError

_ISBN_CLEAN_RE = re.compile(r"[-\s]")
_ISBN10_RE = re.compile(r"^\d{9}[\dX]$")
_ISBN13_RE = re.compile(r"^\d{13}$")


@dataclass(frozen=True)
class ISBN:
    """Value object representing a validated ISBN-10 or ISBN-13."""

    value: str

    def __post_init__(self) -> None:
        cleaned = _ISBN_CLEAN_RE.sub("", self.value).upper()
        if not (_ISBN10_RE.match(cleaned) or _ISBN13_RE.match(cleaned)):
            raise InvalidISBNError(f"'{self.value}' is not a valid ISBN-10/ISBN-13")
        object.__setattr__(self, "value", cleaned)

    def __str__(self) -> str:
        return self.value

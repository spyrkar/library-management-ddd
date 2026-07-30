from typing import Optional

from pydantic import BaseModel, Field


class AuthorResponse(BaseModel):
    id: int
    name: str
    bio: Optional[str] = None

    @classmethod
    def from_domain(cls, author) -> "AuthorResponse":
        return cls(id=author.id, name=author.name, bio=author.bio)


class AuthorCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    bio: Optional[str] = Field(default=None, max_length=2000)


class CategoryResponse(BaseModel):
    id: int
    name: str

    @classmethod
    def from_domain(cls, category) -> "CategoryResponse":
        return cls(id=category.id, name=category.name)


class CategoryCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class BookResponse(BaseModel):
    id: int
    title: str
    isbn: str
    author_id: int
    author_name: Optional[str] = None
    category_id: int
    category_name: Optional[str] = None
    total_copies: int
    available_copies: int
    description: Optional[str] = None
    published_year: Optional[int] = None


class BookCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    isbn: str
    author_id: int
    category_id: int
    total_copies: int = Field(default=1, ge=1, le=100)
    description: Optional[str] = Field(default=None, max_length=2000)
    published_year: Optional[int] = Field(default=None, ge=1000, le=2100)


class BookUpdateRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    isbn: Optional[str] = None
    author_id: Optional[int] = None
    category_id: Optional[int] = None
    total_copies: Optional[int] = Field(default=None, ge=1, le=100)
    description: Optional[str] = Field(default=None, max_length=2000)
    published_year: Optional[int] = Field(default=None, ge=1000, le=2100)

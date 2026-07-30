from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.domain.enums import BookCopyStatus, LoanStatus, MemberRole, MemberStatus, ReservationStatus


class MemberModel(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default=MemberRole.MEMBER.value)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=MemberStatus.ACTIVE.value)
    membership_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AuthorModel(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    bio: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)

    books: Mapped[list["BookModel"]] = relationship(back_populates="author")


class CategoryModel(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    books: Mapped[list["BookModel"]] = relationship(back_populates="category")


class BookModel(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    isbn: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"), nullable=False)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False)
    total_copies: Mapped[int] = mapped_column(default=1)
    description: Mapped[Optional[str]] = mapped_column(String(2000), nullable=True)
    published_year: Mapped[Optional[int]] = mapped_column(nullable=True)

    author: Mapped["AuthorModel"] = relationship(back_populates="books")
    category: Mapped["CategoryModel"] = relationship(back_populates="books")
    copies: Mapped[list["BookCopyModel"]] = relationship(back_populates="book", cascade="all, delete-orphan")


class BookCopyModel(Base):
    __tablename__ = "book_copies"
    __table_args__ = (UniqueConstraint("book_id", "copy_number", name="uq_book_copy_number"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), nullable=False)
    copy_number: Mapped[int] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=BookCopyStatus.AVAILABLE.value)

    book: Mapped["BookModel"] = relationship(back_populates="copies")


class LoanModel(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), nullable=False)
    book_copy_id: Mapped[int] = mapped_column(ForeignKey("book_copies.id"), nullable=False)
    loan_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    due_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    return_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default=LoanStatus.ACTIVE.value)


class ReservationModel(Base):
    __tablename__ = "reservations"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"), nullable=False)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), nullable=False)
    reservation_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=ReservationStatus.PENDING.value)

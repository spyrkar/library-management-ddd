"""Populate the database with demo data: categories, authors, books/copies, and two accounts
(one admin, one member) so the app can be explored immediately after setup.

Usage: python seed.py   (run after `alembic upgrade head`, with DATABASE_URL pointing at a live DB)
"""
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.domain.entities.author import Author
from app.domain.entities.book import Book
from app.domain.entities.book_copy import BookCopy
from app.domain.entities.category import Category
from app.domain.entities.member import Member
from app.domain.enums import MemberRole
from app.domain.value_objects.email import Email
from app.domain.value_objects.isbn import ISBN
from app.repositories.sqlalchemy.author_repository_impl import SqlAlchemyAuthorRepository
from app.repositories.sqlalchemy.book_copy_repository_impl import SqlAlchemyBookCopyRepository
from app.repositories.sqlalchemy.book_repository_impl import SqlAlchemyBookRepository
from app.repositories.sqlalchemy.category_repository_impl import SqlAlchemyCategoryRepository
from app.repositories.sqlalchemy.member_repository_impl import SqlAlchemyMemberRepository

ADMIN_EMAIL = "admin@library.local"
ADMIN_PASSWORD = "Admin123!"
MEMBER_EMAIL = "member@library.local"
MEMBER_PASSWORD = "Member123!"


def seed() -> None:
    db = SessionLocal()
    try:
        members = SqlAlchemyMemberRepository(db)
        authors = SqlAlchemyAuthorRepository(db)
        categories = SqlAlchemyCategoryRepository(db)
        books = SqlAlchemyBookRepository(db)
        copies = SqlAlchemyBookCopyRepository(db)

        if members.get_by_email(ADMIN_EMAIL):
            print("Seed data already present, skipping.")
            return

        members.add(
            Member(
                name="Head Librarian",
                email=Email(ADMIN_EMAIL),
                password_hash=hash_password(ADMIN_PASSWORD),
                role=MemberRole.ADMIN,
            )
        )
        members.add(
            Member(
                name="Demo Member",
                email=Email(MEMBER_EMAIL),
                password_hash=hash_password(MEMBER_PASSWORD),
                role=MemberRole.MEMBER,
            )
        )

        category_map = {
            name: categories.add(Category(name=name))
            for name in ["Fiction", "Science", "History", "Fantasy"]
        }

        author_map = {
            name: authors.add(Author(name=name))
            for name in ["George Orwell", "Isaac Asimov", "J.R.R. Tolkien", "Yuval Noah Harari"]
        }

        demo_books = [
            ("1984", "9780451524935", "George Orwell", "Fiction", 1949, 3),
            ("Foundation", "9780553293357", "Isaac Asimov", "Science", 1951, 2),
            ("The Hobbit", "9780547928227", "J.R.R. Tolkien", "Fantasy", 1937, 2),
            ("Sapiens", "9780062316097", "Yuval Noah Harari", "History", 2011, 1),
        ]

        for title, isbn, author_name, category_name, year, total_copies in demo_books:
            book = books.add(
                Book(
                    title=title,
                    isbn=ISBN(isbn),
                    author_id=author_map[author_name].id,
                    category_id=category_map[category_name].id,
                    total_copies=total_copies,
                    published_year=year,
                )
            )
            for copy_number in range(1, total_copies + 1):
                copies.add(BookCopy(book_id=book.id, copy_number=copy_number))

        db.commit()
        print("Seed data created.")
        print(f"  Admin login:  {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
        print(f"  Member login: {MEMBER_EMAIL} / {MEMBER_PASSWORD}")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()

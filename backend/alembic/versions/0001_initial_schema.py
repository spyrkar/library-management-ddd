"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-07-19

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "members",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False, server_default="MEMBER"),
        sa.Column("status", sa.String(20), nullable=False, server_default="ACTIVE"),
        sa.Column("membership_date", sa.DateTime, nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_members_email", "members", ["email"])

    op.create_table(
        "authors",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(150), nullable=False),
        sa.Column("bio", sa.String(2000), nullable=True),
    )

    op.create_table(
        "categories",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
    )

    op.create_table(
        "books",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("isbn", sa.String(20), nullable=False, unique=True),
        sa.Column("author_id", sa.Integer, sa.ForeignKey("authors.id"), nullable=False),
        sa.Column("category_id", sa.Integer, sa.ForeignKey("categories.id"), nullable=False),
        sa.Column("total_copies", sa.Integer, nullable=False, server_default="1"),
        sa.Column("description", sa.String(2000), nullable=True),
        sa.Column("published_year", sa.Integer, nullable=True),
    )
    op.create_index("ix_books_title", "books", ["title"])

    op.create_table(
        "book_copies",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("book_id", sa.Integer, sa.ForeignKey("books.id"), nullable=False),
        sa.Column("copy_number", sa.Integer, nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="AVAILABLE"),
        sa.UniqueConstraint("book_id", "copy_number", name="uq_book_copy_number"),
    )

    op.create_table(
        "loans",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("member_id", sa.Integer, sa.ForeignKey("members.id"), nullable=False),
        sa.Column("book_copy_id", sa.Integer, sa.ForeignKey("book_copies.id"), nullable=False),
        sa.Column("loan_date", sa.DateTime, nullable=False),
        sa.Column("due_date", sa.DateTime, nullable=False),
        sa.Column("return_date", sa.DateTime, nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="ACTIVE"),
    )

    op.create_table(
        "reservations",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("member_id", sa.Integer, sa.ForeignKey("members.id"), nullable=False),
        sa.Column("book_id", sa.Integer, sa.ForeignKey("books.id"), nullable=False),
        sa.Column("reservation_date", sa.DateTime, nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="PENDING"),
    )


def downgrade() -> None:
    op.drop_table("reservations")
    op.drop_table("loans")
    op.drop_table("book_copies")
    op.drop_index("ix_books_title", table_name="books")
    op.drop_table("books")
    op.drop_table("categories")
    op.drop_table("authors")
    op.drop_index("ix_members_email", table_name="members")
    op.drop_table("members")

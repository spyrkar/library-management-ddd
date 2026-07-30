from app.domain.entities.author import Author
from app.domain.entities.book import Book
from app.domain.entities.book_copy import BookCopy
from app.domain.entities.category import Category
from app.domain.entities.loan import Loan
from app.domain.entities.member import Member
from app.domain.entities.reservation import Reservation
from app.domain.enums import BookCopyStatus, LoanStatus, MemberRole, MemberStatus, ReservationStatus
from app.domain.value_objects.email import Email
from app.domain.value_objects.isbn import ISBN
from app.repositories.sqlalchemy.models import (
    AuthorModel,
    BookCopyModel,
    BookModel,
    CategoryModel,
    LoanModel,
    MemberModel,
    ReservationModel,
)


def member_to_domain(m: MemberModel) -> Member:
    return Member(
        id=m.id,
        name=m.name,
        email=Email(m.email),
        password_hash=m.password_hash,
        role=MemberRole(m.role),
        status=MemberStatus(m.status),
        membership_date=m.membership_date,
    )


def member_to_model(member: Member, model: MemberModel = None) -> MemberModel:
    model = model or MemberModel()
    model.name = member.name
    model.email = str(member.email)
    model.password_hash = member.password_hash
    model.role = member.role.value
    model.status = member.status.value
    if member.membership_date:
        model.membership_date = member.membership_date
    return model


def author_to_domain(a: AuthorModel) -> Author:
    return Author(id=a.id, name=a.name, bio=a.bio)


def author_to_model(author: Author, model: AuthorModel = None) -> AuthorModel:
    model = model or AuthorModel()
    model.name = author.name
    model.bio = author.bio
    return model


def category_to_domain(c: CategoryModel) -> Category:
    return Category(id=c.id, name=c.name)


def category_to_model(category: Category, model: CategoryModel = None) -> CategoryModel:
    model = model or CategoryModel()
    model.name = category.name
    return model


def book_to_domain(b: BookModel) -> Book:
    return Book(
        id=b.id,
        title=b.title,
        isbn=ISBN(b.isbn),
        author_id=b.author_id,
        category_id=b.category_id,
        total_copies=b.total_copies,
        description=b.description,
        published_year=b.published_year,
    )


def book_to_model(book: Book, model: BookModel = None) -> BookModel:
    model = model or BookModel()
    model.title = book.title
    model.isbn = str(book.isbn)
    model.author_id = book.author_id
    model.category_id = book.category_id
    model.total_copies = book.total_copies
    model.description = book.description
    model.published_year = book.published_year
    return model


def book_copy_to_domain(c: BookCopyModel) -> BookCopy:
    return BookCopy(id=c.id, book_id=c.book_id, copy_number=c.copy_number, status=BookCopyStatus(c.status))


def book_copy_to_model(copy: BookCopy, model: BookCopyModel = None) -> BookCopyModel:
    model = model or BookCopyModel()
    model.book_id = copy.book_id
    model.copy_number = copy.copy_number
    model.status = copy.status.value
    return model


def loan_to_domain(l: LoanModel) -> Loan:
    return Loan(
        id=l.id,
        member_id=l.member_id,
        book_copy_id=l.book_copy_id,
        loan_date=l.loan_date,
        due_date=l.due_date,
        return_date=l.return_date,
        status=LoanStatus(l.status),
    )


def loan_to_model(loan: Loan, model: LoanModel = None) -> LoanModel:
    model = model or LoanModel()
    model.member_id = loan.member_id
    model.book_copy_id = loan.book_copy_id
    model.loan_date = loan.loan_date
    model.due_date = loan.due_date
    model.return_date = loan.return_date
    model.status = loan.status.value
    return model


def reservation_to_domain(r: ReservationModel) -> Reservation:
    return Reservation(
        id=r.id,
        member_id=r.member_id,
        book_id=r.book_id,
        reservation_date=r.reservation_date,
        status=ReservationStatus(r.status),
    )


def reservation_to_model(reservation: Reservation, model: ReservationModel = None) -> ReservationModel:
    model = model or ReservationModel()
    model.member_id = reservation.member_id
    model.book_id = reservation.book_id
    model.reservation_date = reservation.reservation_date
    model.status = reservation.status.value
    return model

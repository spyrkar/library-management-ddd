from datetime import datetime, timedelta

import pytest

from app.domain.entities.book_copy import BookCopy
from app.domain.entities.loan import Loan
from app.domain.entities.member import Member
from app.domain.enums import BookCopyStatus, MemberStatus
from app.domain.exceptions import (
    LoanLimitExceededError,
    MemberSuspendedError,
    OverdueLoansExistError,
)
from app.domain.services.loan_policy import MAX_ACTIVE_LOANS_PER_MEMBER, LoanPolicy
from app.domain.value_objects.email import Email


def make_member(status=MemberStatus.ACTIVE, member_id=1) -> Member:
    return Member(
        id=member_id,
        name="Test Member",
        email=Email("member@example.com"),
        password_hash="hashed",
        status=status,
    )


def make_copy(copy_id=1, status=BookCopyStatus.AVAILABLE) -> BookCopy:
    return BookCopy(id=copy_id, book_id=1, copy_number=1, status=status)


def test_create_loan_success_marks_copy_loaned():
    member = make_member()
    copy = make_copy()

    loan = LoanPolicy.create_loan(member, copy, active_loans=[])

    assert loan.member_id == member.id
    assert loan.book_copy_id == copy.id
    assert copy.status is BookCopyStatus.LOANED
    assert (loan.due_date - loan.loan_date).days == 14


def test_suspended_member_cannot_borrow():
    member = make_member(status=MemberStatus.SUSPENDED)
    copy = make_copy()

    with pytest.raises(MemberSuspendedError):
        LoanPolicy.create_loan(member, copy, active_loans=[])


def test_member_with_overdue_loan_cannot_borrow():
    member = make_member()
    copy = make_copy()
    overdue_loan = Loan(
        id=99,
        member_id=member.id,
        book_copy_id=42,
        loan_date=datetime.utcnow() - timedelta(days=30),
        due_date=datetime.utcnow() - timedelta(days=16),
    )

    with pytest.raises(OverdueLoansExistError):
        LoanPolicy.create_loan(member, copy, active_loans=[overdue_loan])


def test_member_at_loan_limit_cannot_borrow():
    member = make_member()
    copy = make_copy()
    active_loans = [
        Loan(
            id=i,
            member_id=member.id,
            book_copy_id=i,
            loan_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=14),
        )
        for i in range(MAX_ACTIVE_LOANS_PER_MEMBER)
    ]

    with pytest.raises(LoanLimitExceededError):
        LoanPolicy.create_loan(member, copy, active_loans=active_loans)


def test_calculate_fine_zero_when_not_overdue():
    loan = Loan(
        member_id=1,
        book_copy_id=1,
        loan_date=datetime.utcnow(),
        due_date=datetime.utcnow() + timedelta(days=14),
    )
    assert loan.calculate_fine() == 0.0


def test_calculate_fine_accrues_per_day_overdue():
    loan = Loan(
        member_id=1,
        book_copy_id=1,
        loan_date=datetime.utcnow() - timedelta(days=20),
        due_date=datetime.utcnow() - timedelta(days=6),
    )
    assert loan.calculate_fine() == pytest.approx(3.0)

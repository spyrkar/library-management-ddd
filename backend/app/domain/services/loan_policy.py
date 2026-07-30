from datetime import datetime, timedelta
from typing import List

from app.domain.entities.book_copy import BookCopy
from app.domain.entities.loan import Loan
from app.domain.entities.member import Member
from app.domain.exceptions import LoanLimitExceededError, OverdueLoansExistError

MAX_ACTIVE_LOANS_PER_MEMBER = 5
LOAN_PERIOD_DAYS = 14


class LoanPolicy:
    """Pure business rules governing whether/how a member may borrow a book copy.

    Takes already-fetched entities/counts as input; the service layer is responsible
    for retrieving them from repositories and persisting the resulting Loan.
    """

    @staticmethod
    def ensure_can_borrow(member: Member, active_loans: List[Loan]) -> None:
        member.ensure_can_borrow()

        if any(loan.is_overdue() for loan in active_loans):
            raise OverdueLoansExistError(
                f"Member {member.id} has overdue loans and cannot borrow more books"
            )

        if len(active_loans) >= MAX_ACTIVE_LOANS_PER_MEMBER:
            raise LoanLimitExceededError(
                f"Member {member.id} already has {len(active_loans)} active loans "
                f"(limit {MAX_ACTIVE_LOANS_PER_MEMBER})"
            )

    @staticmethod
    def create_loan(member: Member, book_copy: BookCopy, active_loans: List[Loan]) -> Loan:
        LoanPolicy.ensure_can_borrow(member, active_loans)
        book_copy.mark_loaned()

        now = datetime.utcnow()
        return Loan(
            member_id=member.id,
            book_copy_id=book_copy.id,
            loan_date=now,
            due_date=now + timedelta(days=LOAN_PERIOD_DAYS),
        )

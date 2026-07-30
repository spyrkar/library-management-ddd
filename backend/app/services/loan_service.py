from typing import List

from sqlalchemy.orm import Session

from app.domain.entities.loan import Loan
from app.domain.exceptions import DomainError
from app.domain.services.loan_policy import LoanPolicy
from app.domain.services.reservation_policy import ReservationPolicy
from app.repositories.sqlalchemy.book_copy_repository_impl import SqlAlchemyBookCopyRepository
from app.repositories.sqlalchemy.loan_repository_impl import SqlAlchemyLoanRepository
from app.repositories.sqlalchemy.member_repository_impl import SqlAlchemyMemberRepository
from app.repositories.sqlalchemy.reservation_repository_impl import SqlAlchemyReservationRepository
from app.services.exceptions import NoAvailableCopyError, NotFoundError


class LoanService:
    def __init__(self, db: Session):
        self.db = db
        self.loans = SqlAlchemyLoanRepository(db)
        self.copies = SqlAlchemyBookCopyRepository(db)
        self.members = SqlAlchemyMemberRepository(db)
        self.reservations = SqlAlchemyReservationRepository(db)

    def borrow_book(self, member_id: int, book_id: int) -> Loan:
        member = self.members.get_by_id(member_id)
        if not member:
            raise NotFoundError(f"Member {member_id} not found")

        copy = self.copies.find_available_for_book(book_id)
        if not copy:
            raise NoAvailableCopyError(f"No available copy for book {book_id}")

        active_loans = self.loans.list_active_for_member(member_id)

        try:
            loan = LoanPolicy.create_loan(member, copy, active_loans)
            created = self.loans.add(loan)
            self.copies.update(copy)
            self.db.commit()
            return created
        except Exception:
            self.db.rollback()
            raise

    def return_loan(self, loan_id: int) -> Loan:
        loan = self.loans.get_by_id(loan_id)
        if not loan:
            raise NotFoundError(f"Loan {loan_id} not found")

        try:
            loan.mark_returned()
            self.loans.update(loan)

            copy = self.copies.get_by_id(loan.book_copy_id)
            copy.mark_returned()

            self._try_fulfill_next_reservation(copy)

            self.db.commit()
            return loan
        except Exception:
            self.db.rollback()
            raise

    def _try_fulfill_next_reservation(self, copy) -> None:
        """After a copy becomes available, auto-loan it to the oldest pending reservation if possible."""
        pending = self.reservations.list_for_book(copy.book_id)
        next_reservation = ReservationPolicy.next_to_fulfill(pending)

        if not next_reservation:
            self.copies.update(copy)
            return

        member = self.members.get_by_id(next_reservation.member_id)
        active_loans = self.loans.list_active_for_member(member.id) if member else []

        try:
            new_loan = LoanPolicy.create_loan(member, copy, active_loans)
        except DomainError:
            # Reserving member currently can't borrow (suspended/over limit/etc.);
            # leave the copy available and the reservation pending for manual resolution.
            self.copies.update(copy)
            return

        self.loans.add(new_loan)
        self.copies.update(copy)
        next_reservation.fulfill()
        self.reservations.update(next_reservation)

    def list_my_loans(self, member_id: int) -> List[Loan]:
        loans = self.loans.list_for_member(member_id)
        for loan in loans:
            loan.refresh_status()
        return loans

    def list_all_loans(self) -> List[Loan]:
        loans = self.loans.list_all()
        for loan in loans:
            loan.refresh_status()
        return loans

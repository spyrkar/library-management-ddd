from typing import List

from sqlalchemy.orm import Session

from app.domain.entities.reservation import Reservation
from app.domain.services.reservation_policy import ReservationPolicy
from app.repositories.sqlalchemy.book_copy_repository_impl import SqlAlchemyBookCopyRepository
from app.repositories.sqlalchemy.book_repository_impl import SqlAlchemyBookRepository
from app.repositories.sqlalchemy.reservation_repository_impl import SqlAlchemyReservationRepository
from app.services.exceptions import ApplicationError, NotFoundError


class ReservationService:
    def __init__(self, db: Session):
        self.db = db
        self.reservations = SqlAlchemyReservationRepository(db)
        self.books = SqlAlchemyBookRepository(db)
        self.copies = SqlAlchemyBookCopyRepository(db)

    def reserve_book(self, member_id: int, book_id: int) -> Reservation:
        if not self.books.get_by_id(book_id):
            raise NotFoundError(f"Book {book_id} not found")

        available_count = self.copies.count_available_for_book(book_id)
        existing = self.reservations.list_for_book(book_id)

        try:
            reservation = ReservationPolicy.create_reservation(
                member_id, book_id, available_count, existing
            )
            created = self.reservations.add(reservation)
            self.db.commit()
            return created
        except Exception:
            self.db.rollback()
            raise

    def cancel_reservation(self, reservation_id: int, member_id: int) -> Reservation:
        reservation = self.reservations.get_by_id(reservation_id)
        if not reservation:
            raise NotFoundError(f"Reservation {reservation_id} not found")
        if reservation.member_id != member_id:
            raise ApplicationError("You can only cancel your own reservations")

        try:
            reservation.cancel()
            updated = self.reservations.update(reservation)
            self.db.commit()
            return updated
        except Exception:
            self.db.rollback()
            raise

    def list_my_reservations(self, member_id: int) -> List[Reservation]:
        return self.reservations.list_for_member(member_id)

from datetime import datetime
from typing import List, Optional

from app.domain.entities.reservation import Reservation
from app.domain.exceptions import BookFullyAvailableError, DuplicateReservationError


class ReservationPolicy:
    """Pure business rules governing reservations of fully-loaned-out books."""

    @staticmethod
    def ensure_can_reserve(
        member_id: int, available_copies_count: int, existing_reservations: List[Reservation]
    ) -> None:
        if available_copies_count > 0:
            raise BookFullyAvailableError(
                "This book currently has an available copy; borrow it directly instead of reserving"
            )
        if any(
            r.member_id == member_id and r.is_pending() for r in existing_reservations
        ):
            raise DuplicateReservationError("You already have a pending reservation for this book")

    @staticmethod
    def create_reservation(
        member_id: int, book_id: int, available_copies_count: int, existing_reservations: List[Reservation]
    ) -> Reservation:
        ReservationPolicy.ensure_can_reserve(member_id, available_copies_count, existing_reservations)
        return Reservation(member_id=member_id, book_id=book_id, reservation_date=datetime.utcnow())

    @staticmethod
    def next_to_fulfill(pending_reservations: List[Reservation]) -> Optional[Reservation]:
        """Oldest pending reservation should be served first (FIFO) when a copy frees up."""
        pending = [r for r in pending_reservations if r.is_pending()]
        if not pending:
            return None
        return min(pending, key=lambda r: r.reservation_date)

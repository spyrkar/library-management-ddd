from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from app.domain.enums import ReservationStatus


@dataclass
class Reservation:
    """Aggregate root: a member's request to be notified/served when a book becomes available."""

    member_id: int
    book_id: int
    reservation_date: datetime
    status: ReservationStatus = ReservationStatus.PENDING
    id: Optional[int] = None

    def cancel(self) -> None:
        self.status = ReservationStatus.CANCELLED

    def fulfill(self) -> None:
        self.status = ReservationStatus.FULFILLED

    def is_pending(self) -> bool:
        return self.status is ReservationStatus.PENDING

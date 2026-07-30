from datetime import datetime

from pydantic import BaseModel


class ReserveRequest(BaseModel):
    book_id: int


class ReservationResponse(BaseModel):
    id: int
    member_id: int
    book_id: int
    reservation_date: datetime
    status: str

    @classmethod
    def from_domain(cls, reservation) -> "ReservationResponse":
        return cls(
            id=reservation.id,
            member_id=reservation.member_id,
            book_id=reservation.book_id,
            reservation_date=reservation.reservation_date,
            status=reservation.status.value,
        )

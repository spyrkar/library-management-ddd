from datetime import datetime, timedelta

import pytest

from app.domain.entities.reservation import Reservation
from app.domain.exceptions import BookFullyAvailableError, DuplicateReservationError
from app.domain.services.reservation_policy import ReservationPolicy


def test_cannot_reserve_when_copy_available():
    with pytest.raises(BookFullyAvailableError):
        ReservationPolicy.create_reservation(
            member_id=1, book_id=1, available_copies_count=1, existing_reservations=[]
        )


def test_can_reserve_when_no_copies_available():
    reservation = ReservationPolicy.create_reservation(
        member_id=1, book_id=1, available_copies_count=0, existing_reservations=[]
    )
    assert reservation.member_id == 1
    assert reservation.book_id == 1
    assert reservation.is_pending()


def test_cannot_duplicate_pending_reservation():
    existing = [
        Reservation(id=1, member_id=1, book_id=1, reservation_date=datetime.utcnow())
    ]
    with pytest.raises(DuplicateReservationError):
        ReservationPolicy.create_reservation(
            member_id=1, book_id=1, available_copies_count=0, existing_reservations=existing
        )


def test_next_to_fulfill_picks_oldest_pending():
    older = Reservation(
        id=1, member_id=1, book_id=1, reservation_date=datetime.utcnow() - timedelta(days=2)
    )
    newer = Reservation(
        id=2, member_id=2, book_id=1, reservation_date=datetime.utcnow() - timedelta(days=1)
    )

    next_reservation = ReservationPolicy.next_to_fulfill([newer, older])

    assert next_reservation is older


def test_next_to_fulfill_ignores_cancelled():
    from app.domain.enums import ReservationStatus

    cancelled = Reservation(
        id=1,
        member_id=1,
        book_id=1,
        reservation_date=datetime.utcnow() - timedelta(days=5),
        status=ReservationStatus.CANCELLED,
    )
    pending = Reservation(
        id=2, member_id=2, book_id=1, reservation_date=datetime.utcnow() - timedelta(days=1)
    )

    assert ReservationPolicy.next_to_fulfill([cancelled, pending]) is pending


def test_next_to_fulfill_returns_none_when_empty():
    assert ReservationPolicy.next_to_fulfill([]) is None

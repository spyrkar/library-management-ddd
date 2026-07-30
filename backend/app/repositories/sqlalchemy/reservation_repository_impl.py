from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities.reservation import Reservation
from app.repositories.interfaces.reservation_repository import ReservationRepository
from app.repositories.sqlalchemy.mappers import reservation_to_domain, reservation_to_model
from app.repositories.sqlalchemy.models import ReservationModel


class SqlAlchemyReservationRepository(ReservationRepository):
    def __init__(self, db: Session):
        self.db = db

    def add(self, reservation: Reservation) -> Reservation:
        model = reservation_to_model(reservation)
        self.db.add(model)
        self.db.flush()
        return reservation_to_domain(model)

    def get_by_id(self, reservation_id: int) -> Optional[Reservation]:
        model = self.db.get(ReservationModel, reservation_id)
        return reservation_to_domain(model) if model else None

    def list_for_book(self, book_id: int) -> List[Reservation]:
        models = self.db.scalars(select(ReservationModel).where(ReservationModel.book_id == book_id)).all()
        return [reservation_to_domain(m) for m in models]

    def list_for_member(self, member_id: int) -> List[Reservation]:
        models = self.db.scalars(
            select(ReservationModel).where(ReservationModel.member_id == member_id)
        ).all()
        return [reservation_to_domain(m) for m in models]

    def update(self, reservation: Reservation) -> Reservation:
        model = self.db.get(ReservationModel, reservation.id)
        reservation_to_model(reservation, model)
        self.db.flush()
        return reservation_to_domain(model)

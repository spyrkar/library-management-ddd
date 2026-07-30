from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.reservation import Reservation


class ReservationRepository(ABC):
    @abstractmethod
    def add(self, reservation: Reservation) -> Reservation: ...

    @abstractmethod
    def get_by_id(self, reservation_id: int) -> Optional[Reservation]: ...

    @abstractmethod
    def list_for_book(self, book_id: int) -> List[Reservation]: ...

    @abstractmethod
    def list_for_member(self, member_id: int) -> List[Reservation]: ...

    @abstractmethod
    def update(self, reservation: Reservation) -> Reservation: ...

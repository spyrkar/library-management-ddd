from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.member import Member


class MemberRepository(ABC):
    @abstractmethod
    def add(self, member: Member) -> Member: ...

    @abstractmethod
    def get_by_id(self, member_id: int) -> Optional[Member]: ...

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[Member]: ...

    @abstractmethod
    def list_all(self) -> List[Member]: ...

    @abstractmethod
    def update(self, member: Member) -> Member: ...

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from app.domain.enums import MemberRole, MemberStatus
from app.domain.exceptions import MemberSuspendedError
from app.domain.value_objects.email import Email


@dataclass
class Member:
    """Aggregate root: a library patron or librarian (admin) account."""

    name: str
    email: Email
    password_hash: str
    role: MemberRole = MemberRole.MEMBER
    status: MemberStatus = MemberStatus.ACTIVE
    membership_date: Optional[datetime] = None
    id: Optional[int] = None

    def ensure_can_borrow(self) -> None:
        if self.status is MemberStatus.SUSPENDED:
            raise MemberSuspendedError(f"Member {self.id} is suspended and cannot borrow books")

    def is_admin(self) -> bool:
        return self.role is MemberRole.ADMIN

    def suspend(self) -> None:
        self.status = MemberStatus.SUSPENDED

    def activate(self) -> None:
        self.status = MemberStatus.ACTIVE

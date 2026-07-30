from typing import List

from sqlalchemy.orm import Session

from app.domain.entities.member import Member
from app.domain.enums import MemberStatus
from app.repositories.sqlalchemy.member_repository_impl import SqlAlchemyMemberRepository
from app.services.exceptions import NotFoundError


class MemberService:
    def __init__(self, db: Session):
        self.db = db
        self.members = SqlAlchemyMemberRepository(db)

    def list_members(self) -> List[Member]:
        return self.members.list_all()

    def get_member(self, member_id: int) -> Member:
        member = self.members.get_by_id(member_id)
        if not member:
            raise NotFoundError(f"Member {member_id} not found")
        return member

    def set_status(self, member_id: int, status: MemberStatus) -> Member:
        member = self.get_member(member_id)
        member.status = status
        try:
            updated = self.members.update(member)
            self.db.commit()
            return updated
        except Exception:
            self.db.rollback()
            raise

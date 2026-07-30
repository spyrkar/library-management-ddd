from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.entities.member import Member
from app.repositories.interfaces.member_repository import MemberRepository
from app.repositories.sqlalchemy.mappers import member_to_domain, member_to_model
from app.repositories.sqlalchemy.models import MemberModel


class SqlAlchemyMemberRepository(MemberRepository):
    def __init__(self, db: Session):
        self.db = db

    def add(self, member: Member) -> Member:
        model = member_to_model(member)
        self.db.add(model)
        self.db.flush()
        return member_to_domain(model)

    def get_by_id(self, member_id: int) -> Optional[Member]:
        model = self.db.get(MemberModel, member_id)
        return member_to_domain(model) if model else None

    def get_by_email(self, email: str) -> Optional[Member]:
        model = self.db.scalar(select(MemberModel).where(MemberModel.email == email.lower()))
        return member_to_domain(model) if model else None

    def list_all(self) -> List[Member]:
        models = self.db.scalars(select(MemberModel)).all()
        return [member_to_domain(m) for m in models]

    def update(self, member: Member) -> Member:
        model = self.db.get(MemberModel, member.id)
        member_to_model(member, model)
        self.db.flush()
        return member_to_domain(model)

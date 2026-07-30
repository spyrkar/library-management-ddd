from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.domain.entities.member import Member
from app.domain.enums import MemberRole
from app.domain.value_objects.email import Email
from app.repositories.sqlalchemy.member_repository_impl import SqlAlchemyMemberRepository
from app.services.exceptions import EmailAlreadyRegisteredError, InvalidCredentialsError


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.members = SqlAlchemyMemberRepository(db)

    def register(self, name: str, email: str, password: str) -> tuple[Member, str]:
        if self.members.get_by_email(email):
            raise EmailAlreadyRegisteredError(f"Email '{email}' is already registered")

        member = Member(
            name=name,
            email=Email(email),
            password_hash=hash_password(password),
            role=MemberRole.MEMBER,
        )
        try:
            created = self.members.add(member)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        token = create_access_token(subject=str(created.id), role=created.role.value)
        return created, token

    def login(self, email: str, password: str) -> tuple[Member, str]:
        member = self.members.get_by_email(email)
        if not member or not verify_password(password, member.password_hash):
            raise InvalidCredentialsError("Invalid email or password")

        token = create_access_token(subject=str(member.id), role=member.role.value)
        return member, token

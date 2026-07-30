from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.domain.entities.member import Member
from app.domain.enums import MemberRole
from app.repositories.sqlalchemy.member_repository_impl import SqlAlchemyMemberRepository

# Plain bearer-token auth (not a real OAuth2 flow): our login endpoint takes JSON
# {email, password}, not the OAuth2 password-grant form fields, so HTTPBearer is used
# instead of OAuth2PasswordBearer — it gives Swagger's "Authorize" dialog a single
# "paste your token" field rather than a (non-functional, for us) username/password form.
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_member(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Member:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not credentials:
        raise credentials_exception

    try:
        payload = decode_access_token(credentials.credentials)
        member_id = int(payload["sub"])
    except (ValueError, KeyError, TypeError):
        raise credentials_exception

    member = SqlAlchemyMemberRepository(db).get_by_id(member_id)
    if not member:
        raise credentials_exception
    return member


def require_admin(member: Member = Depends(get_current_member)) -> Member:
    if member.role is not MemberRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin privileges required",
        )
    return member

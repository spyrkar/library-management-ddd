from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_member, require_admin
from app.core.database import get_db
from app.domain.entities.member import Member
from app.domain.enums import MemberStatus
from app.schemas.member_schemas import MemberListResponse, UpdateMemberStatusRequest
from app.services.exceptions import NotFoundError
from app.services.member_service import MemberService

router = APIRouter(prefix="/api/v1/members", tags=["members"])


@router.get("/me", response_model=MemberListResponse)
def get_my_profile(current: Member = Depends(get_current_member)) -> MemberListResponse:
    return MemberListResponse.from_domain(current)


@router.get("", response_model=List[MemberListResponse])
def list_members(
    db: Session = Depends(get_db), _admin: Member = Depends(require_admin)
) -> List[MemberListResponse]:
    service = MemberService(db)
    return [MemberListResponse.from_domain(m) for m in service.list_members()]


@router.put("/{member_id}/status", response_model=MemberListResponse)
def update_member_status(
    member_id: int,
    payload: UpdateMemberStatusRequest,
    db: Session = Depends(get_db),
    _admin: Member = Depends(require_admin),
) -> MemberListResponse:
    service = MemberService(db)
    try:
        updated = service.set_status(member_id, MemberStatus(payload.status))
        return MemberListResponse.from_domain(updated)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))

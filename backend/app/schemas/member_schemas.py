from datetime import datetime

from pydantic import BaseModel, Field


class MemberListResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    status: str
    membership_date: datetime

    @classmethod
    def from_domain(cls, member) -> "MemberListResponse":
        return cls(
            id=member.id,
            name=member.name,
            email=str(member.email),
            role=member.role.value,
            status=member.status.value,
            membership_date=member.membership_date,
        )


class UpdateMemberStatusRequest(BaseModel):
    status: str = Field(pattern="^(ACTIVE|SUSPENDED)$")

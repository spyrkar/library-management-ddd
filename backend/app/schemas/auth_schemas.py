from datetime import datetime

from pydantic import BaseModel, Field

# Email format/deliverability rules are owned by the domain Email value object
# (app.domain.value_objects.email), not by pydantic's EmailStr, which rejects
# reserved/special-use TLDs like .local that this project's demo accounts use.


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    member: "MemberResponse"


class MemberResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    status: str
    membership_date: datetime

    @classmethod
    def from_domain(cls, member) -> "MemberResponse":
        return cls(
            id=member.id,
            name=member.name,
            email=str(member.email),
            role=member.role.value,
            status=member.status.value,
            membership_date=member.membership_date,
        )


TokenResponse.model_rebuild()

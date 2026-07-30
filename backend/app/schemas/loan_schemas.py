from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class BorrowRequest(BaseModel):
    book_id: int


class LoanResponse(BaseModel):
    id: int
    member_id: int
    book_copy_id: int
    loan_date: datetime
    due_date: datetime
    return_date: Optional[datetime] = None
    status: str
    fine: float

    @classmethod
    def from_domain(cls, loan) -> "LoanResponse":
        return cls(
            id=loan.id,
            member_id=loan.member_id,
            book_copy_id=loan.book_copy_id,
            loan_date=loan.loan_date,
            due_date=loan.due_date,
            return_date=loan.return_date,
            status=loan.status.value,
            fine=loan.calculate_fine(),
        )

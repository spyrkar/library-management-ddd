from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_member, require_admin
from app.core.database import get_db
from app.domain.entities.member import Member
from app.domain.enums import MemberRole
from app.domain.exceptions import DomainError
from app.schemas.loan_schemas import BorrowRequest, LoanResponse
from app.services.exceptions import NoAvailableCopyError, NotFoundError
from app.services.loan_service import LoanService

router = APIRouter(prefix="/api/v1/loans", tags=["loans"])


@router.post("", response_model=LoanResponse, status_code=status.HTTP_201_CREATED)
def borrow_book(
    payload: BorrowRequest,
    db: Session = Depends(get_db),
    current: Member = Depends(get_current_member),
) -> LoanResponse:
    service = LoanService(db)
    try:
        loan = service.borrow_book(current.id, payload.book_id)
        return LoanResponse.from_domain(loan)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except NoAvailableCopyError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    except DomainError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.post("/{loan_id}/return", response_model=LoanResponse)
def return_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    current: Member = Depends(get_current_member),
) -> LoanResponse:
    service = LoanService(db)
    loan = service.loans.get_by_id(loan_id)
    if not loan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Loan {loan_id} not found")
    if current.role is not MemberRole.ADMIN and loan.member_id != current.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not your loan")

    try:
        returned = service.return_loan(loan_id)
        return LoanResponse.from_domain(returned)
    except DomainError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.get("/me", response_model=List[LoanResponse])
def list_my_loans(
    db: Session = Depends(get_db), current: Member = Depends(get_current_member)
) -> List[LoanResponse]:
    service = LoanService(db)
    return [LoanResponse.from_domain(l) for l in service.list_my_loans(current.id)]


@router.get("", response_model=List[LoanResponse])
def list_all_loans(
    db: Session = Depends(get_db), _admin: Member = Depends(require_admin)
) -> List[LoanResponse]:
    service = LoanService(db)
    return [LoanResponse.from_domain(l) for l in service.list_all_loans()]

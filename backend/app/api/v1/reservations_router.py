from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_member
from app.core.database import get_db
from app.domain.entities.member import Member
from app.domain.exceptions import DomainError
from app.schemas.reservation_schemas import ReservationResponse, ReserveRequest
from app.services.exceptions import ApplicationError, NotFoundError
from app.services.reservation_service import ReservationService

router = APIRouter(prefix="/api/v1/reservations", tags=["reservations"])


@router.post("", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
def reserve_book(
    payload: ReserveRequest,
    db: Session = Depends(get_db),
    current: Member = Depends(get_current_member),
) -> ReservationResponse:
    service = ReservationService(db)
    try:
        reservation = service.reserve_book(current.id, payload.book_id)
        return ReservationResponse.from_domain(reservation)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except DomainError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.delete("/{reservation_id}", response_model=ReservationResponse)
def cancel_reservation(
    reservation_id: int,
    db: Session = Depends(get_db),
    current: Member = Depends(get_current_member),
) -> ReservationResponse:
    service = ReservationService(db)
    try:
        reservation = service.cancel_reservation(reservation_id, current.id)
        return ReservationResponse.from_domain(reservation)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except ApplicationError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))


@router.get("/me", response_model=List[ReservationResponse])
def list_my_reservations(
    db: Session = Depends(get_db), current: Member = Depends(get_current_member)
) -> List[ReservationResponse]:
    service = ReservationService(db)
    return [ReservationResponse.from_domain(r) for r in service.list_my_reservations(current.id)]

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.core.database import get_db
from app.domain.entities.member import Member
from app.domain.exceptions import DomainError
from app.schemas.book_schemas import BookCreateRequest, BookResponse, BookUpdateRequest
from app.services.book_service import BookService
from app.services.exceptions import ApplicationError, NotFoundError

router = APIRouter(prefix="/api/v1/books", tags=["books"])


@router.get("", response_model=List[BookResponse])
def list_books(
    title: Optional[str] = None,
    author_id: Optional[int] = None,
    category_id: Optional[int] = None,
    db: Session = Depends(get_db),
) -> List[BookResponse]:
    service = BookService(db)
    return [BookResponse(**b) for b in service.list_books(title, author_id, category_id)]


@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)) -> BookResponse:
    service = BookService(db)
    try:
        return BookResponse(**service.get_book(book_id))
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(
    payload: BookCreateRequest,
    db: Session = Depends(get_db),
    _admin: Member = Depends(require_admin),
) -> BookResponse:
    service = BookService(db)
    try:
        return BookResponse(**service.create_book(**payload.model_dump()))
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except DomainError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.put("/{book_id}", response_model=BookResponse)
def update_book(
    book_id: int,
    payload: BookUpdateRequest,
    db: Session = Depends(get_db),
    _admin: Member = Depends(require_admin),
) -> BookResponse:
    service = BookService(db)
    try:
        return BookResponse(
            **service.update_book(book_id, **payload.model_dump(exclude_unset=True))
        )
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except (ApplicationError, DomainError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    _admin: Member = Depends(require_admin),
) -> None:
    service = BookService(db)
    try:
        service.delete_book(book_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    except ApplicationError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))

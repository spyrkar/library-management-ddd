from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.core.database import get_db
from app.domain.entities.member import Member
from app.schemas.book_schemas import (
    AuthorCreateRequest,
    AuthorResponse,
    CategoryCreateRequest,
    CategoryResponse,
)
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/api/v1", tags=["catalog"])


@router.get("/authors", response_model=List[AuthorResponse])
def list_authors(db: Session = Depends(get_db)) -> List[AuthorResponse]:
    service = CatalogService(db)
    return [AuthorResponse.from_domain(a) for a in service.list_authors()]


@router.post("/authors", response_model=AuthorResponse, status_code=201)
def create_author(
    payload: AuthorCreateRequest,
    db: Session = Depends(get_db),
    _admin: Member = Depends(require_admin),
) -> AuthorResponse:
    service = CatalogService(db)
    return AuthorResponse.from_domain(service.create_author(payload.name, payload.bio))


@router.get("/categories", response_model=List[CategoryResponse])
def list_categories(db: Session = Depends(get_db)) -> List[CategoryResponse]:
    service = CatalogService(db)
    return [CategoryResponse.from_domain(c) for c in service.list_categories()]


@router.post("/categories", response_model=CategoryResponse, status_code=201)
def create_category(
    payload: CategoryCreateRequest,
    db: Session = Depends(get_db),
    _admin: Member = Depends(require_admin),
) -> CategoryResponse:
    service = CatalogService(db)
    return CategoryResponse.from_domain(service.create_category(payload.name))

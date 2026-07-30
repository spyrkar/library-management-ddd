from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import auth_router, books_router, catalog_router, loans_router, members_router, reservations_router
from app.core.config import get_settings
from app.domain.exceptions import DomainError
from app.services.exceptions import ApplicationError

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Library Management System REST API — DDD domain model, layered architecture.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(DomainError)
def handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(ApplicationError)
def handle_application_error(request: Request, exc: ApplicationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


app.include_router(auth_router.router)
app.include_router(books_router.router)
app.include_router(catalog_router.router)
app.include_router(members_router.router)
app.include_router(loans_router.router)
app.include_router(reservations_router.router)


@app.get("/", tags=["health"])
def health_check() -> dict:
    return {"status": "ok", "service": settings.app_name}

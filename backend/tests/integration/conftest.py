import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def _fresh_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def admin_token(client: TestClient) -> str:
    """Register a member then promote to admin directly in the DB (no public admin signup endpoint)."""
    from app.repositories.sqlalchemy.member_repository_impl import SqlAlchemyMemberRepository
    from app.domain.enums import MemberRole

    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Admin User", "email": "admin@test.local", "password": "AdminPass123"},
    )
    member_id = resp.json()["member"]["id"]

    db = TestingSessionLocal()
    try:
        repo = SqlAlchemyMemberRepository(db)
        member = repo.get_by_id(member_id)
        member.role = MemberRole.ADMIN
        repo.update(member)
        db.commit()
    finally:
        db.close()

    login = client.post(
        "/api/v1/auth/login", json={"email": "admin@test.local", "password": "AdminPass123"}
    )
    return login.json()["access_token"]


@pytest.fixture
def member_token(client: TestClient) -> str:
    resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Regular Member", "email": "member@test.local", "password": "MemberPass123"},
    )
    return resp.json()["access_token"]

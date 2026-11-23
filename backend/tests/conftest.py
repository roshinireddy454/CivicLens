import io
import os
import uuid

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config.database import get_db
from app.config.settings import get_settings
from app.main import app
from app.models.base import Base
from app.models.department import Department
from app.models.user import User, UserRole
from app.utils.security import create_access_token, hash_password


def _resolve_test_database_url() -> str:
    explicit = os.getenv("TEST_DATABASE_URL")
    if explicit:
        return explicit
    base, _, _ = get_settings().database_url.rpartition("/")
    return f"{base}/civiclens_test"


TEST_DATABASE_URL = _resolve_test_database_url()
engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def _setup_test_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def _clean_database_after_test():
    yield
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())


@pytest.fixture(autouse=True)
def _patch_external_services(monkeypatch, tmp_path):
    """Tests must never hit real Gemini/Cloudinary, or write into the real dev
    uploads folder — patch the exact names each module imported (not the defining
    module) so the fakes actually take effect."""
    from app.ai.base import AIAnalysisResult
    from app.services import ai_triage_service as ai_triage_module
    from app.services import issue_service as issue_service_module
    from app.services import storage_service as storage_module

    class FakeAIService:
        def analyze_image(self, image_bytes, description):
            return AIAnalysisResult(category="POTHOLE", severity="HIGH", confidence=0.95, summary="Test summary.")

    monkeypatch.setattr(ai_triage_module, "get_ai_service", lambda: FakeAIService())
    monkeypatch.setattr(storage_module, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(
        issue_service_module,
        "get_storage_service",
        lambda: storage_module.LocalStorageService(base_url="http://testserver"),
    )


@pytest.fixture()
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client():
    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def make_user(db_session):
    def _make_user(
        role: UserRole = UserRole.CITIZEN,
        department_id: uuid.UUID | None = None,
        email: str | None = None,
    ) -> User:
        user = User(
            name="Test User",
            email=email or f"user-{uuid.uuid4().hex[:8]}@example.com",
            password_hash=hash_password("TestPass123"),
            role=role,
            department_id=department_id,
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user

    return _make_user


@pytest.fixture()
def make_department(db_session):
    def _make_department(name: str = "Roads & Infrastructure") -> Department:
        department = Department(
            name=name, description="Test department", category="TEST", contact_email="test@civiclens.gov"
        )
        db_session.add(department)
        db_session.commit()
        db_session.refresh(department)
        return department

    return _make_department


@pytest.fixture()
def auth_headers():
    def _auth_headers(user: User) -> dict:
        token = create_access_token(subject=user.id, role=user.role.value)
        return {"Authorization": f"Bearer {token}"}

    return _auth_headers


def make_test_image_bytes(seed: int = 0) -> bytes:
    """Creates a two-tone (left/right split) test image whose brightness pattern
    depends on `seed`'s parity. Average-hash compares each pixel to the image's own
    average, so a plain solid-color image always collapses to the same trivial hash
    and a constant-offset gradient is shift-invariant — neither can distinguish
    "same photo" from "different photo" in tests. An exact left/right inversion
    guarantees the two variants hash as far apart as possible instead."""
    image = Image.new("L", (64, 64))
    pixels = image.load()
    bright_on_left = seed % 2 == 0
    for x in range(64):
        for y in range(64):
            is_bright = (x < 32) == bright_on_left
            pixels[x, y] = 220 if is_bright else 30
    buffer = io.BytesIO()
    image.convert("RGB").save(buffer, format="JPEG")
    return buffer.getvalue()

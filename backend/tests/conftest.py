import os

os.environ["ENVIRONMENT"] = "test"

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.main import app
from app.api.deps import get_db
from app.config import get_settings

settings = get_settings()

# Uses the same Postgres instance as dev (pgvector extension required); tests
# run inside the backend container/CI service where TEST_DATABASE_URL points
# at a disposable database. Only the trailing database name is swapped -
# str.replace() would also corrupt the username since it appears earlier
# in the URL too.
_base_url, _, _db_name = settings.database_url.rpartition("/")
TEST_DATABASE_URL = f"{_base_url}/{_db_name}_test"


@pytest.fixture(scope="session")
def engine():
    eng = create_engine(TEST_DATABASE_URL)
    with eng.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)


@pytest.fixture()
def db_session(engine):
    connection = engine.connect()
    transaction = connection.begin()
    SessionLocal = sessionmaker(bind=connection)
    session = SessionLocal()
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db_session):
    from fastapi.testclient import TestClient

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


class FakeLLMClient:
    """Test double for LLMClient - returns pre-canned structured responses
    instead of ever calling the real OpenAI API."""

    def __init__(self, canned: dict[str, object] | None = None):
        self.canned = canned or {}
        self.calls: list[str] = []

    def complete_structured(self, *, system, user, response_model):
        self.calls.append(response_model.__name__)
        key = response_model.__name__
        if key not in self.canned:
            raise RuntimeError(f"FakeLLMClient has no canned response for {key}")
        return self.canned[key], 5


@pytest.fixture()
def fake_llm():
    return FakeLLMClient()

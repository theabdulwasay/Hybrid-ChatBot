"""
Shared test fixtures.

Sets DATABASE_URL to a temporary SQLite file *before* any `app` module
is imported, so tests never touch the real data/lumina.db.
"""
import os
import tempfile

_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp_db.name}"
os.environ["ENV"] = "test"
os.environ["REQUIRE_API_KEY"] = "false"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.database import Base, engine, SessionLocal, init_db  # noqa: E402
from app.engine_manager import refresh_index  # noqa: E402
from app.seed import seed_knowledge_base  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _setup_database():
    init_db()
    db = SessionLocal()
    try:
        seed_knowledge_base(db)
        refresh_index(db)
    finally:
        db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client():
    from app.main import app
    with TestClient(app) as c:
        yield c

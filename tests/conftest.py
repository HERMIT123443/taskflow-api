import tempfile
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture(scope="function", autouse=True)
def setup_test_database():
    from db import get_db
    from main import app
    from models import Base

    with tempfile.TemporaryDirectory() as temp_dir:
        database_path = Path(temp_dir) / "test.db"

        test_engine = create_engine(
            f"sqlite:///{database_path}",
            connect_args={"check_same_thread": False},
        )

        TestSessionLocal = sessionmaker(
            bind=test_engine,
            autoflush=False,
            autocommit=False,
        )

        Base.metadata.create_all(bind=test_engine)

        def override_get_db():
            db = TestSessionLocal()
            try:
                yield db
            finally:
                db.close()

        previous_overrides = app.dependency_overrides.copy()
        app.dependency_overrides[get_db] = override_get_db

        try:
            yield
        finally:
            app.dependency_overrides.clear()
            app.dependency_overrides.update(previous_overrides)

            Base.metadata.drop_all(bind=test_engine)
            test_engine.dispose()

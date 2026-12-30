import os
import tempfile

import pytest


fd, database_path = tempfile.mkstemp(suffix=".db")
os.close(fd)

previous_database_url = os.environ.get("DATABASE_URL")
os.environ["DATABASE_URL"] = f"sqlite:///{database_path}"


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    from db import engine
    from models import Base

    Base.metadata.create_all(bind=engine)

    try:
        yield
    finally:
        Base.metadata.drop_all(bind=engine)
        engine.dispose()

        if os.path.exists(database_path):
            os.remove(database_path)

        if previous_database_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = previous_database_url

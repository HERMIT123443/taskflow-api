import os
import tempfile

import pytest


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    fd, database_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    os.environ["TASKFLOW_DATABASE"] = database_path

    try:
        from database import init_database

        init_database()
        yield
    finally:
        if os.path.exists(database_path):
            os.remove(database_path)

        os.environ.pop("TASKFLOW_DATABASE", None)

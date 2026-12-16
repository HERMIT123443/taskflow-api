
import pytest

from database import init_database


@pytest.fixture(autouse=True)
def setup_test_database(tmp_path, monkeypatch):
    test_database = tmp_path / "test_tasks.db"

    monkeypatch.setenv(
        "TASKFLOW_DATABASE",
        str(test_database)
    )

    init_database()

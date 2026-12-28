import pytest

from database.seed import seed_database


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    """Every test gets its own empty, seeded database."""
    monkeypatch.setenv("ENTERPRISE_DB", str(tmp_path / "test.db"))
    seed_database()

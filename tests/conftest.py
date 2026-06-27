from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture()
def client(tmp_path: Path) -> TestClient:
    database_path = tmp_path / "subledger-test.db"
    app = create_app(database_url=f"sqlite:///{database_path.as_posix()}")
    with TestClient(app) as test_client:
        yield test_client

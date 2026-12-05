import pytest
from fastapi import HTTPException

from app.config import Settings
from app.database import SessionLocal
from app.main import require_user, settings


def test_production_settings_reject_demo_configuration():
    production = Settings(environment="production")

    with pytest.raises(ValueError, match="production"):
        production.validate_runtime_security()


def test_production_require_user_rejects_missing_bearer(monkeypatch):
    monkeypatch.setattr(settings, "environment", "production")

    with SessionLocal() as db:
        with pytest.raises(HTTPException) as error:
            require_user(None, None, db)

    assert error.value.status_code == 401

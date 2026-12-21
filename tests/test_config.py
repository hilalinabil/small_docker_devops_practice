"""Configuration tests: defaults, environment overrides, and `.env` loading."""

import pytest

from app.config import Settings


def test_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("APP_NAME", "APP_ENV", "APP_PORT", "LOG_LEVEL"):
        monkeypatch.delenv(name, raising=False)

    settings = Settings(_env_file=None)

    assert settings.app_name == "Task Manager API"
    assert settings.app_env == "development"
    assert settings.app_port == 8000
    assert settings.log_level == "info"


def test_environment_variables_override_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("APP_PORT", "9090")

    settings = Settings(_env_file=None)

    assert settings.app_env == "production"
    assert settings.app_port == 9090


def test_dotenv_file_is_loaded(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("APP_ENV=staging\nAPP_PORT=8080\n", encoding="utf-8")
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("APP_PORT", raising=False)

    settings = Settings(_env_file=env_file)

    assert settings.app_env == "staging"
    assert settings.app_port == 8080

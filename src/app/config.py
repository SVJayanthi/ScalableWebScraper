from __future__ import annotations

from typing import Literal

from pydantic import AnyHttpUrl, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Core URLs and credentials
    LOGIN_PAGE_URL: AnyHttpUrl
    BASE_URL: AnyHttpUrl
    TARGET_URL: AnyHttpUrl
    USERNAME: str
    PASSWORD: SecretStr
    EMAIL_CODE: str
    SAVE_DIR: str = "output/"

    # Optional selector overrides (CSS)
    USERNAME_SELECTOR: str = "input[name='username']"
    PASSWORD_SELECTOR: str = "input[name='password']"
    LOGIN_SUBMIT_SELECTOR: str = "button[type='submit'], input[type='submit']"
    ALERT_LINK_SELECTOR: str = "div.alert.alert-danger a"
    EMAIL_CODE_SELECTOR: str = "input[name='email_code']"
    EMAIL_SUBMIT_SELECTOR: str = "button[type='submit'], input[type='submit']"

    # Logging configuration
    LOG_JSON: bool = False
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # Browser configuration
    HEADLESS: bool = True
    TIMEOUT_MS: int = 30000

    # Stealth / anti-bot configuration
    STEALTH_ENABLED: bool = True
    USER_AGENT: str | None = None


def get_settings() -> Settings:
    return Settings()

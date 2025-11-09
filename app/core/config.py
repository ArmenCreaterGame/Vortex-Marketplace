from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, List, Optional

try:
    from pydantic import BaseModel, Field
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ModuleNotFoundError:  # pragma: no cover
    from dataclasses import dataclass, field as dataclass_field

    class BaseModel:  # type: ignore
        def __init__(self, **data):
            for key, value in data.items():
                setattr(self, key, value)

    class BaseSettings(BaseModel):  # type: ignore
        model_config = {}

    def Field(default=None, **kwargs):
        return default

    SettingsConfigDict = dict  # type: ignore

    @dataclass
    class _FeatureFlags:
        steam_enabled: bool = True
        epic_enabled: bool = False
        battle_net_enabled: bool = False
        riot_enabled: bool = False
        crypto_payments_enabled: bool = False


class FeatureFlags(BaseModel):
    steam_enabled: bool = True
    epic_enabled: bool = False
    battle_net_enabled: bool = False
    riot_enabled: bool = False
    crypto_payments_enabled: bool = False

    def __init__(self, **data):
        defaults = {
            "steam_enabled": True,
            "epic_enabled": False,
            "battle_net_enabled": False,
            "riot_enabled": False,
            "crypto_payments_enabled": False,
        }
        defaults.update(data)
        super().__init__(**defaults)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", ".env.local"), env_nested_delimiter="__")

    app_name: str = "VORTEX Marketplace"
    environment: str = Field(default="development", validation_alias="ENVIRONMENT")

    def __init__(self, **data):
        defaults = {
            "app_name": "VORTEX Marketplace",
            "environment": "development",
            "api_host": "0.0.0.0",
            "api_port": 8000,
            "bot_webhook_url": "https://example.com/bot/webhook",
            "postgres_dsn": "postgresql+asyncpg://vortex:vortex@db:5432/vortex",
            "redis_dsn": "redis://redis:6379/0",
            "jwt_secret": "change-me",
            "jwt_algorithm": "HS256",
            "access_token_ttl_minutes": 15,
            "refresh_token_ttl_days": 7,
            "sentry_dsn": None,
            "prometheus_multiproc_dir": None,
            "telegram_bot_token": "test-token",
            "telegram_admin_ids": [],
            "celery_broker_url": "redis://redis:6379/1",
            "celery_result_backend": "redis://redis:6379/2",
            "feature_flags": FeatureFlags(),
            "rate_limit_per_minute": 30,
            "escrow_dispute_sla_hours": 24,
            "escrow_auto_complete_hours": 72,
        }
        defaults.update(data)
        super().__init__(**defaults)
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    bot_webhook_url: str = Field(default="https://example.com/bot/webhook")

    postgres_dsn: str = Field(
        default="postgresql+asyncpg://vortex:vortex@db:5432/vortex",
        validation_alias="POSTGRES_DSN",
    )
    redis_dsn: str = Field(default="redis://redis:6379/0")

    jwt_secret: str = Field(default="change-me", min_length=16)
    jwt_algorithm: str = "HS256"
    access_token_ttl_minutes: int = 15
    refresh_token_ttl_days: int = 7

    sentry_dsn: Optional[str] = None
    prometheus_multiproc_dir: Optional[str] = None

    telegram_bot_token: str = "test-token"
    telegram_admin_ids: List[int] = Field(default_factory=list)

    celery_broker_url: str = Field(default="redis://redis:6379/1")
    celery_result_backend: str = Field(default="redis://redis:6379/2")

    feature_flags: FeatureFlags = Field(default_factory=FeatureFlags)

    rate_limit_per_minute: int = 30
    escrow_dispute_sla_hours: int = 24
    escrow_auto_complete_hours: int = 72

    @property
    def fastapi_kwargs(self) -> Dict[str, Any]:
        return {
            "title": self.app_name,
            "version": "0.1.0",
            "docs_url": "/docs",
            "openapi_url": "/openapi.json",
        }


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

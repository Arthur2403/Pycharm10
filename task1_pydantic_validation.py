from __future__ import annotations

from enum import Enum
import re

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    SecretStr,
    ValidationError,
    field_validator,
    model_validator,
)
from pydantic.networks import IPvAnyAddress


class Environment(str, Enum):
    development = "development"
    staging = "staging"
    production = "production"


class Credentials(BaseModel):
    username: str = Field(min_length=3)
    password: SecretStr


class DatabaseConfig(BaseModel):
    host: IPvAnyAddress
    port: int = Field(ge=1024, le=65535)
    database_name: str = Field(min_length=3, pattern=r"^[A-Za-z0-9_]+$")
    credentials: Credentials


class RedisConfig(BaseModel):
    connection_url: str
    ttl_seconds: int = Field(ge=60, le=86400)

    @field_validator("connection_url")
    @classmethod
    def validate_redis_url(cls, value: str) -> str:
        pattern = r"^rediss?://[A-Za-z0-9.-]+(:\d+)?(/.*)?$"
        if not re.match(pattern, value):
            raise ValueError("connection_url має бути валідним redis:// або rediss:// URL")
        return value


class ServiceConfig(BaseModel):
    service_name: str = Field(min_length=3, max_length=50)
    environment: Environment
    debug_mode: bool = False
    database: DatabaseConfig
    redis: RedisConfig
    admin_emails: list[EmailStr] = Field(min_length=1, max_length=5)
    secret_key: SecretStr = Field(min_length=32)

    @model_validator(mode="after")
    def disable_debug_in_production(self) -> ServiceConfig:
        if self.environment == Environment.production and self.debug_mode:
            self.debug_mode = False
        return self


def run_scenario(title: str, payload: dict) -> None:
    print(f"=== {title} ===")
    try:
        config = ServiceConfig(**payload)
        print("✓ Конфігурація валідна:")
        print(f"  Service: {config.service_name}")
        print(f"  Environment: {config.environment.value}")
        print(f"  Debug Mode: {config.debug_mode}")
        print(f"  Database Host: {config.database.host}:{config.database.port}")
        print(f"  Redis URL: {config.redis.connection_url}")
        print(f"  Admin Emails: {config.admin_emails}")
        print(f"  Secret Key: {config.secret_key}")
    except ValidationError as exc:
        print("✗ Помилка валідації:")
        print(exc)
    print()


if __name__ == "__main__":
    valid_config = {
        "service_name": "payment-service",
        "environment": "production",
        "debug_mode": False,
        "database": {
            "host": "192.168.1.100",
            "port": 5432,
            "database_name": "payments_db",
            "credentials": {
                "username": "admin",
                "password": "super_secret_password_123",
            },
        },
        "redis": {
            "connection_url": "redis://localhost:6379",
            "ttl_seconds": 3600,
        },
        "admin_emails": ["admin@example.com", "support@example.com"],
        "secret_key": "this_is_a_very_long_secret_key_for_jwt_signing_12345",
    }

    run_scenario("Сценарій 1: Валідний JSON", valid_config)

    invalid_debug = valid_config.copy()
    invalid_debug["debug_mode"] = True
    run_scenario("Сценарій 2: debug_mode=True у production (автовиправлення)", invalid_debug)

    invalid_email_and_key = valid_config.copy()
    invalid_email_and_key["admin_emails"] = ["not-an-email", "valid@example.com"]
    invalid_email_and_key["secret_key"] = "short_secret"
    run_scenario("Сценарій 3: Некоректний email та короткий secret_key", invalid_email_and_key)
"""
Application configuration management using Pydantic Settings.
All settings are loaded from environment variables or .env file.
"""

from typing import List
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import json


class Settings(BaseSettings):
    """Main application settings"""

    # Application Settings
    APP_NAME: str = "PAM System"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str
    API_V1_PREFIX: str = "/api/v1"

    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database Configuration
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # Redis Configuration
    REDIS_URL: str
    REDIS_SESSION_DB: int = 1
    REDIS_CACHE_DB: int = 2

    # JWT Authentication
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # MFA Settings
    MFA_ISSUER_NAME: str = "PAM System"
    MFA_TOTP_PERIOD: int = 30
    MFA_BACKUP_CODES_COUNT: int = 10

    # SSH Proxy Configuration
    SSH_PROXY_HOST: str = "0.0.0.0"
    SSH_PROXY_PORT: int = 2222
    SSH_HOST_KEY_PATH: str = "./ssh_host_key"

    # RDP Proxy Configuration
    RDP_PROXY_HOST: str = "0.0.0.0"
    RDP_PROXY_PORT: int = 3389

    # Session Recording
    RECORDING_STORAGE_PATH: str = "/var/pam/recordings"
    RECORDING_MAX_SIZE_MB: int = 1024
    RECORDING_RETENTION_DAYS: int = 90
    RECORDING_FORMAT: str = "asciicast"

    # Credential Encryption
    CREDENTIAL_ENCRYPTION_KEY: str

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_FILE: str = "/var/log/pam/app.log"

    # CORS Configuration
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    CORS_ALLOW_CREDENTIALS: bool = True

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    MFA_MAX_ATTEMPTS: int = 5
    MFA_LOCKOUT_DURATION_MINUTES: int = 15

    # Security
    PASSWORD_MIN_LENGTH: int = 8
    PASSWORD_REQUIRE_UPPERCASE: bool = True
    PASSWORD_REQUIRE_LOWERCASE: bool = True
    PASSWORD_REQUIRE_DIGITS: bool = True
    PASSWORD_REQUIRE_SPECIAL: bool = True
    MAX_LOGIN_ATTEMPTS: int = 5
    ACCOUNT_LOCKOUT_DURATION_MINUTES: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="allow"
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from JSON string if needed"""
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [v]
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.APP_ENV.lower() == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment"""
        return self.APP_ENV.lower() == "development"

    @property
    def database_echo(self) -> bool:
        """Enable SQLAlchemy query logging in development"""
        return self.DEBUG and self.is_development


# Create global settings instance
settings = Settings()


# Validation checks
def validate_settings():
    """Validate critical settings on application startup"""
    errors = []

    # Check SECRET_KEY
    if settings.SECRET_KEY == "your-secret-key-change-in-production-use-random-64-chars":
        if settings.is_production:
            errors.append("SECRET_KEY must be changed in production!")

    # Check JWT_SECRET_KEY
    if settings.JWT_SECRET_KEY == "your-jwt-secret-key-change-in-production-min-32-chars":
        if settings.is_production:
            errors.append("JWT_SECRET_KEY must be changed in production!")

    # Check encryption key
    if len(settings.CREDENTIAL_ENCRYPTION_KEY) < 32:
        errors.append("CREDENTIAL_ENCRYPTION_KEY must be at least 32 characters!")

    # Check database URL
    if not settings.DATABASE_URL:
        errors.append("DATABASE_URL is required!")

    # Check Redis URL
    if not settings.REDIS_URL:
        errors.append("REDIS_URL is required!")

    if errors:
        raise ValueError(f"Configuration errors:\n" + "\n".join(f"  - {e}" for e in errors))

    return True

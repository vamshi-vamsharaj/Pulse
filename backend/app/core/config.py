"""Application configuration loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly typed application settings, sourced from environment/.env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    # --- Application ---
    APP_NAME: str = "Pulse API"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # --- Database ---
    DATABASE_URL: str

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379/0"

    # --- JWT ---
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080  # 7 days

    # --- CORS ---
    # Stored as a raw comma-separated string, not list[str]: pydantic-settings
    # attempts a JSON decode of any env value bound to a list-typed field
    # *before* validators run, which breaks on a plain "http://a,http://b"
    # string. Parsing is done explicitly via the `cors_origins` property below.
    CORS_ORIGINS: str = "http://localhost:3000"

    # --- Logging ---
    LOG_LEVEL: str = "INFO"

    # --- CoinGecko client ---
    COINGECKO_BASE_URL: str = "https://api.coingecko.com/api/v3"
    COINGECKO_TIMEOUT_CONNECT_SECONDS: float = 2.0
    COINGECKO_TIMEOUT_READ_SECONDS: float = 3.0
    COINGECKO_MAX_RETRIES: int = 3

    # --- Circuit breaker (CoinGecko client) ---
    CIRCUIT_BREAKER_FAILURE_THRESHOLD: int = 5
    CIRCUIT_BREAKER_RESET_SECONDS: int = 60

    # --- Price cache ---
    PRICE_CACHE_TTL_SECONDS: int = 20

    # --- Alerts ---
    ALERT_MAX_ACTIVE_PER_USER: int = 20
    ALERT_EVALUATION_INTERVAL_SECONDS: int = 30

    # --- Pagination ---
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    # --- Rate limiting ---
    RATE_LIMIT_LOGIN_MAX_ATTEMPTS: int = 5
    RATE_LIMIT_LOGIN_WINDOW_SECONDS: int = 60

    @property
    def cors_origins(self) -> list[str]:
        """Parsed, whitespace-trimmed list of allowed CORS origins."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance, constructed exactly once per process."""
    return Settings()
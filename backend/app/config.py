"""Settings. Secrets come from the environment only; paper/demo is the default."""

from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

DEMO_BASE_URL = "https://demo-api.kalshi.co/trade-api/v2"
# Verify against https://docs.kalshi.com/ before enabling production reads.
PROD_BASE_URL = "https://api.elections.kalshi.com/trade-api/v2"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="DROPWATCH_", env_file=None, extra="ignore")

    database_url: SecretStr = SecretStr("sqlite+pysqlite:///:memory:")
    log_level: str = "INFO"

    # Kalshi: demo by default. Production requires an explicit opt-in.
    kalshi_env: str = "demo"  # "demo" | "prod"
    kalshi_allow_prod: bool = False
    kalshi_key_id: SecretStr | None = None
    kalshi_private_key_path: str | None = None
    kalshi_series_ticker: str = "KXBTC15M"

    # Stage 2 has no order placement code. This flag exists so later stages must opt in.
    trading_enabled: bool = False

    @property
    def kalshi_base_url(self) -> str:
        if self.kalshi_env == "prod":
            if not self.kalshi_allow_prod:
                raise ValueError(
                    "Production Kalshi access requires DROPWATCH_KALSHI_ALLOW_PROD=true"
                )
            return PROD_BASE_URL
        if self.kalshi_env != "demo":
            raise ValueError("DROPWATCH_KALSHI_ENV must be 'demo' or 'prod'")
        return DEMO_BASE_URL


@lru_cache
def get_settings() -> Settings:
    return Settings()

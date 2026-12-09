from fastapi import FastAPI

from app.config import get_settings
from app.logging_setup import setup_logging

settings = get_settings()
setup_logging(settings.log_level)

app = FastAPI(title="Dropwatch Kalshi Platform", version="0.1.0")


@app.get("/health")
def health() -> dict[str, object]:
    # Reports mode only; never any credential state beyond a boolean.
    return {
        "status": "ok",
        "kalshi_env": settings.kalshi_env,
        "trading_enabled": settings.trading_enabled,
    }

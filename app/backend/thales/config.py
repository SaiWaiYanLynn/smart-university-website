"""Settings. Read from environment variables or from a .env file in app/backend."""
from datetime import datetime, timedelta
from pathlib import Path
import time

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE / '.env', env_prefix='THALES_', extra='ignore')

    db_path: str = str(BASE / 'thales.db')
    upload_dir: str = str(BASE / 'uploads')
    # The prototype runs on a demo clock so that the dates match the Figma designs.
    # The clock starts at demo_start and moves with real time. Set demo_frozen to stop it.
    demo_start: str = '2026-10-15T09:00:00'
    demo_frozen: bool = False
    openrouter_api_key: str = ''
    openrouter_model: str = 'openai/gpt-oss-20b:free'
    assistant_mode: str = 'auto'  # auto, live or scripted


settings = Settings()
_started = time.monotonic()


def restart_clock() -> None:
    """Starts the demo clock again at demo_start. A demo reset calls it, so the dates stay right after hours of running."""
    global _started
    _started = time.monotonic()


def now() -> datetime:
    """The current time of the demo clock."""
    start = datetime.fromisoformat(settings.demo_start)
    if settings.demo_frozen:
        return start
    return start + timedelta(seconds=time.monotonic() - _started)

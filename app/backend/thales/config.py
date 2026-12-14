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
    demo_start: str = '2026-12-15T09:00:00'
    demo_frozen: bool = False
    openrouter_api_key: str = ''
    openrouter_model: str = 'nvidia/nemotron-3.5-lightning:free'  # passed 5 of 5 tool calling checks on 24 November
    assistant_mode: str = 'auto'  # auto, live or scripted
    model_daily_cap: int = 40  # live model calls for each day. Above it, a scripted answer is used. The free tier allows 50.
    testers: bool = False  # true adds the accounts of the team members who test the website, with the record of Wai Yan Lynn. Keep it false for the presentation.
    allow_reset: bool = True  # a public address sets it to false, so a stranger cannot wipe the sample data
    reset_key: str = ''  # with allow_reset false, a reset still works for a caller that sends this secret in the header X-Reset-Key
    frontend_dir: str = ''  # the built website. A container serves it from the same address as the API.
    # Chatwoot, the gateway of LINE and Telegram. All four stay empty on a laptop, and then the channels are off.
    chatwoot_url: str = ''
    chatwoot_account_id: str = ''
    chatwoot_bot_token: str = ''  # the access token of the agent bot
    chatwoot_webhook_token: str = ''  # a secret in the webhook address, so only Chatwoot can call it
    line_account: str = '@706xhzfs'
    telegram_bot: str = '@thales_test_bot'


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

from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

def _bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}

@dataclass(frozen=True)
class Settings:
    api_key: str = os.getenv("OPENAI_API_KEY", "")
    text_provider: str = os.getenv("TEXT_PROVIDER", "demo").lower()
    image_provider: str = os.getenv("IMAGE_PROVIDER", "demo").lower()
    transcription_provider: str = os.getenv("TRANSCRIPTION_PROVIDER", "demo").lower()
    text_model: str = os.getenv("OPENAI_TEXT_MODEL", "gpt-5-mini")
    image_model: str = os.getenv("OPENAI_IMAGE_MODEL", "gpt-image-2")
    transcription_model: str = os.getenv("OPENAI_TRANSCRIBE_MODEL", "gpt-transcribe")
    image_quality: str = os.getenv("OPENAI_IMAGE_QUALITY", "low")
    host: str = os.getenv("APP_HOST", "0.0.0.0")
    port: int = int(os.getenv("APP_PORT", "8765"))
    session_timeout: int = int(os.getenv("SESSION_TIMEOUT_SECONDS", "90"))
    museum_name: str = os.getenv("MUSEUM_NAME", "Children's Museum of Aroostook County")
    admin_pin: str = os.getenv("ADMIN_PIN", "1979")
    app_mode: str = os.getenv("APP_MODE", "development").lower()
    public_demo_enabled: bool = _bool("PUBLIC_DEMO_ENABLED", True)
    demo_access_code: str = os.getenv("DEMO_ACCESS_CODE", "")
    demo_secret_key: str = os.getenv("DEMO_SECRET_KEY", "")
    demo_cookie_hours: int = int(os.getenv("DEMO_COOKIE_HOURS", "12"))
    rate_limit_seconds: int = int(os.getenv("RATE_LIMIT_SECONDS", "30"))
    daily_generation_limit: int = int(os.getenv("DAILY_GENERATION_LIMIT", "50"))
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "10"))
    public_admin_enabled: bool = _bool("PUBLIC_ADMIN_ENABLED", False)
    trust_proxy_headers: bool = _bool("TRUST_PROXY_HEADERS", False)

    @property
    def public_security_required(self) -> bool:
        return self.app_mode in {"private_demo", "public_demo"}

settings = Settings()

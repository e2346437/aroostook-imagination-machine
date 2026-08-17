import base64, hashlib, hmac, json, secrets, time
from collections import defaultdict
from threading import Lock
from fastapi import Request, HTTPException
from app.config import settings

COOKIE_NAME = "imagination_demo_session"
_rate_lock = Lock()
_last_generation = defaultdict(float)

def _secret() -> bytes:
    return (settings.demo_secret_key or "development-only-change-me").encode("utf-8")

def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")

def _b64d(raw: str) -> bytes:
    raw += "=" * (-len(raw) % 4)
    return base64.urlsafe_b64decode(raw.encode("ascii"))

def make_session_cookie() -> str:
    payload = {"exp": int(time.time()) + settings.demo_cookie_hours * 3600,
               "nonce": secrets.token_hex(8)}
    body = _b64e(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    sig = _b64e(hmac.new(_secret(), body.encode("ascii"), hashlib.sha256).digest())
    return f"{body}.{sig}"

def valid_session_cookie(value: str | None) -> bool:
    if not value or "." not in value: return False
    body, sig = value.split(".", 1)
    expected = _b64e(hmac.new(_secret(), body.encode("ascii"), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, expected): return False
    try:
        payload = json.loads(_b64d(body))
        return int(payload.get("exp", 0)) > int(time.time())
    except Exception:
        return False

def client_ip(request: Request) -> str:
    if settings.trust_proxy_headers:
        forwarded = request.headers.get("x-forwarded-for", "")
        if forwarded: return forwarded.split(",", 1)[0].strip()
        real_ip = request.headers.get("x-real-ip")
        if real_ip: return real_ip.strip()
    return request.client.host if request.client else "unknown"

def require_demo_access(request: Request):
    if not settings.public_security_required: return
    if not settings.public_demo_enabled:
        raise HTTPException(status_code=503, detail="Public demo is currently disabled.")
    if not valid_session_cookie(request.cookies.get(COOKIE_NAME)):
        raise HTTPException(status_code=401, detail="Demo access required.")

def enforce_generation_cooldown(request: Request):
    if not settings.public_security_required: return
    ip = client_ip(request); now = time.monotonic()
    with _rate_lock:
        previous = _last_generation[ip]
        wait = settings.rate_limit_seconds - (now - previous)
        if previous and wait > 0:
            raise HTTPException(status_code=429,
                detail=f"Please wait {int(wait)+1} seconds before creating another creature.")
        _last_generation[ip] = now

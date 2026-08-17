from pathlib import Path
import os, sys, tempfile, traceback, secrets
from fastapi import FastAPI, File, UploadFile, HTTPException, Request, Response
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from app.config import settings
from app.models import CreatureInput, GenerateResult, AdminAuth, DemoAccess
from app.providers.factory import text_provider, image_provider, transcription_provider
from app.stats import init_db, record, summary, count_today
from app.security import COOKIE_NAME, make_session_cookie, valid_session_cookie, require_demo_access, enforce_generation_cooldown

def resource_path(relative: str) -> Path:
    if hasattr(sys, "_MEIPASS"): return Path(sys._MEIPASS) / relative
    return Path(__file__).resolve().parent.parent / relative

STATIC = resource_path("app/static")
app = FastAPI(title="Aroostook Imagination Machine", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=STATIC), name="static")
init_db()

@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.update({
        "X-Content-Type-Options":"nosniff", "X-Frame-Options":"DENY",
        "Referrer-Policy":"no-referrer", "Permissions-Policy":"camera=(), geolocation=(), microphone=(self)",
        "Cross-Origin-Opener-Policy":"same-origin", "Cross-Origin-Resource-Policy":"same-origin",
        "Content-Security-Policy":"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; media-src 'self' blob:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
    })
    return response

@app.get("/")
def home(): return FileResponse(STATIC / "index.html")

@app.get("/api/config")
def config(request: Request):
    authenticated = True if not settings.public_security_required else valid_session_cookie(request.cookies.get(COOKIE_NAME))
    return {"museum_name":settings.museum_name, "session_timeout":settings.session_timeout,
            "app_mode":settings.app_mode, "requires_access_code":settings.public_security_required,
            "authenticated":authenticated,
            "providers":{"text":settings.text_provider,"image":settings.image_provider,"transcription":settings.transcription_provider},
            "image_quality":settings.image_quality,
            "limits":{"rate_limit_seconds":settings.rate_limit_seconds if settings.public_security_required else 0,
                      "daily_generation_limit":settings.daily_generation_limit if settings.public_security_required else 0}}

@app.get("/api/health")
def health():
    return {"ok":True,"app_mode":settings.app_mode,
            "providers":{"text":settings.text_provider,"image":settings.image_provider,"transcription":settings.transcription_provider},
            "api_key_present":bool(settings.api_key),"public_demo_enabled":settings.public_demo_enabled}

@app.post("/api/demo/login")
def demo_login(data: DemoAccess, response: Response):
    if not settings.public_security_required: return {"ok":True}
    if not settings.public_demo_enabled: raise HTTPException(status_code=503, detail="Public demo is currently disabled.")
    if not settings.demo_access_code: raise HTTPException(status_code=503, detail="DEMO_ACCESS_CODE is not configured.")
    if not secrets.compare_digest(data.code, settings.demo_access_code): raise HTTPException(status_code=403, detail="Incorrect demo access code.")
    response.set_cookie(COOKIE_NAME, make_session_cookie(), max_age=settings.demo_cookie_hours*3600,
                        httponly=True, secure=settings.app_mode=="public_demo", samesite="lax", path="/")
    return {"ok":True}

@app.post("/api/demo/logout")
def demo_logout(response: Response):
    response.delete_cookie(COOKIE_NAME, path="/")
    return {"ok":True}

@app.post("/api/generate", response_model=GenerateResult)
def generate(creature: CreatureInput, request: Request):
    require_demo_access(request); enforce_generation_cooldown(request)
    if settings.public_security_required and settings.daily_generation_limit > 0 and count_today() >= settings.daily_generation_limit:
        raise HTTPException(status_code=429, detail="The Imagination Machine has used all of today's imagination. Please come back tomorrow.")
    try:
        tp=text_provider(); ip=image_provider(); profile=tp.create_profile(creature)
        image_data_url=ip.generate_image(profile.image_prompt); record("creature_generated")
        return GenerateResult(profile=profile,image_data_url=image_data_url,provider_text=tp.name,provider_image=ip.name)
    except HTTPException: raise
    except Exception as exc:
        traceback.print_exc(); raise HTTPException(status_code=500, detail=f"Generation failed: {exc}")

@app.post("/api/transcribe")
async def transcribe(request: Request, audio: UploadFile = File(...)):
    require_demo_access(request)
    data=await audio.read(); max_bytes=settings.max_upload_mb*1024*1024
    if len(data)>max_bytes: raise HTTPException(status_code=413, detail=f"Audio upload exceeds {settings.max_upload_mb} MB.")
    suffix=Path(audio.filename or "recording.webm").suffix or ".webm"; temp_path=None
    try:
        with tempfile.NamedTemporaryFile(delete=False,suffix=suffix) as tmp:
            temp_path=tmp.name; tmp.write(data)
        provider=transcription_provider(); text=provider.transcribe(temp_path)
        return {"text":text,"provider":provider.name}
    except Exception as exc:
        traceback.print_exc(); raise HTTPException(status_code=500, detail=f"Transcription failed: {exc}")
    finally:
        if temp_path:
            try: os.unlink(temp_path)
            except OSError: pass

@app.post("/api/admin/login")
def admin_login(auth: AdminAuth):
    if settings.public_security_required and not settings.public_admin_enabled: raise HTTPException(status_code=404, detail="Not found")
    if auth.pin != settings.admin_pin: raise HTTPException(status_code=403, detail="Incorrect PIN")
    return {"ok":True,"stats":summary()}

@app.get("/api/admin/stats")
def admin_stats(pin: str):
    if settings.public_security_required and not settings.public_admin_enabled: raise HTTPException(status_code=404, detail="Not found")
    if pin != settings.admin_pin: raise HTTPException(status_code=403, detail="Incorrect PIN")
    return summary()

def run():
    uvicorn.run(app, host=settings.host, port=settings.port, log_level="info",
                proxy_headers=settings.trust_proxy_headers,
                forwarded_allow_ips="*" if settings.trust_proxy_headers else "127.0.0.1")
if __name__ == "__main__": run()

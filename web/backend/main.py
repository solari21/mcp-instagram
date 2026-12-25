"""
web/backend/main.py - API FastAPI + SSE para MCP Instagram Studio.

Reutiliza directamente los motores existentes en `engine/` y `rea_instagram_engine.py`,
con importaciones perezosas para los módulos opcionales (`engine.carousel_renderer`,
`engine.accounts`, `engine.analytics_store`).
"""

from __future__ import annotations

import inspect
import os
import re
import shutil
import sys
import tempfile
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from urllib.parse import quote

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi import Body, FastAPI, File, HTTPException, Query, Request, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from starlette.background import BackgroundTask

from engine import (
    analyze_script,
    analyze_style_references,
    audit_post_metrics,
    audit_profile_data,
    build_reel_project,
    check_video_toolchain,
    clean_text,
    detect_text,
    download_reference_video,
    evaluate_hook,
    generate_comments,
    generate_cover_image,
    generate_gemini_background,
    get_motion_presets,
    lint_caption,
    list_edge_tts_voices,
    manage_radar,
    mix_audio_with_ducking,
    plan_carousel,
    plan_dm_sequence,
    plan_story_sequence,
    plan_week,
    preview_edge_tts_voice,
    render_reel_project,
    repurpose_content,
    triage_replies,
)
from rea_instagram_engine import rea_audit_creative_asset
from web.backend.jobs import JobReporter, job_manager, now_madrid_iso

APP_TITLE = "MCP Instagram Studio API"
APP_VERSION = "1.2.0"

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8765",
    "http://127.0.0.1:8765",
]

STUDIO_DIR = (PROJECT_ROOT / "video_studio").resolve()
ACCOUNTS_BASE_DIR = (PROJECT_ROOT / "accounts").resolve()
FRONTEND_DIST_DIR = (PROJECT_ROOT / "web" / "frontend" / "dist").resolve()

STATIC_MEDIA_BUCKETS: Dict[str, Path] = {
    "exports": (STUDIO_DIR / "exports").resolve(),
    "covers": (STUDIO_DIR / "covers").resolve(),
    "audio_mixes": (STUDIO_DIR / "audio_mixes").resolve(),
    "voice_previews": (STUDIO_DIR / "voice_previews").resolve(),
    "style_reference": (STUDIO_DIR / "style_reference").resolve(),
    "carousels": (STUDIO_DIR / "carousels").resolve(),
    "backgrounds": (STUDIO_DIR / "backgrounds").resolve(),
}

ACCOUNT_MEDIA_BUCKETS: Dict[str, str] = {
    "accounts_covers": "covers_dir",
    "accounts_carousels": "carousels_dir",
    "accounts_exports": "exports_dir",
    "accounts_backgrounds": "backgrounds_dir",
}

ACCOUNT_BUCKET_FALLBACK_SUBDIR: Dict[str, str] = {
    "accounts_covers": "covers",
    "accounts_carousels": "carousels",
    "accounts_exports": "exports",
    "accounts_backgrounds": "backgrounds",
}

_ACCOUNT_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")
_SAFE_HANDLE_RE = re.compile(r"^[A-Za-z0-9._]{1,30}$")
_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
_SAFE_MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".webm", ".mp3", ".wav", ".m4a", ".srt", ".json"}
_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}
_MEDIA_EXPORT_EXTS = {".mp4", ".mov", ".webm", ".mp3", ".wav", ".m4a"}

app = FastAPI(title=APP_TITLE, version=APP_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers_middleware(request: Request, call_next: Callable[..., Any]) -> Response:
    requires_csrf_check = (
        request.method.upper() not in _SAFE_METHODS
        or request.url.path == "/api/analytics/export-csv"
    )
    response: Optional[Response] = None
    if requires_csrf_check:
        sec_fetch_site = (request.headers.get("sec-fetch-site") or "").strip().lower()
        if sec_fetch_site == "cross-site":
            response = JSONResponse(
                status_code=403,
                content={"detail": "Solicitud cross-site bloqueada."},
            )
        else:
            origin = (request.headers.get("origin") or "").strip().rstrip("/")
            if origin and origin not in ALLOWED_ORIGINS:
                response = JSONResponse(
                    status_code=403,
                    content={"detail": f"Origin no permitido: {origin}"},
                )
    if response is None:
        response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


# =====================================================================
# UTILIDADES INTERNAS (IMPORTACIONES PEREZOSAS, RUTAS Y MULTIMEDIA)
# =====================================================================

def _import_accounts_module() -> Optional[Any]:
    try:
        from engine import accounts as mod
        return mod
    except Exception:
        return None


def _import_carousel_module() -> Optional[Any]:
    try:
        from engine import carousel_renderer as mod
        return mod
    except Exception:
        return None


def _import_analytics_module() -> Optional[Any]:
    try:
        from engine import analytics_store as mod
        return mod
    except Exception:
        return None


def _require_module(mod: Optional[Any], label: str) -> Any:
    if mod is None:
        raise HTTPException(
            status_code=503,
            detail=f"El módulo opcional '{label}' no está disponible todavía en este entorno.",
        )
    return mod


def _call_with_accepted_kwargs(fn: Callable[..., Any], kwargs: Dict[str, Any]) -> Any:
    """Invoca una función pasando únicamente los parámetros que acepta su firma."""
    sig = inspect.signature(fn)
    accepts_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
    if accepts_var_kw:
        return fn(**kwargs)
    filtered = {k: v for k, v in kwargs.items() if k in sig.parameters}
    return fn(**filtered)


def _validate_slug(slug: str) -> str:
    clean = (slug or "").strip()
    if not _ACCOUNT_SLUG_RE.match(clean):
        raise HTTPException(
            status_code=400,
            detail=f"Slug inválido: '{slug}'. Debe cumplir ^[a-z0-9][a-z0-9_-]{{0,31}}$.",
        )
    return clean


def _sanitize_output_filename(raw_name: str, expected_ext: str) -> str:
    """Valida y normaliza un nombre de archivo de salida rechazando traversal y puntos iniciales."""
    candidate = (raw_name or "").strip()
    if not candidate or "\x00" in candidate or "/" in candidate or "\\" in candidate or ":" in candidate:
        raise HTTPException(status_code=400, detail=f"output_filename inválido: '{raw_name}'.")
    name = Path(candidate).name
    if name in (".", "..") or name.startswith("."):
        raise HTTPException(status_code=400, detail=f"output_filename inválido: '{raw_name}'.")
    ext = expected_ext.lower()
    if not name.lower().endswith(ext):
        name = f"{name}{ext}"
    stem = Path(name).stem.strip()
    if not stem or stem in (".", "..") or stem.startswith("."):
        raise HTTPException(status_code=400, detail=f"output_filename inválido: '{raw_name}'.")
    return name


def _cleanup_temp_csv(target: Path, allowed_dir: Path) -> None:
    """Elimina un CSV temporal tras enviar la respuesta HTTP si reside bajo allowed_dir."""
    try:
        if target.is_file() and _is_relative_safe(target, allowed_dir):
            target.unlink(missing_ok=True)
    except Exception:
        pass


def _validate_handle(handle: str) -> str:
    clean = (handle or "").strip().lstrip("@").lower()
    if not _SAFE_HANDLE_RE.match(clean):
        raise HTTPException(status_code=400, detail=f"Handle inválido: '{handle}'.")
    return clean


def _is_relative_safe(candidate: Path, root: Path) -> bool:
    try:
        return candidate.resolve().is_relative_to(root.resolve())
    except Exception:
        return False


def _validate_local_input_path(raw_path: str, label: str = "ruta") -> Path:
    if not raw_path or not raw_path.strip():
        raise HTTPException(status_code=400, detail=f"{label} vacía.")
    resolved = Path(raw_path).expanduser().resolve()
    allowed_roots = [PROJECT_ROOT.resolve(), Path(tempfile.gettempdir()).resolve()]
    if not any(_is_relative_safe(resolved, r) for r in allowed_roots):
        raise HTTPException(
            status_code=403,
            detail=f"{label} fuera de los directorios permitidos del proyecto o temporal.",
        )
    return resolved


def _get_account_paths_safe(slug: str) -> Dict[str, Path]:
    acc_mod = _import_accounts_module()
    if acc_mod is not None and hasattr(acc_mod, "get_account_paths"):
        try:
            raw = acc_mod.get_account_paths(slug)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if isinstance(raw, dict):
            out: Dict[str, Path] = {}
            for k, v in raw.items():
                if k == "slug":
                    continue
                if isinstance(v, (str, Path)):
                    out[k] = Path(v).resolve()
            if out:
                if "dir" in out and "backgrounds_dir" not in out:
                    out["backgrounds_dir"] = (out["dir"] / "backgrounds").resolve()
                return out
    base = (ACCOUNTS_BASE_DIR / slug).resolve()
    return {
        "dir": base,
        "covers_dir": (base / "covers").resolve(),
        "carousels_dir": (base / "carousels").resolve(),
        "exports_dir": (base / "exports").resolve(),
        "radar_json": (base / "radar.json").resolve(),
        "analytics_db": (base / "analytics.db").resolve(),
        "voice_md": (base / "voice.md").resolve(),
    }


def _get_active_context() -> Dict[str, Any]:
    """Obtiene rutas efectivas de la cuenta activa o fallback al estudio global."""
    acc_mod = _import_accounts_module()
    active_res: Optional[Dict[str, Any]] = None
    slug: Optional[str] = None
    account_info: Dict[str, Any] = {}
    paths: Dict[str, Path] = {}
    if acc_mod is not None and hasattr(acc_mod, "get_active_account"):
        try:
            active_res = acc_mod.get_active_account()
            if isinstance(active_res, dict) and active_res.get("ok") is not False:
                slug = active_res.get("slug") or active_res.get("id")
                raw_acc = active_res.get("account")
                account_info = raw_acc if isinstance(raw_acc, dict) else active_res
                raw_paths = active_res.get("paths")
                if isinstance(raw_paths, dict):
                    paths = {
                        k: Path(v).resolve()
                        for k, v in raw_paths.items()
                        if k != "slug" and isinstance(v, (str, Path))
                    }
        except Exception:
            active_res = None

    if slug:
        if not paths:
            paths = _get_account_paths_safe(slug)
        return {
            "slug": slug,
            "account": account_info,
            "handle": str(account_info.get("handle") or ""),
            "covers_dir": paths.get("covers_dir", STUDIO_DIR / "covers"),
            "carousels_dir": paths.get("carousels_dir", STUDIO_DIR / "carousels"),
            "exports_dir": paths.get("exports_dir", STUDIO_DIR / "exports"),
            "backgrounds_dir": paths.get("backgrounds_dir", (ACCOUNTS_BASE_DIR / slug / "backgrounds").resolve()),
            "radar_json": paths.get("radar_json", PROJECT_ROOT / "data" / "radar.json"),
            "analytics_db": paths.get("analytics_db"),
        }

    return {
        "slug": None,
        "account": None,
        "handle": "",
        "covers_dir": (STUDIO_DIR / "covers").resolve(),
        "carousels_dir": (STUDIO_DIR / "carousels").resolve(),
        "exports_dir": (STUDIO_DIR / "exports").resolve(),
        "backgrounds_dir": (STUDIO_DIR / "backgrounds").resolve(),
        "radar_json": (PROJECT_ROOT / "data" / "radar.json").resolve(),
        "analytics_db": None,
    }


def _build_media_url(bucket: str, rel_parts: str) -> str:
    safe_rel = "/".join(quote(part, safe="") for part in rel_parts.replace("\\", "/").split("/") if part)
    return f"/api/media/{bucket}/{safe_rel}"


def _file_to_media_url(file_path: Path, active_slug: Optional[str] = None) -> Optional[str]:
    """Convierte una ruta local dentro de un bucket permitido en URL `/api/media/...`."""
    try:
        resolved = file_path.resolve()
    except Exception:
        return None

    for bucket, root in STATIC_MEDIA_BUCKETS.items():
        if _is_relative_safe(resolved, root):
            rel = resolved.relative_to(root).as_posix()
            return _build_media_url(bucket, rel)

    slug_candidates: List[str] = []
    if active_slug:
        slug_candidates.append(active_slug)
    acc_mod = _import_accounts_module()
    if acc_mod is not None and hasattr(acc_mod, "list_accounts"):
        try:
            listed = acc_mod.list_accounts()
            rows = listed.get("accounts", listed) if isinstance(listed, dict) else listed
            if isinstance(rows, list):
                for item in rows:
                    if isinstance(item, dict):
                        s = item.get("slug") or item.get("id")
                        if s and s not in slug_candidates:
                            slug_candidates.append(str(s))
        except Exception:
            pass

    for slug in slug_candidates:
        paths = _get_account_paths_safe(slug)
        for bucket, key in ACCOUNT_MEDIA_BUCKETS.items():
            root = paths.get(key)
            if root and _is_relative_safe(resolved, root):
                rel = resolved.relative_to(root).as_posix()
                return _build_media_url(bucket, f"{slug}/{rel}")

    if _is_relative_safe(resolved, ACCOUNTS_BASE_DIR):
        parts = resolved.relative_to(ACCOUNTS_BASE_DIR).parts
        if len(parts) >= 3:
            slug, subdir = parts[0], parts[1]
            tail = "/".join(parts[2:])
            for bucket, expected_sub in ACCOUNT_BUCKET_FALLBACK_SUBDIR.items():
                if subdir == expected_sub:
                    return _build_media_url(bucket, f"{slug}/{tail}")
    return None


def _is_rea_certified(audit: Any) -> bool:
    if not isinstance(audit, dict):
        return False
    return bool(audit.get("aprobado")) and audit.get("veredicto") == "CERTIFICADO"


def _find_obscura_bin() -> Optional[str]:
    env_bin = os.environ.get("OBSCURA_BIN_PATH", "").strip()
    if env_bin:
        env_path = Path(env_bin).expanduser()
        if env_path.is_file():
            return str(env_path.resolve())
    found = shutil.which("obscura")
    if found:
        return found
    userprofile = Path(os.environ.get("USERPROFILE", os.path.expanduser("~")))
    cand = userprofile / ".gemini" / "config" / "bin" / "obscura.exe"
    if cand.is_file():
        return str(cand)
    return None


def _find_yt_dlp_bin() -> Optional[str]:
    found = shutil.which("yt-dlp")
    if found:
        return found
    userprofile = Path(os.environ.get("USERPROFILE", os.path.expanduser("~")))
    for cand in (
        userprofile / ".gemini" / "config" / "bin" / "yt-dlp.exe",
        PROJECT_ROOT / ".venv-video" / "Scripts" / "yt-dlp.exe",
    ):
        if cand.is_file():
            return str(cand)
    return None


def _is_playwright_available() -> bool:
    try:
        import importlib.util
        return importlib.util.find_spec("playwright") is not None
    except Exception:
        return False


def _session_exists_flag() -> bool:
    raw = os.environ.get("INSTAGRAM_STORAGE_STATE_FILE", str(PROJECT_ROOT / "instagram_storage_state.json"))
    try:
        p = Path(raw).expanduser().resolve()
        return p.is_file() and p.stat().st_size > 2
    except Exception:
        return False


def _scan_dir_assets(
    directory: Path,
    allowed_exts: set[str],
    bucket: str,
    prefix: str = "",
    limit: int = 100,
) -> List[Dict[str, Any]]:
    if not directory.is_dir():
        return []
    files: List[Path] = []
    for p in directory.rglob("*"):
        if p.is_file() and p.suffix.lower() in allowed_exts and _is_relative_safe(p, directory):
            files.append(p)
    files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    items: List[Dict[str, Any]] = []
    for f in files[:limit]:
        stat = f.stat()
        rel = f.relative_to(directory).as_posix()
        rel_with_prefix = f"{prefix}/{rel}" if prefix else rel
        items.append({
            "name": f.name,
            "relative_path": rel,
            "bucket": bucket,
            "media_url": _build_media_url(bucket, rel_with_prefix),
            "size_bytes": stat.st_size,
            "extension": f.suffix.lower(),
            "modified_at": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
        })
    return items


# =====================================================================
# MODELOS PYDANTIC
# =====================================================================

class AccountCreateRequest(BaseModel):
    slug: str
    display_name: str
    handle: str
    voice_notes: str = ""
    set_active: bool = True


class AccountVoiceUpdateRequest(BaseModel):
    content: str = Field(max_length=262144)


class HookScoreRequest(BaseModel):
    hook: str


class BeatsSheetRequest(BaseModel):
    script_text: str
    target_seconds: float = Field(default=30.0, ge=5.0, le=300.0)
    wpm: int = Field(default=165, ge=80, le=260)


class CaptionLintRequest(BaseModel):
    caption: str
    target_keywords: Optional[List[str]] = None


class TextRequest(BaseModel):
    text: str


class PlanWeekRequest(BaseModel):
    offer: str
    target_audience: str
    core_topics: List[str] = Field(default_factory=list)
    weekly_event: str = ""


class CarouselPlanRequest(BaseModel):
    topic: str
    points: List[str] = Field(default_factory=list)
    cta: str = ""


class StorySequenceRequest(BaseModel):
    context: str
    goal: str


class DmSequenceRequest(BaseModel):
    trigger_action: str
    offer_name: str


class CommentsRequest(BaseModel):
    target_post: str
    account_handle: str


class ReplyTriageRequest(BaseModel):
    comments: List[str] = Field(default_factory=list)


class RepurposeRequest(BaseModel):
    source_text: str


class AuditMetricsRequest(BaseModel):
    views: int
    reach: int
    non_follower_pct: float = 0.0
    hold_3s_pct: float = 0.0
    watch_time_sec: float = 0.0
    sends: int = 0
    follows: int = 0


class ProfileScoreRequest(BaseModel):
    handle: str = ""
    name: str = ""
    bio: str = ""
    link: Any = ""
    highlights: List[str] = Field(default_factory=list)
    pinned_posts: Any = 0
    pinned_count: int = 0
    photo_url: str = ""
    has_face_photo: Optional[bool] = None


class AudioPreviewRequest(BaseModel):
    voice: str = "es-ES-AlvaroNeural"
    text: Optional[str] = None
    rate: str = "+0%"
    pitch: str = "+0Hz"


class AudioMixRequest(BaseModel):
    voice_path: str
    music_path: str
    music_volume: float = Field(default=0.16, ge=0.01, le=1.5)
    ducking: bool = True
    target_lufs: float = Field(default=-14.0, ge=-30.0, le=-6.0)
    fade_out_seconds: float = Field(default=1.5, ge=0.0, le=30.0)
    output_filename: Optional[str] = None


class CoverGenerateRequest(BaseModel):
    title: str
    subtitle: str = ""
    format_type: str = "reel"
    accent_color: str = "#22D3EE"
    bg_style: str = "dark_grid"
    badge: str = ""
    footer: str = ""
    output_filename: Optional[str] = None
    background_image: Optional[str] = None
    bg_blur: int = Field(default=0, ge=0, le=32)
    bg_overlay_opacity: float = Field(default=0.58, ge=0.0, le=0.92)


class CarouselRenderRequest(BaseModel):
    slides: List[Dict[str, Any]]
    theme: str = "dark_editorial"
    accent_color: str = "#22D3EE"
    handle: str = ""
    certify_rea: bool = True
    project_slug: Optional[str] = None
    background_image: Optional[str] = None
    bg_blur: int = Field(default=0, ge=0, le=32)
    bg_overlay_opacity: float = Field(default=0.62, ge=0.0, le=0.92)


class GeminiBackgroundRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=1000)
    aspect_ratio: str = "4:5"
    model: Optional[str] = None


class VideoDownloadReferenceRequest(BaseModel):
    url: str
    max_height: int = Field(default=1080, ge=360, le=2160)
    timeout_seconds: int = Field(default=180, ge=15, le=600)
    use_session_cookies: bool = True


class VideoAnalyzeStyleRequest(BaseModel):
    reference_dir: Optional[str] = None
    write_rules: bool = True
    scene_threshold: float = 0.18


class VideoBuildRequest(BaseModel):
    title: str
    script_text: str = ""
    audio_path: Optional[str] = None
    hook_text: Optional[str] = None
    badge: str = "REEL IA"
    cta_text: str = "Guárdalo y compártelo"
    voice: str = "es-ES-AlvaroNeural"
    whisper_model: str = "base"
    language: str = "es"
    project_slug: Optional[str] = None


class VideoRenderRequest(BaseModel):
    project_dir: str
    fps: int = Field(default=30, ge=15, le=60)
    quality: str = "standard"
    run_lint: bool = True
    fail_on_lint_error: bool = False
    output_filename: Optional[str] = None


class RadarAddRequest(BaseModel):
    handle: str
    category: str = "general"
    notes: str = ""


class RadarScanRequest(BaseModel):
    handle: Optional[str] = None
    limit: int = Field(default=12, ge=3, le=30)


class AnalyticsSnapshotRequest(BaseModel):
    handle: str = ""
    followers: int = Field(default=0, ge=0)
    following: int = Field(default=0, ge=0)
    posts_count: int = Field(default=0, ge=0)
    audit_score: Optional[float] = Field(default=None, ge=0, le=100)
    median_views: Optional[float] = None
    outliers_count: int = Field(default=0, ge=0)
    reels: Optional[List[Dict[str, Any]]] = None
    notes: str = ""


# =====================================================================
# 1. SALUD, DOCTOR Y TRABAJOS SSE
# =====================================================================

@app.get("/api/health")
def api_health() -> Dict[str, Any]:
    ctx = _get_active_context()
    return {
        "ok": True,
        "service": APP_TITLE,
        "version": APP_VERSION,
        "timestamp": now_madrid_iso(),
        "active_account": ctx["slug"],
        "optional_modules": {
            "accounts": _import_accounts_module() is not None,
            "carousel_renderer": _import_carousel_module() is not None,
            "analytics_store": _import_analytics_module() is not None,
        },
    }


@app.get("/api/doctor")
def api_doctor() -> Dict[str, Any]:
    toolchain = check_video_toolchain()
    yt_dlp_bin = _find_yt_dlp_bin()
    obscura_bin = _find_obscura_bin()
    playwright_ok = _is_playwright_available()
    session_ok = _session_exists_flag()
    tools = toolchain.get("tools", {}) if isinstance(toolchain, dict) else {}
    tools["yt_dlp"] = {
        "available": yt_dlp_bin is not None,
        "path": Path(yt_dlp_bin).name if yt_dlp_bin else None,
    }
    tools["playwright"] = {"available": playwright_ok}
    obscura_status = {
        "ok": bool(obscura_bin),
        "path": str(obscura_bin) if obscura_bin else "",
        "version": "stealth",
    }
    tools["obscura"] = obscura_status
    return {
        "ok": True,
        "checked_at": now_madrid_iso(),
        "all_ready": bool(toolchain.get("all_ready")) if isinstance(toolchain, dict) else False,
        "toolchain": toolchain,
        "tools": tools,
        "obscura": obscura_status,
        "yt_dlp": tools["yt_dlp"],
        "playwright": playwright_ok,
        "session_exists": session_ok,
    }


@app.get("/api/jobs")
def api_list_jobs(limit: int = Query(50, ge=1, le=200), kind: Optional[str] = None) -> Dict[str, Any]:
    jobs = job_manager.list_jobs(limit=limit, kind=kind)
    return {"ok": True, "total": len(jobs), "jobs": jobs}


@app.get("/api/jobs/{job_id}")
def api_get_job(job_id: str) -> Dict[str, Any]:
    job = job_manager.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Trabajo '{job_id}' no encontrado.")
    return {"ok": True, "job": job}


@app.get("/api/jobs/{job_id}/events")
async def api_job_events(job_id: str) -> StreamingResponse:
    if job_manager.get_job(job_id) is None:
        raise HTTPException(status_code=404, detail=f"Trabajo '{job_id}' no encontrado.")
    return StreamingResponse(
        job_manager.subscribe_sse(job_id, heartbeat_seconds=15.0),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# =====================================================================
# 2. SERVIDOR SEGURO DE ARCHIVOS MULTIMEDIA
# =====================================================================

@app.get("/api/media/{bucket}/{rel_path:path}")
def api_serve_media(bucket: str, rel_path: str) -> FileResponse:
    if "\x00" in rel_path or ":" in rel_path or ".." in Path(rel_path).parts or rel_path.startswith(("/", "\\")):
        raise HTTPException(status_code=400, detail="Ruta multimedia inválida.")

    if bucket in STATIC_MEDIA_BUCKETS:
        root = STATIC_MEDIA_BUCKETS[bucket]
        target = (root / rel_path).resolve()
        if not _is_relative_safe(target, root):
            raise HTTPException(status_code=403, detail="Acceso denegado (path traversal bloqueado).")
    elif bucket in ACCOUNT_MEDIA_BUCKETS:
        parts = [p for p in rel_path.replace("\\", "/").split("/") if p]
        if len(parts) < 2:
            raise HTTPException(status_code=400, detail="Se requiere '{slug}/{archivo}' para buckets de cuenta.")
        slug = _validate_slug(parts[0])
        sub_rel = "/".join(parts[1:])
        paths = _get_account_paths_safe(slug)
        key = ACCOUNT_MEDIA_BUCKETS[bucket]
        root = paths.get(key)
        if root is None:
            raise HTTPException(status_code=404, detail="Bucket de cuenta no disponible.")
        root = root.resolve()
        target = (root / sub_rel).resolve()
        if not _is_relative_safe(target, root):
            raise HTTPException(status_code=403, detail="Acceso denegado (path traversal bloqueado).")
    else:
        raise HTTPException(status_code=404, detail=f"Bucket '{bucket}' no permitido.")

    if not target.is_file():
        raise HTTPException(status_code=404, detail="Archivo no encontrado.")
    if target.suffix.lower() not in _SAFE_MEDIA_EXTS:
        raise HTTPException(status_code=403, detail="Extensión de archivo no permitida en /api/media.")

    return FileResponse(path=str(target), filename=target.name)


# =====================================================================
# 3. MULTI-CUENTA (LAZY: engine.accounts)
# =====================================================================

@app.get("/api/accounts")
def api_list_accounts() -> Any:
    mod = _require_module(_import_accounts_module(), "engine.accounts")
    return mod.list_accounts()


@app.post("/api/accounts")
def api_create_account(payload: AccountCreateRequest) -> Any:
    mod = _require_module(_import_accounts_module(), "engine.accounts")
    slug = _validate_slug(payload.slug)
    handle = _validate_handle(payload.handle)
    res = mod.create_account(
        slug=slug,
        display_name=payload.display_name.strip(),
        handle=handle,
        voice_notes=payload.voice_notes,
        set_active=payload.set_active,
    )
    if isinstance(res, dict) and res.get("ok") is False:
        raise HTTPException(status_code=400, detail=res.get("error", "No se pudo crear la cuenta."))
    return res


@app.get("/api/accounts/active")
def api_get_active_account() -> Any:
    mod = _require_module(_import_accounts_module(), "engine.accounts")
    return mod.get_active_account()


@app.post("/api/accounts/{slug}/activate")
def api_activate_account(slug: str) -> Any:
    mod = _require_module(_import_accounts_module(), "engine.accounts")
    clean_slug = _validate_slug(slug)
    res = mod.set_active_account(clean_slug)
    if isinstance(res, dict) and res.get("ok") is False:
        raise HTTPException(status_code=404, detail=res.get("error", f"Cuenta '{clean_slug}' no encontrada."))
    return res


@app.get("/api/accounts/{slug}/files")
def api_account_files(slug: str) -> Dict[str, Any]:
    mod = _require_module(_import_accounts_module(), "engine.accounts")
    clean_slug = _validate_slug(slug)
    try:
        paths = mod.get_account_paths(clean_slug)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if isinstance(paths, dict) and paths.get("ok") is False:
        raise HTTPException(status_code=404, detail=paths.get("error", "Cuenta no encontrada."))
    p_map = {k: Path(v).resolve() for k, v in paths.items() if k != "slug" and isinstance(v, (str, Path))}
    covers = _scan_dir_assets(p_map.get("covers_dir", Path("__none__")), _IMAGE_EXTS, "accounts_covers", prefix=clean_slug)
    carousels = _scan_dir_assets(p_map.get("carousels_dir", Path("__none__")), _IMAGE_EXTS, "accounts_carousels", prefix=clean_slug)
    exports = _scan_dir_assets(p_map.get("exports_dir", Path("__none__")), _MEDIA_EXPORT_EXTS, "accounts_exports", prefix=clean_slug)
    voice_content = ""
    voice_path = p_map.get("voice_md")
    if voice_path and voice_path.is_file():
        voice_content = voice_path.read_text(encoding="utf-8", errors="replace")
    style_guide_content = ""
    style_guide_path = p_map.get("style_guide_md")
    if style_guide_path and style_guide_path.is_file():
        style_guide_content = style_guide_path.read_text(encoding="utf-8", errors="replace")
    return {
        "ok": True,
        "slug": clean_slug,
        "voice_md": voice_content,
        "style_guide_md": style_guide_content,
        "paths": {k: str(v) for k, v in p_map.items()},
        "covers": covers,
        "carousels": carousels,
        "exports": exports,
    }


@app.put("/api/accounts/{slug}/voice")
def api_update_account_voice(slug: str, payload: AccountVoiceUpdateRequest) -> Any:
    mod = _require_module(_import_accounts_module(), "engine.accounts")
    clean_slug = _validate_slug(slug)
    res = mod.update_account_voice(clean_slug, payload.content)
    if isinstance(res, dict) and res.get("ok") is False:
        raise HTTPException(status_code=400, detail=res.get("error", "No se pudo actualizar voice.md."))
    return res


@app.delete("/api/accounts/{slug}")
def api_delete_account(slug: str) -> Any:
    mod = _require_module(_import_accounts_module(), "engine.accounts")
    clean_slug = _validate_slug(slug)
    res = mod.delete_account(clean_slug)
    if isinstance(res, dict) and res.get("ok") is False:
        raise HTTPException(status_code=404, detail=res.get("error", "No se pudo eliminar la cuenta."))
    return res


# =====================================================================
# 4. ESTRATEGIA Y AUDITORÍA (REUTILIZACIÓN DIRECTA DE engine/)
# =====================================================================

@app.post("/api/strategy/hook-score")
def api_hook_score(payload: HookScoreRequest) -> Dict[str, Any]:
    return evaluate_hook(payload.hook)


@app.post("/api/strategy/beats-sheet")
def api_beats_sheet(payload: BeatsSheetRequest) -> Dict[str, Any]:
    return analyze_script(payload.script_text, target_seconds=payload.target_seconds, wpm=payload.wpm)


@app.post("/api/strategy/caption-lint")
def api_caption_lint(payload: CaptionLintRequest) -> Dict[str, Any]:
    return lint_caption(payload.caption, target_keywords=payload.target_keywords)


@app.post("/api/strategy/humanize")
def api_humanize(payload: TextRequest) -> Dict[str, Any]:
    return clean_text(payload.text)


@app.post("/api/strategy/detect-ai")
def api_detect_ai(payload: TextRequest) -> Dict[str, Any]:
    return detect_text(payload.text)


@app.post("/api/strategy/plan-week")
def api_plan_week(payload: PlanWeekRequest) -> Dict[str, Any]:
    return plan_week(
        offer=payload.offer,
        target_audience=payload.target_audience,
        core_topics=payload.core_topics,
        weekly_event=payload.weekly_event,
    )


@app.post("/api/strategy/carousel-plan")
def api_carousel_plan(payload: CarouselPlanRequest) -> Dict[str, Any]:
    return plan_carousel(topic=payload.topic, points=payload.points, cta=payload.cta)


@app.post("/api/strategy/story-sequence")
def api_story_sequence(payload: StorySequenceRequest) -> Dict[str, Any]:
    return plan_story_sequence(context=payload.context, goal=payload.goal)


@app.post("/api/strategy/dm-sequence")
def api_dm_sequence(payload: DmSequenceRequest) -> Dict[str, Any]:
    return plan_dm_sequence(trigger_action=payload.trigger_action, offer_name=payload.offer_name)


@app.post("/api/strategy/comments")
def api_comments(payload: CommentsRequest) -> Dict[str, Any]:
    return generate_comments(target_post=payload.target_post, account_handle=payload.account_handle)


@app.post("/api/strategy/reply-triage")
def api_reply_triage(payload: ReplyTriageRequest) -> Dict[str, Any]:
    return triage_replies(comments=payload.comments)


@app.post("/api/strategy/repurpose")
def api_repurpose(payload: RepurposeRequest) -> Dict[str, Any]:
    return repurpose_content(source_text=payload.source_text)


@app.post("/api/strategy/audit-metrics")
def api_audit_metrics(payload: AuditMetricsRequest) -> Dict[str, Any]:
    return audit_post_metrics(
        views=payload.views,
        reach=payload.reach,
        non_follower_pct=payload.non_follower_pct,
        hold_3s_pct=payload.hold_3s_pct,
        watch_time_sec=payload.watch_time_sec,
        sends=payload.sends,
        follows=payload.follows,
    )


@app.post("/api/strategy/profile-score")
def api_profile_score(payload: ProfileScoreRequest) -> Dict[str, Any]:
    return audit_profile_data(payload.model_dump())


# =====================================================================
# 5. AUDIO (VOCES EDGE-TTS, PREVIEW SÍNCRONO Y MEZCLA ASÍNCRONA SSE)
# =====================================================================

@app.get("/api/audio/voices")
def api_audio_voices(language: str = "es", limit: int = Query(50, ge=1, le=300)) -> Dict[str, Any]:
    return list_edge_tts_voices(language=language, limit=limit)


@app.post("/api/audio/preview")
def api_audio_preview(payload: AudioPreviewRequest) -> Dict[str, Any]:
    res = preview_edge_tts_voice(
        voice=payload.voice,
        text=payload.text,
        rate=payload.rate,
        pitch=payload.pitch,
    )
    if isinstance(res, dict) and res.get("ok") and res.get("output_path"):
        out_p = Path(res["output_path"])
        if not out_p.is_absolute():
            out_p = (PROJECT_ROOT / out_p).resolve()
        res["media_url"] = _file_to_media_url(out_p)
    return res


@app.post("/api/audio/mix")
def api_audio_mix(payload: AudioMixRequest) -> Dict[str, Any]:
    v_path = _validate_local_input_path(payload.voice_path, "voice_path")
    m_path = _validate_local_input_path(payload.music_path, "music_path")
    out_path: Optional[str] = None
    out_dir = STATIC_MEDIA_BUCKETS["audio_mixes"]
    if payload.output_filename:
        safe_name = _sanitize_output_filename(payload.output_filename, ".mp3")
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = (out_dir / safe_name).resolve()
        if not _is_relative_safe(out_file, out_dir):
            raise HTTPException(status_code=400, detail="Nombre de archivo inválido para mezcla de audio.")
        out_path = str(out_file)

    def _worker(reporter: JobReporter) -> Dict[str, Any]:
        reporter.update(20, "Analizando pistas y aplicando auto-ducking con FFmpeg...")
        res = mix_audio_with_ducking(
            voice_path=str(v_path),
            music_path=str(m_path),
            output_path=out_path,
            music_volume=payload.music_volume,
            ducking=payload.ducking,
            target_lufs=payload.target_lufs,
            fade_out_seconds=payload.fade_out_seconds,
        )
        if isinstance(res, dict) and res.get("ok"):
            raw_out = res.get("absolute_path") or res.get("output_path") or out_path
            if raw_out:
                cand = Path(raw_out)
                if not cand.is_absolute():
                    cand = (PROJECT_ROOT / cand).resolve()
                res["media_url"] = _file_to_media_url(cand) or _build_media_url("audio_mixes", cand.name)
        reporter.update(90, "Mezcla normalizada a LUFS.")
        return res

    job = job_manager.submit("audio_mix", f"Mezcla audio ({v_path.name})", _worker)
    return {"ok": True, "job_id": job["id"], "job": job}


# =====================================================================
# 6. PORTADAS, CARRUSELES PNG Y GALERÍA
# =====================================================================

def _resolve_background_ref(raw_ref: Optional[str], ctx: Dict[str, Any]) -> Optional[str]:
    """Resuelve un nombre o media_url de fondo de forma estrictamente contenida."""
    if not raw_ref or not str(raw_ref).strip():
        return None
    ref = str(raw_ref).strip()
    if "/" in ref and ref.startswith("/api/media/"):
        parts = ref.split("/")
        if len(parts) >= 5:
            bucket = parts[3]
            tail = "/".join(parts[4:])
            if bucket == "backgrounds":
                cand = (STATIC_MEDIA_BUCKETS["backgrounds"] / tail).resolve()
                if _is_relative_safe(cand, STATIC_MEDIA_BUCKETS["backgrounds"]) and cand.is_file():
                    return str(cand)
            elif bucket == "accounts_backgrounds" and len(parts) >= 6:
                slug = _validate_slug(parts[4])
                acc_tail = "/".join(parts[5:])
                acc_bg_root = (ACCOUNTS_BASE_DIR / slug / "backgrounds").resolve()
                cand = (acc_bg_root / acc_tail).resolve()
                if _is_relative_safe(cand, acc_bg_root) and cand.is_file():
                    return str(cand)
        raise HTTPException(status_code=400, detail="Referencia media_url de fondo inválida.")
    safe_name = Path(ref).name
    if safe_name != ref or safe_name.startswith(".") or ".." in ref:
        raise HTTPException(status_code=400, detail="Nombre de fondo inválido.")
    acc_bg_dir = Path(ctx["backgrounds_dir"]).resolve()
    cand_acc = (acc_bg_dir / safe_name).resolve()
    if _is_relative_safe(cand_acc, acc_bg_dir) and cand_acc.is_file():
        return str(cand_acc)
    cand_global = (STATIC_MEDIA_BUCKETS["backgrounds"] / safe_name).resolve()
    if _is_relative_safe(cand_global, STATIC_MEDIA_BUCKETS["backgrounds"]) and cand_global.is_file():
        return str(cand_global)
    raise HTTPException(status_code=404, detail=f"Imagen de fondo no encontrada: {safe_name}")


@app.get("/api/backgrounds")
def api_backgrounds_list() -> Dict[str, Any]:
    from engine.media_studio import _resolve_gemini_api_key

    ctx = _get_active_context()
    acc_bg_dir = Path(ctx["backgrounds_dir"]).resolve()
    global_bg_dir = STATIC_MEDIA_BUCKETS["backgrounds"]
    items: List[Dict[str, Any]] = []
    seen: set[str] = set()
    for d in (acc_bg_dir, global_bg_dir):
        if not d.is_dir():
            continue
        for f in sorted(d.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
            if not f.is_file() or f.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
                continue
            if f.name in seen:
                continue
            seen.add(f.name)
            url = _file_to_media_url(f, active_slug=ctx["slug"])
            if not url:
                continue
            items.append({
                "filename": f.name,
                "media_url": url,
                "size_bytes": f.stat().st_size,
                "source": "gemini" if f.name.startswith("gemini_") else "upload",
            })
    return {
        "ok": True,
        "total": len(items),
        "gemini_configured": bool(_resolve_gemini_api_key()),
        "backgrounds": items,
    }


@app.post("/api/backgrounds/upload")
async def api_backgrounds_upload(file: UploadFile = File(...)) -> Dict[str, Any]:
    from io import BytesIO
    from PIL import Image

    ctx = _get_active_context()
    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Archivo vacío.")
    if len(raw_bytes) > 12 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="La imagen supera el máximo permitido (12 MB).")
    try:
        with Image.open(BytesIO(raw_bytes)) as im:
            im.verify()
            fmt = (im.format or "").upper()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"El archivo no es una imagen válida: {exc}") from exc

    ext_map = {"PNG": ".png", "JPEG": ".jpg", "WEBP": ".webp"}
    if fmt not in ext_map:
        raise HTTPException(status_code=400, detail=f"Formato no permitido ({fmt}). Usa PNG, JPEG o WebP.")

    bg_dir = Path(ctx["backgrounds_dir"]).resolve()
    bg_dir.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^a-zA-Z0-9_-]+", "-", Path(file.filename or "fondo").stem.lower()).strip("-_")[:28] or "fondo"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = (bg_dir / f"bg_{stem}_{stamp}_{uuid.uuid4().hex[:6]}{ext_map[fmt]}").resolve()
    if not _is_relative_safe(out_file, bg_dir):
        raise HTTPException(status_code=400, detail="Ruta destino inválida.")
    out_file.write_bytes(raw_bytes)

    return {
        "ok": True,
        "filename": out_file.name,
        "media_url": _file_to_media_url(out_file, active_slug=ctx["slug"]),
        "size_bytes": out_file.stat().st_size,
        "source": "upload",
    }


@app.delete("/api/backgrounds/{filename}")
def api_backgrounds_delete(filename: str) -> Dict[str, Any]:
    safe_name = Path(filename).name
    if safe_name != filename or safe_name.startswith(".") or ".." in filename:
        raise HTTPException(status_code=400, detail="Nombre de archivo inválido.")
    ctx = _get_active_context()
    acc_bg_dir = Path(ctx["backgrounds_dir"]).resolve()
    target = (acc_bg_dir / safe_name).resolve()
    if _is_relative_safe(target, acc_bg_dir) and target.is_file():
        target.unlink()
        return {"ok": True, "deleted": safe_name}
    raise HTTPException(status_code=404, detail=f"Fondo no encontrado: {safe_name}")


@app.post("/api/backgrounds/generate-gemini")
def api_backgrounds_generate_gemini(payload: GeminiBackgroundRequest) -> Dict[str, Any]:
    ctx = _get_active_context()
    bg_dir = Path(ctx["backgrounds_dir"]).resolve()
    bg_dir.mkdir(parents=True, exist_ok=True)
    res = generate_gemini_background(
        prompt=payload.prompt,
        aspect_ratio=payload.aspect_ratio,
        output_dir=str(bg_dir),
        model=payload.model,
    )
    if not isinstance(res, dict) or not res.get("ok"):
        raise HTTPException(
            status_code=400,
            detail=(res or {}).get("error", "No se pudo generar el fondo con Gemini."),
        )
    abs_path = Path(res["absolute_path"]).resolve()
    res["media_url"] = _file_to_media_url(abs_path, active_slug=ctx["slug"])
    res["source"] = "gemini"
    return res


@app.post("/api/covers/generate")
def api_covers_generate(payload: CoverGenerateRequest) -> Dict[str, Any]:
    ctx = _get_active_context()
    covers_dir: Path = Path(ctx["covers_dir"]).resolve()
    covers_dir.mkdir(parents=True, exist_ok=True)
    if payload.output_filename:
        safe_name = _sanitize_output_filename(payload.output_filename, ".png")
        out_file = (covers_dir / safe_name).resolve()
    else:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        slug_title = re.sub(r"[^a-zA-Z0-9_-]+", "-", payload.title.strip().lower()).strip("-_")[:28] or "cover"
        out_file = (covers_dir / f"cover_{payload.format_type}_{slug_title}_{stamp}.png").resolve()

    if not _is_relative_safe(out_file, covers_dir):
        raise HTTPException(status_code=400, detail="Nombre de archivo inválido para portada.")

    bg_resolved = _resolve_background_ref(payload.background_image, ctx)

    res = generate_cover_image(
        title=payload.title,
        subtitle=payload.subtitle,
        format_type=payload.format_type,
        accent_color=payload.accent_color,
        bg_style=payload.bg_style,
        badge=payload.badge,
        footer=payload.footer,
        output_path=str(out_file),
        background_image=bg_resolved,
        bg_blur=payload.bg_blur,
        bg_overlay_opacity=payload.bg_overlay_opacity,
    )
    if not isinstance(res, dict) or not res.get("ok"):
        raise HTTPException(status_code=400, detail=(res or {}).get("error", "Error generando portada."))

    abs_path = Path(res.get("absolute_path") or out_file)
    if not abs_path.is_absolute():
        abs_path = (PROJECT_ROOT / abs_path).resolve()
    asset_type = "story" if payload.format_type.strip().lower() == "reel" else "carousel_slide"
    rea_audit = rea_audit_creative_asset(str(abs_path), asset_type=asset_type)
    media_url = _file_to_media_url(abs_path, active_slug=ctx["slug"])
    if not media_url and _is_relative_safe(abs_path, covers_dir):
        rel = abs_path.relative_to(covers_dir).as_posix()
        media_url = (
            _build_media_url("accounts_covers", f"{ctx['slug']}/{rel}")
            if ctx["slug"]
            else _build_media_url("covers", rel)
        )
    res["rea_audit"] = rea_audit
    res["rea_certified"] = _is_rea_certified(rea_audit)
    res["media_url"] = media_url
    res["account_slug"] = ctx["slug"]
    return res


@app.post("/api/carousels/render")
def api_carousels_render(payload: CarouselRenderRequest) -> Dict[str, Any]:
    mod = _require_module(_import_carousel_module(), "engine.carousel_renderer")
    if not payload.slides:
        raise HTTPException(status_code=400, detail="Debes incluir al menos una diapositiva en 'slides'.")
    ctx = _get_active_context()
    base_dir: Path = Path(ctx["carousels_dir"]).resolve()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    folder_name = _validate_slug(payload.project_slug) if payload.project_slug else f"carousel_{stamp}"
    out_dir = (base_dir / folder_name).resolve()
    if not _is_relative_safe(out_dir, base_dir):
        raise HTTPException(status_code=400, detail="project_slug inválido.")
    out_dir.mkdir(parents=True, exist_ok=True)
    effective_handle = payload.handle.strip() or ctx.get("handle", "")
    bg_resolved = _resolve_background_ref(payload.background_image, ctx)

    def _worker(reporter: JobReporter) -> Dict[str, Any]:
        total = len(payload.slides)
        reporter.update(10, f"Preparando renderizado de {total} diapositivas 4:5...")
        render_fn = mod.render_carousel_pngs
        sig = inspect.signature(render_fn)

        def _on_slide_progress(idx: int, total_slides: int, msg: str = "") -> None:
            pct = 10 + int((max(1, idx) / max(1, total_slides)) * 80)
            reporter.update(pct, msg or f"Renderizada lámina {idx}/{total_slides}")

        call_kwargs: Dict[str, Any] = {
            "slides": payload.slides,
            "theme": payload.theme,
            "accent_color": payload.accent_color,
            "handle": effective_handle,
            "output_dir": str(out_dir),
            "certify_rea": payload.certify_rea,
            "background_image": bg_resolved,
            "bg_blur": payload.bg_blur,
            "bg_overlay_opacity": payload.bg_overlay_opacity,
        }
        if "progress_callback" in sig.parameters:
            call_kwargs["progress_callback"] = _on_slide_progress

        res = _call_with_accepted_kwargs(render_fn, call_kwargs)
        if isinstance(res, dict):
            slides_out = res.get("slides") or res.get("files") or res.get("outputs") or []
            if isinstance(slides_out, list):
                enriched = []
                for idx, entry in enumerate(slides_out, start=1):
                    pct = 15 + int((idx / max(1, len(slides_out))) * 80)
                    if isinstance(entry, dict):
                        p_str = entry.get("absolute_path") or entry.get("path") or entry.get("file_path") or ""
                        if p_str:
                            entry["media_url"] = _file_to_media_url(Path(p_str), active_slug=ctx["slug"])
                        enriched.append(entry)
                    elif isinstance(entry, str):
                        p_obj = Path(entry)
                        enriched.append({
                            "path": entry,
                            "media_url": _file_to_media_url(p_obj, active_slug=ctx["slug"]),
                        })
                    reporter.update(pct, f"Verificada lámina {idx}/{len(slides_out)}")
                res["slides_media"] = enriched
            res["account_slug"] = ctx["slug"]
        return res

    job = job_manager.submit("carousel_render", f"Carrusel PNG ({len(payload.slides)} láminas)", _worker)
    return {"ok": True, "job_id": job["id"], "job": job}


@app.get("/api/covers/gallery")
def api_covers_gallery(limit: int = Query(100, ge=1, le=300)) -> Dict[str, Any]:
    ctx = _get_active_context()
    covers: List[Dict[str, Any]] = []
    carousels: List[Dict[str, Any]] = []
    if ctx["slug"]:
        covers.extend(_scan_dir_assets(Path(ctx["covers_dir"]), _IMAGE_EXTS, "accounts_covers", prefix=ctx["slug"], limit=limit))
        carousels.extend(_scan_dir_assets(Path(ctx["carousels_dir"]), _IMAGE_EXTS, "accounts_carousels", prefix=ctx["slug"], limit=limit))
    covers.extend(_scan_dir_assets(STATIC_MEDIA_BUCKETS["covers"], _IMAGE_EXTS, "covers", limit=limit))
    carousels.extend(_scan_dir_assets(STATIC_MEDIA_BUCKETS["carousels"], _IMAGE_EXTS, "carousels", limit=limit))
    return {
        "ok": True,
        "account_slug": ctx["slug"],
        "total_covers": len(covers),
        "total_carousels": len(carousels),
        "covers": covers[:limit],
        "carousels": carousels[:limit],
    }


# =====================================================================
# 7. VIDEO STUDIO (PRESETS, EXPORTS, YT-DLP, ESTILO, BUILD, RENDER SSE)
# =====================================================================

@app.get("/api/video/presets")
def api_video_presets(category: str = "all", query: Optional[str] = None) -> Dict[str, Any]:
    return get_motion_presets(category=category, query=query)


@app.get("/api/video/exports")
def api_video_exports(limit: int = Query(100, ge=1, le=300)) -> Dict[str, Any]:
    ctx = _get_active_context()
    exports: List[Dict[str, Any]] = []
    if ctx["slug"]:
        exports.extend(_scan_dir_assets(Path(ctx["exports_dir"]), _MEDIA_EXPORT_EXTS, "accounts_exports", prefix=ctx["slug"], limit=limit))
    exports.extend(_scan_dir_assets(STATIC_MEDIA_BUCKETS["exports"], _MEDIA_EXPORT_EXTS, "exports", limit=limit))
    audio_mixes = _scan_dir_assets(STATIC_MEDIA_BUCKETS["audio_mixes"], _MEDIA_EXPORT_EXTS, "audio_mixes", limit=limit)
    voice_previews = _scan_dir_assets(STATIC_MEDIA_BUCKETS["voice_previews"], _MEDIA_EXPORT_EXTS, "voice_previews", limit=limit)
    return {
        "ok": True,
        "account_slug": ctx["slug"],
        "total_exports": len(exports),
        "exports": exports[:limit],
        "audio_mixes": audio_mixes[:limit],
        "voice_previews": voice_previews[:limit],
    }


@app.post("/api/video/download-reference")
def api_video_download_reference(payload: VideoDownloadReferenceRequest) -> Dict[str, Any]:
    def _worker(reporter: JobReporter) -> Dict[str, Any]:
        reporter.update(15, f"Descargando vídeo de referencia con yt-dlp: {payload.url[:70]}")
        res = download_reference_video(
            url=payload.url,
            max_height=payload.max_height,
            timeout_seconds=payload.timeout_seconds,
            use_session_cookies=payload.use_session_cookies,
        )
        if isinstance(res, dict) and res.get("ok") and res.get("absolute_path"):
            res["media_url"] = _file_to_media_url(Path(res["absolute_path"]))
        reporter.update(90, "Descarga finalizada.")
        return res

    job = job_manager.submit("download_reference", "Descargar referencia (yt-dlp)", _worker)
    return {"ok": True, "job_id": job["id"], "job": job}


@app.post("/api/video/analyze-style")
def api_video_analyze_style(payload: VideoAnalyzeStyleRequest) -> Dict[str, Any]:
    safe_ref_dir: Optional[str] = None
    if payload.reference_dir:
        safe_ref_dir = str(_validate_local_input_path(payload.reference_dir, "reference_dir"))

    def _worker(reporter: JobReporter) -> Dict[str, Any]:
        reporter.update(20, "Analizando paleta, ritmo de cortes y LUFS en style_reference/...")
        res = analyze_style_references(
            reference_dir=safe_ref_dir,
            write_rules=payload.write_rules,
            scene_threshold=payload.scene_threshold,
        )
        reporter.update(90, "Perfil de estilo actualizado.")
        return res

    job = job_manager.submit("analyze_style", "Análisis de estilo (FFmpeg)", _worker)
    return {"ok": True, "job_id": job["id"], "job": job}


@app.post("/api/video/build")
def api_video_build(payload: VideoBuildRequest) -> Dict[str, Any]:
    safe_audio: Optional[str] = None
    if payload.audio_path:
        safe_audio = str(_validate_local_input_path(payload.audio_path, "audio_path"))

    def _worker(reporter: JobReporter) -> Dict[str, Any]:
        reporter.update(15, f"Construyendo proyecto HyperFrames '{payload.title}' (Edge TTS + Whisper)...")
        res = build_reel_project(
            title=payload.title,
            script_text=payload.script_text,
            audio_path=safe_audio,
            hook_text=payload.hook_text,
            badge=payload.badge,
            cta_text=payload.cta_text,
            voice=payload.voice,
            whisper_model=payload.whisper_model,
            language=payload.language,
            project_slug=payload.project_slug,
        )
        reporter.update(90, "Proyecto HyperFrames generado.")
        return res

    job = job_manager.submit("video_build", f"Build Reel: {payload.title[:40]}", _worker)
    return {"ok": True, "job_id": job["id"], "job": job}


@app.post("/api/video/render")
def api_video_render(payload: VideoRenderRequest) -> Dict[str, Any]:
    proj_path = _validate_local_input_path(payload.project_dir, "project_dir")
    ctx = _get_active_context()
    out_mp4: Optional[str] = None
    if payload.output_filename:
        safe_name = _sanitize_output_filename(payload.output_filename, ".mp4")
        exp_dir = Path(ctx["exports_dir"]).resolve()
        exp_dir.mkdir(parents=True, exist_ok=True)
        out_file = (exp_dir / safe_name).resolve()
        if not _is_relative_safe(out_file, exp_dir):
            raise HTTPException(status_code=400, detail="Nombre de archivo inválido para renderizado.")
        out_mp4 = str(out_file)

    def _worker(reporter: JobReporter) -> Dict[str, Any]:
        reporter.update(15, f"Renderizando MP4 1080x1920 con HyperFrames ({payload.quality})...")
        res = render_reel_project(
            project_dir=str(proj_path),
            output_mp4=out_mp4,
            fps=payload.fps,
            quality=payload.quality,
            run_lint=payload.run_lint,
            fail_on_lint_error=payload.fail_on_lint_error,
        )
        if isinstance(res, dict) and res.get("ok") and res.get("output_mp4"):
            res["media_url"] = _file_to_media_url(Path(res["output_mp4"]), active_slug=ctx["slug"])
        reporter.update(95, "Render MP4 y auditoría REA finalizados.")
        return res

    job = job_manager.submit("video_render", f"Render MP4: {proj_path.name}", _worker)
    return {"ok": True, "job_id": job["id"], "job": job}


# =====================================================================
# 8. RADAR LOCAL DE REFERENTES (SCOPED A CUENTA ACTIVA + ANALYTICS DB)
# =====================================================================

@app.get("/api/radar")
def api_radar_list() -> Dict[str, Any]:
    ctx = _get_active_context()
    radar_path = str(Path(ctx["radar_json"]).resolve())
    res = manage_radar(action="list", radar_path=radar_path)
    if isinstance(res, dict):
        res["account_slug"] = ctx["slug"]
    return res


@app.post("/api/radar")
def api_radar_add(payload: RadarAddRequest) -> Dict[str, Any]:
    ctx = _get_active_context()
    radar_path = str(Path(ctx["radar_json"]).resolve())
    handle = _validate_handle(payload.handle)
    res = manage_radar(
        action="add",
        handle=handle,
        category=payload.category,
        notes=payload.notes,
        radar_path=radar_path,
    )
    if not isinstance(res, dict) or not res.get("ok"):
        raise HTTPException(status_code=400, detail=(res or {}).get("error", "No se pudo añadir cuenta al radar."))
    res["account_slug"] = ctx["slug"]
    return res


@app.delete("/api/radar/{handle}")
def api_radar_remove(handle: str) -> Dict[str, Any]:
    ctx = _get_active_context()
    radar_path = str(Path(ctx["radar_json"]).resolve())
    clean_handle = _validate_handle(handle)
    res = manage_radar(action="remove", handle=clean_handle, radar_path=radar_path)
    if not isinstance(res, dict) or not res.get("ok"):
        raise HTTPException(status_code=400, detail=(res or {}).get("error", "No se pudo eliminar del radar."))
    res["account_slug"] = ctx["slug"]
    return res


@app.post("/api/radar/scan")
def api_radar_scan(payload: RadarScanRequest = Body(default_factory=RadarScanRequest)) -> Dict[str, Any]:
    ctx = _get_active_context()
    radar_path = str(Path(ctx["radar_json"]).resolve())
    db_path = str(Path(ctx["analytics_db"]).resolve()) if ctx.get("analytics_db") else None
    clean_handle = _validate_handle(payload.handle) if payload.handle else None

    def _worker(reporter: JobReporter) -> Dict[str, Any]:
        target_desc = f"@{clean_handle}" if clean_handle else "todas las cuentas del radar"
        reporter.update(15, f"Escaneando {target_desc} en vivo con Obscura...")
        res = manage_radar(
            action="scan",
            handle=clean_handle,
            limit=payload.limit,
            radar_path=radar_path,
        )
        if not isinstance(res, dict) or not res.get("ok"):
            return res if isinstance(res, dict) else {"ok": False, "error": "Fallo en escaneo del radar."}

        recorded_snapshots = 0
        recorded_reels = 0
        analytics_mod = _import_analytics_module()
        if analytics_mod is not None:
            reporter.update(75, "Registrando snapshots y outliers en base de analítica...")
            for item in res.get("results", []):
                if not isinstance(item, dict) or not item.get("ok"):
                    continue
                h = item.get("handle", "")
                snap = item.get("snapshot") or {}
                if hasattr(analytics_mod, "record_profile_snapshot"):
                    try:
                        notes_parts = ["source=radar_scan"]
                        reels_count_val = snap.get("reels_count")
                        if reels_count_val is not None:
                            notes_parts.append(f"reels_count={reels_count_val}")
                        _call_with_accepted_kwargs(
                            analytics_mod.record_profile_snapshot,
                            {
                                "handle": h,
                                "median_views": snap.get("median_views"),
                                "outliers_count": snap.get("outliers_count") or 0,
                                "notes": "; ".join(notes_parts),
                                "db_path": db_path,
                            },
                        )
                        recorded_snapshots += 1
                    except Exception as exc:
                        reporter.log(f"Aviso snapshot @{h}: {exc}")
                if hasattr(analytics_mod, "record_reel_metrics"):
                    outliers = [r for r in (snap.get("top_outliers") or []) if isinstance(r, dict)]
                    if outliers:
                        reel_rows = [
                            {
                                "url": reel.get("url", ""),
                                "views": reel.get("views", 0),
                                "outlier_multiple": reel.get("multiplo_outlier"),
                                "hook": reel.get("hook", ""),
                                "formula": reel.get("formula_gancho", ""),
                                "is_outlier": reel.get("es_outlier_real", False),
                            }
                            for reel in outliers
                        ]
                        try:
                            rm_res = _call_with_accepted_kwargs(
                                analytics_mod.record_reel_metrics,
                                {
                                    "handle": h,
                                    "reels": reel_rows,
                                    "median_views": snap.get("median_views"),
                                    "db_path": db_path,
                                },
                            )
                            if isinstance(rm_res, dict) and rm_res.get("ok"):
                                recorded_reels += int(rm_res.get("inserted", len(reel_rows)))
                            else:
                                recorded_reels += len(reel_rows)
                        except Exception as exc:
                            reporter.log(f"Aviso reels @{h}: {exc}")

        res["account_slug"] = ctx["slug"]
        res["analytics_recorded"] = {
            "snapshots": recorded_snapshots,
            "reels": recorded_reels,
        }
        reporter.update(95, "Escaneo del radar completado.")
        return res

    job = job_manager.submit("radar_scan", "Escaneo en vivo del Radar", _worker)
    return {"ok": True, "job_id": job["id"], "job": job}


# =====================================================================
# 9. ANALÍTICA HISTÓRICA Y EXPORTACIÓN CSV (LAZY: engine.analytics_store)
# =====================================================================

@app.get("/api/analytics")
def api_get_analytics(
    handle: Optional[str] = None,
    limit: int = Query(50, ge=1, le=500),
) -> Any:
    mod = _require_module(_import_analytics_module(), "engine.analytics_store")
    ctx = _get_active_context()
    db_path = str(Path(ctx["analytics_db"]).resolve()) if ctx.get("analytics_db") else None
    clean_handle = _validate_handle(handle) if handle else None
    return _call_with_accepted_kwargs(
        mod.get_analytics_summary,
        {"handle": clean_handle, "limit": limit, "db_path": db_path},
    )


@app.post("/api/analytics/snapshot")
def api_record_analytics_snapshot(payload: AnalyticsSnapshotRequest) -> Dict[str, Any]:
    mod = _require_module(_import_analytics_module(), "engine.analytics_store")
    ctx = _get_active_context()
    db_path = str(Path(ctx["analytics_db"]).resolve()) if ctx.get("analytics_db") else None
    effective_handle = _validate_handle(payload.handle or ctx.get("handle") or "")
    snap_res = _call_with_accepted_kwargs(
        mod.record_profile_snapshot,
        {
            "handle": effective_handle,
            "followers": payload.followers,
            "following": payload.following,
            "posts_count": payload.posts_count,
            "audit_score": payload.audit_score,
            "median_views": payload.median_views,
            "outliers_count": payload.outliers_count,
            "notes": payload.notes,
            "db_path": db_path,
        },
    )
    if not isinstance(snap_res, dict) or not snap_res.get("ok"):
        raise HTTPException(
            status_code=400,
            detail=(snap_res or {}).get("error", "No se pudo registrar el snapshot de analítica."),
        )
    reels_saved = 0
    if payload.reels and hasattr(mod, "record_reel_metrics"):
        valid_reels = [r for r in payload.reels if isinstance(r, dict)]
        if valid_reels:
            rm_res = _call_with_accepted_kwargs(
                mod.record_reel_metrics,
                {
                    "handle": effective_handle,
                    "reels": valid_reels,
                    "median_views": payload.median_views,
                    "db_path": db_path,
                },
            )
            if isinstance(rm_res, dict) and rm_res.get("ok"):
                reels_saved = int(rm_res.get("inserted", len(valid_reels)))
            else:
                reels_saved = len(valid_reels)
    return {
        "ok": True,
        "handle": effective_handle,
        "snapshot": snap_res,
        "reels_saved": reels_saved,
    }


@app.get("/api/analytics/export-csv")
def api_analytics_export_csv(
    table: str = "all",
    handle: Optional[str] = None,
) -> FileResponse:
    mod = _require_module(_import_analytics_module(), "engine.analytics_store")
    ctx = _get_active_context()
    db_path = str(Path(ctx["analytics_db"]).resolve()) if ctx.get("analytics_db") else None
    clean_handle = _validate_handle(handle) if handle else None
    raw_table = (table or "all").strip().lower()
    table_aliases = {
        "profile_snapshots": "snapshots",
        "reel_metrics": "reels",
    }
    safe_table = table_aliases.get(raw_table, re.sub(r"[^a-zA-Z0-9_-]+", "_", raw_table) or "all")
    export_dir = Path(tempfile.gettempdir()) / "mcp_instagram_csv"
    export_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = (export_dir / f"analytics_{safe_table}_{stamp}_{uuid.uuid4().hex[:6]}.csv").resolve()
    res = _call_with_accepted_kwargs(
        mod.export_analytics_csv,
        {
            "table": safe_table,
            "handle": clean_handle,
            "output_path": str(out_file),
            "db_path": db_path,
        },
    )
    csv_path = out_file
    if isinstance(res, dict):
        if res.get("ok") is False:
            raise HTTPException(status_code=400, detail=res.get("error", "Error exportando CSV."))
        returned_path = res.get("output_path") or res.get("path") or res.get("csv_path")
        if returned_path:
            csv_path = Path(returned_path).resolve()
    elif isinstance(res, (str, Path)):
        csv_path = Path(res).resolve()

    if not csv_path.is_file():
        raise HTTPException(status_code=404, detail="No se generó el archivo CSV solicitado.")
    return FileResponse(
        path=str(csv_path),
        filename=csv_path.name,
        media_type="text/csv; charset=utf-8",
        background=BackgroundTask(_cleanup_temp_csv, csv_path, export_dir),
    )


# =====================================================================
# 10. FRONTEND SPA ESTÁTICO (SI EXISTE web/frontend/dist)
# =====================================================================

if FRONTEND_DIST_DIR.is_dir() and (FRONTEND_DIST_DIR / "index.html").is_file():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="frontend-assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str) -> Response:
        if full_path.startswith("api/") or full_path == "api":
            return JSONResponse(status_code=404, content={"detail": "API endpoint not found."})
        candidate = (FRONTEND_DIST_DIR / full_path).resolve()
        if full_path and _is_relative_safe(candidate, FRONTEND_DIST_DIR) and candidate.is_file():
            return FileResponse(path=str(candidate))
        return FileResponse(path=str(FRONTEND_DIST_DIR / "index.html"))

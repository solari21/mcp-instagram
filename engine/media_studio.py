"""
engine/media_studio.py - Extensiones open-source (clean-room) para MCP Instagram.

Capacidades implementadas con código propio y librerías de código abierto:
  1. Descarga de vídeos de referencia (yt-dlp, Unlicense) -> `video_studio/style_reference/`.
  2. Catálogo y previsualización de voces neuronales gratuitas (edge-tts, LGPL/GPL-3.0).
  3. Mezcla de audio profesional con auto-ducking y normalización LUFS (FFmpeg, GPL).
  4. Generador programático de portadas 9:16, 4:5 y 1:1 con zonas seguras (Pillow).
  5. Radar local de referentes y outliers (JSON persistente + Obscura + swipe_analyzer).
  6. Catálogo de presets de movimiento/estilo y referencias open-source (MIT/Apache-2.0).
"""

from __future__ import annotations

import base64
import ipaddress
import json
import math
import os
import re
import shutil
import socket
import subprocess
import tempfile
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from .video_engine import (
    DEFAULT_STUDIO_DIR,
    DEFAULT_VOICE,
    PROJECT_ROOT,
    _portable_path,
    _sha256_file,
    _slugify,
    generate_voiceover_edge_tts,
    probe_media,
    resolve_ffmpeg_bin,
)

try:
    _MADRID_TZ = ZoneInfo("Europe/Madrid")
except Exception:
    _MADRID_TZ = None

DEFAULT_RADAR_PATH = PROJECT_ROOT / "data" / "radar.json"
DEFAULT_STORAGE_STATE_PATH = Path(
    os.environ.get("INSTAGRAM_STORAGE_STATE_FILE", str(PROJECT_ROOT / "instagram_storage_state.json"))
)
DEFAULT_COVERS_DIR = DEFAULT_STUDIO_DIR / "covers"
DEFAULT_BACKGROUNDS_DIR = DEFAULT_STUDIO_DIR / "backgrounds"
DEFAULT_GEMINI_IMAGE_MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-nano-banana-2.1")
DEFAULT_AUDIO_MIX_DIR = DEFAULT_STUDIO_DIR / "audio_mixes"
DEFAULT_REFERENCE_DIR = DEFAULT_STUDIO_DIR / "style_reference"

_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_HANDLE_RE = re.compile(r"^[A-Za-z0-9._]{1,30}$")

COVER_FORMATS: Dict[str, Tuple[int, int, str]] = {
    "reel": (1080, 1920, "9:16"),
    "carousel": (1080, 1350, "4:5"),
    "square": (1080, 1080, "1:1"),
}

RECOMMENDED_VOICES: List[str] = [
    "es-ES-AlvaroNeural",
    "es-ES-ElviraNeural",
    "es-ES-XimenaNeural",
    "es-MX-JorgeNeural",
    "es-MX-DaliaNeural",
    "es-AR-TomasNeural",
    "es-AR-ElenaNeural",
    "en-US-AndrewMultilingualNeural",
    "en-US-AriaNeural",
]

MOTION_PRESETS: List[Dict[str, Any]] = [
    {
        "id": "snap-hook-vertical",
        "name": "Gancho Rápido Vertical",
        "category": "hook",
        "engine": "hyperframes",
        "pacing_shot_s": 1.8,
        "transition": "snap_blur_in",
        "caption_style": "active_word_highlight",
        "ffmpeg_hint": "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920",
        "description": "Entrada de alto impacto en los primeros 3 s con titular de contraste y subtítulo palabra a palabra.",
        "oss_ref": "heygen-com/hyperframes (Apache-2.0)",
    },
    {
        "id": "editorial-carousel-cover",
        "name": "Portada Editorial 4:5",
        "category": "cover",
        "engine": "pillow",
        "aspect_ratio": "4:5",
        "bg_style": "dark_grid",
        "accent_color": "#22D3EE",
        "description": "Portada limpia de 6 palabras con retícula sutil y badge superior para máximo CTR en el feed.",
        "oss_ref": "Implementación propia (Pillow)",
    },
    {
        "id": "podcast-audio-duck",
        "name": "Voz Principal + Música con Ducking",
        "category": "audio",
        "engine": "ffmpeg",
        "target_lufs": -14.0,
        "music_volume": 0.16,
        "ducking": True,
        "ffmpeg_hint": "sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350,loudnorm=I=-14:TP=-1.5:LRA=11",
        "description": "Atenúa automáticamente la base musical cuando entra la voz y normaliza a -14 LUFS para Instagram.",
        "oss_ref": "FFmpeg (GPL) + Leonxlnx/earshot (MIT, referencia)",
    },
    {
        "id": "line-diagram-explainer",
        "name": "Esquema Técnico en Trazos",
        "category": "motion",
        "engine": "hyperframes",
        "pacing_shot_s": 2.8,
        "transition": "draw_stroke_reveal",
        "bg_style": "dark_grid",
        "description": "Explicaciones técnicas paso a paso con líneas vectoriales animadas y rótulos limpios.",
        "oss_ref": "cth9191/animate (MIT, referencia)",
    },
    {
        "id": "kinetic-shot-sequence",
        "name": "Secuencia Dinámica de Tomas",
        "category": "motion",
        "engine": "hyperframes",
        "pacing_shot_s": 2.1,
        "transition": "whip_zoom_ease",
        "description": "Alternancia de planos cortos (2 s) con zoom suave y texto cinético para sostener retención.",
        "oss_ref": "Vincentwei1021/video-shotcraft (Apache-2.0; nota: su demo usa Remotion con licencia aparte para >3 empleados)",
    },
    {
        "id": "retro-pixel-accent",
        "name": "Acento Pixel/Glitch Sutil",
        "category": "fx",
        "engine": "ffmpeg",
        "ffmpeg_hint": "rgbashift=rh=-2:bh=2,unsharp=3:3:0.6",
        "description": "Toque breve de aberración cromática para cortes en transiciones tech/gaming.",
        "oss_ref": "patch-gg/pixelfx (MIT, referencia)",
    },
    {
        "id": "anti-slop-story",
        "name": "Arco Narrativo sin Relleno",
        "category": "script",
        "engine": "text",
        "structure": ["Gancho concreto", "Tensión/Problema", "Evidencia numérica", "Giro/Aprendizaje", "CTA único"],
        "description": "Estructura narrativa directa pensada para combinarse con ig_humanize y ig_detect_ai.",
        "oss_ref": "yaxeen/storytelling-skills (MIT) + rediumvex/viral-hooks-skill (MIT) + heydamir/unslop (MIT)",
    },
]

OSS_ECOSYSTEM_REFERENCES: List[Dict[str, str]] = [
    {"repo": "heygen-com/hyperframes", "license": "Apache-2.0", "role": "Motor HTML/CSS/GSAP -> MP4 (ya integrado en video_studio)"},
    {"repo": "yt-dlp/yt-dlp", "license": "Unlicense", "role": "Descarga de vídeos de referencia para análisis"},
    {"repo": "rany2/edge-tts", "license": "LGPL/GPL-3.0", "role": "TTS neuronal gratuito (ya instalado en .venv-video)"},
    {"repo": "SYSTRAN/faster-whisper", "license": "MIT", "role": "Transcripción palabra a palabra (ya instalado en .venv-video)"},
    {"repo": "Vincentwei1021/video-shotcraft", "license": "Apache-2.0", "role": "Ideas de cámara/movimiento (ojo: Remotion tiene licencia comercial >3 empleados)"},
    {"repo": "cth9191/animate", "license": "MIT", "role": "Estilos de líneas, pizarra y diagramas animados"},
    {"repo": "patch-gg/pixelfx", "license": "MIT", "role": "Efectos visuales y transiciones ligeras"},
    {"repo": "Leonxlnx/earshot", "license": "MIT", "role": "Procesado/diseño de audio y SFX"},
    {"repo": "yaxeen/storytelling-skills", "license": "MIT", "role": "Estructuras narrativas para vídeo corto"},
    {"repo": "rediumvex/viral-hooks-skill", "license": "MIT", "role": "Fórmulas de ganchos de retención"},
    {"repo": "heydamir/unslop", "license": "MIT", "role": "Limpieza de estilo y muletillas de IA"},
]


def _now_madrid_iso() -> str:
    if _MADRID_TZ is not None:
        return datetime.now(_MADRID_TZ).isoformat(timespec="seconds")
    return datetime.now().isoformat(timespec="seconds")


def _find_yt_dlp() -> Optional[str]:
    found = shutil.which("yt-dlp")
    if found:
        return found
    userprofile = Path(os.environ.get("USERPROFILE", os.path.expanduser("~")))
    candidates = [
        userprofile / ".gemini" / "config" / "bin" / "yt-dlp.exe",
        PROJECT_ROOT / ".venv-video" / "Scripts" / "yt-dlp.exe",
    ]
    for cand in candidates:
        if cand.exists():
            return str(cand)
    return None


def _find_edge_tts() -> Optional[str]:
    found = shutil.which("edge-tts")
    if found:
        return found
    venv_exe = PROJECT_ROOT / ".venv-video" / "Scripts" / "edge-tts.exe"
    if venv_exe.exists():
        return str(venv_exe)
    return None


def _find_ffmpeg() -> Optional[str]:
    return resolve_ffmpeg_bin()


def _is_safe_http_url(url: str) -> Tuple[bool, str]:
    """Valida esquema http/https, ausencia de credenciales embebidas y bloquea IPs privadas/loopback/metadata (SSRF)."""
    try:
        parsed = urlparse((url or "").strip())
    except Exception:
        return False, "URL con sintaxis inválida."
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False, "Solo se permiten URLs públicas con esquema http:// o https://."
    if parsed.username or parsed.password:
        return False, "No se permiten credenciales embebidas en la URL."
    host = parsed.hostname.strip().lower()
    if host in {"localhost", "localhost.localdomain"} or host.endswith(".local"):
        return False, "Se bloqueó un host local por seguridad (SSRF)."
    try:
        infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80), proto=socket.IPPROTO_TCP)
    except socket.gaierror:
        return False, f"No se pudo resolver el host '{host}'."
    if not infos:
        return False, f"No se obtuvieron direcciones IP para '{host}'."
    for info in infos:
        ip_str = info[4][0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            return False, f"Dirección IP inválida devuelta para '{host}'."
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved or ip.is_unspecified:
            return False, f"Se bloqueó una dirección IP no pública ({ip}) por seguridad (SSRF)."
    return True, ""


def _resolve_safe_path(raw_path: str, allowed_roots: Optional[List[Path]] = None) -> Tuple[Optional[Path], str]:
    """Resuelve una ruta y verifica que esté contenida dentro de las raíces permitidas (proyecto o tmp)."""
    if not raw_path or not str(raw_path).strip():
        return None, "Ruta vacía."
    try:
        resolved = Path(raw_path).expanduser().resolve()
    except Exception as exc:
        return None, f"Ruta inválida: {exc}"
    roots = allowed_roots or [PROJECT_ROOT.resolve(), Path(tempfile.gettempdir()).resolve()]
    for root in roots:
        try:
            if resolved.is_relative_to(root):
                return resolved, ""
        except AttributeError:
            if str(resolved).lower().startswith(str(root).lower()):
                return resolved, ""
    return None, f"Ruta fuera de los directorios permitidos (proyecto o temporal): {resolved}"


def _safe_int(value: Any, default: int, min_val: int, max_val: int) -> Tuple[Optional[int], str]:
    try:
        num = int(value)
    except (TypeError, ValueError):
        return None, f"Valor entero inválido: {value!r}"
    return max(min_val, min(num, max_val)), ""


def _storage_state_to_netscape_cookies(storage_state_path: Path) -> Tuple[Optional[Path], str]:
    """
    Convierte un `instagram_storage_state.json` (formato Playwright/Obscura) a un archivo
    temporal en formato Netscape (`cookies.txt`) para `yt-dlp --cookies`.
    El llamador DEBE borrar siempre el archivo temporal en un bloque `finally`.
    """
    if not storage_state_path.is_file():
        return None, ""
    try:
        raw = json.loads(storage_state_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return None, f"No se pudo leer storage_state JSON: {exc}"

    cookies = raw.get("cookies", []) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
    if not isinstance(cookies, list) or not cookies:
        return None, ""

    lines = ["# Netscape HTTP Cookie File", "# Generated temporarily from instagram_storage_state.json"]
    written = 0
    for c in cookies:
        if not isinstance(c, dict):
            continue
        domain = str(c.get("domain") or "").strip()
        name = str(c.get("name") or "").strip()
        value = str(c.get("value") or "")
        if not domain or not name:
            continue
        if any(ch in domain or ch in name or ch in value for ch in ("\n", "\r", "\t")):
            continue
        include_subdomains = "TRUE" if domain.startswith(".") else "FALSE"
        path = str(c.get("path") or "/").strip() or "/"
        secure = "TRUE" if c.get("secure") else "FALSE"
        raw_exp = c.get("expires", c.get("expirationDate", 0))
        try:
            exp_int = int(float(raw_exp))
            if exp_int < 0:
                exp_int = 0
        except (TypeError, ValueError):
            exp_int = 0
        lines.append(f"{domain}\t{include_subdomains}\t{path}\t{secure}\t{exp_int}\t{name}\t{value}")
        written += 1

    if written == 0:
        return None, ""

    tmp_file = tempfile.NamedTemporaryFile(
        mode="w",
        prefix="ig_ytdlp_cookies_",
        suffix=".txt",
        encoding="utf-8",
        delete=False,
    )
    try:
        tmp_file.write("\n".join(lines) + "\n")
        tmp_file.flush()
    finally:
        tmp_file.close()
    return Path(tmp_file.name), ""


# =====================================================================
# 1. INGESTA DE VÍDEOS DE REFERENCIA (yt-dlp)
# =====================================================================

def download_reference_video(
    url: str,
    output_dir: Optional[str] = None,
    max_height: int = 1080,
    timeout_seconds: int = 180,
    use_session_cookies: bool = True,
    storage_state_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Descarga un vídeo público de referencia (Reel/Short/YouTube) con `yt-dlp`
    para alimentarlo en `ig_video_analyze_style` o `ig_video_transcribe`.
    Si `use_session_cookies=True` y existe `instagram_storage_state.json`, convierte
    temporalmente las cookies a formato Netscape (`--cookies`) y las borra en `finally`.
    """
    clean_url = (url or "").strip()
    url_ok, url_err = _is_safe_http_url(clean_url)
    if not url_ok:
        return {
            "ok": False,
            "error": f"URL inválida: {url_err}",
        }

    yt_dlp = _find_yt_dlp()
    if not yt_dlp:
        return {
            "ok": False,
            "error": "No se encontró `yt-dlp` en PATH ni en ~/.gemini/config/bin/yt-dlp.exe.",
        }

    height, h_err = _safe_int(max_height, 1080, 360, 2160)
    if height is None:
        return {"ok": False, "error": f"max_height inválido: {h_err}"}

    if output_dir:
        target_dir, dir_err = _resolve_safe_path(output_dir)
        if target_dir is None:
            return {"ok": False, "error": f"output_dir bloqueado: {dir_err}"}
    else:
        target_dir = DEFAULT_REFERENCE_DIR
    target_dir.mkdir(parents=True, exist_ok=True)

    out_tmpl = str(target_dir / "ref_%(extractor)s_%(id)s.%(ext)s")
    fmt = f"bv*[height<={height}][ext=mp4]+ba[ext=m4a]/b[height<={height}][ext=mp4]/b[height<={height}]/b"

    cmd = [
        yt_dlp,
        "--no-playlist",
        "--no-warnings",
        "--proto", "https,http",
        "--merge-output-format", "mp4",
        "-f", fmt,
        "--write-info-json",
        "--print", "after_move:filepath",
        "-o", out_tmpl,
    ]

    temp_cookies_path: Optional[Path] = None
    cookies_used = False
    try:
        if use_session_cookies:
            if storage_state_path:
                state_path, sp_err = _resolve_safe_path(storage_state_path)
                if state_path is None:
                    return {"ok": False, "error": f"storage_state_path bloqueado: {sp_err}"}
            else:
                state_path = DEFAULT_STORAGE_STATE_PATH
            temp_cookies_path, ck_err = _storage_state_to_netscape_cookies(state_path)
            if temp_cookies_path is not None:
                cmd.extend(["--cookies", str(temp_cookies_path)])
                cookies_used = True
            elif ck_err:
                # No bloqueamos la descarga pública si el storage_state está dañado
                pass

        cmd.extend(["--", clean_url])

        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
            shell=False,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"Timeout ({timeout_seconds}s) descargando la referencia con yt-dlp."}
    except Exception as exc:
        return {"ok": False, "error": f"Error ejecutando yt-dlp: {exc}"}
    finally:
        if temp_cookies_path is not None:
            try:
                temp_cookies_path.unlink(missing_ok=True)
            except Exception:
                pass

    if proc.returncode != 0:
        err_tail = (proc.stderr or proc.stdout or "").strip()[-800:]
        return {
            "ok": False,
            "error": "yt-dlp devolvió error al descargar el vídeo.",
            "returncode": proc.returncode,
            "details": err_tail,
        }

    lines = [ln.strip() for ln in (proc.stdout or "").splitlines() if ln.strip()]
    media_path: Optional[Path] = None
    for ln in reversed(lines):
        cand = Path(ln)
        if cand.exists() and cand.is_file():
            media_path = cand.resolve()
            break

    if media_path is None:
        return {
            "ok": False,
            "error": "yt-dlp finalizó sin reportar un archivo descargado válido.",
            "stdout_tail": "\n".join(lines[-5:]),
        }

    info: Dict[str, Any] = {}
    info_json = media_path.with_suffix(".info.json")
    if info_json.exists():
        try:
            raw_info = json.loads(info_json.read_text(encoding="utf-8", errors="replace"))
            info = {
                "id": raw_info.get("id"),
                "title": raw_info.get("title"),
                "uploader": raw_info.get("uploader") or raw_info.get("channel"),
                "extractor": raw_info.get("extractor"),
                "duration_s": raw_info.get("duration"),
                "width": raw_info.get("width"),
                "height": raw_info.get("height"),
                "view_count": raw_info.get("view_count"),
                "like_count": raw_info.get("like_count"),
                "comment_count": raw_info.get("comment_count"),
            }
        except Exception:
            pass

    probe = probe_media(str(media_path)) if _find_ffmpeg() else {}
    return {
        "ok": True,
        "file_path": _portable_path(media_path),
        "absolute_path": str(media_path),
        "size_bytes": media_path.stat().st_size,
        "sha256": _sha256_file(media_path),
        "metadata": info,
        "probe": probe if isinstance(probe, dict) and not probe.get("error") else None,
        "cookies_used": cookies_used,
        "downloaded_at": _now_madrid_iso(),
        "next_step": "Ejecuta ig_video_analyze_style() para actualizar la guía de estilo o ig_video_transcribe() sobre este archivo.",
    }


# =====================================================================
# 2. CATÁLOGO Y PREVISUALIZACIÓN DE VOCES EDGE TTS
# =====================================================================

def list_edge_tts_voices(language: str = "es", limit: int = 50) -> Dict[str, Any]:
    """
    Lista las voces neuronales gratuitas disponibles en `edge-tts`, filtradas por idioma/locale.
    """
    edge_exe = _find_edge_tts()
    if not edge_exe:
        return {
            "ok": False,
            "error": "No se encontró `edge-tts` en PATH ni en .venv-video/Scripts/edge-tts.exe.",
        }

    try:
        proc = subprocess.run(
            [edge_exe, "--list-voices"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            shell=False,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "Timeout consultando voces de edge-tts."}
    except Exception as exc:
        return {"ok": False, "error": f"Error ejecutando edge-tts --list-voices: {exc}"}

    if proc.returncode != 0:
        return {
            "ok": False,
            "error": "edge-tts --list-voices falló.",
            "details": (proc.stderr or proc.stdout or "").strip()[-600:],
        }

    voices: List[Dict[str, str]] = []
    lang_filter = (language or "all").strip().lower()
    for line in (proc.stdout or "").splitlines():
        s = line.strip()
        if not s or s.startswith("Name") or s.startswith("---"):
            continue
        parts = re.split(r"\s{2,}", s)
        if not parts:
            continue
        name = parts[0].strip()
        if not name.endswith("Neural") and "-" not in name:
            continue
        gender = parts[1].strip() if len(parts) > 1 else ""
        categories = parts[2].strip() if len(parts) > 2 else ""
        personalities = parts[3].strip() if len(parts) > 3 else ""
        locale_parts = name.split("-")
        locale = "-".join(locale_parts[:2]) if len(locale_parts) >= 2 else ""

        if lang_filter not in {"all", "*", ""}:
            if not name.lower().startswith(lang_filter):
                continue

        voices.append({
            "short_name": name,
            "locale": locale,
            "gender": gender,
            "content_categories": categories,
            "voice_personalities": personalities,
            "recommended": name in RECOMMENDED_VOICES,
        })

    max_items, l_err = _safe_int(limit, 50, 1, 300)
    if max_items is None:
        return {"ok": False, "error": f"limit inválido: {l_err}"}
    return {
        "ok": True,
        "language_filter": language,
        "total_matched": len(voices),
        "returned": min(len(voices), max_items),
        "recommended": [v for v in RECOMMENDED_VOICES if lang_filter in {"all", "*", ""} or v.lower().startswith(lang_filter)],
        "voices": voices[:max_items],
    }


def preview_edge_tts_voice(
    voice: str = DEFAULT_VOICE,
    text: Optional[str] = None,
    output_path: Optional[str] = None,
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> Dict[str, Any]:
    """
    Genera una muestra breve en MP3 usando `edge-tts` para escuchar cómo suena una voz.
    """
    clean_voice = (voice or DEFAULT_VOICE).strip()
    if not text or not text.strip():
        if clean_voice.lower().startswith("en-"):
            sample_text = "This is a quick neural voice preview for your next Instagram Reel."
        else:
            sample_text = "Esta es una prueba rápida de voz neuronal para tu próximo Reel de Instagram."
    else:
        sample_text = text.strip()

    if output_path:
        safe_dest, path_err = _resolve_safe_path(output_path)
        if safe_dest is None:
            return {"ok": False, "error": f"output_path bloqueado: {path_err}"}
        dest = str(safe_dest)
    else:
        preview_dir = DEFAULT_STUDIO_DIR / "voice_previews"
        preview_dir.mkdir(parents=True, exist_ok=True)
        dest = str(preview_dir / f"preview_{_slugify(clean_voice)}.mp3")

    res = generate_voiceover_edge_tts(
        text=sample_text,
        output_path=dest,
        voice=clean_voice,
        rate=rate,
        pitch=pitch,
    )
    if isinstance(res, dict):
        res["preview_voice"] = clean_voice
        res["sample_text"] = sample_text
    return res


# =====================================================================
# 3. MEZCLA DE AUDIO PROFESIONAL CON DUCKING + LOUDNORM (FFmpeg)
# =====================================================================

def mix_audio_with_ducking(
    voice_path: str,
    music_path: str,
    output_path: Optional[str] = None,
    music_volume: float = 0.16,
    ducking: bool = True,
    target_lufs: float = -14.0,
    fade_out_seconds: float = 1.5,
) -> Dict[str, Any]:
    """
    Mezcla una pista de voz con música de fondo usando FFmpeg:
      - Ajusta la música al largo exacto de la voz (con bucle si es más corta).
      - Aplica auto-ducking (`sidechaincompress`) cuando hay voz activa.
      - Normaliza el volumen integrado con `loudnorm` (-14 LUFS por defecto).
    """
    ffmpeg = _find_ffmpeg()
    if not ffmpeg:
        return {"ok": False, "error": "No se encontró `ffmpeg` en PATH."}

    v_path = Path(voice_path).expanduser().resolve()
    m_path = Path(music_path).expanduser().resolve()
    if not v_path.is_file():
        return {"ok": False, "error": f"No existe el archivo de voz: {voice_path}"}
    if not m_path.is_file():
        return {"ok": False, "error": f"No existe el archivo de música: {music_path}"}

    v_probe = probe_media(str(v_path))
    if not isinstance(v_probe, dict) or v_probe.get("error"):
        return {"ok": False, "error": "No se pudo leer la pista de voz con ffprobe.", "details": v_probe}
    if not v_probe.get("has_audio"):
        return {"ok": False, "error": f"La pista de voz no contiene stream de audio: {voice_path}"}

    m_probe = probe_media(str(m_path))
    if not isinstance(m_probe, dict) or m_probe.get("error"):
        return {"ok": False, "error": "No se pudo leer la pista de música con ffprobe.", "details": m_probe}
    if not m_probe.get("has_audio"):
        return {"ok": False, "error": f"La pista de música no contiene stream de audio: {music_path}"}

    duration = float(v_probe.get("duration_sec") or 0.0)
    if duration <= 0.1:
        return {"ok": False, "error": f"Duración de voz inválida ({duration}s)."}

    try:
        raw_vol = float(music_volume)
        raw_lufs = float(target_lufs)
        raw_fade = float(fade_out_seconds)
    except (TypeError, ValueError):
        return {"ok": False, "error": "music_volume, target_lufs y fade_out_seconds deben ser numéricos."}
    if not (math.isfinite(raw_vol) and math.isfinite(raw_lufs) and math.isfinite(raw_fade)):
        return {"ok": False, "error": "music_volume, target_lufs y fade_out_seconds deben ser valores finitos."}

    vol = max(0.01, min(raw_vol, 1.5))
    lufs = max(-30.0, min(raw_lufs, -6.0))
    fade = max(0.0, min(raw_fade, duration * 0.5))
    fade_start = max(0.0, duration - fade)

    if output_path:
        out_file, path_err = _resolve_safe_path(output_path)
        if out_file is None:
            return {"ok": False, "error": f"output_path bloqueado: {path_err}"}
    else:
        DEFAULT_AUDIO_MIX_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_file = DEFAULT_AUDIO_MIX_DIR / f"mix_{_slugify(v_path.stem)}_{stamp}.mp3"
    out_file.parent.mkdir(parents=True, exist_ok=True)

    fade_filter = f",afade=t=out:st={fade_start:.2f}:d={fade:.2f}" if fade > 0 else ""

    if ducking:
        filter_complex = (
            f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo,asplit=2[v_main][v_sc];"
            f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"volume={vol:.3f}{fade_filter}[m_bed];"
            f"[m_bed][v_sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[m_duck];"
            f"[v_main][m_duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            f"loudnorm=I={lufs:.1f}:TP=-1.5:LRA=11[aout]"
        )
    else:
        filter_complex = (
            f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo[v_main];"
            f"[1:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{duration:.3f},asetpts=PTS-STARTPTS,"
            f"volume={vol:.3f}{fade_filter}[m_bed];"
            f"[v_main][m_bed]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            f"loudnorm=I={lufs:.1f}:TP=-1.5:LRA=11[aout]"
        )

    cmd = [
        ffmpeg, "-y",
        "-i", str(v_path),
        "-stream_loop", "-1",
        "-i", str(m_path),
        "-filter_complex", filter_complex,
        "-map", "[aout]",
        "-t", f"{duration:.3f}",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        "-ar", "44100",
        str(out_file),
    ]

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            shell=False,
        )
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "Timeout ejecutando mezcla de audio FFmpeg."}
    except Exception as exc:
        return {"ok": False, "error": f"Error ejecutando FFmpeg: {exc}"}

    if proc.returncode != 0 or not out_file.exists():
        return {
            "ok": False,
            "error": "FFmpeg no pudo generar la mezcla de audio.",
            "details": (proc.stderr or "").strip()[-800:],
        }

    out_probe = probe_media(str(out_file))
    dur_val = round(float(out_probe.get("duration_sec") or duration), 3)
    return {
        "ok": True,
        "output_path": _portable_path(out_file),
        "absolute_path": str(out_file),
        "size_bytes": out_file.stat().st_size,
        "duration_sec": dur_val,
        "duration_seconds": dur_val,
        "ducking": bool(ducking),
        "music_volume": vol,
        "target_lufs": lufs,
        "fade_out_seconds": fade,
        "probe": out_probe if isinstance(out_probe, dict) and not out_probe.get("error") else None,
        "created_at": _now_madrid_iso(),
    }


# =====================================================================
# 4. GENERADOR PROGRAMÁTICO DE PORTADAS 9:16 / 4:5 / 1:1 (Pillow)
# =====================================================================

def _hex_to_rgb(hex_color: str, fallback: Tuple[int, int, int] = (34, 211, 238)) -> Tuple[int, int, int]:
    if not _HEX_COLOR_RE.match(hex_color or ""):
        return fallback
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _load_ttf_font(size: int, bold: bool = False):
    from PIL import ImageFont

    windir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    candidates = (
        ["segoeuib.ttf", "arialbd.ttf", "calibrib.ttf", "bahnschrift.ttf", "DejaVuSans-Bold.ttf"]
        if bold
        else ["segoeui.ttf", "arial.ttf", "calibri.ttf", "bahnschrift.ttf", "DejaVuSans.ttf"]
    )
    for name in candidates:
        p = windir / name
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def _truncate_to_width(draw, text: str, font, max_width: int, add_ellipsis: bool = True) -> str:
    suffix = "…" if add_ellipsis else ""
    candidate = text.rstrip()
    bbox = draw.textbbox((0, 0), candidate + suffix, font=font)
    if bbox[2] - bbox[0] <= max_width:
        return candidate + suffix
    while len(candidate) > 1:
        candidate = candidate[:-1].rstrip()
        bbox = draw.textbbox((0, 0), candidate + suffix, font=font)
        if bbox[2] - bbox[0] <= max_width:
            return candidate + suffix
    return suffix or text[:1]


def _wrap_text(draw, text: str, font, max_width: int, max_lines: int = 4) -> List[str]:
    words = text.split()
    if not words:
        return []
    limit_lines = max(1, int(max_lines))
    if limit_lines == 1:
        joined = " ".join(words)
        bbox = draw.textbbox((0, 0), joined, font=font)
        if bbox[2] - bbox[0] <= max_width:
            return [joined]
        return [_truncate_to_width(draw, joined, font, max_width, add_ellipsis=True)]

    lines: List[str] = []
    idx = 0
    while idx < len(words):
        current = words[idx]
        idx += 1
        while idx < len(words):
            trial = f"{current} {words[idx]}"
            bbox = draw.textbbox((0, 0), trial, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current = trial
                idx += 1
            else:
                break
        if len(lines) == limit_lines - 1:
            if idx < len(words):
                current = current + " " + " ".join(words[idx:])
                lines.append(_truncate_to_width(draw, current, font, max_width, add_ellipsis=True))
            else:
                bbox = draw.textbbox((0, 0), current, font=font)
                if bbox[2] - bbox[0] > max_width:
                    lines.append(_truncate_to_width(draw, current, font, max_width, add_ellipsis=True))
                else:
                    lines.append(current)
            return lines
        bbox = draw.textbbox((0, 0), current, font=font)
        if bbox[2] - bbox[0] > max_width:
            current = _truncate_to_width(draw, current, font, max_width, add_ellipsis=True)
        lines.append(current)
    return lines


def generate_cover_image(
    title: str,
    subtitle: str = "",
    format_type: str = "reel",
    accent_color: str = "#22D3EE",
    bg_style: str = "dark_grid",
    badge: str = "",
    footer: str = "",
    output_path: Optional[str] = None,
    background_image: Optional[str] = None,
    bg_blur: int = 0,
    bg_overlay_opacity: float = 0.58,
) -> Dict[str, Any]:
    """
    Genera una portada profesional PNG en 1080x1920 (`reel`), 1080x1350 (`carousel`)
    o 1080x1080 (`square`) con zonas seguras para la cuadrícula de Instagram.
    Soporta imagen de fondo personalizada (`background_image`) con desenfoque
    (`bg_blur`) y oscurecido de contraste (`bg_overlay_opacity`).
    """
    try:
        from PIL import Image, ImageDraw, ImageFilter, ImageOps
    except ImportError:
        return {"ok": False, "error": "Pillow no está instalado en el entorno Python actual."}

    clean_title = (title or "").strip()
    if not clean_title:
        return {"ok": False, "error": "El título de la portada no puede estar vacío."}

    fmt_key = (format_type or "reel").strip().lower()
    if fmt_key not in COVER_FORMATS:
        return {"ok": False, "error": f"Formato no soportado: {format_type}. Usa reel, carousel o square."}

    width, height, ratio_str = COVER_FORMATS[fmt_key]
    accent_rgb = _hex_to_rgb(accent_color, (34, 211, 238))
    style = (bg_style or "dark_grid").strip().lower()

    if style == "bold_contrast":
        bg_top = (15, 23, 42)
        bg_bot = (2, 6, 23)
    elif style == "midnight_minimal":
        bg_top = (17, 24, 39)
        bg_bot = (9, 13, 22)
    else:
        style = "dark_grid"
        bg_top = (11, 15, 26)
        bg_bot = (20, 27, 45)

    img = Image.new("RGB", (width, height), bg_top)
    draw = ImageDraw.Draw(img, "RGBA")

    used_bg_image = False
    if background_image and str(background_image).strip():
        bg_path, bg_err = _resolve_safe_path(str(background_image))
        if bg_path is None or not bg_path.is_file():
            return {"ok": False, "error": f"Imagen de fondo inválida: {bg_err or background_image}"}
        try:
            with Image.open(bg_path) as raw_bg:
                fitted = ImageOps.fit(raw_bg.convert("RGB"), (width, height), method=Image.Resampling.LANCZOS)
            blur_radius = max(0, min(int(bg_blur or 0), 32))
            if blur_radius > 0:
                fitted = fitted.filter(ImageFilter.GaussianBlur(radius=blur_radius))
            img.paste(fitted, (0, 0))
            draw = ImageDraw.Draw(img, "RGBA")
            scrim_op = max(0.0, min(float(bg_overlay_opacity if bg_overlay_opacity is not None else 0.58), 0.92))
            scrim_alpha = int(round(scrim_op * 255))
            draw.rectangle([(0, 0), (width, height)], fill=(6, 10, 20, scrim_alpha))
            used_bg_image = True
        except Exception as exc:
            return {"ok": False, "error": f"No se pudo procesar la imagen de fondo: {exc}"}
    else:
        # Gradiente vertical suave
        for y in range(height):
            t = y / max(1, height - 1)
            r = int(bg_top[0] * (1 - t) + bg_bot[0] * t)
            g = int(bg_top[1] * (1 - t) + bg_bot[1] * t)
            b = int(bg_top[2] * (1 - t) + bg_bot[2] * t)
            draw.line([(0, y), (width, y)], fill=(r, g, b))

    # Detalle geométrico / retícula
    if style == "dark_grid" and not used_bg_image:
        step = 90
        for x in range(0, width, step):
            draw.line([(x, 0), (x, height)], fill=(148, 163, 184, 22), width=1)
        for y in range(0, height, step):
            draw.line([(0, y), (width, y)], fill=(148, 163, 184, 22), width=1)

    # Halo superior sutil del color de acento
    for radius, alpha in [(520, 18), (380, 26), (240, 32)]:
        cx, cy = int(width * 0.5), int(height * 0.24)
        draw.ellipse((cx - radius, cy - radius, cx + radius, cy + radius), fill=(*accent_rgb, alpha))

    # Zona segura (en 9:16 protege el recorte central 4:5 del grid)
    safe_margin_x = 96
    safe_top = int(height * 0.20) if fmt_key == "reel" else 110
    safe_bottom = int(height * 0.80) if fmt_key == "reel" else height - 110
    content_w = width - safe_margin_x * 2

    if style == "bold_contrast":
        draw.rounded_rectangle(
            [safe_margin_x - 28, safe_top - 40, width - safe_margin_x + 28, safe_bottom + 20],
            radius=36,
            fill=(15, 23, 42, 220),
            outline=(*accent_rgb, 170),
            width=4,
        )

    # Barra de acento vertical/superior
    cursor_y = safe_top + 20
    if badge.strip():
        badge_font = _load_ttf_font(34, bold=True)
        b_text = badge.strip().upper()
        bb = draw.textbbox((0, 0), b_text, font=badge_font)
        bw, bh = bb[2] - bb[0] + 54, bb[3] - bb[1] + 28
        draw.rounded_rectangle(
            [safe_margin_x, cursor_y, safe_margin_x + bw, cursor_y + bh],
            radius=18,
            fill=(*accent_rgb, 36),
            outline=(*accent_rgb, 210),
            width=2,
        )
        draw.text((safe_margin_x + 27, cursor_y + 11), b_text, font=badge_font, fill=(*accent_rgb, 255))
        cursor_y += bh + 54
    else:
        draw.rounded_rectangle(
            [safe_margin_x, cursor_y, safe_margin_x + 120, cursor_y + 10],
            radius=5,
            fill=(*accent_rgb, 255),
        )
        cursor_y += 58

    # Título principal con ajuste automático
    title_size = 96 if len(clean_title) <= 32 else (80 if len(clean_title) <= 58 else 68)
    title_font = _load_ttf_font(title_size, bold=True)
    title_lines = _wrap_text(draw, clean_title, title_font, content_w, max_lines=5)
    line_gap = int(title_size * 1.16)
    for line in title_lines:
        draw.text((safe_margin_x, cursor_y), line, font=title_font, fill=(248, 250, 252, 255))
        cursor_y += line_gap

    # Subtítulo
    clean_sub = (subtitle or "").strip()
    if clean_sub:
        cursor_y += 30
        sub_font = _load_ttf_font(44, bold=False)
        sub_lines = _wrap_text(draw, clean_sub, sub_font, content_w, max_lines=3)
        for line in sub_lines:
            draw.text((safe_margin_x, cursor_y), line, font=sub_font, fill=(203, 213, 225, 255))
            cursor_y += 58

    # Pie / handle en zona segura inferior
    clean_footer = (footer or "").strip()
    if clean_footer:
        footer_font = _load_ttf_font(34, bold=True)
        draw.text((safe_margin_x, safe_bottom - 68), clean_footer, font=footer_font, fill=(*accent_rgb, 235))

    if output_path:
        out_file, path_err = _resolve_safe_path(output_path)
        if out_file is None:
            return {"ok": False, "error": f"output_path bloqueado: {path_err}"}
    else:
        DEFAULT_COVERS_DIR.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_file = DEFAULT_COVERS_DIR / f"cover_{fmt_key}_{_slugify(clean_title)[:28]}_{stamp}.png"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_file), format="PNG", optimize=True)

    return {
        "ok": True,
        "output_path": _portable_path(out_file),
        "absolute_path": str(out_file),
        "format": fmt_key,
        "aspect_ratio": ratio_str,
        "width": width,
        "height": height,
        "bg_style": style,
        "used_background_image": used_bg_image,
        "accent_color": accent_color if _HEX_COLOR_RE.match(accent_color or "") else "#22D3EE",
        "size_bytes": out_file.stat().st_size,
        "sha256": _sha256_file(out_file),
        "created_at": _now_madrid_iso(),
    }


def _resolve_gemini_api_key() -> str:
    """Resuelve GEMINI_API_KEY desde entorno o archivos .env locales sin exponer secretos."""
    key = (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()
    if key:
        return key
    candidates = [
        PROJECT_ROOT / ".env",
        Path(os.environ.get("USERPROFILE", os.path.expanduser("~"))) / ".gemini" / "config" / "gemini.env",
    ]
    for env_path in candidates:
        if not env_path.is_file():
            continue
        try:
            for raw_line in env_path.read_text(encoding="utf-8", errors="replace").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                if k.strip() in {"GEMINI_API_KEY", "GOOGLE_API_KEY"}:
                    val = v.strip().strip('"').strip("'")
                    if val:
                        return val
        except Exception:
            continue
    return ""


def generate_gemini_background(
    prompt: str,
    aspect_ratio: str = "4:5",
    output_dir: Optional[str] = None,
    model: Optional[str] = None,
    timeout_seconds: int = 90,
) -> Dict[str, Any]:
    """
    Genera una imagen de fondo usando la API oficial REST de Gemini (`generateContent`
    con `responseModalities: ['TEXT', 'IMAGE']`). Requiere `GEMINI_API_KEY`.
    """
    clean_prompt = (prompt or "").strip()
    if not clean_prompt:
        return {"ok": False, "error": "El prompt para generar el fondo no puede estar vacío."}
    if len(clean_prompt) > 1000:
        return {"ok": False, "error": "El prompt supera el máximo permitido (1000 caracteres)."}

    api_key = _resolve_gemini_api_key()
    if not api_key:
        return {
            "ok": False,
            "missing_api_key": True,
            "error": (
                "Falta GEMINI_API_KEY. Añádela en el archivo .env del proyecto "
                "(GEMINI_API_KEY=tu_clave) o en variables de entorno para generar fondos con Gemini."
            ),
        }

    chosen_model = (model or os.environ.get("GEMINI_IMAGE_MODEL") or DEFAULT_GEMINI_IMAGE_MODEL).strip()
    if not re.match(r"^[A-Za-z0-9._-]+$", chosen_model):
        return {"ok": False, "error": f"Nombre de modelo Gemini inválido: {chosen_model}"}

    if output_dir:
        out_dir, d_err = _resolve_safe_path(output_dir)
        if out_dir is None:
            return {"ok": False, "error": f"output_dir bloqueado: {d_err}"}
    else:
        out_dir = DEFAULT_BACKGROUNDS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    ratio_label = aspect_ratio if aspect_ratio in {"9:16", "4:5", "1:1", "16:9"} else "4:5"
    full_prompt = (
        f"{clean_prompt}. "
        f"Aspect ratio {ratio_label}. Background photography/illustration suitable for social media text overlay: "
        "no text, no watermarks, no letters, clean composition with subtle dark moody tones."
    )

    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{chosen_model}:generateContent"
    payload = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": full_prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }).encode("utf-8")

    req = urllib.request.Request(
        endpoint,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=max(15, min(int(timeout_seconds), 180))) as resp:
            raw_body = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        err_text = exc.read().decode("utf-8", errors="replace")[:500] if exc.fp else str(exc)
        return {
            "ok": False,
            "error": f"Gemini API devolvió HTTP {exc.code}.",
            "details": err_text,
            "model": chosen_model,
        }
    except Exception as exc:
        return {"ok": False, "error": f"Error conectando con Gemini API: {exc}", "model": chosen_model}

    try:
        data = json.loads(raw_body)
    except json.JSONDecodeError:
        return {"ok": False, "error": "Respuesta JSON inválida de Gemini API."}

    img_b64 = None
    mime_type = "image/png"
    for cand in data.get("candidates", []) or []:
        parts = (cand.get("content") or {}).get("parts", []) or []
        for part in parts:
            inline = part.get("inlineData") or part.get("inline_data")
            if isinstance(inline, dict) and inline.get("data"):
                img_b64 = inline["data"]
                mime_type = str(inline.get("mimeType") or inline.get("mime_type") or "image/png")
                break
        if img_b64:
            break

    if not img_b64:
        return {
            "ok": False,
            "error": "Gemini respondió sin datos de imagen (prueba otro prompt o modelo).",
            "model": chosen_model,
        }

    try:
        raw_bytes = base64.b64decode(img_b64)
    except Exception as exc:
        return {"ok": False, "error": f"No se pudo decodificar la imagen base64 de Gemini: {exc}"}

    ext = ".jpg" if "jpeg" in mime_type.lower() or "jpg" in mime_type.lower() else (".webp" if "webp" in mime_type.lower() else ".png")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_file = out_dir / f"gemini_{_slugify(clean_prompt)[:28]}_{stamp}{ext}"
    out_file.write_bytes(raw_bytes)

    return {
        "ok": True,
        "filename": out_file.name,
        "file_path": _portable_path(out_file),
        "absolute_path": str(out_file),
        "size_bytes": out_file.stat().st_size,
        "mime_type": mime_type,
        "model": chosen_model,
        "aspect_ratio": ratio_label,
        "prompt": clean_prompt,
        "sha256": _sha256_file(out_file),
        "created_at": _now_madrid_iso(),
    }


# =====================================================================
# 5. RADAR LOCAL DE REFERENTES Y OUTLIERS
# =====================================================================

def _load_radar_data(radar_path: Path) -> Dict[str, Any]:
    if not radar_path.exists():
        return {"version": "1.0", "updated_at": _now_madrid_iso(), "accounts": []}
    try:
        data = json.loads(radar_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("accounts"), list):
            return data
    except Exception:
        pass
    # Respaldar archivo corrupto antes de inicializar uno nuevo
    try:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = radar_path.with_suffix(f".corrupt.{stamp}.bak")
        shutil.copy2(radar_path, backup)
    except Exception:
        pass
    return {"version": "1.0", "updated_at": _now_madrid_iso(), "accounts": []}


def _save_radar_data(radar_path: Path, data: Dict[str, Any]) -> None:
    radar_path.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = _now_madrid_iso()
    radar_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def manage_radar(
    action: str = "list",
    handle: Optional[str] = None,
    category: str = "general",
    notes: str = "",
    limit: int = 12,
    radar_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Gestiona un radar local persistente (`data/radar.json`) de cuentas de referencia.
    Acciones: `list`, `add`, `remove`, `scan`.
    """
    if radar_path:
        path, path_err = _resolve_safe_path(radar_path)
        if path is None:
            return {"ok": False, "error": f"radar_path bloqueado: {path_err}"}
    else:
        path = DEFAULT_RADAR_PATH
    act = (action or "list").strip().lower()
    data = _load_radar_data(path)
    accounts: List[Dict[str, Any]] = data.get("accounts", [])

    if act == "list":
        return {
            "ok": True,
            "action": "list",
            "radar_file": _portable_path(path),
            "total": len(accounts),
            "accounts": accounts,
            "updated_at": data.get("updated_at"),
        }

    clean_handle = (handle or "").strip().lstrip("@").lower()
    if act in {"add", "remove"}:
        if not clean_handle or not _HANDLE_RE.match(clean_handle):
            return {"ok": False, "error": f"Handle de Instagram inválido: '{handle}'."}

    if act == "add":
        existing = next((a for a in accounts if a.get("handle") == clean_handle), None)
        if existing:
            existing["category"] = (category or existing.get("category") or "general").strip()
            if notes:
                existing["notes"] = notes.strip()
            _save_radar_data(path, data)
            return {"ok": True, "action": "add", "status": "updated", "account": existing, "total": len(accounts)}
        entry = {
            "handle": clean_handle,
            "category": (category or "general").strip(),
            "notes": (notes or "").strip(),
            "added_at": _now_madrid_iso(),
            "last_scan": None,
        }
        accounts.append(entry)
        data["accounts"] = accounts
        _save_radar_data(path, data)
        return {"ok": True, "action": "add", "status": "added", "account": entry, "total": len(accounts)}

    if act == "remove":
        before = len(accounts)
        accounts = [a for a in accounts if a.get("handle") != clean_handle]
        data["accounts"] = accounts
        _save_radar_data(path, data)
        return {
            "ok": True,
            "action": "remove",
            "removed": before - len(accounts),
            "handle": clean_handle,
            "total": len(accounts),
        }

    if act == "scan":
        targets = [a for a in accounts if not clean_handle or a.get("handle") == clean_handle]
        if not targets:
            return {"ok": False, "error": "No hay cuentas en el radar que coincidan para escanear."}

        try:
            from obscura_instagram import ObscuraInstagramEngine
            from .swipe_analyzer import analyze_reels_swipe
        except Exception as exc:
            return {"ok": False, "error": f"No se pudo cargar Obscura/swipe_analyzer para escaneo en vivo: {exc}"}

        results: List[Dict[str, Any]] = []
        max_reels, mr_err = _safe_int(limit, 12, 3, 30)
        if max_reels is None:
            return {"ok": False, "error": f"limit inválido: {mr_err}"}
        try:
            with ObscuraInstagramEngine() as ig:
                for acc in targets:
                    h = acc["handle"]
                    try:
                        reels_res = ig.get_reels(h, limit=max_reels)
                        if isinstance(reels_res, dict) and reels_res.get("error"):
                            results.append({"handle": h, "ok": False, "error": reels_res["error"]})
                            continue
                        reels_list = reels_res.get("reels", []) if isinstance(reels_res, dict) else []
                        if reels_list:
                            analysis = analyze_reels_swipe(reels_list)
                            if isinstance(analysis, dict) and analysis.get("error"):
                                results.append({"handle": h, "ok": False, "error": analysis["error"]})
                                continue
                        else:
                            analysis = {
                                "mediana_base": None,
                                "total_analizados": 0,
                                "reels_ordenados": [],
                                "formulas_ganadoras": [],
                            }
                        ranked = analysis.get("reels_ordenados", []) if isinstance(analysis, dict) else []
                        outliers = [r for r in ranked if r.get("es_outlier_real")]
                        snapshot = {
                            "scanned_at": _now_madrid_iso(),
                            "reels_count": len(reels_list),
                            "median_views": analysis.get("mediana_base"),
                            "outliers_count": len(outliers),
                            "winning_formulas": analysis.get("formulas_ganadoras", []),
                            "top_outliers": outliers[:3],
                        }
                        acc["last_scan"] = snapshot
                        results.append({"handle": h, "ok": True, "snapshot": snapshot})
                    except Exception as exc:
                        results.append({"handle": h, "ok": False, "error": str(exc)})
        except Exception as exc:
            return {"ok": False, "error": f"Error iniciando ObscuraInstagramEngine: {exc}"}

        data["accounts"] = accounts
        _save_radar_data(path, data)
        return {
            "ok": True,
            "action": "scan",
            "scanned": len(results),
            "results": results,
            "radar_file": _portable_path(path),
        }

    return {"ok": False, "error": f"Acción no reconocida: '{action}'. Usa list, add, remove o scan."}


# =====================================================================
# 6. CATÁLOGO DE PRESETS DE MOVIMIENTO Y REFERENCIAS OPEN-SOURCE
# =====================================================================

def get_motion_presets(category: str = "all", query: Optional[str] = None) -> Dict[str, Any]:
    """
    Devuelve presets propios de producción (HyperFrames/FFmpeg/Pillow) y referencias
    open-source (MIT / Apache-2.0 / Unlicense) sin copiar código propietario.
    """
    cat = (category or "all").strip().lower()
    q = (query or "").strip().lower()

    presets = []
    for item in MOTION_PRESETS:
        if cat not in {"all", "*", ""} and item["category"].lower() != cat:
            continue
        if q:
            haystack = " ".join(
                str(item.get(k, "")) for k in ("id", "name", "category", "description", "oss_ref", "engine")
            ).lower()
            if q not in haystack:
                continue
        presets.append(item)

    return {
        "ok": True,
        "category": cat,
        "query": query or "",
        "total_presets": len(presets),
        "presets": presets,
        "oss_references": OSS_ECOSYSTEM_REFERENCES,
    }

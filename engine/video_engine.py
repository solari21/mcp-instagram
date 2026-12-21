"""
engine/video_engine.py - Motor local gratuito de producción de Reels 9:16 para MCP Instagram.

Integra las 4 herramientas gratuitas:
  1. HyperFrames (HeyGen, HTML/CSS/GSAP -> MP4 1080x1920)
  2. FFmpeg / FFprobe (cortes, detección de escenas, loudness LUFS, muxing)
  3. Whisper via faster-whisper (subtítulos con timestamps por palabra + .srt/.json)
  4. Edge TTS (voz en off neuronal gratuita en español y otros idiomas)

Además soporta audio propio del usuario (p. ej. voz grabada o salida de ElevenLabs)
y análisis real de reels de referencia en `video_studio/style_reference/` para
generar `style_profile.json` y `style_guide.md` como regla de estilo reutilizable.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

try:
    _MADRID_TZ = ZoneInfo("Europe/Madrid")
except Exception:
    _MADRID_TZ = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_STUDIO_DIR = PROJECT_ROOT / "video_studio"
DEFAULT_VENV_PYTHON = PROJECT_ROOT / ".venv-video" / "Scripts" / "python.exe"
DEFAULT_VIDEO_EXTS = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}
DEFAULT_AUDIO_EXTS = {".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac"}
DEFAULT_VOICE = "es-ES-AlvaroNeural"

HYPERFRAMES_VERSION = "0.10.59"

DEFAULT_STYLE_PROFILE: Dict[str, Any] = {
    "version": "1.1",
    "generated_at": "",
    "source_count": 0,
    "sources": [],
    "format": {
        "width": 1080,
        "height": 1920,
        "aspect_ratio": "9:16",
        "fps": 30,
    },
    "palette": {
        "background": "#0B0F1A",
        "surface": "#141B2D",
        "primary_text": "#F8FAFC",
        "muted_text": "#94A3B8",
        "accent": "#22D3EE",
        "accent_secondary": "#F59E0B",
        "theme": "dark",
    },
    "typography": {
        "display_font": "'Segoe UI', 'Inter', system-ui, sans-serif",
        "body_font": "'Segoe UI', 'Inter', system-ui, sans-serif",
        "hook_size_px": 74,
        "caption_size_px": 56,
        "badge_size_px": 28,
    },
    "pacing": {
        "avg_shot_seconds": 2.4,
        "cuts_per_minute": 25.0,
        "target_lufs": -14.0,
        "words_per_caption_group": 4,
    },
    "motion": {
        "transition_style": "snap_blur_in",
        "caption_emphasis": "active_word_highlight",
        "progress_bar": True,
        "ambient_glow": True,
    },
    "rules": [
        "Formato vertical obligatorio 1080x1920 (9:16) a 30 fps.",
        "Gancho visual y verbal en los primeros 3 segundos con titular de alto contraste.",
        "Subtítulos dinámicos sincronizados palabra a palabra en la zona segura central-baja.",
        "Máximo 3-4 palabras por línea de subtítulo resaltando únicamente la palabra activa.",
        "Cambios visuales o énfasis de retención alineados al ritmo medido (ideal 2-4 s en reels rápidos).",
        "Audio normalizado cerca de -14 LUFS para reproducción consistente en Instagram.",
    ],
}


def _now_madrid_iso() -> str:
    if _MADRID_TZ is not None:
        return datetime.now(_MADRID_TZ).isoformat(timespec="seconds")
    return datetime.now().isoformat(timespec="seconds")


def _slugify(value: str, fallback: str = "reel") -> str:
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip().lower()).strip("-_")
    return clean[:48] or fallback


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _portable_path(path: Path) -> str:
    """Convierte rutas absolutas bajo USERPROFILE o PROJECT_ROOT a forma portable."""
    try:
        rel = path.resolve().relative_to(PROJECT_ROOT.resolve())
        return str(rel).replace("\\", "/")
    except ValueError:
        pass
    user_prof = os.environ.get("USERPROFILE", "")
    if user_prof:
        try:
            rel_u = path.resolve().relative_to(Path(user_prof).resolve())
            return "%USERPROFILE%/" + str(rel_u).replace("\\", "/")
        except ValueError:
            pass
    return str(path)


def _normalize_hex6(color: str, fallback: str = "#22D3EE") -> str:
    """Valida y normaliza un color a formato estricto #RRGGBB."""
    raw = str(color or "").strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", raw):
        return raw.upper()
    if re.fullmatch(r"#[0-9a-fA-F]{3}", raw):
        return ("#" + "".join(ch * 2 for ch in raw[1:])).upper()
    if re.fullmatch(r"#[0-9a-fA-F]{8}", raw):
        return raw[:7].upper()
    return fallback.upper()


def _hex_luma(hex6: str) -> float:
    h = _normalize_hex6(hex6, "#0B0F1A")
    r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _darken_hex(hex6: str, factor: float = 0.62) -> str:
    h = _normalize_hex6(hex6, "#0284C7")
    r = max(0, min(255, int(int(h[1:3], 16) * factor)))
    g = max(0, min(255, int(int(h[3:5], 16) * factor)))
    b = max(0, min(255, int(int(h[5:7], 16) * factor)))
    return f"#{r:02X}{g:02X}{b:02X}"


def _sanitize_css_font(font_value: str, fallback: str = "'Segoe UI', system-ui, sans-serif") -> str:
    cleaned = re.sub(r"[;{}<>`\\]", "", str(font_value or "")).strip()
    return cleaned if cleaned else fallback


def _resolve_winget_link(exe_name: str) -> Optional[str]:
    local_app = os.environ.get("LOCALAPPDATA", "")
    if local_app:
        candidate = Path(local_app) / "Microsoft" / "WinGet" / "Links" / exe_name
        if candidate.is_file():
            return str(candidate)
        pkgs = Path(local_app) / "Microsoft" / "WinGet" / "Packages"
        if pkgs.is_dir():
            for match in pkgs.glob(f"Gyan.FFmpeg*/**/bin/{exe_name}"):
                if match.is_file():
                    return str(match)
    return None


def resolve_ffmpeg_bin() -> Optional[str]:
    found = shutil.which("ffmpeg")
    if found:
        return found
    return _resolve_winget_link("ffmpeg.exe")


def resolve_ffprobe_bin() -> Optional[str]:
    found = shutil.which("ffprobe")
    if found:
        return found
    return _resolve_winget_link("ffprobe.exe")


def resolve_npx_runner() -> Optional[List[str]]:
    """
    Devuelve el prefijo de comando para ejecutar HyperFrames vía Node/npx evitando
    hardcodear rutas de usuario. Prioriza `mcp-npx.exe` si existe en ~/.gemini/config/bin/.
    """
    user_prof = os.environ.get("USERPROFILE", os.path.expanduser("~"))
    wrapper = Path(user_prof) / ".gemini" / "config" / "bin" / "mcp-npx.exe"
    if wrapper.is_file():
        return [str(wrapper)]
    npx_found = shutil.which("npx") or shutil.which("npx.cmd")
    if npx_found:
        return [npx_found]
    return None


def resolve_video_python() -> str:
    if DEFAULT_VENV_PYTHON.is_file():
        return str(DEFAULT_VENV_PYTHON)
    return os.environ.get("IG_VIDEO_PYTHON", shutil.which("python") or "python")


def _augmented_env() -> Dict[str, str]:
    env = os.environ.copy()
    extra_dirs: List[str] = []
    ffmpeg_bin = resolve_ffmpeg_bin()
    if ffmpeg_bin:
        extra_dirs.append(str(Path(ffmpeg_bin).parent))
    if extra_dirs:
        current = env.get("PATH", "")
        env["PATH"] = os.pathsep.join(extra_dirs + ([current] if current else []))
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    return env


def _run_cmd(
    cmd: List[str],
    cwd: Optional[Path] = None,
    timeout: int = 300,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=_augmented_env(),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def init_video_studio(base_dir: Optional[str] = None) -> Dict[str, Any]:
    """Crea la estructura canónica del estudio de Reels (Paso 1 del método)."""
    studio = Path(base_dir).resolve() if base_dir else DEFAULT_STUDIO_DIR
    dirs = {
        "studio": studio,
        "raw_videos": studio / "raw_videos",
        "style_reference": studio / "style_reference",
        "exports": studio / "exports",
        "projects": studio / "projects",
    }
    created: List[str] = []
    for key, path in dirs.items():
        existed = path.exists()
        path.mkdir(parents=True, exist_ok=True)
        if not existed:
            created.append(key)

    return {
        "ok": True,
        "studio_dir": str(studio),
        "folders": {k: str(v) for k, v in dirs.items()},
        "created": created,
        "style_guide_path": str(studio / "style_guide.md"),
        "style_profile_path": str(studio / "style_profile.json"),
    }


def check_video_toolchain() -> Dict[str, Any]:
    """Verifica disponibilidad y versiones reales de las 4 herramientas gratuitas."""
    studio_info = init_video_studio()
    ffmpeg_bin = resolve_ffmpeg_bin()
    ffprobe_bin = resolve_ffprobe_bin()
    npx_runner = resolve_npx_runner()
    video_py = resolve_video_python()

    result: Dict[str, Any] = {
        "studio": studio_info["folders"],
        "video_python": _portable_path(Path(video_py)),
        "tools": {},
    }

    # FFmpeg
    if ffmpeg_bin:
        proc = _run_cmd([ffmpeg_bin, "-version"], timeout=15)
        first = proc.stdout.splitlines()[0] if proc.stdout else ""
        result["tools"]["ffmpeg"] = {
            "available": proc.returncode == 0,
            "path": _portable_path(Path(ffmpeg_bin)),
            "version": first,
        }
    else:
        result["tools"]["ffmpeg"] = {"available": False, "error": "ffmpeg no encontrado"}

    # FFprobe
    if ffprobe_bin:
        proc = _run_cmd([ffprobe_bin, "-version"], timeout=15)
        first = proc.stdout.splitlines()[0] if proc.stdout else ""
        result["tools"]["ffprobe"] = {
            "available": proc.returncode == 0,
            "path": _portable_path(Path(ffprobe_bin)),
            "version": first,
        }
    else:
        result["tools"]["ffprobe"] = {"available": False, "error": "ffprobe no encontrado"}

    # HyperFrames
    if npx_runner:
        proc = _run_cmd(
            npx_runner + ["--yes", f"hyperframes@{HYPERFRAMES_VERSION}", "--version"],
            timeout=45,
        )
        ver = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else ""
        result["tools"]["hyperframes"] = {
            "available": proc.returncode == 0 and bool(ver),
            "runner": _portable_path(Path(npx_runner[0])),
            "version": ver,
        }
    else:
        result["tools"]["hyperframes"] = {"available": False, "error": "npx no encontrado"}

    # Edge TTS & faster-whisper mediante script temporal (sin python -c multilínea)
    probe_source = (
        "import json\n"
        "from importlib.metadata import version\n"
        "out = {}\n"
        "for mod_name, key in (('edge_tts', 'edge_tts'), ('faster_whisper', 'whisper')):\n"
        "    try:\n"
        "        pkg = __import__(mod_name)\n"
        "        ver = getattr(pkg, '__version__', None)\n"
        "        if not ver:\n"
        "            ver = version(mod_name.replace('_', '-'))\n"
        "        out[key] = {'available': True, 'version': str(ver)}\n"
        "    except Exception as exc:\n"
        "        out[key] = {'available': False, 'error': str(exc)}\n"
        "print(json.dumps(out))\n"
    )
    with tempfile.TemporaryDirectory(prefix="ig_video_probe_") as td:
        probe_py = Path(td) / "probe.py"
        probe_py.write_text(probe_source, encoding="utf-8")
        proc = _run_cmd([video_py, str(probe_py)], timeout=30)

    if proc.returncode == 0 and proc.stdout.strip():
        try:
            py_tools = json.loads(proc.stdout.strip().splitlines()[-1])
            result["tools"].update(py_tools)
        except json.JSONDecodeError:
            result["tools"]["edge_tts"] = {"available": False, "error": proc.stdout.strip()[:200]}
            result["tools"]["whisper"] = {"available": False, "error": proc.stderr.strip()[:200]}
    else:
        err = (proc.stderr or proc.stdout).strip()[:200]
        result["tools"]["edge_tts"] = {"available": False, "error": err}
        result["tools"]["whisper"] = {"available": False, "error": err}

    required_keys = ("ffmpeg", "ffprobe", "hyperframes", "edge_tts", "whisper")
    result["all_ready"] = all(result["tools"].get(k, {}).get("available") for k in required_keys)
    return result


def probe_media(media_path: str) -> Dict[str, Any]:
    """Inspecciona un archivo de audio o vídeo con ffprobe real."""
    path = Path(media_path).resolve()
    if not path.is_file():
        return {"error": f"Archivo no encontrado: {path}"}
    ffprobe_bin = resolve_ffprobe_bin()
    if not ffprobe_bin:
        return {"error": "ffprobe no está disponible en el sistema."}

    proc = _run_cmd(
        [
            ffprobe_bin,
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(path),
        ],
        timeout=30,
    )
    if proc.returncode != 0:
        return {"error": f"ffprobe falló: {proc.stderr.strip()[:300]}"}

    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return {"error": f"JSON inválido de ffprobe: {exc}"}

    fmt = data.get("format", {})
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    fps = 0.0
    if v_stream and v_stream.get("r_frame_rate"):
        raw_fps = v_stream["r_frame_rate"]
        if "/" in raw_fps:
            num, den = raw_fps.split("/", 1)
            try:
                fps = float(num) / float(den) if float(den) else 0.0
            except ValueError:
                fps = 0.0
        else:
            try:
                fps = float(raw_fps)
            except ValueError:
                fps = 0.0

    return {
        "path": str(path),
        "filename": path.name,
        "size_bytes": path.stat().st_size,
        "duration_sec": round(float(fmt.get("duration", 0.0) or 0.0), 3),
        "bit_rate": int(fmt.get("bit_rate", 0) or 0),
        "has_video": v_stream is not None,
        "has_audio": a_stream is not None,
        "width": int(v_stream.get("width", 0)) if v_stream else 0,
        "height": int(v_stream.get("height", 0)) if v_stream else 0,
        "fps": round(fps, 3),
        "video_codec": v_stream.get("codec_name", "") if v_stream else "",
        "audio_codec": a_stream.get("codec_name", "") if a_stream else "",
        "sample_rate": int(a_stream.get("sample_rate", 0)) if a_stream else 0,
    }


def generate_voiceover_edge_tts(
    text: str,
    output_path: Optional[str] = None,
    voice: str = DEFAULT_VOICE,
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> Dict[str, Any]:
    """Genera voz en off gratuita en formato MP3 usando Edge TTS."""
    clean = text.strip()
    if not clean:
        return {"ok": False, "error": "El texto para locución está vacío."}

    studio = init_video_studio()
    if output_path:
        out_file = Path(output_path).resolve()
    else:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_file = Path(studio["folders"]["raw_videos"]) / f"voiceover_{stamp}.mp3"
    out_file.parent.mkdir(parents=True, exist_ok=True)

    video_py = resolve_video_python()
    helper_source = (
        "import asyncio, json, sys\n"
        "import edge_tts\n"
        "async def main():\n"
        "    with open(sys.argv[1], 'r', encoding='utf-8') as fh:\n"
        "        cfg = json.load(fh)\n"
        "    comm = edge_tts.Communicate(cfg['text'], cfg['voice'], rate=cfg['rate'], pitch=cfg['pitch'])\n"
        "    await comm.save(cfg['out'])\n"
        "asyncio.run(main())\n"
    )
    with tempfile.TemporaryDirectory(prefix="ig_edge_tts_") as td:
        helper_py = Path(td) / "run_edge_tts.py"
        cfg_file = Path(td) / "cfg.json"
        helper_py.write_text(helper_source, encoding="utf-8")
        cfg_file.write_text(
            json.dumps(
                {
                    "text": clean,
                    "voice": voice,
                    "rate": rate,
                    "pitch": pitch,
                    "out": str(out_file),
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        proc = _run_cmd([video_py, str(helper_py), str(cfg_file)], timeout=120)
        if proc.returncode != 0 or not out_file.is_file() or out_file.stat().st_size == 0:
            return {
                "ok": False,
                "error": f"Edge TTS falló: {(proc.stderr or proc.stdout).strip()[:400]}",
            }

    media_info = probe_media(str(out_file))
    return {
        "ok": True,
        "output_path": _portable_path(out_file),
        "voice": voice,
        "rate": rate,
        "pitch": pitch,
        "char_count": len(clean),
        "size_bytes": out_file.stat().st_size,
        "duration_sec": media_info.get("duration_sec", 0.0),
        "sha256": _sha256_file(out_file),
        "engine": "edge-tts",
        "cost": "0€ (gratuito)",
    }


def _format_srt_timestamp(seconds: float) -> str:
    ms_total = max(0, int(round(seconds * 1000)))
    hours, rem = divmod(ms_total, 3600000)
    minutes, rem = divmod(rem, 60000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def write_srt_from_segments(segments: List[Dict[str, Any]], srt_path: Path) -> None:
    """Escribe un archivo .srt válido a partir de segmentos o grupos de palabras."""
    lines: List[str] = []
    idx = 1
    for seg in segments:
        text = str(seg.get("text", "")).strip()
        if not text:
            continue
        start = _format_srt_timestamp(float(seg.get("start", 0.0)))
        end = _format_srt_timestamp(float(seg.get("end", 0.0)))
        lines.append(f"{idx}\n{start} --> {end}\n{text}\n")
        idx += 1
    srt_path.parent.mkdir(parents=True, exist_ok=True)
    srt_path.write_text("\n".join(lines), encoding="utf-8")


def transcribe_audio_whisper(
    audio_path: str,
    model_size: str = "base",
    language: str = "es",
    output_json: Optional[str] = None,
    output_srt: Optional[str] = None,
    initial_prompt: Optional[str] = None,
) -> Dict[str, Any]:
    """Transcribe audio/vídeo con Whisper (faster-whisper) vía PCM WAV de FFmpeg (sin PyAV)."""
    src = Path(audio_path).resolve()
    if not src.is_file():
        return {"ok": False, "error": f"Archivo de audio/vídeo no encontrado: {src}"}

    ffmpeg_bin = resolve_ffmpeg_bin()
    if not ffmpeg_bin:
        return {"ok": False, "error": "FFmpeg no disponible para decodificar audio para Whisper."}

    video_py = resolve_video_python()
    helper_source = (
        "import json, sys, wave\n"
        "import numpy as np\n"
        "from faster_whisper import WhisperModel\n"
        "with open(sys.argv[1], 'r', encoding='utf-8') as fh:\n"
        "    cfg = json.load(fh)\n"
        "with wave.open(cfg['wav'], 'rb') as wf:\n"
        "    pcm = wf.readframes(wf.getnframes())\n"
        "audio_np = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0\n"
        "model = WhisperModel(cfg['model_size'], device='cpu', compute_type='int8')\n"
        "lang = cfg['language'] or None\n"
        "prompt = (cfg.get('initial_prompt') or '').strip() or None\n"
        "segments_iter, info = model.transcribe(\n"
        "    audio_np,\n"
        "    language=lang,\n"
        "    word_timestamps=True,\n"
        "    vad_filter=False,\n"
        "    initial_prompt=prompt,\n"
        ")\n"
        "segments = []\n"
        "words = []\n"
        "full_parts = []\n"
        "for seg in segments_iter:\n"
        "    seg_words = []\n"
        "    for w in (seg.words or []):\n"
        "        item = {'word': w.word.strip(), 'start': round(float(w.start), 3), 'end': round(float(w.end), 3)}\n"
        "        if item['word']:\n"
        "            seg_words.append(item)\n"
        "            words.append(item)\n"
        "    txt = seg.text.strip()\n"
        "    if txt:\n"
        "        full_parts.append(txt)\n"
        "    segments.append({'start': round(float(seg.start), 3), 'end': round(float(seg.end), 3), 'text': txt, 'words': seg_words})\n"
        "payload = {\n"
        "    'ok': True,\n"
        "    'language': getattr(info, 'language', lang or ''),\n"
        "    'language_probability': round(float(getattr(info, 'language_probability', 0.0) or 0.0), 3),\n"
        "    'duration_sec': round(float(getattr(info, 'duration', 0.0) or 0.0), 3),\n"
        "    'text': ' '.join(full_parts).strip(),\n"
        "    'segments': segments,\n"
        "    'words': words,\n"
        "}\n"
        "with open(cfg['out'], 'w', encoding='utf-8') as out_fh:\n"
        "    json.dump(payload, out_fh, ensure_ascii=False, indent=2)\n"
    )
    with tempfile.TemporaryDirectory(prefix="ig_whisper_") as td:
        td_path = Path(td)
        helper_py = td_path / "run_whisper.py"
        cfg_file = td_path / "cfg.json"
        out_tmp = td_path / "out.json"
        wav_tmp = td_path / "pcm.wav"

        dec = _run_cmd(
            [
                ffmpeg_bin,
                "-y",
                "-i",
                str(src),
                "-vn",
                "-ac",
                "1",
                "-ar",
                "16000",
                "-c:a",
                "pcm_s16le",
                str(wav_tmp),
            ],
            timeout=120,
        )
        if dec.returncode != 0 or not wav_tmp.is_file():
            return {
                "ok": False,
                "error": f"FFmpeg no pudo decodificar audio para Whisper: {(dec.stderr or dec.stdout).strip()[-400:]}",
            }

        helper_py.write_text(helper_source, encoding="utf-8")
        cfg_file.write_text(
            json.dumps(
                {
                    "wav": str(wav_tmp),
                    "model_size": model_size,
                    "language": language,
                    "initial_prompt": initial_prompt or "",
                    "out": str(out_tmp),
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        proc = _run_cmd([video_py, str(helper_py), str(cfg_file)], timeout=300)
        if proc.returncode != 0 or not out_tmp.is_file():
            return {
                "ok": False,
                "error": f"Whisper falló: {(proc.stderr or proc.stdout).strip()[-700:]}",
            }
        payload = json.loads(out_tmp.read_text(encoding="utf-8"))

    payload["source_path"] = _portable_path(src)
    payload["model_size"] = model_size
    payload["word_count"] = len(payload.get("words", []))

    if output_json:
        json_path = Path(output_json).resolve()
        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        payload["json_path"] = str(json_path)

    if output_srt:
        srt_path = Path(output_srt).resolve()
        write_srt_from_segments(payload.get("segments", []), srt_path)
        payload["srt_path"] = str(srt_path)

    return payload


def _extract_dominant_palette(video_path: Path, duration_sec: float) -> Dict[str, Any]:
    """Extrae paleta dominante y candidatos de acento saturados desde 8 fotogramas reales."""
    ffmpeg_bin = resolve_ffmpeg_bin()
    if not ffmpeg_bin or duration_sec <= 0:
        return {"colors": [], "accent_candidates": [], "avg_luma": 40.0}

    sample_times = [
        round(duration_sec * (i / 9.0), 2)
        for i in range(1, 9)
        if duration_sec * (i / 9.0) >= 0.0
    ]
    buckets: Counter[Tuple[int, int, int]] = Counter()
    accent_buckets: Counter[Tuple[int, int, int]] = Counter()
    luma_values: List[float] = []

    for ts in sample_times:
        proc = subprocess.run(
            [
                ffmpeg_bin,
                "-ss",
                str(ts),
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-vf",
                "scale=32:32",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ],
            env=_augmented_env(),
            capture_output=True,
            timeout=20,
        )
        raw = proc.stdout
        if proc.returncode != 0 or len(raw) < 3:
            continue
        for i in range(0, len(raw) - 2, 3):
            r, g, b = raw[i], raw[i + 1], raw[i + 2]
            luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
            luma_values.append(luma)
            qr = min(255, (r // 32) * 32 + 16)
            qg = min(255, (g // 32) * 32 + 16)
            qb = min(255, (b // 32) * 32 + 16)
            buckets[(qr, qg, qb)] += 1
            mx, mn = max(r, g, b), min(r, g, b)
            sat = (mx - mn) / mx if mx > 0 else 0.0
            if sat >= 0.30 and 55 <= luma <= 220:
                accent_buckets[(qr, qg, qb)] += 1

    top_hex = [f"#{r:02X}{g:02X}{b:02X}" for (r, g, b), _ in buckets.most_common(6)]
    accent_hex = [f"#{r:02X}{g:02X}{b:02X}" for (r, g, b), _ in accent_buckets.most_common(8)]
    avg_luma = round(sum(luma_values) / len(luma_values), 1) if luma_values else 40.0
    return {"colors": top_hex, "accent_candidates": accent_hex, "avg_luma": avg_luma}


def _detect_scene_cuts(video_path: Path, threshold: float = 0.18) -> int:
    """Cuenta cambios de escena reales con el filtro select/showinfo de FFmpeg 9.x."""
    ffmpeg_bin = resolve_ffmpeg_bin()
    if not ffmpeg_bin:
        return 0
    proc = _run_cmd(
        [
            ffmpeg_bin,
            "-i",
            str(video_path),
            "-vf",
            f"select='gt(scene,{threshold})',showinfo",
            "-fps_mode",
            "vfr",
            "-f",
            "null",
            "-",
        ],
        timeout=90,
    )
    stderr = proc.stderr or ""
    return len(re.findall(r"pts_time:", stderr))


def _measure_loudness_lufs(media_path: Path) -> Optional[float]:
    """Mide el loudness integrado (LUFS) real usando el filtro ebur128 de FFmpeg."""
    ffmpeg_bin = resolve_ffmpeg_bin()
    if not ffmpeg_bin:
        return None
    proc = _run_cmd(
        [
            ffmpeg_bin,
            "-i",
            str(media_path),
            "-af",
            "ebur128=framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        timeout=60,
    )
    stderr = proc.stderr or ""
    matches = re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", stderr)
    if matches:
        try:
            return round(float(matches[-1]), 1)
        except ValueError:
            return None
    return None


def _pick_accent_color(colors: List[str], fallback: str = "#22D3EE") -> str:
    """Selecciona el color acento más saturado y equilibrado en luminancia."""
    best = _normalize_hex6(fallback, "#22D3EE")
    best_score = -1.0
    for hex_color in colors:
        h = _normalize_hex6(hex_color, "")
        if not h:
            continue
        r, g, b = int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)
        mx, mn = max(r, g, b), min(r, g, b)
        sat = (mx - mn) / mx if mx > 0 else 0.0
        luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
        if 55 <= luma <= 220 and sat > 0.28:
            score = sat * 100 - abs(luma - 145) * 0.18
            if score > best_score:
                best_score = score
                best = h
    return best


def _render_style_guide_md(profile: Dict[str, Any]) -> str:
    pal = profile["palette"]
    fmt = profile["format"]
    pac = profile["pacing"]
    typ = profile["typography"]
    mot = profile["motion"]
    lines = [
        "# Hoja de Estilo de Reels (Regla Reutilizable)",
        "",
        f"- **Generada**: {profile.get('generated_at', '')}",
        f"- **Reels analizados**: {profile.get('source_count', 0)}",
        f"- **Tema detectado**: `{pal.get('theme', 'dark')}`",
        f"- **Formato objetivo**: `{fmt['width']}x{fmt['height']}` (`{fmt['aspect_ratio']}` a `{fmt['fps']} fps`)",
        "",
        "## 1. Paleta Visual Extraída",
        "",
        f"- Fondo principal: `{pal['background']}`",
        f"- Superficie / tarjetas: `{pal['surface']}`",
        f"- Texto principal: `{pal['primary_text']}`",
        f"- Texto secundario: `{pal['muted_text']}`",
        f"- Color acento primario: `{pal['accent']}`",
        f"- Color acento secundario: `{pal['accent_secondary']}`",
        "",
        "## 2. Tipografía y Jerarquía",
        "",
        f"- Display: `{typ['display_font']}`",
        f"- Gancho / Titular: `{typ['hook_size_px']} px`",
        f"- Subtítulos dinámicos: `{typ['caption_size_px']} px`",
        f"- Etiqueta superior: `{typ['badge_size_px']} px`",
        "",
        "## 3. Ritmo, Cortes y Audio",
        "",
        f"- Duración media por plano (medida): `{pac['avg_shot_seconds']} s`",
        f"- Cadencia estimada: `{pac['cuts_per_minute']} cortes/min`",
        f"- Volumen objetivo: `{pac['target_lufs']} LUFS`",
        f"- Palabras por bloque de subtítulo: `{pac['words_per_caption_group']}`",
        "",
        "## 4. Movimiento y Transiciones",
        "",
        f"- Transición base: `{mot['transition_style']}`",
        f"- Énfasis en subtítulos: `{mot['caption_emphasis']}`",
        f"- Barra de progreso superior: `{'activa' if mot['progress_bar'] else 'inactiva'}`",
        f"- Halo ambiental animado: `{'activo' if mot['ambient_glow'] else 'inactivo'}`",
        "",
        "## 5. Reglas Obligatorias de Montaje",
        "",
    ]
    for rule in profile.get("rules", []):
        lines.append(f"- {rule}")
    lines.append("")
    if profile.get("sources"):
        lines.append("## 6. Fuentes de Referencia Analizadas")
        lines.append("")
        for src in profile["sources"]:
            lines.append(
                f"- `{src.get('filename')}` — {src.get('width')}x{src.get('height')} "
                f"({src.get('duration_sec')}s, {src.get('scene_cuts')} cortes, "
                f"{src.get('loudness_lufs')} LUFS, acentos: {', '.join(src.get('accent_candidates', [])[:3]) or 'n/a'})"
            )
        lines.append("")
    return "\n".join(lines)


def analyze_style_references(
    reference_dir: Optional[str] = None,
    write_rules: bool = True,
    scene_threshold: float = 0.18,
) -> Dict[str, Any]:
    """Analiza reels virales en style_reference/ y genera style_profile.json + style_guide.md."""
    studio = init_video_studio()
    ref_path = Path(reference_dir).resolve() if reference_dir else Path(studio["folders"]["style_reference"])
    if not ref_path.is_dir():
        return {"ok": False, "error": f"Carpeta de referencia no encontrada: {ref_path}"}

    video_files = sorted(
        p for p in ref_path.iterdir() if p.is_file() and p.suffix.lower() in DEFAULT_VIDEO_EXTS
    )
    if not video_files:
        return {
            "ok": False,
            "error": f"No hay vídeos de referencia en {ref_path}. Suelta 2-3 reels (.mp4/.mov/.webm).",
        }

    analyzed: List[Dict[str, Any]] = []
    all_accent_candidates: List[str] = []
    lumas: List[float] = []
    lufs_list: List[float] = []
    cpm_list: List[float] = []
    shot_list: List[float] = []

    for vf in video_files:
        meta = probe_media(str(vf))
        if "error" in meta:
            continue
        dur = float(meta.get("duration_sec", 0.0) or 0.0)
        cuts = _detect_scene_cuts(vf, threshold=scene_threshold)
        shots = max(1, cuts + 1)
        avg_shot = round(dur / shots, 2) if dur > 0 else 2.5
        cpm = round((cuts / dur) * 60.0, 1) if dur > 0 else 20.0
        lufs = _measure_loudness_lufs(vf)
        pal_info = _extract_dominant_palette(vf, dur)

        analyzed.append(
            {
                "filename": vf.name,
                "width": meta.get("width", 0),
                "height": meta.get("height", 0),
                "fps": meta.get("fps", 0.0),
                "duration_sec": dur,
                "scene_cuts": cuts,
                "avg_shot_seconds": avg_shot,
                "cuts_per_minute": cpm,
                "loudness_lufs": lufs,
                "avg_luma": pal_info["avg_luma"],
                "palette": pal_info["colors"],
                "accent_candidates": pal_info["accent_candidates"],
            }
        )
        all_accent_candidates.extend(pal_info["accent_candidates"])
        all_accent_candidates.extend(pal_info["colors"])
        lumas.append(pal_info["avg_luma"])
        if lufs is not None:
            lufs_list.append(lufs)
        cpm_list.append(cpm)
        shot_list.append(avg_shot)

    if not analyzed:
        return {"ok": False, "error": "No se pudo analizar ningún vídeo válido en style_reference/."}

    avg_luma = sum(lumas) / len(lumas)
    is_dark = avg_luma < 145
    accent = _pick_accent_color(all_accent_candidates, fallback="#0EA5E9" if not is_dark else "#22D3EE")

    profile = json.loads(json.dumps(DEFAULT_STYLE_PROFILE))
    profile["generated_at"] = _now_madrid_iso()
    profile["source_count"] = len(analyzed)
    profile["sources"] = analyzed
    profile["palette"] = {
        "background": "#0B0F1A" if is_dark else "#F8FAFC",
        "surface": "#141B2D" if is_dark else "#FFFFFF",
        "primary_text": "#F8FAFC" if is_dark else "#0F172A",
        "muted_text": "#94A3B8" if is_dark else "#475569",
        "accent": accent,
        "accent_secondary": "#F59E0B" if accent.upper() != "#F59E0B" else "#0284C7",
        "theme": "dark" if is_dark else "light",
    }
    profile["pacing"]["avg_shot_seconds"] = round(sum(shot_list) / len(shot_list), 2)
    profile["pacing"]["cuts_per_minute"] = round(sum(cpm_list) / len(cpm_list), 1)
    if lufs_list:
        profile["pacing"]["target_lufs"] = round(sum(lufs_list) / len(lufs_list), 1)

    studio_root = Path(studio["folders"]["studio"])
    profile_path = studio_root / "style_profile.json"
    guide_path = studio_root / "style_guide.md"
    if write_rules:
        profile_path.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
        guide_path.write_text(_render_style_guide_md(profile), encoding="utf-8")

    return {
        "ok": True,
        "profile_path": str(profile_path) if write_rules else "",
        "guide_path": str(guide_path) if write_rules else "",
        "profile": profile,
    }


def load_style_profile(profile_path: Optional[str] = None) -> Dict[str, Any]:
    """Carga el perfil de estilo guardado o devuelve el estándar por defecto."""
    candidate = Path(profile_path).resolve() if profile_path else (DEFAULT_STUDIO_DIR / "style_profile.json")
    if candidate.is_file():
        try:
            return json.loads(candidate.read_text(encoding="utf-8"))
        except Exception:
            pass
    return json.loads(json.dumps(DEFAULT_STYLE_PROFILE))


def _group_words_into_chunks(
    words: List[Dict[str, Any]],
    words_per_chunk: int = 4,
    fallback_text: str = "",
    total_duration: float = 5.0,
) -> List[Dict[str, Any]]:
    """Agrupa palabras con timestamps en bloques cortos sin solapamientos y clampados a total_duration."""
    chunks: List[Dict[str, Any]] = []
    size = max(1, words_per_chunk)
    dur_cap = max(0.5, float(total_duration))

    if words:
        for i in range(0, len(words), size):
            grp = words[i : i + size]
            start = max(0.0, min(dur_cap - 0.15, float(grp[0]["start"])))
            end = min(dur_cap, max(float(grp[-1]["end"]), start + 0.25))
            chunks.append(
                {
                    "index": len(chunks),
                    "start": round(start, 3),
                    "end": round(end, 3),
                    "text": " ".join(w["word"] for w in grp).strip(),
                    "words": grp,
                }
            )
    elif fallback_text.strip():
        tokens = fallback_text.strip().split()
        groups = [tokens[i : i + size] for i in range(0, len(tokens), size)]
        step = dur_cap / max(1, len(groups))
        for idx, grp in enumerate(groups):
            start = round(idx * step, 3)
            end = round(min(dur_cap, (idx + 1) * step), 3)
            w_step = (end - start) / max(1, len(grp))
            grp_words = [
                {
                    "word": tok,
                    "start": round(start + wi * w_step, 3),
                    "end": round(start + (wi + 1) * w_step, 3),
                }
                for wi, tok in enumerate(grp)
            ]
            chunks.append(
                {
                    "index": idx,
                    "start": start,
                    "end": end,
                    "text": " ".join(grp),
                    "words": grp_words,
                }
            )

    # Clamping secuencial estricto para evitar superposición entre bloques consecutivos
    for i in range(len(chunks) - 1):
        next_start = float(chunks[i + 1]["start"])
        if float(chunks[i]["end"]) > next_start:
            chunks[i]["end"] = round(max(float(chunks[i]["start"]) + 0.1, next_start - 0.02), 3)
    return chunks


def _generate_hyperframes_html(
    title: str,
    hook: str,
    chunks: List[Dict[str, Any]],
    duration_sec: float,
    profile: Dict[str, Any],
    badge: str = "REEL IA",
    cta_text: str = "Guárdalo y compártelo",
    has_audio: bool = True,
) -> str:
    pal = profile.get("palette", DEFAULT_STYLE_PROFILE["palette"])
    typ = profile.get("typography", DEFAULT_STYLE_PROFILE["typography"])

    bg = _normalize_hex6(pal.get("background", "#0B0F1A"), "#0B0F1A")
    surface = _normalize_hex6(pal.get("surface", "#141B2D"), "#141B2D")
    ink = _normalize_hex6(pal.get("primary_text", "#F8FAFC"), "#F8FAFC")
    muted = _normalize_hex6(pal.get("muted_text", "#94A3B8"), "#94A3B8")
    accent = _normalize_hex6(pal.get("accent", "#22D3EE"), "#22D3EE")
    accent2 = _normalize_hex6(pal.get("accent_secondary", "#F59E0B"), "#F59E0B")
    font_display = _sanitize_css_font(typ.get("display_font", "'Segoe UI', system-ui, sans-serif"))

    is_dark = _hex_luma(bg) < 145
    if is_dark:
        caption_bg = f"{surface}EE"
        caption_ink = "#F8FAFC"
        caption_border = f"{accent}55"
        track_bg = "rgba(255,255,255,0.16)"
        badge_bg = "rgba(255,255,255,0.08)"
        badge_border = f"{accent}66"
        badge_ink = accent
        active_word_ink = accent
        grid_line = "rgba(255,255,255,0.035)"
        cta_ink = "#06101B"
        shadow_color = "rgba(0,0,0,0.45)"
    else:
        dark_accent = _darken_hex(accent, 0.62)
        caption_bg = "#0F172AF2"
        caption_ink = "#F8FAFC"
        caption_border = f"{accent}88"
        track_bg = "rgba(15,23,42,0.14)"
        badge_bg = "rgba(15,23,42,0.07)"
        badge_border = f"{dark_accent}55"
        badge_ink = dark_accent
        active_word_ink = accent if _hex_luma(accent) >= 120 else "#38BDF8"
        grid_line = "rgba(15,23,42,0.045)"
        cta_ink = "#FFFFFF" if _hex_luma(accent) < 150 else "#06101B"
        shadow_color = "rgba(15,23,42,0.16)"

    safe_title = html.escape(title)
    safe_hook = html.escape(hook)
    safe_badge = html.escape(badge)
    safe_cta = html.escape(cta_text)

    dur = round(max(1.5, duration_sec), 3)
    hook_end = round(min(3.0, dur * 0.4), 3)
    cta_start = round(max(hook_end + 0.5, dur - 2.2), 3)
    cta_dur = round(max(0.5, dur - cta_start), 3)

    chunks_html_parts: List[str] = []
    timeline_js_parts: List[str] = []

    timeline_js_parts.append(
        f'tl.fromTo("#progress-fill", {{ scaleX: 0 }}, {{ scaleX: 1, duration: {dur}, ease: "none" }}, 0);'
    )
    timeline_js_parts.append(
        f'tl.fromTo("#glow-a", {{ y: 0, opacity: 0.42 }}, {{ y: -90, opacity: 0.68, duration: {dur}, ease: "sine.inOut" }}, 0);'
    )
    timeline_js_parts.append(
        'tl.fromTo("#hook-card", { opacity: 0, y: 36, scale: 0.95 }, { opacity: 1, y: 0, scale: 1, duration: 0.32, ease: "power3.out" }, 0);'
    )
    if dur > 4.0:
        timeline_js_parts.append(
            f'tl.to("#hook-card", {{ opacity: 0.95, y: -96, scale: 0.9, duration: 0.42, ease: "power2.inOut" }}, {hook_end});'
        )

    for ch in chunks:
        cid = f"cap-{ch['index']}"
        start = max(0.0, min(dur - 0.12, float(ch["start"])))
        end = min(dur, max(start + 0.12, float(ch["end"])))
        cdur = max(0.12, round(end - start, 3))
        words_list = ch.get("words", [])
        word_spans = " ".join(
            f'<span class="w" id="{cid}-w-{wi}">{html.escape(w["word"])}</span>'
            for wi, w in enumerate(words_list)
        )
        chunks_html_parts.append(
            f'<div id="{cid}" class="caption-block" data-start="{round(start, 3)}" data-duration="{cdur}" data-track-index="2">{word_spans}</div>'
        )
        timeline_js_parts.append(
            f'tl.fromTo("#{cid}", {{ opacity: 0, y: 18, scale: 0.97 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.1, ease: "power2.out" }}, {round(start, 3)});'
        )
        # Resaltar únicamente la palabra activa y devolverla a caption_ink al terminar
        for wi, w in enumerate(words_list):
            ws = max(start, min(dur - 0.05, float(w["start"])))
            we = float(w.get("end", ws + 0.18))
            if wi + 1 < len(words_list):
                next_ws = float(words_list[wi + 1]["start"])
                we = min(we, next_ws)
            we = max(ws + 0.05, min(end, we))
            timeline_js_parts.append(
                f'tl.to("#{cid}-w-{wi}", {{ color: "{active_word_ink}", scale: 1.07, duration: 0.05, ease: "power2.out" }}, {round(ws, 3)});'
            )
            if we < end:
                timeline_js_parts.append(
                    f'tl.to("#{cid}-w-{wi}", {{ color: "{caption_ink}", scale: 1.0, duration: 0.05, ease: "power2.out" }}, {round(we, 3)});'
                )
        exit_t = min(dur - 0.04, max(start + 0.08, round(end - 0.06, 3)))
        timeline_js_parts.append(
            f'tl.to("#{cid}", {{ opacity: 0, y: -8, duration: 0.06, ease: "power2.in" }}, {round(exit_t, 3)});'
        )

    timeline_js_parts.append(
        f'tl.fromTo("#cta-pill", {{ opacity: 0, y: 26 }}, {{ opacity: 1, y: 0, duration: 0.28, ease: "back.out(1.6)" }}, {cta_start});'
    )

    audio_tag = (
        f'<audio id="voice-track" src="audio.mp3" data-start="0" data-duration="{dur}" data-track-index="10"></audio>'
        if has_audio
        else ""
    )

    chunks_html = "\n        ".join(chunks_html_parts)
    timeline_js = "\n      ".join(timeline_js_parts)

    return f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>{safe_title}</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{
        --bg: {bg};
        --surface: {surface};
        --ink: {ink};
        --muted: {muted};
        --accent: {accent};
        --accent2: {accent2};
        --caption-bg: {caption_bg};
        --caption-ink: {caption_ink};
        --font-display: {font_display};
      }}
      * {{
        margin: 0;
        padding: 0;
        box-sizing: border-box;
      }}
      html, body {{
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: var(--bg);
        font-family: var(--font-display);
        color: var(--ink);
      }}
      #root {{
        position: relative;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: radial-gradient(circle at 80% 15%, {accent}24, transparent 46%),
                    radial-gradient(circle at 20% 85%, {accent2}1F, transparent 50%),
                    var(--bg);
      }}
      #glow-a {{
        position: absolute;
        width: 720px;
        height: 720px;
        border-radius: 50%;
        top: 220px;
        left: 180px;
        background: radial-gradient(circle, {accent}2E 0%, transparent 70%);
        filter: blur(48px);
        pointer-events: none;
      }}
      #grid-overlay {{
        position: absolute;
        inset: 0;
        background-image: linear-gradient({grid_line} 1px, transparent 1px),
                          linear-gradient(90deg, {grid_line} 1px, transparent 1px);
        background-size: 72px 72px;
        pointer-events: none;
      }}
      #progress-track {{
        position: absolute;
        top: 56px;
        left: 64px;
        right: 64px;
        height: 10px;
        border-radius: 99px;
        background: {track_bg};
        overflow: hidden;
      }}
      #progress-fill {{
        width: 100%;
        height: 100%;
        transform-origin: left center;
        transform: scaleX(0);
        background: linear-gradient(90deg, var(--accent), var(--accent2));
      }}
      #badge {{
        position: absolute;
        top: 108px;
        left: 64px;
        padding: 12px 26px;
        border-radius: 999px;
        background: {badge_bg};
        border: 1.5px solid {badge_border};
        color: {badge_ink};
        font-size: {typ.get('badge_size_px', 28)}px;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
      }}
      #hook-card {{
        position: absolute;
        top: 420px;
        left: 68px;
        right: 68px;
        padding: 52px 48px;
        border-radius: 36px;
        background: {surface}F2;
        border: 2px solid {accent}66;
        box-shadow: 0 30px 70px {shadow_color};
      }}
      #hook-label {{
        color: {accent2 if _hex_luma(accent2) < 160 or is_dark else _darken_hex(accent2, 0.72)};
        font-size: 26px;
        font-weight: 800;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        margin-bottom: 18px;
      }}
      #hook-text {{
        color: var(--ink);
        font-size: {typ.get('hook_size_px', 70)}px;
        font-weight: 800;
        line-height: 1.08;
        letter-spacing: -0.02em;
      }}
      #captions-stage {{
        position: absolute;
        left: 64px;
        right: 64px;
        top: 1160px;
        height: 280px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      .caption-block {{
        position: absolute;
        width: 100%;
        text-align: center;
        font-size: {typ.get('caption_size_px', 56)}px;
        font-weight: 800;
        line-height: 1.24;
        opacity: 0;
        padding: 24px 32px;
        border-radius: 28px;
        background: var(--caption-bg);
        border: 2px solid {caption_border};
        box-shadow: 0 24px 60px rgba(0, 0, 0, 0.28);
      }}
      .caption-block .w {{
        display: inline-block;
        margin: 0 7px;
        color: var(--caption-ink);
      }}
      #cta-pill {{
        position: absolute;
        bottom: 168px;
        left: 50%;
        transform: translateX(-50%);
        padding: 22px 46px;
        border-radius: 999px;
        background: var(--accent);
        color: {cta_ink};
        font-size: 36px;
        font-weight: 800;
        letter-spacing: -0.01em;
        opacity: 0;
        white-space: nowrap;
        box-shadow: 0 18px 44px {accent}55;
      }}
      #footer-brand {{
        position: absolute;
        bottom: 72px;
        left: 64px;
        right: 64px;
        text-align: center;
        color: var(--muted);
        font-size: 26px;
        font-weight: 600;
        letter-spacing: 0.04em;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{dur}"
      data-width="1080"
      data-height="1920"
    >
      <div id="grid-overlay"></div>
      <div id="glow-a"></div>
      <div id="progress-track"><div id="progress-fill"></div></div>
      <div id="badge" class="clip" data-start="0" data-duration="{dur}" data-track-index="1">{safe_badge}</div>
      <div id="hook-card" class="clip" data-start="0" data-duration="{dur}" data-track-index="1">
        <div id="hook-label">ANTIGRAVITY · VIDEO ENGINE</div>
        <h1 id="hook-text">{safe_hook}</h1>
      </div>
      <div id="captions-stage">
        {chunks_html}
      </div>
      <div id="cta-pill" class="clip" data-start="{cta_start}" data-duration="{cta_dur}" data-track-index="3">{safe_cta}</div>
      <div id="footer-brand">{safe_title}</div>
      {audio_tag}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      {timeline_js}
      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""


def build_reel_project(
    title: str,
    script_text: str = "",
    audio_path: Optional[str] = None,
    hook_text: Optional[str] = None,
    badge: str = "REEL IA",
    cta_text: str = "Guárdalo y compártelo",
    voice: str = DEFAULT_VOICE,
    whisper_model: str = "base",
    language: str = "es",
    project_slug: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Construye un proyecto HyperFrames 9:16 completo (Paso 4: 1 solo prompt).
    Acepta audio propio (p. ej. voz grabada o ElevenLabs) o genera voz con Edge TTS.
    """
    studio = init_video_studio()
    slug = _slugify(project_slug or title or "reel")
    proj_dir = Path(studio["folders"]["projects"]) / slug
    proj_dir.mkdir(parents=True, exist_ok=True)

    audio_dest = proj_dir / "audio.mp3"
    voiceover_info: Dict[str, Any] = {}

    if audio_path:
        src_audio = Path(audio_path).resolve()
        if not src_audio.is_file():
            return {"ok": False, "error": f"Audio proporcionado no existe: {src_audio}"}
        if src_audio.suffix.lower() == ".mp3":
            shutil.copy2(src_audio, audio_dest)
        else:
            ffmpeg_bin = resolve_ffmpeg_bin()
            if not ffmpeg_bin:
                return {"ok": False, "error": "FFmpeg necesario para convertir el audio a MP3."}
            conv = _run_cmd(
                [ffmpeg_bin, "-y", "-i", str(src_audio), "-c:a", "libmp3lame", "-q:a", "2", str(audio_dest)],
                timeout=90,
            )
            if conv.returncode != 0 or not audio_dest.is_file():
                return {"ok": False, "error": f"Error convirtiendo audio: {conv.stderr[:300]}"}
        voiceover_info = {
            "engine": "user_audio",
            "source": _portable_path(src_audio),
            "output_path": _portable_path(audio_dest),
        }
    elif script_text.strip():
        vo = generate_voiceover_edge_tts(
            text=script_text.strip(),
            output_path=str(audio_dest),
            voice=voice,
        )
        if not vo.get("ok"):
            return vo
        voiceover_info = vo
    else:
        return {"ok": False, "error": "Debes proporcionar `script_text` o `audio_path`."}

    media_info = probe_media(str(audio_dest))
    duration_sec = max(2.0, float(media_info.get("duration_sec", 0.0) or 0.0))

    # Extraer solo términos técnicos/propios como pista breve para Whisper
    # (pasar el guion entero como initial_prompt provoca que Whisper trunque el final del audio)
    glossary_terms: List[str] = []
    if script_text.strip():
        seen_lower: set[str] = set()
        for tok in re.findall(r"\b[A-Za-z0-9][A-Za-z0-9_-]{1,}\b", script_text):
            is_tech = (
                any(ch.isupper() for ch in tok[1:])
                or tok.isupper()
                or tok.lower() in {"reels", "reel", "whisper", "ffmpeg", "hyperframes", "edge", "tts"}
            )
            if is_tech and tok.lower() not in seen_lower:
                seen_lower.add(tok.lower())
                glossary_terms.append(tok)
    glossary_prompt = ", ".join(glossary_terms[:12]) if glossary_terms else None

    # Transcripción real con Whisper usando únicamente glosario breve cuando aplica
    subs_json = proj_dir / "subtitles.json"
    subs_srt = proj_dir / "subtitles.srt"
    whisper_res = transcribe_audio_whisper(
        audio_path=str(audio_dest),
        model_size=whisper_model,
        language=language,
        output_json=str(subs_json),
        output_srt=None,
        initial_prompt=glossary_prompt,
    )
    if not whisper_res.get("ok"):
        return whisper_res

    profile = load_style_profile()
    words_per_chunk = int(profile.get("pacing", {}).get("words_per_caption_group", 4))
    chunks = _group_words_into_chunks(
        words=whisper_res.get("words", []),
        words_per_chunk=words_per_chunk,
        fallback_text=script_text or whisper_res.get("text", ""),
        total_duration=duration_sec,
    )
    # Generar subtitles.srt desde los bloques agrupados (3-4 palabras) según la hoja de estilo
    write_srt_from_segments(chunks, subs_srt)

    resolved_hook = (hook_text or "").strip()
    if not resolved_hook:
        source_line = (script_text or whisper_res.get("text", "")).strip()
        resolved_hook = re.split(r"[.!?\n]", source_line)[0].strip()[:90] or title

    html_content = _generate_hyperframes_html(
        title=title,
        hook=resolved_hook,
        chunks=chunks,
        duration_sec=duration_sec,
        profile=profile,
        badge=badge,
        cta_text=cta_text,
        has_audio=audio_dest.is_file(),
    )

    index_path = proj_dir / "index.html"
    index_path.write_text(html_content, encoding="utf-8")

    hf_cfg = {
        "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
        "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
        "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
        "media": {"autoProxy": True},
    }
    (proj_dir / "hyperframes.json").write_text(json.dumps(hf_cfg, indent=2), encoding="utf-8")

    pkg_json = {
        "name": slug,
        "private": True,
        "type": "module",
        "scripts": {
            "dev": f"npx --yes hyperframes@{HYPERFRAMES_VERSION} preview",
            "check": f"npx --yes hyperframes@{HYPERFRAMES_VERSION} check",
            "render": f"npx --yes hyperframes@{HYPERFRAMES_VERSION} render",
        },
    }
    (proj_dir / "package.json").write_text(json.dumps(pkg_json, indent=2), encoding="utf-8")

    rel_proj = _portable_path(proj_dir)
    preview_cmd = f'Set-Location "{rel_proj}"; npx --yes hyperframes@{HYPERFRAMES_VERSION} preview'
    meta = {
        "id": slug,
        "title": title,
        "hook": resolved_hook,
        "duration_sec": round(duration_sec, 3),
        "created_at": _now_madrid_iso(),
        "voiceover": voiceover_info,
        "whisper_model": whisper_model,
        "word_count": whisper_res.get("word_count", 0),
        "caption_chunks": len(chunks),
        "style_source_count": profile.get("source_count", 0),
        "style_theme": profile.get("palette", {}).get("theme", "dark"),
        "preview_command": preview_cmd,
    }
    (proj_dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "ok": True,
        "project_dir": str(proj_dir),
        "index_html": str(index_path),
        "audio_path": str(audio_dest),
        "subtitles_json": str(subs_json),
        "subtitles_srt": str(subs_srt),
        "duration_sec": round(duration_sec, 3),
        "word_count": whisper_res.get("word_count", 0),
        "transcript_preview": whisper_res.get("text", "")[:240],
        "hook": resolved_hook,
        "style_theme": meta["style_theme"],
        "preview_command": preview_cmd,
    }


def render_reel_project(
    project_dir: str,
    output_mp4: Optional[str] = None,
    fps: int = 30,
    quality: str = "standard",
    run_lint: bool = True,
    fail_on_lint_error: bool = False,
) -> Dict[str, Any]:
    """Renderiza una composición HyperFrames a MP4 1080x1920 y certifica audio/vídeo."""
    proj = Path(project_dir).resolve()
    if not (proj / "index.html").is_file():
        return {"ok": False, "error": f"No existe index.html en {proj}"}

    npx_runner = resolve_npx_runner()
    if not npx_runner:
        return {"ok": False, "error": "npx no está disponible para ejecutar HyperFrames."}

    studio = init_video_studio()
    if output_mp4:
        out_path = Path(output_mp4).resolve()
    else:
        out_path = Path(studio["folders"]["exports"]) / f"{proj.name}.mp4"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    lint_result: Dict[str, Any] = {"ran": False, "passed": True}
    if run_lint:
        lp = _run_cmd(
            npx_runner + ["--yes", f"hyperframes@{HYPERFRAMES_VERSION}", "lint"],
            cwd=proj,
            timeout=90,
        )
        lint_result = {
            "ran": True,
            "returncode": lp.returncode,
            "passed": lp.returncode == 0,
            "output": (lp.stdout + "\n" + lp.stderr).strip()[-1000:],
        }
        if fail_on_lint_error and lp.returncode != 0:
            return {
                "ok": False,
                "error": "hyperframes lint devolvió errores.",
                "lint": lint_result,
            }

    render_cmd = npx_runner + [
        "--yes",
        f"hyperframes@{HYPERFRAMES_VERSION}",
        "render",
        "-o",
        str(out_path),
        "--fps",
        str(fps),
    ]
    if quality in ("draft", "standard", "high"):
        render_cmd.extend(["--quality", quality])

    proc = _run_cmd(render_cmd, cwd=proj, timeout=360)
    if proc.returncode != 0 or not out_path.is_file() or out_path.stat().st_size == 0:
        return {
            "ok": False,
            "error": f"Render HyperFrames falló: {(proc.stderr or proc.stdout).strip()[-1000:]}",
            "lint": lint_result,
        }

    # Verificar que el MP4 tiene pista de audio; si no, muxear audio.mp3 con FFmpeg
    probe = probe_media(str(out_path))
    muxed_audio = False
    audio_file = proj / "audio.mp3"
    if not probe.get("has_audio") and audio_file.is_file():
        ffmpeg_bin = resolve_ffmpeg_bin()
        if ffmpeg_bin:
            fd, tmp_name = tempfile.mkstemp(dir=str(out_path.parent), suffix=".mux.mp4")
            os.close(fd)
            tmp_mux = Path(tmp_name)
            try:
                mux_proc = _run_cmd(
                    [
                        ffmpeg_bin,
                        "-y",
                        "-i",
                        str(out_path),
                        "-i",
                        str(audio_file),
                        "-c:v",
                        "copy",
                        "-c:a",
                        "aac",
                        "-b:a",
                        "192k",
                        "-shortest",
                        str(tmp_mux),
                    ],
                    timeout=90,
                )
                if mux_proc.returncode == 0 and tmp_mux.is_file() and tmp_mux.stat().st_size > 0:
                    tmp_mux.replace(out_path)
                    muxed_audio = True
                    probe = probe_media(str(out_path))
            finally:
                tmp_mux.unlink(missing_ok=True)

    # Certificación 9:16 con el motor REA existente si está disponible
    creative_audit: Dict[str, Any] = {}
    rea_certified = False
    try:
        from rea_instagram_engine import rea_audit_creative_asset

        creative_audit = rea_audit_creative_asset(str(out_path), asset_type="reel_video")
        if isinstance(creative_audit, dict):
            rea_certified = bool(
                creative_audit.get("aprobado")
                or creative_audit.get("approved")
                or creative_audit.get("certificado")
                or creative_audit.get("valid")
                or creative_audit.get("ok")
            )
    except Exception as exc:
        creative_audit = {"warning": f"No se pudo ejecutar auditoría REA: {exc}"}

    return {
        "ok": True,
        "output_mp4": str(out_path),
        "size_bytes": out_path.stat().st_size,
        "sha256": _sha256_file(out_path),
        "muxed_audio_fallback": muxed_audio,
        "media_probe": probe,
        "lint": lint_result,
        "rea_audit": creative_audit,
        "rea_certified": rea_certified,
    }

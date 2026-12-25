# -*- coding: utf-8 -*-
"""
engine/accounts.py - Aislamiento multi-cuenta bajo `accounts/<slug>/` con `active.json`.

Permite gestionar múltiples perfiles de Instagram (voz, guía de estilo, radar, estado de sesión,
analítica SQLite, portadas, carruseles y exportaciones) con validación estricta de slugs y
contención de rutas dentro de `PROJECT_ROOT` o `tempfile.gettempdir()`.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

try:
    _MADRID_TZ = ZoneInfo("Europe/Madrid")
except Exception:
    _MADRID_TZ = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ACCOUNTS_ROOT = PROJECT_ROOT / "accounts"
LEGACY_VOICE_PATH = PROJECT_ROOT / "templates" / "voice.md"
ACTIVE_FILENAME = "active.json"
PROFILE_FILENAME = "account.json"
DEFAULT_SLUG = "default"
MAX_VOICE_BYTES = 256 * 1024

_ACCOUNTS_LOCK = threading.RLock()
_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")
_HANDLE_RE = re.compile(r"^[A-Za-z0-9._]{0,30}$")


def _atomic_write_text(path: Path, content: str) -> None:
    """Escribe texto UTF-8 de forma atómica usando temporal en el mismo directorio y os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _now_madrid_iso() -> str:
    """Devuelve marca temporal ISO-8601 en Europe/Madrid (con fallback local sin tzdata)."""
    if _MADRID_TZ is not None:
        return datetime.now(_MADRID_TZ).isoformat(timespec="seconds")
    return datetime.now().isoformat(timespec="seconds")


def _is_within_root(target: Path, root: Path) -> bool:
    """Comprueba de forma segura que target resida dentro de root."""
    resolved = target.resolve()
    resolved_root = root.resolve()
    try:
        return resolved.is_relative_to(resolved_root)
    except AttributeError:
        norm_resolved = os.path.normcase(str(resolved))
        norm_root = os.path.normcase(str(resolved_root))
        try:
            return os.path.commonpath([norm_resolved, norm_root]) == norm_root
        except ValueError:
            return False


def _resolve_base_dir(base_dir: Optional[str] = None) -> Path:
    """Valida que base_dir (opcional) esté dentro de PROJECT_ROOT o tempdir del sistema."""
    if base_dir is None or not str(base_dir).strip():
        return DEFAULT_ACCOUNTS_ROOT.resolve()
    try:
        resolved = Path(str(base_dir)).expanduser().resolve()
    except Exception as exc:
        raise ValueError(f"base_dir inválido: {exc}") from exc

    allowed_roots = [PROJECT_ROOT.resolve(), Path(tempfile.gettempdir()).resolve()]
    if any(_is_within_root(resolved, root) for root in allowed_roots):
        return resolved
    raise ValueError(f"base_dir fuera de directorios permitidos (proyecto o temporal): {resolved}")


def _validate_slug(slug: Optional[str]) -> str:
    """Valida slug estricto ^[a-z0-9][a-z0-9_-]{0,31}$ evitando traversal."""
    clean = (slug or "").strip()
    if not _SLUG_RE.match(clean):
        raise ValueError(
            f"Slug de cuenta inválido '{slug}'. Debe cumplir ^[a-z0-9][a-z0-9_-]{{0,31}}$."
        )
    return clean


def _account_dir_for(slug: str, root: Path) -> Path:
    """Resuelve el directorio de la cuenta verificando contención estricta bajo root."""
    valid_slug = _validate_slug(slug)
    acc_dir = (root / valid_slug).resolve()
    if not _is_within_root(acc_dir, root) or acc_dir == root.resolve():
        raise ValueError(f"Ruta de cuenta fuera del directorio base permitido: {acc_dir}")
    return acc_dir


def _active_file(root: Path) -> Path:
    return root / ACTIVE_FILENAME


def _read_active_slug(root: Path) -> Optional[str]:
    active_path = _active_file(root)
    if not active_path.is_file():
        return None
    try:
        data = json.loads(active_path.read_text(encoding="utf-8"))
        slug = str(data.get("active_slug") or "").strip()
        return slug if _SLUG_RE.match(slug) else None
    except Exception:
        return None


def _write_active_slug(root: Path, slug: str) -> None:
    root.mkdir(parents=True, exist_ok=True)
    payload = {"active_slug": slug, "updated_at": _now_madrid_iso()}
    _atomic_write_text(_active_file(root), json.dumps(payload, indent=2, ensure_ascii=False))


def _read_profile(acc_dir: Path, fallback_slug: str) -> Dict[str, Any]:
    prof_path = acc_dir / PROFILE_FILENAME
    if prof_path.is_file():
        try:
            data = json.loads(prof_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("slug", fallback_slug)
                return data
        except Exception:
            pass
    return {
        "slug": fallback_slug,
        "display_name": fallback_slug,
        "handle": "",
        "created_at": None,
        "updated_at": None,
    }


def _write_profile(acc_dir: Path, profile: Dict[str, Any]) -> None:
    prof_path = acc_dir / PROFILE_FILENAME
    _atomic_write_text(prof_path, json.dumps(profile, indent=2, ensure_ascii=False))


def _build_paths_dict(slug: str, acc_dir: Path) -> Dict[str, str]:
    """Construye el mapa canónico de rutas aisladas de una cuenta."""
    return {
        "slug": slug,
        "dir": str(acc_dir),
        "voice_md": str(acc_dir / "voice.md"),
        "style_guide_md": str(acc_dir / "style_guide.md"),
        "style_profile_json": str(acc_dir / "style_profile.json"),
        "radar_json": str(acc_dir / "radar.json"),
        "storage_state_json": str(acc_dir / "instagram_storage_state.json"),
        "analytics_db": str(acc_dir / "analytics.db"),
        "covers_dir": str(acc_dir / "covers"),
        "carousels_dir": str(acc_dir / "carousels"),
        "exports_dir": str(acc_dir / "exports"),
    }


def _ensure_subdirs(paths: Dict[str, str]) -> None:
    """Crea la estructura de subdirectorios de una cuenta."""
    for key in ("dir", "covers_dir", "carousels_dir", "exports_dir"):
        Path(paths[key]).mkdir(parents=True, exist_ok=True)


def _discover_account_slugs(root: Path) -> List[str]:
    """Lista slugs válidos existentes dentro de root."""
    if not root.is_dir():
        return []
    slugs: List[str] = []
    for entry in sorted(root.iterdir(), key=lambda p: p.name):
        if entry.is_dir() and _SLUG_RE.match(entry.name):
            slugs.append(entry.name)
    return slugs


def _provision_default_if_missing(root: Path) -> str:
    """Auto-aprovisiona la cuenta `default` si no existe ninguna, copiando templates/voice.md."""
    with _ACCOUNTS_LOCK:
        root.mkdir(parents=True, exist_ok=True)
        existing = _discover_account_slugs(root)
        if existing:
            active = _read_active_slug(root)
            if active and active in existing:
                return active
            chosen = DEFAULT_SLUG if DEFAULT_SLUG in existing else existing[0]
            _write_active_slug(root, chosen)
            return chosen

        acc_dir = _account_dir_for(DEFAULT_SLUG, root)
        paths = _build_paths_dict(DEFAULT_SLUG, acc_dir)
        _ensure_subdirs(paths)

        voice_target = Path(paths["voice_md"])
        if not voice_target.exists():
            if LEGACY_VOICE_PATH.is_file():
                _atomic_write_text(voice_target, LEGACY_VOICE_PATH.read_text(encoding="utf-8"))
            else:
                _atomic_write_text(voice_target, "# voice.md (Cuenta default)\n")

        now = _now_madrid_iso()
        _write_profile(
            acc_dir,
            {
                "slug": DEFAULT_SLUG,
                "display_name": "Cuenta Principal",
                "handle": "",
                "created_at": now,
                "updated_at": now,
            },
        )
        _write_active_slug(root, DEFAULT_SLUG)
        return DEFAULT_SLUG


def get_account_paths(
    slug: Optional[str] = None,
    base_dir: Optional[str] = None,
) -> Dict[str, str]:
    """
    Devuelve todas las rutas aisladas de una cuenta (o de la cuenta activa si slug es None).
    Lanza ValueError si base_dir o slug incumplen las reglas de seguridad.
    """
    root = _resolve_base_dir(base_dir)
    if slug is None or not str(slug).strip():
        target_slug = _provision_default_if_missing(root)
    else:
        target_slug = _validate_slug(slug)
    acc_dir = _account_dir_for(target_slug, root)
    return _build_paths_dict(target_slug, acc_dir)


def list_accounts(base_dir: Optional[str] = None) -> Dict[str, Any]:
    """Lista todas las cuentas configuradas y señala cuál está activa."""
    try:
        root = _resolve_base_dir(base_dir)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}

    active_slug = _read_active_slug(root)
    slugs = _discover_account_slugs(root)
    accounts: List[Dict[str, Any]] = []
    for s in slugs:
        acc_dir = _account_dir_for(s, root)
        prof = _read_profile(acc_dir, s)
        paths = _build_paths_dict(s, acc_dir)
        accounts.append({
            **prof,
            "slug": s,
            "is_active": s == active_slug,
            "has_voice_md": Path(paths["voice_md"]).is_file(),
            "has_storage_state": Path(paths["storage_state_json"]).is_file(),
            "paths": paths,
        })

    return {
        "ok": True,
        "base_dir": str(root),
        "active_slug": active_slug,
        "total": len(accounts),
        "accounts": accounts,
    }


def get_active_account(base_dir: Optional[str] = None) -> Dict[str, Any]:
    """
    Obtiene la cuenta activa. Si no existen cuentas, auto-aprovisiona `default`
    copiando `templates/voice.md` (sin borrar el archivo original).
    """
    try:
        root = _resolve_base_dir(base_dir)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}

    with _ACCOUNTS_LOCK:
        active_slug = _provision_default_if_missing(root)
        acc_dir = _account_dir_for(active_slug, root)
        paths = _build_paths_dict(active_slug, acc_dir)
        profile = _read_profile(acc_dir, active_slug)
    return {
        "ok": True,
        "slug": active_slug,
        "account": {**profile, "slug": active_slug, "is_active": True},
        "paths": paths,
    }


def create_account(
    slug: str,
    display_name: str = "",
    handle: str = "",
    voice_notes: str = "",
    set_active: bool = False,
    base_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Crea un perfil aislado de cuenta bajo `<base_dir>/<slug>/`."""
    try:
        root = _resolve_base_dir(base_dir)
        clean_slug = _validate_slug(slug)
        acc_dir = _account_dir_for(clean_slug, root)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}

    clean_handle = (handle or "").strip().lstrip("@").lower()
    if clean_handle and not _HANDLE_RE.match(clean_handle):
        return {"ok": False, "error": f"Handle de Instagram inválido: '{handle}'."}

    with _ACCOUNTS_LOCK:
        root.mkdir(parents=True, exist_ok=True)
        try:
            acc_dir.mkdir(exist_ok=False)
        except FileExistsError:
            return {"ok": False, "error": f"La cuenta '{clean_slug}' ya existe."}

        paths = _build_paths_dict(clean_slug, acc_dir)
        _ensure_subdirs(paths)

        voice_path = Path(paths["voice_md"])
        if (voice_notes or "").strip():
            _atomic_write_text(voice_path, voice_notes.strip() + "\n")
        elif LEGACY_VOICE_PATH.is_file():
            _atomic_write_text(voice_path, LEGACY_VOICE_PATH.read_text(encoding="utf-8"))
        else:
            _atomic_write_text(voice_path, f"# voice.md ({display_name or clean_slug})\n")

        now = _now_madrid_iso()
        profile = {
            "slug": clean_slug,
            "display_name": (display_name or clean_slug).strip(),
            "handle": clean_handle,
            "created_at": now,
            "updated_at": now,
        }
        _write_profile(acc_dir, profile)

        if set_active or _read_active_slug(root) is None:
            _write_active_slug(root, clean_slug)
        active_slug = _read_active_slug(root)

    return {
        "ok": True,
        "slug": clean_slug,
        "active": active_slug == clean_slug,
        "account": {**profile, "is_active": active_slug == clean_slug},
        "paths": paths,
    }


def set_active_account(slug: str, base_dir: Optional[str] = None) -> Dict[str, Any]:
    """Establece una cuenta existente como la cuenta activa en `active.json`."""
    try:
        root = _resolve_base_dir(base_dir)
        clean_slug = _validate_slug(slug)
        acc_dir = _account_dir_for(clean_slug, root)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}

    with _ACCOUNTS_LOCK:
        if not acc_dir.is_dir():
            return {"ok": False, "error": f"La cuenta '{clean_slug}' no existe."}

        _write_active_slug(root, clean_slug)
        paths = _build_paths_dict(clean_slug, acc_dir)
        profile = _read_profile(acc_dir, clean_slug)
    return {
        "ok": True,
        "active_slug": clean_slug,
        "account": {**profile, "slug": clean_slug, "is_active": True},
        "paths": paths,
    }


def update_account_voice(
    slug: str,
    content: str,
    base_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Actualiza el archivo `voice.md` aislado de una cuenta existente."""
    try:
        root = _resolve_base_dir(base_dir)
        clean_slug = _validate_slug(slug)
        acc_dir = _account_dir_for(clean_slug, root)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}

    if not isinstance(content, str):
        return {"ok": False, "error": "content debe ser una cadena de texto."}

    content_bytes = len(content.encode("utf-8"))
    if content_bytes > MAX_VOICE_BYTES:
        return {
            "ok": False,
            "error": f"voice.md excede el tamaño máximo permitido ({MAX_VOICE_BYTES} bytes; recibido: {content_bytes}).",
        }

    with _ACCOUNTS_LOCK:
        if not acc_dir.is_dir():
            return {"ok": False, "error": f"La cuenta '{clean_slug}' no existe."}

        voice_path = acc_dir / "voice.md"
        _atomic_write_text(voice_path, content)

        profile = _read_profile(acc_dir, clean_slug)
        profile["updated_at"] = _now_madrid_iso()
        _write_profile(acc_dir, profile)
        size_bytes = voice_path.stat().st_size

    return {
        "ok": True,
        "slug": clean_slug,
        "voice_md": str(voice_path),
        "bytes": size_bytes,
        "updated_at": profile["updated_at"],
    }


def delete_account(slug: str, base_dir: Optional[str] = None) -> Dict[str, Any]:
    """
    Elimina una cuenta existente. Rechaza eliminar la última cuenta restante o
    `default` mientras esté activa (o cualquier cuenta activa sin cambiar primero).
    """
    try:
        root = _resolve_base_dir(base_dir)
        clean_slug = _validate_slug(slug)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}

    with _ACCOUNTS_LOCK:
        raw_acc_dir = root / clean_slug
        if raw_acc_dir.is_symlink():
            return {
                "ok": False,
                "error": f"No se permite eliminar el enlace simbólico '{clean_slug}'.",
            }

        try:
            acc_dir = _account_dir_for(clean_slug, root)
        except ValueError as exc:
            return {"ok": False, "error": str(exc)}

        if not acc_dir.is_dir():
            return {"ok": False, "error": f"La cuenta '{clean_slug}' no existe."}

        slugs = _discover_account_slugs(root)
        if len(slugs) <= 1:
            return {
                "ok": False,
                "error": "No se puede eliminar la última cuenta restante.",
            }

        active_slug = _read_active_slug(root)
        if clean_slug == DEFAULT_SLUG and active_slug == DEFAULT_SLUG:
            return {
                "ok": False,
                "error": "No se puede eliminar la cuenta 'default' mientras esté activa; cambia primero a otra cuenta.",
            }
        if active_slug == clean_slug:
            return {
                "ok": False,
                "error": f"No se puede eliminar la cuenta activa '{clean_slug}'; cambia primero a otra cuenta.",
            }

        if raw_acc_dir.is_symlink():
            return {
                "ok": False,
                "error": f"No se permite eliminar el enlace simbólico '{clean_slug}'.",
            }
        shutil.rmtree(acc_dir)
    return {
        "ok": True,
        "deleted_slug": clean_slug,
        "active_slug": active_slug,
        "remaining": len(slugs) - 1,
    }

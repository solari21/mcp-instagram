# -*- coding: utf-8 -*-
"""
engine/analytics_store.py - Almacén histórico SQLite de snapshots de perfil y métricas de Reels.

Todas las consultas están parametrizadas (cero SQL injection), las rutas se validan dentro de
`PROJECT_ROOT` o `tempfile.gettempdir()`, las conexiones se cierran explícitamente con
`contextlib.closing` y la exportación CSV (UTF-8-SIG) neutraliza inyecciones de fórmulas (`=+-@`).
"""

from __future__ import annotations

import csv
import math
import os
import re
import sqlite3
import statistics
import sys
import tempfile
from contextlib import closing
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
DEFAULT_ANALYTICS_DB = PROJECT_ROOT / "data" / "analytics.db"
DEFAULT_EXPORTS_DIR = PROJECT_ROOT / "data" / "exports"

_HANDLE_RE = re.compile(r"^[A-Za-z0-9._]{1,30}$")
_VALID_EXPORT_TABLES = {"snapshots", "reels", "all"}
_CSV_CONTROL_PREFIXES = ("\t", "\r", "\n")
_CSV_FORMULA_PREFIXES = ("=", "+", "-", "@", "|", "\uff1d", "\uff0b", "\uff0d", "\uff20")
_OUTLIER_TRUE_STRINGS = {"1", "true", "yes", "si", "sí"}
_OUTLIER_FALSE_STRINGS = {"0", "false", "no", ""}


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


def _resolve_safe_path(raw_path: Optional[str], default_path: Path) -> Tuple[Optional[Path], str]:
    """Valida que una ruta quede contenida dentro de PROJECT_ROOT o tempdir del sistema."""
    target = default_path if (raw_path is None or not str(raw_path).strip()) else Path(str(raw_path))
    try:
        resolved = target.expanduser().resolve()
    except Exception as exc:
        return None, f"Ruta inválida: {exc}"

    allowed_roots = [PROJECT_ROOT.resolve(), Path(tempfile.gettempdir()).resolve()]
    for root in allowed_roots:
        if _is_within_root(resolved, root):
            return resolved, ""
    return None, f"Ruta fuera de directorios permitidos (proyecto o temporal): {resolved}"


def _normalize_handle(handle: str) -> str:
    return (handle or "").strip().lstrip("@").lower()


def _csv_safe(value: Any) -> Any:
    """Neutraliza formula injection en celdas CSV textuales."""
    if value is None:
        return ""
    if isinstance(value, str) and (
        value.startswith(_CSV_CONTROL_PREFIXES)
        or value.lstrip(" \t\r\n").startswith(_CSV_FORMULA_PREFIXES)
    ):
        return "'" + value
    return value


def _connect(db_file: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_file), timeout=15)
    conn.row_factory = sqlite3.Row
    return conn


def init_analytics_db(db_path: Optional[str] = None) -> Dict[str, Any]:
    """Inicializa la base de datos SQLite y crea las tablas si no existen."""
    target, err = _resolve_safe_path(db_path, DEFAULT_ANALYTICS_DB)
    if target is None:
        return {"ok": False, "error": f"db_path bloqueado: {err}"}

    target.parent.mkdir(parents=True, exist_ok=True)
    with closing(_connect(target)) as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS profile_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    handle TEXT NOT NULL,
                    followers INTEGER NOT NULL DEFAULT 0,
                    following INTEGER NOT NULL DEFAULT 0,
                    posts_count INTEGER NOT NULL DEFAULT 0,
                    audit_score REAL,
                    median_views REAL,
                    outliers_count INTEGER NOT NULL DEFAULT 0,
                    notes TEXT NOT NULL DEFAULT '',
                    recorded_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS reel_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    handle TEXT NOT NULL,
                    shortcode TEXT NOT NULL DEFAULT '',
                    url TEXT NOT NULL DEFAULT '',
                    views INTEGER NOT NULL DEFAULT 0,
                    likes INTEGER NOT NULL DEFAULT 0,
                    comments INTEGER NOT NULL DEFAULT 0,
                    hook TEXT NOT NULL DEFAULT '',
                    formula TEXT NOT NULL DEFAULT '',
                    outlier_multiple REAL,
                    is_outlier INTEGER NOT NULL DEFAULT 0,
                    recorded_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_snapshots_handle_time "
                "ON profile_snapshots(handle, recorded_at)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_reels_handle_views "
                "ON reel_metrics(handle, views)"
            )

    return {
        "ok": True,
        "db_path": str(target),
        "tables": ["profile_snapshots", "reel_metrics"],
    }


def record_profile_snapshot(
    handle: str,
    followers: int = 0,
    following: int = 0,
    posts_count: int = 0,
    audit_score: Optional[float] = None,
    median_views: Optional[float] = None,
    outliers_count: int = 0,
    notes: str = "",
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Registra una instantánea histórica del perfil en `profile_snapshots`."""
    clean_handle = _normalize_handle(handle)
    if not clean_handle or not _HANDLE_RE.match(clean_handle):
        return {"ok": False, "error": f"Handle de Instagram inválido: '{handle}'."}

    init_res = init_analytics_db(db_path=db_path)
    if not init_res.get("ok"):
        return init_res
    target = Path(init_res["db_path"])
    recorded_at = _now_madrid_iso()

    try:
        followers_val = max(0, int(0 if followers is None else followers))
        following_val = max(0, int(0 if following is None else following))
        posts_val = max(0, int(0 if posts_count is None else posts_count))
        outliers_val = max(0, int(0 if outliers_count is None else outliers_count))
        audit_val = float(audit_score) if audit_score is not None else None
        median_val = float(median_views) if median_views is not None else None
    except (TypeError, ValueError) as exc:
        return {"ok": False, "error": f"Valor numérico inválido en snapshot: {exc}"}

    if audit_val is not None and not math.isfinite(audit_val):
        return {"ok": False, "error": "audit_score debe ser un número finito."}
    if median_val is not None and not math.isfinite(median_val):
        return {"ok": False, "error": "median_views debe ser un número finito."}

    with closing(_connect(target)) as conn:
        with conn:
            cur = conn.execute(
                """
                INSERT INTO profile_snapshots
                    (handle, followers, following, posts_count, audit_score,
                     median_views, outliers_count, notes, recorded_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    clean_handle,
                    followers_val,
                    following_val,
                    posts_val,
                    audit_val,
                    median_val,
                    outliers_val,
                    str(notes or "").strip(),
                    recorded_at,
                ),
            )
            row_id = cur.lastrowid

    return {
        "ok": True,
        "id": row_id,
        "handle": clean_handle,
        "followers": followers_val,
        "following": following_val,
        "posts_count": posts_val,
        "audit_score": audit_val,
        "median_views": median_val,
        "outliers_count": outliers_val,
        "notes": str(notes or "").strip(),
        "recorded_at": recorded_at,
        "db_path": str(target),
    }


def record_reel_metrics(
    handle: str,
    reels: List[Dict[str, Any]],
    median_views: Optional[float] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Inserta métricas de uno o varios Reels y calcula `outlier_multiple` / `is_outlier`."""
    clean_handle = _normalize_handle(handle)
    if not clean_handle or not _HANDLE_RE.match(clean_handle):
        return {"ok": False, "error": f"Handle de Instagram inválido: '{handle}'."}

    if not isinstance(reels, list) or not reels:
        return {"ok": False, "error": "reels debe ser una lista no vacía de diccionarios."}

    init_res = init_analytics_db(db_path=db_path)
    if not init_res.get("ok"):
        return init_res
    target = Path(init_res["db_path"])
    recorded_at = _now_madrid_iso()

    parsed_views: List[int] = []
    for item in reels:
        if not isinstance(item, dict):
            continue
        raw_v = item.get("views", item.get("reproducciones", item.get("plays", 0)))
        try:
            v_int = max(0, int(raw_v or 0))
            if v_int > 0:
                parsed_views.append(v_int)
        except (TypeError, ValueError):
            pass

    if median_views is not None:
        try:
            base_median: Optional[float] = float(median_views)
        except (TypeError, ValueError):
            return {"ok": False, "error": f"median_views inválido: '{median_views}'."}
        if not math.isfinite(base_median):
            return {"ok": False, "error": "median_views debe ser un número finito."}
    elif parsed_views:
        base_median = float(statistics.median(parsed_views))
    else:
        base_median = None

    rows_to_insert: List[Tuple[Any, ...]] = []
    outliers_detected = 0

    for item in reels:
        if not isinstance(item, dict):
            continue
        shortcode = str(item.get("shortcode") or item.get("code") or "").strip()
        url = str(item.get("url") or "").strip()
        try:
            views = max(0, int(item.get("views", item.get("reproducciones", item.get("plays", 0))) or 0))
            likes = max(0, int(item.get("likes", item.get("me_gusta", 0)) or 0))
            comments = max(0, int(item.get("comments", item.get("comentarios", 0)) or 0))
        except (TypeError, ValueError):
            views, likes, comments = 0, 0, 0

        hook = str(item.get("hook", item.get("gancho", "")) or "").strip()
        formula = str(item.get("formula", item.get("formula_detectada", "")) or "").strip()

        raw_mult = item.get("outlier_multiple", item.get("multiplicador"))
        if raw_mult is not None:
            try:
                parsed_mult = float(raw_mult)
            except (TypeError, ValueError):
                mult = None
            else:
                if not math.isfinite(parsed_mult):
                    return {"ok": False, "error": f"outlier_multiple debe ser un número finito: '{raw_mult}'."}
                mult = round(parsed_mult, 2)
        elif base_median and base_median > 0:
            computed_mult = round(views / base_median, 2)
            if not math.isfinite(computed_mult):
                return {"ok": False, "error": "outlier_multiple calculado no es finito."}
            mult = computed_mult
        else:
            mult = None

        raw_outlier = item.get("is_outlier", item.get("es_outlier_real"))
        if raw_outlier is not None:
            if isinstance(raw_outlier, bool):
                is_outlier = 1 if raw_outlier else 0
            elif isinstance(raw_outlier, str):
                norm_flag = raw_outlier.strip().lower()
                if norm_flag in _OUTLIER_TRUE_STRINGS:
                    is_outlier = 1
                elif norm_flag in _OUTLIER_FALSE_STRINGS:
                    is_outlier = 0
                else:
                    return {"ok": False, "error": f"Valor is_outlier inválido: '{raw_outlier}'."}
            else:
                is_outlier = 1 if bool(raw_outlier) else 0
        else:
            is_outlier = 1 if (mult is not None and mult >= 2.0) else 0

        if is_outlier:
            outliers_detected += 1

        rows_to_insert.append((
            clean_handle,
            shortcode,
            url,
            views,
            likes,
            comments,
            hook,
            formula,
            mult,
            is_outlier,
            recorded_at,
        ))

    if not rows_to_insert:
        return {"ok": False, "error": "No se encontraron registros válidos de Reels para guardar."}

    with closing(_connect(target)) as conn:
        with conn:
            conn.executemany(
                """
                INSERT INTO reel_metrics
                    (handle, shortcode, url, views, likes, comments,
                     hook, formula, outlier_multiple, is_outlier, recorded_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows_to_insert,
            )

    return {
        "ok": True,
        "handle": clean_handle,
        "inserted": len(rows_to_insert),
        "outliers_detected": outliers_detected,
        "median_views": base_median,
        "recorded_at": recorded_at,
        "db_path": str(target),
    }


def get_analytics_summary(
    handle: Optional[str] = None,
    limit: int = 50,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Calcula KPIs históricos, snapshots recientes, top outliers y handles seguidos."""
    init_res = init_analytics_db(db_path=db_path)
    if not init_res.get("ok"):
        return init_res
    target = Path(init_res["db_path"])

    safe_limit = max(1, min(int(limit or 50), 500))
    clean_handle = _normalize_handle(handle) if handle else None
    if clean_handle and not _HANDLE_RE.match(clean_handle):
        return {"ok": False, "error": f"Handle de Instagram inválido: '{handle}'."}

    with closing(_connect(target)) as conn:
        if clean_handle:
            total_snapshots = conn.execute(
                "SELECT COUNT(*) FROM profile_snapshots WHERE handle = ?",
                (clean_handle,),
            ).fetchone()[0]
            total_reels = conn.execute(
                "SELECT COUNT(*) FROM reel_metrics WHERE handle = ?",
                (clean_handle,),
            ).fetchone()[0]
            total_outliers = conn.execute(
                "SELECT COUNT(*) FROM reel_metrics WHERE handle = ? AND is_outlier = 1",
                (clean_handle,),
            ).fetchone()[0]
            avg_audit = conn.execute(
                "SELECT AVG(audit_score) FROM profile_snapshots WHERE handle = ? AND audit_score IS NOT NULL",
                (clean_handle,),
            ).fetchone()[0]
            latest_med_row = conn.execute(
                "SELECT median_views FROM profile_snapshots "
                "WHERE handle = ? AND median_views IS NOT NULL ORDER BY recorded_at DESC, id DESC LIMIT 1",
                (clean_handle,),
            ).fetchone()
            snap_rows = conn.execute(
                "SELECT * FROM profile_snapshots WHERE handle = ? "
                "ORDER BY recorded_at DESC, id DESC LIMIT ?",
                (clean_handle, safe_limit),
            ).fetchall()
            outlier_rows = conn.execute(
                "SELECT * FROM reel_metrics WHERE handle = ? AND is_outlier = 1 "
                "ORDER BY COALESCE(outlier_multiple, 0) DESC, views DESC LIMIT ?",
                (clean_handle, safe_limit),
            ).fetchall()
        else:
            total_snapshots = conn.execute("SELECT COUNT(*) FROM profile_snapshots").fetchone()[0]
            total_reels = conn.execute("SELECT COUNT(*) FROM reel_metrics").fetchone()[0]
            total_outliers = conn.execute(
                "SELECT COUNT(*) FROM reel_metrics WHERE is_outlier = 1"
            ).fetchone()[0]
            avg_audit = conn.execute(
                "SELECT AVG(audit_score) FROM profile_snapshots WHERE audit_score IS NOT NULL"
            ).fetchone()[0]
            latest_med_row = conn.execute(
                "SELECT median_views FROM profile_snapshots "
                "WHERE median_views IS NOT NULL ORDER BY recorded_at DESC, id DESC LIMIT 1"
            ).fetchone()
            snap_rows = conn.execute(
                "SELECT * FROM profile_snapshots ORDER BY recorded_at DESC, id DESC LIMIT ?",
                (safe_limit,),
            ).fetchall()
            outlier_rows = conn.execute(
                "SELECT * FROM reel_metrics WHERE is_outlier = 1 "
                "ORDER BY COALESCE(outlier_multiple, 0) DESC, views DESC LIMIT ?",
                (safe_limit,),
            ).fetchall()

        handle_rows = conn.execute(
            """
            SELECT handle FROM profile_snapshots
            UNION
            SELECT handle FROM reel_metrics
            ORDER BY handle ASC
            """
        ).fetchall()

    snapshots = [dict(r) for r in snap_rows]
    top_outliers = [dict(r) for r in outlier_rows]
    tracked_handles = [r["handle"] for r in handle_rows]

    return {
        "ok": True,
        "handle": clean_handle,
        "db_path": str(target),
        "total_snapshots": int(total_snapshots),
        "total_reels": int(total_reels),
        "total_outliers": int(total_outliers),
        "avg_audit_score": round(float(avg_audit), 2) if avg_audit is not None else None,
        "latest_median_views": (
            float(latest_med_row["median_views"]) if latest_med_row is not None else None
        ),
        "snapshots": snapshots,
        "top_outliers": top_outliers,
        "tracked_handles": tracked_handles,
    }


def export_analytics_csv(
    table: str = "all",
    handle: Optional[str] = None,
    output_path: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Exporta `snapshots`, `reels` o `all` a CSV codificado en UTF-8-SIG,
    escapando valores textuales peligrosos contra inyección de fórmulas (`=+-@`).
    """
    norm_table = (table or "all").strip().lower()
    if norm_table not in _VALID_EXPORT_TABLES:
        return {
            "ok": False,
            "error": f"table inválido '{table}'. Permitidos: {', '.join(sorted(_VALID_EXPORT_TABLES))}.",
        }

    clean_handle = _normalize_handle(handle) if handle else None
    if clean_handle and not _HANDLE_RE.match(clean_handle):
        return {"ok": False, "error": f"Handle de Instagram inválido: '{handle}'."}

    init_res = init_analytics_db(db_path=db_path)
    if not init_res.get("ok"):
        return init_res
    target_db = Path(init_res["db_path"])

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    default_out = DEFAULT_EXPORTS_DIR / f"analytics_{norm_table}_{stamp}.csv"
    out_file, out_err = _resolve_safe_path(output_path, default_out)
    if out_file is None:
        return {"ok": False, "error": f"output_path bloqueado: {out_err}"}

    out_file.parent.mkdir(parents=True, exist_ok=True)
    rows_written = 0

    with closing(_connect(target_db)) as conn:
        snap_rows: List[sqlite3.Row] = []
        reel_rows: List[sqlite3.Row] = []

        if norm_table in {"snapshots", "all"}:
            if clean_handle:
                snap_rows = conn.execute(
                    "SELECT id, handle, followers, following, posts_count, audit_score, "
                    "median_views, outliers_count, notes, recorded_at "
                    "FROM profile_snapshots WHERE handle = ? ORDER BY recorded_at DESC, id DESC",
                    (clean_handle,),
                ).fetchall()
            else:
                snap_rows = conn.execute(
                    "SELECT id, handle, followers, following, posts_count, audit_score, "
                    "median_views, outliers_count, notes, recorded_at "
                    "FROM profile_snapshots ORDER BY recorded_at DESC, id DESC"
                ).fetchall()

        if norm_table in {"reels", "all"}:
            if clean_handle:
                reel_rows = conn.execute(
                    "SELECT id, handle, shortcode, url, views, likes, comments, hook, "
                    "formula, outlier_multiple, is_outlier, recorded_at "
                    "FROM reel_metrics WHERE handle = ? ORDER BY recorded_at DESC, id DESC",
                    (clean_handle,),
                ).fetchall()
            else:
                reel_rows = conn.execute(
                    "SELECT id, handle, shortcode, url, views, likes, comments, hook, "
                    "formula, outlier_multiple, is_outlier, recorded_at "
                    "FROM reel_metrics ORDER BY recorded_at DESC, id DESC"
                ).fetchall()

    with out_file.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        if norm_table == "snapshots":
            headers = [
                "id", "handle", "followers", "following", "posts_count",
                "audit_score", "median_views", "outliers_count", "notes", "recorded_at",
            ]
            writer.writerow(headers)
            for row in snap_rows:
                writer.writerow([_csv_safe(row[h]) for h in headers])
                rows_written += 1
        elif norm_table == "reels":
            headers = [
                "id", "handle", "shortcode", "url", "views", "likes", "comments",
                "hook", "formula", "outlier_multiple", "is_outlier", "recorded_at",
            ]
            writer.writerow(headers)
            for row in reel_rows:
                writer.writerow([_csv_safe(row[h]) for h in headers])
                rows_written += 1
        else:
            headers = [
                "record_type", "id", "handle", "followers", "following", "posts_count",
                "audit_score", "median_views", "outliers_count", "notes",
                "shortcode", "url", "views", "likes", "comments", "hook",
                "formula", "outlier_multiple", "is_outlier", "recorded_at",
            ]
            writer.writerow(headers)
            for row in snap_rows:
                writer.writerow([
                    "snapshot",
                    _csv_safe(row["id"]),
                    _csv_safe(row["handle"]),
                    _csv_safe(row["followers"]),
                    _csv_safe(row["following"]),
                    _csv_safe(row["posts_count"]),
                    _csv_safe(row["audit_score"]),
                    _csv_safe(row["median_views"]),
                    _csv_safe(row["outliers_count"]),
                    _csv_safe(row["notes"]),
                    "", "", "", "", "", "", "", "", "",
                    _csv_safe(row["recorded_at"]),
                ])
                rows_written += 1
            for row in reel_rows:
                writer.writerow([
                    "reel",
                    _csv_safe(row["id"]),
                    _csv_safe(row["handle"]),
                    "", "", "", "", "", "", "",
                    _csv_safe(row["shortcode"]),
                    _csv_safe(row["url"]),
                    _csv_safe(row["views"]),
                    _csv_safe(row["likes"]),
                    _csv_safe(row["comments"]),
                    _csv_safe(row["hook"]),
                    _csv_safe(row["formula"]),
                    _csv_safe(row["outlier_multiple"]),
                    _csv_safe(row["is_outlier"]),
                    _csv_safe(row["recorded_at"]),
                ])
                rows_written += 1

    return {
        "ok": True,
        "table": norm_table,
        "handle": clean_handle,
        "output_path": str(out_file),
        "rows_written": rows_written,
        "encoding": "utf-8-sig",
        "created_at": _now_madrid_iso(),
    }

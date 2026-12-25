# -*- coding: utf-8 -*-
"""
engine/carousel_renderer.py - Renderizador HTML/CSS -> PNG 4:5 (1080x1350) para carruseles de Instagram.

Genera diapositivas editoriales nítidas usando Playwright Chromium headless a escala exacta
1080x1350 (`device_scale_factor=1`), 100% offline (sin fuentes ni assets externos), con escape
HTML estricto (`html.escape`) contra XSS y certificación binaria opcional mediante
`rea_instagram_engine.rea_audit_creative_asset`.
"""

from __future__ import annotations

import base64
import hashlib
import html
import os
import re
import shutil
import sys
import tempfile
import uuid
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
DEFAULT_CAROUSELS_DIR = PROJECT_ROOT / "video_studio" / "carousels"

SLIDE_WIDTH = 1080
SLIDE_HEIGHT = 1350
MIN_SLIDES = 1
MAX_SLIDES = 15

VALID_SLIDE_TYPES = {"cover", "content", "summary", "cta"}
VALID_THEMES = {"dark_editorial", "clean_light", "bold_gradient"}

_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_HANDLE_SANITIZE_RE = re.compile(r"[^A-Za-z0-9._]")


def _now_madrid_iso() -> str:
    """Devuelve marca temporal ISO-8601 en Europe/Madrid (con fallback local sin tzdata)."""
    if _MADRID_TZ is not None:
        return datetime.now(_MADRID_TZ).isoformat(timespec="seconds")
    return datetime.now().isoformat(timespec="seconds")


def _portable_path(path: Path) -> str:
    """Convierte rutas bajo PROJECT_ROOT o USERPROFILE a representación portable."""
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(PROJECT_ROOT.resolve())).replace("\\", "/")
    except ValueError:
        pass
    user_prof = os.environ.get("USERPROFILE", "")
    if user_prof:
        try:
            rel_u = resolved.relative_to(Path(user_prof).resolve())
            return "%USERPROFILE%/" + str(rel_u).replace("\\", "/")
        except ValueError:
            pass
    return str(resolved)


def _sha256_file(path: Path) -> str:
    """Calcula el hash SHA-256 completo de un archivo en disco."""
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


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


def _resolve_safe_output_dir(raw_dir: Optional[str]) -> Tuple[Optional[Path], str]:
    """Valida que output_dir esté contenido dentro de PROJECT_ROOT o tempdir del sistema."""
    if raw_dir is None or not str(raw_dir).strip():
        target = DEFAULT_CAROUSELS_DIR / f"carousel_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        return target.resolve(), ""
    try:
        resolved = Path(str(raw_dir)).expanduser().resolve()
    except Exception as exc:
        return None, f"output_dir inválido: {exc}"

    allowed_roots = [PROJECT_ROOT.resolve(), Path(tempfile.gettempdir()).resolve()]
    for root in allowed_roots:
        if _is_within_root(resolved, root):
            return resolved, ""
    return None, f"output_dir fuera de directorios permitidos (proyecto o temporal): {resolved}"


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convierte #RRGGBB validado a tupla (r, g, b)."""
    clean = hex_color.lstrip("#")
    return (int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16))


def _contrast_text_for_hex(hex_color: str) -> str:
    """Elige texto oscuro o claro legible sobre un fondo de acento."""
    r, g, b = _hex_to_rgb(hex_color)
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return "#090D16" if luma > 155 else "#F8FAFC"


def _theme_tokens(theme: str, accent_color: str) -> Dict[str, str]:
    """Devuelve variables CSS de paleta y textura para los 3 temas editoriales."""
    r, g, b = _hex_to_rgb(accent_color)
    accent_text = _contrast_text_for_hex(accent_color)

    if theme == "clean_light":
        return {
            "bg": "#F7F5F0",
            "bg_extra": (
                f"radial-gradient(circle at 88% 12%, rgba({r},{g},{b},0.16), transparent 42%),"
                "radial-gradient(circle at 12% 88%, rgba(15,23,42,0.05), transparent 40%),"
                "linear-gradient(180deg, #FAF9F6 0%, #F2EFE9 100%)"
            ),
            "grid_color": "rgba(15,23,42,0.045)",
            "surface": "#FFFFFF",
            "surface_border": "rgba(15,23,42,0.10)",
            "text": "#0F172A",
            "muted": "#475569",
            "badge_bg": f"rgba({r},{g},{b},0.14)",
            "badge_border": f"rgba({r},{g},{b},0.42)",
            "badge_text": "#0F172A",
            "accent": accent_color,
            "accent_soft": f"rgba({r},{g},{b},0.12)",
            "accent_text": accent_text,
            "track_bg": "rgba(15,23,42,0.10)",
            "shadow": "0 20px 50px rgba(15,23,42,0.07)",
        }

    if theme == "bold_gradient":
        return {
            "bg": "#0C0A1D",
            "bg_extra": (
                f"radial-gradient(circle at 85% 18%, rgba({r},{g},{b},0.42), transparent 48%),"
                "radial-gradient(circle at 10% 82%, rgba(99,102,241,0.34), transparent 52%),"
                "linear-gradient(155deg, #0D0B1E 0%, #161130 52%, #090C18 100%)"
            ),
            "grid_color": "rgba(255,255,255,0.045)",
            "surface": "rgba(255,255,255,0.08)",
            "surface_border": "rgba(255,255,255,0.18)",
            "text": "#FFFFFF",
            "muted": "#CBD5E1",
            "badge_bg": f"rgba({r},{g},{b},0.24)",
            "badge_border": f"rgba({r},{g},{b},0.65)",
            "badge_text": "#FFFFFF",
            "accent": accent_color,
            "accent_soft": f"rgba({r},{g},{b},0.20)",
            "accent_text": accent_text,
            "track_bg": "rgba(255,255,255,0.18)",
            "shadow": "0 24px 60px rgba(0,0,0,0.35)",
        }

    # dark_editorial (default)
    return {
        "bg": "#090D16",
        "bg_extra": (
            f"radial-gradient(circle at 90% 10%, rgba({r},{g},{b},0.18), transparent 44%),"
            "radial-gradient(circle at 8% 92%, rgba(56,189,248,0.07), transparent 42%),"
            "linear-gradient(180deg, #0B101C 0%, #070A12 100%)"
        ),
        "grid_color": "rgba(148,163,184,0.055)",
        "surface": "rgba(20,27,45,0.86)",
        "surface_border": "rgba(148,163,184,0.18)",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "badge_bg": f"rgba({r},{g},{b},0.14)",
        "badge_border": f"rgba({r},{g},{b},0.48)",
        "badge_text": accent_color,
        "accent": accent_color,
        "accent_soft": f"rgba({r},{g},{b},0.12)",
        "accent_text": accent_text,
        "track_bg": "rgba(148,163,184,0.20)",
        "shadow": "0 24px 60px rgba(0,0,0,0.40)",
    }


def _split_body_items(raw_body: Any) -> List[str]:
    """Normaliza body (str o list) a una lista limpia de líneas no vacías."""
    if raw_body is None:
        return []
    if isinstance(raw_body, list):
        return [str(item).strip() for item in raw_body if str(item).strip()]
    text = str(raw_body).replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        return []
    return [line.strip() for line in text.split("\n") if line.strip()]


def _render_body_html(raw_body: Any, slide_type: str) -> str:
    """Genera HTML seguro y escapado para el cuerpo de cada tipo de diapositiva."""
    items = _split_body_items(raw_body)
    if not items:
        return ""

    if slide_type == "summary":
        cards = []
        for idx, line in enumerate(items[:6], start=1):
            clean = re.sub(r"^[-*•]\s*", "", line)
            escaped = html.escape(clean, quote=True)
            cards.append(
                f'<div class="summary-item">'
                f'<span class="summary-num">{idx:02d}</span>'
                f'<span class="summary-text">{escaped}</span>'
                f"</div>"
            )
        return f'<div class="summary-list">{"".join(cards)}</div>'

    is_bullet_list = len(items) > 1 and any(re.match(r"^([-*•]|\d+[.)])\s+", ln) for ln in items)
    if is_bullet_list:
        lis = []
        for line in items[:8]:
            clean = re.sub(r"^([-*•]|\d+[.)])\s+", "", line)
            lis.append(f"<li>{html.escape(clean, quote=True)}</li>")
        return f'<ul class="body-list">{"".join(lis)}</ul>'

    paragraphs = [f'<p class="body-para">{html.escape(ln, quote=True)}</p>' for ln in items[:6]]
    return f'<div class="body-group">{"".join(paragraphs)}</div>'


def _title_font_size(title: str, slide_type: str) -> int:
    """Ajusta el tamaño tipográfico del titular para evitar desbordes en 1080x1350."""
    length = len(title)
    if slide_type == "cover":
        if length <= 32:
            return 88
        if length <= 55:
            return 74
        if length <= 85:
            return 62
        return 52
    if slide_type == "cta":
        if length <= 34:
            return 76
        if length <= 65:
            return 62
        return 52
    if length <= 36:
        return 66
    if length <= 68:
        return 54
    return 46


def _encode_bg_data_uri(background_image: Optional[str]) -> Tuple[Optional[str], str]:
    """Valida una imagen local dentro de PROJECT_ROOT/tempdir y la devuelve como data URI."""
    if not background_image or not str(background_image).strip():
        return None, ""
    try:
        resolved = Path(background_image).expanduser().resolve()
    except Exception as exc:
        return None, f"Ruta de fondo inválida: {exc}"
    allowed = [PROJECT_ROOT.resolve(), Path(tempfile.gettempdir()).resolve()]
    if not any(_is_within_root(resolved, r) for r in allowed):
        return None, f"Ruta de fondo fuera de directorios permitidos: {resolved}"
    if not resolved.is_file():
        return None, f"Imagen de fondo no encontrada: {resolved}"
    ext = resolved.suffix.lower()
    mime_map = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
    if ext not in mime_map:
        return None, f"Formato de imagen no soportado ({ext}). Usa PNG, JPEG o WebP."
    if resolved.stat().st_size > 15 * 1024 * 1024:
        return None, "La imagen de fondo supera el máximo permitido (15 MB)."
    b64 = base64.b64encode(resolved.read_bytes()).decode("ascii")
    return f"data:{mime_map[ext]};base64,{b64}", ""


def _build_slide_html(
    slide: Dict[str, Any],
    index: int,
    total: int,
    theme: str,
    accent_color: str,
    handle: str,
    bg_data_uri: Optional[str] = None,
    bg_blur: int = 0,
    bg_overlay_opacity: float = 0.62,
) -> str:
    """Construye el documento HTML5 autocontenido (1080x1350 exacto) con escape XSS estricto."""
    slide_type = str(slide.get("type") or ("cover" if index == 1 else "content")).strip().lower()
    if slide_type not in VALID_SLIDE_TYPES:
        slide_type = "content"

    raw_title = str(slide.get("title") or "").strip()
    raw_badge = str(slide.get("badge") or "").strip()
    raw_highlight = str(slide.get("highlight") or "").strip()
    raw_body = slide.get("body")

    esc_title = html.escape(raw_title, quote=True)
    esc_badge = html.escape(raw_badge, quote=True)
    esc_highlight = html.escape(raw_highlight, quote=True)

    clean_handle = _HANDLE_SANITIZE_RE.sub("", (handle or "").strip().lstrip("@"))
    esc_handle = html.escape(f"@{clean_handle}" if clean_handle else "", quote=True)

    tokens = _theme_tokens(theme, accent_color)
    title_px = _title_font_size(raw_title, slide_type)
    progress_pct = round((index / max(total, 1)) * 100, 2)
    counter_label = f"{index:02d} / {total:02d}"

    badge_html = f'<div class="badge">{esc_badge}</div>' if esc_badge else '<div class="badge-spacer"></div>'
    body_html = _render_body_html(raw_body, slide_type)

    if slide_type == "cover":
        highlight_html = f'<div class="cover-highlight">{esc_highlight}</div>' if esc_highlight else ""
        main_content = f"""
        <div class="cover-wrap">
            <div class="accent-bar"></div>
            <h1 class="title" style="font-size:{title_px}px;">{esc_title}</h1>
            {body_html}
            {highlight_html}
        </div>
        """
        footer_left = esc_handle or "CARRUSEL 4:5"
        footer_right = "DESLIZA &rarr;" if total > 1 else counter_label
    elif slide_type == "cta":
        highlight_html = f'<div class="cta-pill">{esc_highlight}</div>' if esc_highlight else ""
        handle_card = f'<div class="cta-handle">{esc_handle}</div>' if esc_handle else ""
        main_content = f"""
        <div class="cta-wrap">
            <div class="cta-ring"></div>
            <h1 class="title" style="font-size:{title_px}px;">{esc_title}</h1>
            {body_html}
            {highlight_html}
            {handle_card}
        </div>
        """
        footer_left = esc_handle or "GUARDA Y COMPARTE"
        footer_right = counter_label
    elif slide_type == "summary":
        highlight_html = f'<div class="highlight-box">{esc_highlight}</div>' if esc_highlight else ""
        main_content = f"""
        <div class="content-wrap">
            <h1 class="title" style="font-size:{title_px}px;">{esc_title}</h1>
            {body_html}
            {highlight_html}
        </div>
        """
        footer_left = esc_handle or "RESUMEN"
        footer_right = counter_label
    else:
        highlight_html = f'<div class="highlight-box">{esc_highlight}</div>' if esc_highlight else ""
        main_content = f"""
        <div class="content-wrap">
            <div class="slide-kicker">{index:02d}</div>
            <h1 class="title" style="font-size:{title_px}px;">{esc_title}</h1>
            {body_html}
            {highlight_html}
        </div>
        """
        footer_left = esc_handle or "DESLIZA"
        footer_right = counter_label

    bg_layer_html = ""
    if bg_data_uri:
        safe_blur = max(0, min(int(bg_blur or 0), 32))
        safe_op = max(0.0, min(float(bg_overlay_opacity if bg_overlay_opacity is not None else 0.62), 0.92))
        scrim_rgb = "248, 250, 252" if theme == "clean_light" else "6, 10, 20"
        bg_layer_html = (
            f'<div style="position:absolute;inset:0;z-index:0;overflow:hidden;">'
            f'<img src="{bg_data_uri}" alt="" style="width:100%;height:100%;object-fit:cover;'
            f'transform:scale(1.06);filter:blur({safe_blur}px);" />'
            f'<div style="position:absolute;inset:0;background:rgba({scrim_rgb},{safe_op:.2f});"></div>'
            f'</div>'
        )
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=1080, height=1350, initial-scale=1.0" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: {tokens["bg"]};
    color: {tokens["text"]};
    font-family: 'Inter', 'Segoe UI', 'Liberation Sans', 'Noto Sans', system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1350px;
    padding: 74px 76px 66px 76px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background-image: {tokens["bg_extra"]};
  }}
  .grid-overlay {{
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, {tokens["grid_color"]} 1px, transparent 1px),
      linear-gradient(to bottom, {tokens["grid_color"]} 1px, transparent 1px);
    background-size: 64px 64px;
    pointer-events: none;
  }}
  .top-row, .main-area, .footer-area {{
    position: relative;
    z-index: 2;
  }}
  .top-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
  }}
  .badge {{
    display: inline-flex;
    align-items: center;
    padding: 12px 24px;
    border-radius: 999px;
    background: {tokens["badge_bg"]};
    border: 1.5px solid {tokens["badge_border"]};
    color: {tokens["badge_text"]};
    font-size: 23px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    max-width: 720px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }}
  .badge-spacer {{ height: 48px; }}
  .top-index {{
    font-size: 24px;
    font-weight: 700;
    letter-spacing: 0.08em;
    color: {tokens["muted"]};
    font-variant-numeric: tabular-nums;
  }}
  .main-area {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 36px 0;
  }}
  .accent-bar {{
    width: 112px;
    height: 10px;
    border-radius: 999px;
    background: {tokens["accent"]};
    margin-bottom: 36px;
  }}
  .slide-kicker {{
    font-size: 96px;
    font-weight: 900;
    line-height: 0.9;
    letter-spacing: -0.05em;
    color: {tokens["accent"]};
    opacity: 0.92;
    margin-bottom: 24px;
    font-variant-numeric: tabular-nums;
  }}
  .title {{
    font-weight: 850;
    line-height: 1.06;
    letter-spacing: -0.03em;
    color: {tokens["text"]};
    word-wrap: break-word;
    margin-bottom: 32px;
  }}
  .body-group {{
    display: flex;
    flex-direction: column;
    gap: 20px;
  }}
  .body-para {{
    font-size: 35px;
    line-height: 1.42;
    color: {tokens["muted"]};
    font-weight: 450;
  }}
  .body-list {{
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 20px;
  }}
  .body-list li {{
    position: relative;
    padding-left: 38px;
    font-size: 34px;
    line-height: 1.38;
    color: {tokens["text"]};
    opacity: 0.92;
  }}
  .body-list li::before {{
    content: "";
    position: absolute;
    left: 0;
    top: 17px;
    width: 15px;
    height: 15px;
    border-radius: 4px;
    background: {tokens["accent"]};
  }}
  .cover-highlight {{
    margin-top: 38px;
    display: inline-flex;
    align-self: flex-start;
    padding: 18px 28px;
    border-radius: 18px;
    background: {tokens["surface"]};
    border: 1.5px solid {tokens["surface_border"]};
    border-left: 6px solid {tokens["accent"]};
    font-size: 29px;
    font-weight: 650;
    color: {tokens["text"]};
    box-shadow: {tokens["shadow"]};
  }}
  .highlight-box {{
    margin-top: 40px;
    padding: 28px 32px;
    border-radius: 22px;
    background: {tokens["surface"]};
    border: 1.5px solid {tokens["surface_border"]};
    border-left: 7px solid {tokens["accent"]};
    font-size: 31px;
    line-height: 1.36;
    font-weight: 650;
    color: {tokens["text"]};
    box-shadow: {tokens["shadow"]};
  }}
  .summary-list {{
    display: flex;
    flex-direction: column;
    gap: 18px;
    margin-top: 8px;
  }}
  .summary-item {{
    display: flex;
    align-items: flex-start;
    gap: 24px;
    padding: 22px 26px;
    border-radius: 20px;
    background: {tokens["surface"]};
    border: 1.5px solid {tokens["surface_border"]};
    box-shadow: {tokens["shadow"]};
  }}
  .summary-num {{
    flex-shrink: 0;
    width: 56px;
    height: 56px;
    border-radius: 14px;
    background: {tokens["accent_soft"]};
    color: {tokens["accent"]};
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
  }}
  .summary-text {{
    font-size: 31px;
    line-height: 1.34;
    font-weight: 550;
    color: {tokens["text"]};
    padding-top: 6px;
  }}
  .cta-wrap {{
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    padding: 0 24px;
  }}
  .cta-ring {{
    width: 84px;
    height: 84px;
    border-radius: 999px;
    border: 8px solid {tokens["accent"]};
    margin-bottom: 38px;
    box-shadow: 0 0 0 18px {tokens["accent_soft"]};
  }}
  .cta-wrap .body-para {{
    max-width: 820px;
    font-size: 34px;
  }}
  .cta-pill {{
    margin-top: 44px;
    padding: 24px 48px;
    border-radius: 999px;
    background: {tokens["accent"]};
    color: {tokens["accent_text"]};
    font-size: 33px;
    font-weight: 850;
    letter-spacing: -0.01em;
    box-shadow: {tokens["shadow"]};
  }}
  .cta-handle {{
    margin-top: 28px;
    font-size: 30px;
    font-weight: 700;
    color: {tokens["muted"]};
    letter-spacing: 0.01em;
  }}
  .footer-area {{
    display: flex;
    flex-direction: column;
    gap: 20px;
  }}
  .progress-track {{
    width: 100%;
    height: 6px;
    border-radius: 999px;
    background: {tokens["track_bg"]};
    overflow: hidden;
  }}
  .progress-fill {{
    height: 100%;
    width: {progress_pct}%;
    border-radius: 999px;
    background: {tokens["accent"]};
  }}
  .footer-meta {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 23px;
    font-weight: 700;
    letter-spacing: 0.06em;
    color: {tokens["muted"]};
    font-variant-numeric: tabular-nums;
  }}
</style>
</head>
<body>
  <div class="canvas">
    {bg_layer_html}
    <div class="grid-overlay" style="position:relative;z-index:1;{('display:none;' if bg_data_uri else '')}"></div>
    <div class="top-row" style="position:relative;z-index:2;">
      {badge_html}
      <div class="top-index">{counter_label}</div>
    </div>
    <div class="main-area" style="position:relative;z-index:2;">
      {main_content}
    </div>
    <div class="footer-area" style="position:relative;z-index:2;">
      <div class="progress-track"><div class="progress-fill"></div></div>
      <div class="footer-meta">
        <span>{footer_left}</span>
        <span>{footer_right}</span>
      </div>
    </div>
  </div>
</body>
</html>"""


def _safe_route_handler(route: Any) -> None:
    """Bloquea peticiones de red externas durante el renderizado HTML offline."""
    url = str(getattr(route.request, "url", "") or "").lower()
    if url.startswith(("about:", "data:")):
        route.continue_()
    else:
        route.abort()


def render_carousel_pngs(
    slides: List[Dict[str, Any]],
    theme: str = "dark_editorial",
    accent_color: str = "#22D3EE",
    handle: str = "",
    output_dir: Optional[str] = None,
    certify_rea: bool = True,
    background_image: Optional[str] = None,
    bg_blur: int = 0,
    bg_overlay_opacity: float = 0.62,
) -> Dict[str, Any]:
    """
    Renderiza entre 1 y 15 diapositivas HTML/CSS como PNG exactos 1080x1350 (4:5)
    usando Playwright Chromium headless y certifica opcionalmente cada PNG con REA.
    """
    bg_data_uri, bg_err = _encode_bg_data_uri(background_image)
    if bg_err:
        return {"ok": False, "error": bg_err}
    if not isinstance(slides, list) or len(slides) < MIN_SLIDES or len(slides) > MAX_SLIDES:
        return {
            "ok": False,
            "error": f"El número de diapositivas debe estar entre {MIN_SLIDES} y {MAX_SLIDES}.",
        }

    norm_theme = (theme or "dark_editorial").strip().lower()
    if norm_theme not in VALID_THEMES:
        return {
            "ok": False,
            "error": f"Tema inválido '{theme}'. Permitidos: {', '.join(sorted(VALID_THEMES))}.",
        }

    norm_accent = (accent_color or "").strip()
    if not _HEX_COLOR_RE.match(norm_accent):
        return {
            "ok": False,
            "error": f"accent_color inválido '{accent_color}'. Debe cumplir ^#[0-9A-Fa-f]{{6}}$.",
        }

    out_dir, path_err = _resolve_safe_output_dir(output_dir)
    if out_dir is None:
        return {"ok": False, "error": f"Ruta de salida bloqueada: {path_err}"}

    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        return {
            "ok": False,
            "error": f"Playwright no está disponible para renderizar carruseles PNG: {exc}",
        }

    rea_audit_fn = None
    if certify_rea:
        try:
            from rea_instagram_engine import rea_audit_creative_asset
            rea_audit_fn = rea_audit_creative_asset
        except Exception as exc:
            return {
                "ok": False,
                "error": f"No se pudo importar rea_instagram_engine.rea_audit_creative_asset: {exc}",
            }

    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{uuid.uuid4().hex[:8]}"
    staging_dir = out_dir / f".staging_{stamp}"
    staging_dir.mkdir(parents=True, exist_ok=False)

    staged_items: List[Dict[str, Any]] = []
    rendered_slides: List[Dict[str, Any]] = []
    total = len(slides)

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            try:
                context = browser.new_context(
                    viewport={"width": SLIDE_WIDTH, "height": SLIDE_HEIGHT},
                    device_scale_factor=1,
                )
                try:
                    page = context.new_page()
                    page.route("**/*", _safe_route_handler)

                    for idx, raw_slide in enumerate(slides, start=1):
                        slide = raw_slide if isinstance(raw_slide, dict) else {"title": str(raw_slide)}
                        slide_type = str(slide.get("type") or ("cover" if idx == 1 else "content")).strip().lower()
                        if slide_type not in VALID_SLIDE_TYPES:
                            slide_type = "content"
                        title_text = str(slide.get("title") or "").strip()

                        html_doc = _build_slide_html(
                            slide=slide,
                            index=idx,
                            total=total,
                            theme=norm_theme,
                            accent_color=norm_accent,
                            handle=handle,
                            bg_data_uri=bg_data_uri,
                            bg_blur=bg_blur,
                            bg_overlay_opacity=bg_overlay_opacity,
                        )
                        filename = f"slide_{idx:02d}.png"
                        staging_png = (staging_dir / filename).resolve()

                        page.set_content(html_doc, wait_until="load", timeout=15000)
                        page.screenshot(path=str(staging_png), type="png", full_page=False, timeout=15000)

                        rea_audit: Optional[Dict[str, Any]] = None
                        rea_certified = False
                        if certify_rea and rea_audit_fn is not None:
                            rea_audit = rea_audit_fn(str(staging_png), asset_type="carousel_slide")
                            rea_certified = bool(
                                isinstance(rea_audit, dict)
                                and rea_audit.get("aprobado")
                                and rea_audit.get("veredicto") == "CERTIFICADO"
                            )

                        staged_items.append({
                            "index": idx,
                            "type": slide_type,
                            "title": title_text,
                            "filename": filename,
                            "staging_png": staging_png,
                            "rea_audit": rea_audit,
                            "rea_certified": rea_certified,
                        })
                finally:
                    context.close()
            finally:
                browser.close()

        for item in staged_items:
            out_png = (out_dir / item["filename"]).resolve()
            os.replace(item["staging_png"], out_png)
            rea_audit = item["rea_audit"]
            if isinstance(rea_audit, dict) and "ruta_completa" in rea_audit:
                rea_audit = {**rea_audit, "ruta_completa": str(out_png)}
            rendered_slides.append({
                "index": item["index"],
                "type": item["type"],
                "title": item["title"],
                "filename": item["filename"],
                "file_path": _portable_path(out_png),
                "absolute_path": str(out_png),
                "size_bytes": out_png.stat().st_size,
                "sha256": _sha256_file(out_png),
                "rea_audit": rea_audit,
                "rea_certified": item["rea_certified"],
            })
    except Exception as exc:
        return {"ok": False, "error": f"Error renderizando carrusel con Chromium headless: {exc}"}
    finally:
        if staging_dir.exists():
            shutil.rmtree(staging_dir, ignore_errors=True)

    rea_checked = bool(certify_rea)
    all_certified = all(s["rea_certified"] for s in rendered_slides) if rea_checked else None

    return {
        "ok": True,
        "theme": norm_theme,
        "accent_color": norm_accent.upper(),
        "total_slides": total,
        "width": SLIDE_WIDTH,
        "height": SLIDE_HEIGHT,
        "output_dir": _portable_path(out_dir),
        "slides": rendered_slides,
        "rea_checked": rea_checked,
        "all_certified": all_certified,
        "created_at": _now_madrid_iso(),
    }

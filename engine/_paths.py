"""Resolución de rutas de datos y plantillas compatible con código fuente y paquetes wheel (.whl)."""

import site
import sys
from pathlib import Path


def resolve_resource_dir(subdir: str) -> Path:
    """Devuelve la ruta al directorio de recursos (`data` o `templates`)."""
    engine_dir = Path(__file__).parent.resolve()
    candidates = [
        engine_dir.parent / subdir,
        Path(sys.prefix) / "share" / "mcp-instagram" / subdir,
    ]
    user_base = getattr(site, "USER_BASE", None)
    if user_base:
        candidates.append(Path(user_base) / "share" / "mcp-instagram" / subdir)

    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    return candidates[0]


DATA_DIR = resolve_resource_dir("data")
TEMPLATES_DIR = resolve_resource_dir("templates")

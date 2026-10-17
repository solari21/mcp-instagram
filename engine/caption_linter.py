"""
caption_linter.py - Linter de publicaciones y previsualizador del corte de 125 caracteres en el feed de Instagram.
Verifica el tope estricto de 5 hashtags (Meta 18 dic 2025), una única llamada a la acción y palabras clave SEO.
"""

import re
import textwrap
from typing import Dict, Any, List, Optional, Tuple

LIMIT = 2200             # Límite técnico de Instagram
TRUNCATE = 125           # Corte visual aproximado del feed antes de "... más"
HASHTAG_LIMIT = 5        # Límite oficial anunciado por @Creators en dic 2025

HASHTAG_RE = re.compile(r"(?:^|\s)(#[A-Za-z0-9_Á-ú]+)")
MENTION_RE = re.compile(r"(?:^|\s)(@[A-Za-z0-9_.]+)")
LINK_RE = re.compile(r"https?://\S+|\bwww\.\S+|\b[a-z0-9-]+\.(?:com|co|io|net|org|es|ai|app)/\S*", re.IGNORECASE)
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF☀-➿←-⇿️]")
CONCRETE_RE = re.compile(r"(?:\$|€)\s?\d|\b\d[\d,.]*\b|(?<!^)\b[A-ZÁÉÍÓÚ][a-záéíóú]{2,}\b", re.MULTILINE)

ASKS = [
    (re.compile(r"(?i)\b(?:comenta|comment)\s+(?:la palabra\s+|\")?[A-Z0-9Á-Ú]{2,}\b"), "Comentar palabra clave"),
    (re.compile(r"(?i)\b(?:escríbeme|mándame|dm|mensaje)\s+(?:por privado|al privado|un dm)\b"), "Escribir por privado (DM)"),
    (re.compile(r"(?i)\b(?:guarda|guardar|save)\s+(?:este|esto|esta publicación)\b"), "Guardar publicación"),
    (re.compile(r"(?i)\b(?:comparte|compartir|share)\s+(?:con|esto)\b"), "Compartir"),
    (re.compile(r"(?i)\b(?:sígueme|sigue a|follow)\b"), "Seguir la cuenta"),
    (re.compile(r"(?i)\b(?:link|enlace)\s+en\s+(?:la\s+)?bio\b"), "Enlace en la biografía"),
    (re.compile(r"(?i)\b(?:desliza|swipe|siguiente diapositiva)\b"), "Deslizar carrusel"),
    (re.compile(r"(?i)\b(?:cuéntame|qué opinas|cuál prefieres|déjamelo en los comentarios)\b"), "Pregunta de opinión")
]

FILLER_TAGS = {
    "#viral", "#fyp", "#explore", "#explorepage", "#foryou", "#foryoupage",
    "#trending", "#instagood", "#love", "#follow", "#like4like", "#reels",
    "#reelsinstagram", "#viralreels", "#instadaily", "#parati", "#tendencia"
}


def render_feed_box(text: str, truncate_len: int = TRUNCATE) -> str:
    cleaned = text.strip()
    if len(cleaned) <= truncate_len:
        visible = cleaned
        truncated = False
    else:
        visible = cleaned[:truncate_len]
        truncated = True
        
    wrapped = textwrap.wrap(visible, width=54)
    if not wrapped:
        wrapped = [""]
        
    box_lines = [
        "  LO QUE MUESTRA EL FEED (ANTES DE TOCAR 'MÁS'):",
        "  +" + "-" * 56 + "+"
    ]
    for wline in wrapped:
        box_lines.append(f"  | {wline:<54} |")
        
    if truncated:
        box_lines.append("  +" + "-" * 46 + " ... más +")
    else:
        box_lines.append("  +" + "-" * 56 + "+")
        
    return "\n".join(box_lines)


def lint_caption(caption: str, target_keywords: Optional[List[str]] = None) -> Dict[str, Any]:
    text = caption.strip()
    total_len = len(text)
    
    # 1. Primera línea
    first_line = text.split("\n")[0].strip() if text else ""
    first_line_len = len(first_line)
    
    # 2. Hashtags
    hashtags = [h.strip() for h in HASHTAG_RE.findall(text)]
    hashtag_count = len(hashtags)
    filler_found = [h for h in hashtags if h.lower() in FILLER_TAGS]
    
    # 3. Enlaces
    links = LINK_RE.findall(text)
    
    # 4. Llamadas a la acción (CTAs)
    asks_found = []
    for pat, desc in ASKS:
        if pat.search(text):
            asks_found.append(desc)
            
    # 5. Marcadores concretos en la ventana visible
    visible_snippet = text[:TRUNCATE]
    concrete_in_window = len(CONCRETE_RE.findall(visible_snippet))
    
    # 6. Palabras clave / términos de búsqueda
    keywords_status = {}
    if target_keywords:
        for kw in target_keywords:
            kw_clean = kw.strip()
            if kw_clean:
                found = bool(re.search(re.escape(kw_clean), text, re.IGNORECASE))
                keywords_status[kw_clean] = found

    checks: List[Dict[str, Any]] = []
    
    # Check longitud total
    if total_len <= LIMIT:
        checks.append({"status": "PASS", "item": "LONGITUD", "msg": f"{total_len} / {LIMIT} caracteres"})
    else:
        checks.append({"status": "FAIL", "item": "LONGITUD", "msg": f"{total_len} caracteres. Supera el límite de {LIMIT}."})
        
    # Check primera línea
    if first_line_len <= TRUNCATE:
        checks.append({"status": "PASS", "item": "PRIMERA LÍNEA", "msg": f"{first_line_len} caracteres. Entra completa antes de '... más'."})
    else:
        checks.append({"status": "WARN", "item": "PRIMERA LÍNEA", "msg": f"{first_line_len} caracteres. Se cortará a los {TRUNCATE} caracteres a mitad de frase."})
        
    # Check hashtags
    if hashtag_count <= HASHTAG_LIMIT:
        checks.append({"status": "PASS", "item": "HASHTAGS", "msg": f"{hashtag_count} / {HASHTAG_LIMIT} hashtags permitidos."})
    else:
        checks.append({"status": "FAIL", "item": "HASHTAGS", "msg": f"{hashtag_count} hashtags detectados. Instagram penaliza más de 5 desde dic 2025."})
        
    if filler_found:
        checks.append({"status": "WARN", "item": "TAGS GENÉRICOS", "msg": f"Detectados hashtags basura: {', '.join(filler_found)}. Reducen la relevancia SEO."})
        
    # Check concreción
    if concrete_in_window >= 1:
        checks.append({"status": "PASS", "item": "GANCHO CONCRETO", "msg": f"{concrete_in_window} datos/cifras en la ventana visible de 125 caracteres."})
    else:
        checks.append({"status": "WARN", "item": "GANCHO CONCRETO", "msg": "Sin números ni nombres propios en los primeros 125 caracteres."})
        
    # Check llamadas a la acción
    if len(asks_found) == 1:
        checks.append({"status": "PASS", "item": "LLAMADA A LA ACCIÓN", "msg": f"1 sola llamada clara: '{asks_found[0]}'."})
    elif len(asks_found) == 0:
        checks.append({"status": "WARN", "item": "LLAMADA A LA ACCIÓN", "msg": "Sin llamada a la acción clara. Pide comentar, guardar o escribir por DM."})
    else:
        checks.append({"status": "WARN", "item": "LLAMADA A LA ACCIÓN", "msg": f"{len(asks_found)} llamadas contradictorias: {', '.join(asks_found)}. Quédate solo con una."})
        
    # Check enlaces
    if links:
        checks.append({"status": "WARN", "item": "ENLACE EN TEXTO", "msg": f"Detectada URL '{links[0]}'. Los enlaces NO son clicables en el feed de Instagram. Usa 'enlace en bio' o automatización DM."})
        
    # Check keywords
    if keywords_status:
        missing = [k for k, v in keywords_status.items() if not v]
        if not missing:
            checks.append({"status": "PASS", "item": "TÉRMINOS SEO", "msg": f"Todas las palabras clave presentes ({', '.join(target_keywords)})."})
        else:
            checks.append({"status": "WARN", "item": "TÉRMINOS SEO", "msg": f"Faltan términos clave: {', '.join(missing)}."})

    feed_box = render_feed_box(text)
    
    report_lines = [feed_box, ""]
    for c in checks:
        icon = "[PASS]" if c["status"] == "PASS" else ("[WARN]" if c["status"] == "WARN" else "[FAIL]")
        report_lines.append(f"  {icon:<6}  {c['item']:<20}  {c['msg']}")
        
    return {
        "longitud_total": total_len,
        "longitud_primera_linea": first_line_len,
        "hashtags": hashtags,
        "total_hashtags": hashtag_count,
        "llamadas_accion": asks_found,
        "enlaces_detectados": links,
        "previsualizacion_feed": feed_box,
        "comprobaciones": checks,
        "informe_completo": "\n".join(report_lines)
    }

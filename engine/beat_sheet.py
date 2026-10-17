"""
beat_sheet.py - Desglose temporizado de guiones de Reels y detección de puntos de fuga.
Calcula marcas de tiempo según ritmo de habla (WPM), detecta ganchos largos, pausas estáticas y bucles.
"""

import re
from typing import Dict, Any, List, Optional, Tuple

WORD_RE = re.compile(r"[A-Za-z0-9$€%'’-]+")
SENT_RE = re.compile(r"[^.!?\n]+[.!?]*")
CONCRETE_RE = re.compile(r"(?:\$|€)\s?\d|\b\d[\d,.]*\b|(?<!^)\b[A-ZÁÉÍÓÚ][a-záéíóú]{2,}\b", re.MULTILINE)

STOPWORDS = {
    # EN
    "the", "a", "an", "and", "or", "but", "if", "of", "to", "in", "on", "for",
    "with", "that", "this", "it", "is", "are", "was", "were", "be", "been",
    "you", "your", "i", "my", "me", "we", "our", "they", "them", "he", "she",
    "so", "just", "not", "no", "do", "did", "does", "have", "has", "had",
    "will", "can", "at", "as", "by", "from", "out", "up", "off", "one", "all",
    # ES
    "el", "la", "los", "las", "un", "una", "unos", "unas", "y", "o", "pero",
    "si", "de", "a", "en", "con", "por", "para", "que", "este", "esta", "esto",
    "es", "son", "era", "fui", "ha", "han", "tú", "tu", "yo", "mi", "me",
    "nosotros", "ellos", "él", "ella", "así", "solo", "no", "hacer", "tiene",
    "al", "del", "como"
}

HOOK_WINDOW = 3.0     # Segundos máximos recomendados para el gancho
MAX_BEAT = 4.0        # Segundos máximos en una sola idea sin cambio de plano
ABSTRACT_RUN = 3      # Número de tomas consecutivas sin elementos concretos


def count_words(text: str) -> List[str]:
    # Normalizar números con comas para que "$18,000" cuente como 1 palabra
    cleaned = re.sub(r"(?<=\d),(?=\d)", "", text)
    return WORD_RE.findall(cleaned)


def format_tc(seconds: float) -> str:
    m, s = divmod(seconds, 60)
    return f"{int(m)}:{s:04.1f}"


def suggest_onscreen(text: str) -> str:
    words = count_words(text)
    if not words:
        return ""
    # Seleccionar las palabras de mayor impacto (evitar stopwords)
    meaningful = [w.upper() for w in words if w.lower() not in STOPWORDS]
    if not meaningful:
        meaningful = [w.upper() for w in words]
    return " ".join(meaningful[:5])


def analyze_script(script_text: str, target_seconds: float = 30.0, wpm: int = 165) -> Dict[str, Any]:
    wps = wpm / 60.0
    lines = [line.strip() for line in script_text.splitlines() if line.strip()]
    if not lines:
        lines = [s.strip() for s in SENT_RE.findall(script_text) if s.strip()]

    beats: List[Dict[str, Any]] = []
    current_time = 0.0
    abstract_streak = 0
    warnings = []
    
    total_words = 0
    
    for idx, line in enumerate(lines):
        words = count_words(line)
        word_count = len(words)
        total_words += word_count
        
        duration = word_count / wps if wps > 0 else 0.0
        duration = round(duration, 1)
        
        start_tc = format_tc(current_time)
        
        # Clasificar tipo de beat
        if idx == 0:
            b_type = "HOOK"
            if duration > HOOK_WINDOW:
                warnings.append(
                    f"El GANCHO dura {duration}s (supera los {HOOK_WINDOW}s). Acórtalo para retener antes del scroll."
                )
        elif idx == len(lines) - 1:
            b_type = "CTA"
        else:
            b_type = "MID"
            
        if duration > MAX_BEAT:
            warnings.append(
                f"El beat {idx + 1} ({b_type}) dura {duration}s sin cambio. Divide la frase o mete un corte en pantalla."
            )
            
        # Detección de concreción
        has_concrete = bool(CONCRETE_RE.search(line))
        if not has_concrete:
            abstract_streak += 1
            if abstract_streak >= ABSTRACT_RUN:
                warnings.append(
                    f"Racha de {abstract_streak} frases abstractas seguidas en el beat {idx + 1}. Mete un dato, número o ejemplo."
                )
        else:
            abstract_streak = 0
            
        on_screen = suggest_onscreen(line)
        
        beats.append({
            "beat_number": idx + 1,
            "tipo": b_type,
            "timestamp": start_tc,
            "segundo_inicio": round(current_time, 1),
            "duracion_segundos": duration,
            "palabras": word_count,
            "texto": line,
            "texto_pantalla_sugerido": on_screen,
            "tiene_dato_concreto": has_concrete
        })
        
        current_time += duration

    total_duration = round(current_time, 1)
    
    # Comprobar si hay bucle (looping reel)
    has_loop = False
    if len(lines) >= 2:
        hook_words = set(w.lower() for w in count_words(lines[0]) if w.lower() not in STOPWORDS)
        last_words = set(w.lower() for w in count_words(lines[-1]) if w.lower() not in STOPWORDS)
        shared = hook_words.intersection(last_words)
        if shared:
            has_loop = True
            warnings.append(
                f"¡Bucle detectado! La última frase repite '{', '.join(shared)}' del gancho. Fomenta segundas visualizaciones."
            )

    diff = round(total_duration - target_seconds, 1)
    if diff > 5.0:
        warnings.append(f"El guion dura {total_duration}s (+{diff}s sobre el objetivo de {target_seconds}s).")
    elif diff < -5.0:
        warnings.append(f"El guion dura {total_duration}s ({diff}s bajo el objetivo de {target_seconds}s). Considera añadir detalle o grabarlo corto.")

    # Generar representación de texto del beat sheet
    sheet_lines = [
        f"BEAT SHEET  ·  {total_words} palabras  ·  ~{total_duration}s a {wpm} wpm  ·  objetivo: {target_seconds}s",
        "=" * 74
    ]
    for b in beats:
        sheet_lines.append(
            f"  {b['timestamp']:>6}   {b['duracion_segundos']:>4.1f}s  {b['tipo']:<5}  {b['texto']}"
        )
        if b['texto_pantalla_sugerido']:
            sheet_lines.append(f"          [PANTALLA: {b['texto_pantalla_sugerido']}]")
            
    sheet_lines.append("-" * 74)
    if warnings:
        sheet_lines.append("OBSERVACIONES Y ALERTAS:")
        for w in warnings:
            sheet_lines.append(f"  • {w}")
    else:
        sheet_lines.append("Ritmo impecable. Sin alertas de retención.")
        
    return {
        "palabras_totales": total_words,
        "duracion_total_segundos": total_duration,
        "duracion_objetivo": target_seconds,
        "wpm": wpm,
        "tiene_bucle": has_loop,
        "beats": beats,
        "alertas": warnings,
        "beat_sheet_formateado": "\n".join(sheet_lines)
    }

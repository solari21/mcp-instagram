"""
humanizer.py - Eliminación de huellas mecánicas de IA en textos y guiones.
Ejecuta 3 pasadas: caracteres invisibles, normalización tipográfica y reemplazo de léxico de IA (ES/EN).
Detecta y alerta sobre estructuras mecánicas que requieren decisión humana.
"""

import json
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

HERE = Path(__file__).parent.resolve()
DATA_DIR = HERE.parent / "data"
SLOP_FILE = DATA_DIR / "slop.json"

URL_RE = re.compile(r"https?://\S+|www\.\S+|\S+@\S+\.\S+")
SENT_RE = re.compile(r"[^.!?\n]+[.!?]*")


def load_lexicon() -> Dict[str, Any]:
    if not SLOP_FILE.exists():
        return {"invisible": [], "typographic": [], "words": [], "phrases": [], "structures": []}
    with open(SLOP_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _parse_codepoint(spec: str) -> Any:
    if "-" in spec:
        a, b = spec.split("-")
        return (int(a[2:], 16), int(b[2:], 16))
    return int(spec[2:], 16)


def protect_urls(text: str) -> Tuple[str, List[str]]:
    urls: List[str] = []
    def _repl(m):
        urls.append(m.group(0))
        return f"__URL_STASH_{len(urls) - 1}__"
    safe = URL_RE.sub(_repl, text)
    return safe, urls


def restore_urls(text: str, urls: List[str]) -> str:
    res = text
    for i, u in enumerate(urls):
        res = res.replace(f"__URL_STASH_{i}__", u)
    return res


def match_casing(original: str, replacement: str) -> str:
    if original.isupper():
        return replacement.upper()
    if original and original[0].isupper() and (len(original) == 1 or original[1:].islower()):
        return replacement.capitalize()
    return replacement.lower()


def clean_text(text: str) -> Dict[str, Any]:
    lex = load_lexicon()
    changes_log: List[Dict[str, str]] = []
    
    current, urls = protect_urls(text)
    
    # ---------------------------------------------------------
    # PASADA 1: CARACTERES INVISIBLES Y DE CONTROL
    # ---------------------------------------------------------
    for inv in lex.get("invisible", []):
        spec = inv["cp"]
        parsed = _parse_codepoint(spec)
        name = inv.get("name", spec)
        
        if isinstance(parsed, tuple):
            start, end = parsed
            chars = [chr(cp) for cp in range(start, end + 1)]
            pat = "[" + "".join(re.escape(c) for c in chars) + "]"
        else:
            pat = re.escape(chr(parsed))
            
        matches = len(re.findall(pat, current))
        if matches > 0:
            current = re.sub(pat, "", current)
            changes_log.append({
                "pasada": "1_invisibles",
                "tipo": name,
                "ocurrencias": str(matches),
                "accion": "Eliminado carácter invisible"
            })

    # ---------------------------------------------------------
    # PASADA 2: NORMALIZACIÓN TIPOGRÁFICA
    # ---------------------------------------------------------
    for typo in lex.get("typographic", []):
        src = typo["from"]
        dst = typo["to"]
        name = typo.get("name", src)
        
        count = current.count(src)
        if count > 0:
            current = current.replace(src, dst)
            changes_log.append({
                "pasada": "2_tipografia",
                "tipo": name,
                "ocurrencias": str(count),
                "accion": f"Reemplazado '{src}' por '{dst}'"
            })
            
    # Limpieza de espacios redundantes generados por comas o guiones
    current = re.sub(r"[ \t]+", " ", current)
    current = re.sub(r" ,", ",", current)

    # ---------------------------------------------------------
    # PASADA 3: LÉXICO Y FRASES HECHAS DE IA (ES / EN)
    # ---------------------------------------------------------
    # Frases compuestas primero (mayor especificidad)
    for phrase in lex.get("phrases", []):
        find_str = phrase["find"]
        repl_str = phrase["replace"]
        family = phrase.get("family", "phrases")
        
        pat = re.compile(r"\b" + re.escape(find_str) + r"\b", re.IGNORECASE)
        def _phrase_repl(m):
            matched = m.group(0)
            rep = match_casing(matched, repl_str)
            changes_log.append({
                "pasada": "3_lexico",
                "tipo": family,
                "ocurrencias": "1",
                "accion": f"Cambiado cliché '{matched}' -> '{rep}'"
            })
            return rep
            
        current = pat.sub(_phrase_repl, current)

    # Palabras individuales
    for word in lex.get("words", []):
        find_w = word["find"]
        repl_w = word["replace"]
        family = word.get("family", "words")
        
        pat = re.compile(r"\b" + re.escape(find_w) + r"\b", re.IGNORECASE)
        def _word_repl(m):
            matched = m.group(0)
            rep = match_casing(matched, repl_w)
            changes_log.append({
                "pasada": "3_lexico",
                "tipo": family,
                "ocurrencias": "1",
                "accion": f"Reemplazada palabra '{matched}' -> '{rep}'"
            })
            return rep
            
        current = pat.sub(_word_repl, current)

    # Restaurar URLs protegidas
    cleaned_text = restore_urls(current, urls)
    
    # ---------------------------------------------------------
    # DETECCIÓN DE ESTRUCTURAS SINTÁCTICAS SOSPECHOSAS (AVISO)
    # ---------------------------------------------------------
    structural_alerts: List[Dict[str, str]] = []
    for struct in lex.get("structures", []):
        pat_str = struct.get("regex")
        if pat_str:
            try:
                found = list(re.finditer(pat_str, cleaned_text))
                if found:
                    structural_alerts.append({
                        "id": struct.get("id", "struct"),
                        "nombre": struct.get("name", "Estructura típica de IA"),
                        "ocurrencias": str(len(found)),
                        "ejemplo": found[0].group(0)[:60],
                        "recomendacion": struct.get("fix", "Reescribe con mayor naturalidad.")
                    })
            except Exception:
                continue

    return {
        "texto_original": text,
        "texto_limpio": cleaned_text,
        "total_cambios": len(changes_log),
        "cambios_aplicados": changes_log,
        "estructuras_alertadas": structural_alerts
    }

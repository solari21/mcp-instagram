"""
ai_detector.py - Panel de 5 pruebas heurísticas locales para evaluar la naturalidad humana de un texto.
Mide variación de longitud de frases (burstiness), especificidad, densidad de clichés, huella tipográfica y voz.
"""

import json
import re
import statistics
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

HERE = Path(__file__).parent.resolve()
DATA_DIR = HERE.parent / "data"
SLOP_FILE = DATA_DIR / "slop.json"

SENT_RE = re.compile(r"[^.!?\n]+[.!?]*")
WORD_RE = re.compile(r"[A-Za-zÁ-ú0-9']+")
PRONOUNS = re.compile(r"\b(yo|mi|mis|me|conmigo|tú|te|ti|tu|tus|nosotros|nos|i|me|my|mine|we|us|our|you|your)\b", re.IGNORECASE)
NUMBERS = re.compile(r"\b\d[\d,.]*%?\b|(?:\$|€)\s?\d")
PROPER = re.compile(r"(?<![.!?]\s)(?<!^)\b[A-ZÁÉÍÓÚ][a-záéíóú]{2,}\b")


def clamp(val: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, val))


def scale(val: float, human_target: float, machine_target: float) -> float:
    if human_target == machine_target:
        return 50.0
    return clamp((val - machine_target) / (human_target - machine_target) * 100.0)


def get_sentences(text: str) -> List[str]:
    return [s.strip() for s in SENT_RE.findall(text) if len(s.split()) > 2]


def get_words(text: str) -> List[str]:
    return WORD_RE.findall(text)


def load_lexicon() -> Dict[str, Any]:
    if not SLOP_FILE.exists():
        return {}
    with open(SLOP_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def score_burstiness(sents: List[str]) -> Tuple[float, str]:
    if len(sents) < 2:
        return 50.0, "Texto muy breve para medir variación de ritmo."
    lengths = [len(get_words(s)) for s in sents]
    stdev = statistics.stdev(lengths) if len(lengths) > 1 else 0.0
    # Humano típico: stdev >= 7.0 (combina frases cortas con largas)
    # Máquina típica: stdev <= 2.5 (frases uniformes)
    sc = scale(stdev, human_target=7.0, machine_target=2.0)
    return round(sc, 1), f"Desviación estándar de frases: {round(stdev, 2)} palabras"


def score_specificity(text: str, words: List[str]) -> Tuple[float, str]:
    n_words = len(words)
    if n_words == 0:
        return 0.0, "0 palabras"
    nums = len(NUMBERS.findall(text))
    props = len(PROPER.findall(text))
    total_markers = nums + props
    rate_per_100 = (total_markers / n_words) * 100.0
    # Humano concreto: >= 6 marcadores por 100 palabras
    # IA genérica: <= 1 marcador por 100 palabras
    sc = scale(rate_per_100, human_target=6.0, machine_target=1.0)
    return round(sc, 1), f"{round(rate_per_100, 1)} datos concretos (cifras/nombres) por 100 palabras"


def score_slop_density(text: str, words: List[str]) -> Tuple[float, str]:
    n_words = len(words)
    if n_words == 0:
        return 100.0, "0 palabras"
    lex = load_lexicon()
    matched_slop = 0
    
    # Comprobar frases
    for p in lex.get("phrases", []):
        pat = re.compile(r"\b" + re.escape(p["find"]) + r"\b", re.IGNORECASE)
        matched_slop += len(pat.findall(text))
        
    for w in lex.get("words", []):
        pat = re.compile(r"\b" + re.escape(w["find"]) + r"\b", re.IGNORECASE)
        matched_slop += len(pat.findall(text))
        
    rate_per_100 = (matched_slop / n_words) * 100.0
    # 0 slop = 100. >= 4 términos slop por 100 palabras = 0.
    sc = clamp(100.0 - (rate_per_100 * 25.0))
    return round(sc, 1), f"{matched_slop} frases hechas ({round(rate_per_100, 1)} por 100 palabras)"


def score_fingerprint(text: str) -> Tuple[float, str]:
    tells = []
    # Comprobar guiones largos
    em_dashes = text.count("—")
    if em_dashes > 0:
        tells.append(f"{em_dashes} guiones largos (—)")
        
    # Comprobar comillas curvas
    curlies = sum(text.count(c) for c in "“”‘’")
    if curlies > 0:
        tells.append(f"{curlies} comillas tipográficas curvas")
        
    # Comprobar elipsis unicode
    if "…" in text:
        tells.append("Elipsis unicode (…)")
        
    penalty = em_dashes * 25.0 + curlies * 5.0 + (15.0 if "…" in text else 0.0)
    sc = clamp(100.0 - penalty)
    detail = "Tipografía limpia y natural." if not tells else f"Detectado: {', '.join(tells)}"
    return round(sc, 1), detail


def score_voice(text: str, words: List[str]) -> Tuple[float, str]:
    n_words = len(words)
    if n_words == 0:
        return 50.0, "0 palabras"
        
    lex = load_lexicon()
    structural_hits = 0
    for st in lex.get("structures", []):
        pat = st.get("regex")
        if pat:
            try:
                structural_hits += len(re.findall(pat, text))
            except Exception:
                pass
                
    pronoun_count = len(PRONOUNS.findall(text))
    pronoun_rate = (pronoun_count / n_words) * 100.0
    
    # Mayor presencia de pronombres personales denota voz humana directa
    base = 50.0 + min(30.0, pronoun_rate * 5.0)
    base -= structural_hits * 15.0
    sc = clamp(base)
    return round(sc, 1), f"Tasa de pronombres: {round(pronoun_rate, 1)}%, Estructuras mecánicas: {structural_hits}"


def detect_text(text: str) -> Dict[str, Any]:
    sents = get_sentences(text)
    words = get_words(text)
    
    s_rst, d_rst = score_burstiness(sents)
    s_spc, d_spc = score_specificity(text, words)
    s_slp, d_slp = score_slop_density(text, words)
    s_fng, d_fng = score_fingerprint(text)
    s_voc, d_voc = score_voice(text, words)
    
    # Puntuación global ponderada
    overall = (
        s_rst * 0.25 +
        s_spc * 0.20 +
        s_slp * 0.25 +
        s_fng * 0.15 +
        s_voc * 0.15
    )
    overall = round(overall, 1)
    status = "APROBADO (HUMANO)" if overall >= 70.0 else "SOSPECHOSO (IA)"
    
    breakdown = {
        "variacion_frases_burstiness": {"puntos": s_rst, "detalle": d_rst},
        "especificidad_concrecion": {"puntos": s_spc, "detalle": d_spc},
        "densidad_cliches_slop": {"puntos": s_slp, "detalle": d_slp},
        "huella_tipografica": {"puntos": s_fng, "detalle": d_fng},
        "voz_y_pronombres": {"puntos": s_voc, "detalle": d_voc}
    }
    
    return {
        "puntuacion_humana": overall,
        "estado": status,
        "total_palabras": len(words),
        "total_frases": len(sents),
        "desglose": breakdown
    }

"""
hook_scorer.py - Evaluador de ganchos de Reels basado en 26 fórmulas y 5 pruebas empíricas.
Soporte bilingüe completo (español e inglés) para números hablados, dinero y disparadores.
"""

import json
import re
import statistics
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

HERE = Path(__file__).parent.resolve()
DATA_DIR = HERE.parent / "data"
HOOKS_FILE = DATA_DIR / "hooks.json"

WORD_RE = re.compile(r"[A-Za-z0-9$€%'’-]+")
NUMBER_RE = re.compile(
    r"(?:\$|€)\s?\d[\d,]*(?:\.\d+)?"
    r"|\b\d[\d,]*(?:\.\d+)?\s?"
    r"(?:%|k\b|x\b|hrs?\b|horas?\b|mins?\b|minutos?\b|seg\b|segundos?\b"
    r"|días?\b|days?\b|semanas?\b|weeks?\b|meses?\b|months?\b|años?\b|years?\b)?",
    re.IGNORECASE
)
PROPER_RE = re.compile(r"(?<!^)\b[A-ZÁÉÍÓÚ][a-záéíóú]{2,}\b")
HASHTAG_RE = re.compile(r"(?:^|\s)#\w+")
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF☀-➿]")

SPOKEN_NUMBERS = {
    # Inglés
    "zero", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "fifteen", "twenty", "thirty", "forty", "fifty",
    "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "million",
    "billion", "dozen", "half", "twice", "triple",
    # Español
    "cero", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve",
    "diez", "once", "doce", "quince", "veinte", "treinta", "cuarenta", "cincuenta",
    "sesenta", "setenta", "ochenta", "noventa", "cien", "ciento", "mil", "millón",
    "millones", "docena", "mitad", "doble", "triple", "cuádruple"
}

MONEY_WORDS = {
    "dollars", "dollar", "bucks", "grand", "percent", "cents", "euros", "euro",
    "pavos", "plata", "dinero", "facturación", "sueldo", "salario", "alquiler",
    "millionaire", "billionaire", "revenue", "profit", "salary", "rent"
}

STAKES = {
    # EN
    "stop", "never", "wrong", "mistake", "mistakes", "lost", "lose", "losing",
    "cost", "costs", "broke", "broken", "failed", "failure", "fail", "nobody",
    "no", "not", "don't", "dont", "doesn't", "didn't", "can't", "won't",
    "quit", "quitting", "fired", "deleted", "delete", "killed", "kills", "kill",
    "replaced", "replaces", "cut", "beat", "free", "paid", "charged", "hired",
    "saved", "first", "banned", "illegal", "worst", "hate", "hated", "wasted",
    "waste", "scam", "lie", "lied", "lying", "truth", "secret", "hidden",
    "stole", "stolen", "before", "until", "instead", "but", "except", "unless",
    "problem", "risk", "danger", "warning", "regret", "wish", "should",
    "shouldn't", "still", "already", "only", "without", "versus", "vs", "actually",
    # ES
    "deja", "para", "nunca", "mal", "error", "errores", "perdí", "perder", "perdiendo",
    "costó", "cuesta", "roto", "falló", "fallo", "fracaso", "nadie", "ninguno",
    "no", "dejé", "despedido", "borrado", "eliminar", "reemplazó", "gratis",
    "pagado", "cobrado", "ahorrado", "primer", "primero", "prohibido", "ilegal",
    "peor", "odio", "malgastado", "estafa", "mentira", "verdad", "secreto",
    "oculto", "robado", "antes", "hasta", "en vez", "pero", "excepto", "menos",
    "problema", "riesgo", "peligro", "advertencia", "arrepentí", "deberías",
    "todavía", "ya", "solo", "sin", "frente", "contra"
}

WEAK_OPENERS = [
    # EN
    "so", "ok", "okay", "hey", "hi", "hello", "guys", "yo", "alright",
    "welcome", "today", "basically", "honestly", "look", "listen", "um",
    "just", "let", "lets", "let's", "i wanted", "i want", "one of",
    "have you", "did you", "do you", "are you", "in this", "in today",
    "the thing", "a lot", "there is", "there are", "this is", "it is",
    "as a", "when it", "if you've", "you know",
    # ES
    "bueno", "vale", "ok", "hola", "qué tal", "buenas", "chicos", "bienvenidos",
    "hoy", "básicamente", "honestamente", "mira", "escucha", "eh", "quería",
    "quiero", "en este", "en el día de hoy", "la verdad", "mucho", "hay",
    "esto es", "es que", "como un", "cuando", "ya sabes"
]

DEALBREAKERS = [
    (re.compile(r"(?i)^\s*(?:stop scrolling|don'?t scroll|no hagas scroll|deja de scrollear|para de bajar)"),
     "Abre pidiendo que no hagas scroll. Rogar atención demuestra que no te la has ganado."),
    (re.compile(r"(?i)^\s*(?:hey|hi|hello|hola|buenas|bienvenidos|qué tal)\b"),
     "Saludo innecesario. Nadie entra al feed para que lo saluden."),
    (re.compile(r"(?i)^\s*(?:in this video|today i want to|today i'?m going to|en este video|hoy te voy a enseñar|hoy quiero hablar)\b"),
     "Preámbulo explicativo. Empieza directo en el punto que ibas a decir en el segundo 6."),
    (re.compile(r"(?i)#\w+\s+#\w+"),
     "Abre con hashtags. El gancho es para humanos, no para robots de búsqueda."),
    (re.compile(r"(?i)\b(?:link in bio|enlace en bio)\b"),
     "Pide salir de la app en la primera frase antes de dar un solo gramo de valor.")
]


def load_formulas() -> List[Dict[str, Any]]:
    if not HOOKS_FILE.exists():
        return []
    with open(HOOKS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("hooks", [])


def classify_hook(hook: str) -> Optional[Dict[str, Any]]:
    formulas = load_formulas()
    for f in formulas:
        pat = f.get("match")
        if pat:
            try:
                if re.search(pat, hook, re.IGNORECASE):
                    return {
                        "id": f["id"],
                        "name": f["name"],
                        "template": f["template"],
                        "example": f["example"],
                        "on_screen": f["on_screen"],
                        "trap": f["trap"]
                    }
            except Exception:
                continue
    return None


def score_length(words: List[str]) -> Tuple[float, str]:
    n = len(words)
    if n == 0:
        return 0.0, "Vacío"
    if 6 <= n <= 12:
        return 100.0, f"{n} palabras (óptimo: se dice en ~2.5s)"
    if n < 6:
        sc = max(40.0, 100.0 - (6 - n) * 15)
        return sc, f"{n} palabras (muy breve, puede carecer de contexto)"
    # n > 12
    sc = max(0.0, 100.0 - (n - 12) * 10)
    return sc, f"{n} palabras (demasiado largo: superará los 3s)"


def score_concrete(hook: str, words: List[str]) -> Tuple[float, str]:
    numbers = NUMBER_RE.findall(hook)
    lower_words = set(w.lower() for w in words)
    spoken_nums = lower_words.intersection(SPOKEN_NUMBERS)
    money = lower_words.intersection(MONEY_WORDS)
    propers = PROPER_RE.findall(hook)
    
    total = len(numbers) + len(spoken_nums) + len(money) + len(propers)
    if total >= 2:
        return 100.0, f"{total} marcadores concretos (cifras/nombres/dinero)"
    if total == 1:
        return 75.0, "1 marcador concreto presente"
    return 20.0, "0 marcadores concretos (afirmación abstracta)"


def score_stakes(words: List[str]) -> Tuple[float, str]:
    lower_words = set(w.lower() for w in words)
    matched = lower_words.intersection(STAKES)
    if matched:
        return 100.0, f"Pone algo en juego con: {', '.join(list(matched)[:3])}"
    return 40.0, "Sin palabras de riesgo o conflicto. Es una simple declaración."


def score_frontload(hook: str) -> Tuple[float, str]:
    lower = hook.lower().strip()
    for opener in WEAK_OPENERS:
        if lower.startswith(opener + " ") or lower == opener:
            return 10.0, f"Abre débilmente con: '{opener}'"
    return 100.0, "Carga frontal limpia. Sin preámbulos vacíos."


def score_address(hook: str) -> Tuple[float, str]:
    # Evalúa si se dirige a una persona/situación específica
    if re.search(r"\b(?:you|your|tu|tus|te|ti|usted|contigo|para ti|si eres)\b", hook, re.IGNORECASE):
        return 100.0, "Apela directamente al espectador (segunda persona)"
    if re.search(r"\b(?:i|my|yo|mi|mis|me|hice|perdí)\b", hook, re.IGNORECASE):
        return 85.0, "Primera persona testimonial (alta empatía)"
    return 50.0, "Tercera persona o impersonal"


def evaluate_hook(hook: str) -> Dict[str, Any]:
    hook_clean = hook.strip()
    words = WORD_RE.findall(hook_clean)
    
    # Comprobar dealbreakers
    dealbreakers = []
    for pat, msg in DEALBREAKERS:
        if pat.search(hook_clean):
            dealbreakers.append(msg)
            
    s_len, msg_len = score_length(words)
    s_cnc, msg_cnc = score_concrete(hook_clean, words)
    s_stk, msg_stk = score_stakes(words)
    s_frn, msg_frn = score_frontload(hook_clean)
    s_adr, msg_adr = score_address(hook_clean)
    
    # Pesos equilibrados empíricamente
    overall = (
        s_len * 0.25 +
        s_cnc * 0.30 +
        s_stk * 0.15 +
        s_frn * 0.15 +
        s_adr * 0.15
    )
    
    if dealbreakers:
        overall = min(overall, 45.0)
        
    overall = round(overall, 1)
    
    if overall >= 80.0:
        verdict = "FUERTE"
    elif overall >= 55.0:
        verdict = "ACEPTABLE"
    else:
        verdict = "DÉBIL"
        
    scores = {
        "duracion_3s": {"score": s_len, "detalle": msg_len},
        "especificidad": {"score": s_cnc, "detalle": msg_cnc},
        "apuesta_conflicto": {"score": s_stk, "detalle": msg_stk},
        "carga_frontal": {"score": s_frn, "detalle": msg_frn},
        "audiencia_direccion": {"score": s_adr, "detalle": msg_adr}
    }
    
    weakest_name = min(scores.keys(), key=lambda k: scores[k]["score"])
    classified = classify_hook(hook_clean)
    
    return {
        "hook": hook_clean,
        "nota_final": overall,
        "veredicto": verdict,
        "prueba_mas_debil": weakest_name,
        "desglose": scores,
        "dealbreakers": dealbreakers,
        "formula_identificada": classified
    }

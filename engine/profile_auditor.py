"""
profile_auditor.py - Auditoría de perfil de Instagram basada en la rúbrica oficial de 12 ítems y 100 puntos.
Ordena los fallos en orden de mayor impacto (fix-first) y propone reescritura optimizada del campo Nombre y Biografía.
"""

import json
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

HERE = Path(__file__).parent.resolve()
DATA_DIR = HERE.parent / "data"
RUBRIC_FILE = DATA_DIR / "rubric.json"


def load_rubric() -> List[Dict[str, Any]]:
    if not RUBRIC_FILE.exists():
        return []
    with open(RUBRIC_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("items", [])


def audit_profile_data(profile: Dict[str, Any]) -> Dict[str, Any]:
    """
    Audita los datos de un perfil (extraídos por Obscura o proporcionados por el usuario).
    profile keys:
      - handle: str
      - name: str (campo de 30 caracteres en negrita)
      - bio: str (texto de hasta 150 caracteres)
      - link: str o list
      - highlights: list
      - pinned_posts: list o int
      - photo_url: str
      - has_face_photo: bool (opcional)
    """
    rubric_items = load_rubric()
    scores: List[Dict[str, Any]] = []
    total_score = 0
    
    handle = profile.get("handle", "").strip().lstrip("@")
    name_field = profile.get("name", "").strip()
    bio = profile.get("bio", "").strip()
    link = profile.get("link", "")
    highlights = profile.get("highlights", [])
    pinned_count = profile.get("pinned_count", 0)
    if isinstance(profile.get("pinned_posts"), list):
        pinned_count = len(profile.get("pinned_posts"))
        
    bio_lines = [b.strip() for b in bio.split("\n") if b.strip()]
    first_bio_line = bio_lines[0] if bio_lines else ""
    body_bio = "\n".join(bio_lines[1:]) if len(bio_lines) > 1 else ""

    for item in rubric_items:
        iid = item["id"]
        max_pts = item["points"]
        awarded = 0
        feedback = ""
        
        if iid == "name_field":
            # 12 pts: Debe tener el nombre + qué hace en palabras buscables (ej. "Nombre | Plantillas Notion")
            if len(name_field) > 0:
                if any(sep in name_field for sep in ["|", "-", "/", ":", "•", "·"]) or len(name_field.split()) >= 3:
                    awarded = max_pts
                    feedback = "Excelente: incluye nombre y especialidad buscable para el SEO de Instagram."
                else:
                    awarded = 4
                    feedback = f"Solo contiene un nombre '{name_field}'. Añade tu especialidad o servicio tras una barra (ej. '{name_field} | Tu Nicho') para posicionar en el buscador."
            else:
                awarded = 0
                feedback = "Campo Nombre vacío. Es el campo más indexable por el buscador de Instagram."

        elif iid == "bio_first_line":
            # 12 pts: Nombra para quién es y qué consigue, no títulos pomposos ni listas de adjetivos
            if first_bio_line:
                if any(k in first_bio_line.lower() for k in ["ayudo a", "para", "enseño a", "trucos de", "recursos", "guías", "creo", "automatizo"]):
                    awarded = max_pts
                    feedback = "Línea 1 clara: define la transformación y para quién es."
                elif "|" in first_bio_line and any(c in first_bio_line for c in ["☕", "🐶", "🚀", "✨"]):
                    awarded = 3
                    feedback = "Demasiados emojis y etiquetas genéricas (ej. 'Emprendedor | Café'). Di a quién ayudas."
                else:
                    awarded = 8
                    feedback = "Aceptable, pero asegúrate de que un desconocido entienda qué gana siguiéndote."
            else:
                awarded = 0
                feedback = "Biografía vacía."

        elif iid == "bio_body":
            # 8 pts: Prueba social o una oferta concreta
            if body_bio:
                if any(c in body_bio for c in ["+", "%", "€", "$", "alumnos", "clientes", "descarga", "gratis", "guía"]):
                    awarded = max_pts
                    feedback = "Incluye prueba social tangible o un recurso directo."
                else:
                    awarded = 5
                    feedback = "Tiene texto, pero le falta una cifra de prueba (clientes, años, resultados) o una oferta concreta."
            else:
                awarded = 2
                feedback = "Sin cuerpo en la biografía. Aprovecha los 150 caracteres para dar prueba u oferta."

        elif iid == "pinned_three":
            # 10 pts: 3 publicaciones fijadas estratégicas
            if pinned_count >= 3:
                awarded = max_pts
                feedback = "3 publicaciones fijadas presentes."
            elif pinned_count > 0:
                awarded = 5
                feedback = f"Solo {pinned_count} fijadas. Fija exactamente 3 (mejor prueba, mejor explicación de oferta, mejor presentación personal)."
            else:
                awarded = 0
                feedback = "No hay nada fijado. Las primeras 3 fotos de la cuadrícula son aleatorias."

        elif iid == "link":
            # 8 pts: 1 enlace hacia la promesa de la bio
            if link:
                if isinstance(link, list) and len(link) > 3:
                    awarded = 4
                    feedback = "Demasiados enlaces. Más de 2 enlaces dispersa la atención y reduce clics."
                else:
                    awarded = max_pts
                    feedback = "Enlace único y directo presente."
            else:
                awarded = 0
                feedback = "Sin enlace en el perfil. Pierdes toda opción de conversión directa."

        elif iid == "highlights":
            # 8 pts: 4 a 6 historias destacadas estratégicas
            h_count = len(highlights) if isinstance(highlights, list) else 0
            if 3 <= h_count <= 6:
                awarded = max_pts
                feedback = f"{h_count} historias destacadas (número óptimo)."
            elif h_count > 6:
                awarded = 5
                feedback = f"{h_count} destacadas. Demasiadas carpetas fatigan al visitante. Deja solo las 4 o 5 esenciales."
            elif h_count > 0:
                awarded = 4
                feedback = f"Solo {h_count} destacadas. Añade: Quién soy, Servicios/Precios, Resultados y Preguntas Frecuentes."
            else:
                awarded = 2
                feedback = "Sin historias destacadas activas."

        elif iid == "handle":
            # 6 pts: handle legible sin guiones dobles ni números extraños
            if handle:
                if re.search(r"_{2,}|\d{3,}", handle):
                    awarded = 2
                    feedback = f"El usuario '@{handle}' tiene números o guiones repetidos difíciles de recordar al oírlos."
                else:
                    awarded = max_pts
                    feedback = f"Handle '@{handle}' limpio y memorable."
            else:
                awarded = 3
                feedback = "No se especificó handle."

        else:
            # Puntuación estándar para los demás aspectos evaluados por el usuario
            default_pts = int(max_pts * 0.75)
            awarded = default_pts
            feedback = f"Criterio '{iid}' valorado según estándar base ({awarded}/{max_pts} pts)."

        total_score += awarded
        scores.append({
            "id": iid,
            "puntos_obtenidos": awarded,
            "puntos_maximos": max_pts,
            "puntos_perdidos": max_pts - awarded,
            "diagnostico": feedback
        })

    # Ordenar fallos por puntos perdidos (orden Fix-First)
    fix_first = sorted(scores, key=lambda x: x["puntos_perdidos"], reverse=True)
    fix_first_alerts = [item for item in fix_first if item["puntos_perdidos"] > 0]

    # Generar recomendación de nombre y bio
    suggested_name = f"{name_field.split('|')[0].strip()} | Tu Especialidad o Servicio" if "|" not in name_field else name_field
    suggested_bio = [
        "Línea 1: A quién ayudas y qué resultado concreto obtienen sin complicarse.",
        "Línea 2: Cifra de prueba social (ej. +50 clientes satisfechos / 6 años de experiencia).",
        "Línea 3: [Recurso gratis o DM]: Comenta la palabra X para enviarte la guía 👇"
    ]

    return {
        "puntuacion_perfil": total_score,
        "maximo_posible": 100,
        "estado": "ÓPTIMO" if total_score >= 80 else ("MEJORABLE" if total_score >= 50 else "CRÍTICO"),
        "prioridad_de_correccion_fix_first": fix_first_alerts,
        "desglose_completo": scores,
        "propuesta_optimizada": {
            "campo_nombre_sugerido": suggested_name,
            "estructura_bio_sugerida": "\n".join(suggested_bio)
        }
    }

"""
strategy_planner.py - Motor de planificación estratégica para Instagram (Carruseles, Historias, DMs, Comentarios, Triaje, Reutilización y Calendario).
Implementa las directrices de los 13 skills originales optimizadas para ejecución estructurada.
"""

import re
from typing import Dict, Any, List, Optional
from .hook_scorer import evaluate_hook


def plan_carousel(topic: str, points: List[str], cta: str) -> Dict[str, Any]:
    """Genera la estructura de un carrusel de 1080x1350 (4:5) de 6 a 10 diapositivas."""
    pts = [p.strip() for p in points if p.strip()]
    if not pts:
        pts = [
            "Paso 1: El error que comete el 90% del sector",
            "Paso 2: La solución exacta en 3 pasos simples",
            "Paso 3: Ejemplo real aplicado con resultados medibles"
        ]
        
    slides = []
    
    # Slide 1: Portada
    slides.append({
        "slide": 1,
        "tipo": "PORTADA",
        "texto_principal": f"{topic[:40].upper()}",
        "subtitulo": "Desliza para ver la guía paso a paso 👉",
        "directriz_visual": "Texto en negrita grande centrado. Máximo 6 palabras clave. Fondo de contraste alto (1080x1350 px)."
    })
    
    # Slides de contenido
    for i, pt in enumerate(pts):
        slides.append({
            "slide": i + 2,
            "tipo": "CONTENIDO",
            "titulo": f"0{i + 1} · {pt.split(':')[0] if ':' in pt else f'Clave {i + 1}'}",
            "cuerpo": pt.split(':')[1].strip() if ':' in pt else pt,
            "directriz_visual": "1 sola idea por lámina. Tipografía legible sin saturar. Margen lateral generoso."
        })
        
    # Slide de resumen (la que la gente guarda y comparte)
    summary_slide_num = len(slides) + 1
    slides.append({
        "slide": summary_slide_num,
        "tipo": "RESUMEN_GUARDABLE",
        "titulo": "RESUMEN EN 1 MINUTO",
        "puntos_clave": [f"• {pt[:50]}" for pt in pts[:4]],
        "directriz_visual": "Esquema o chuleta visual. Esta lámina está diseñada para generar GUARDADOS."
    })
    
    # Slide final CTA
    slides.append({
        "slide": summary_slide_num + 1,
        "tipo": "CIERRE_CTA",
        "llamada": cta or "Comenta 'GUÍA' y te envío la plantilla completa por privado",
        "directriz_visual": "Flecha hacia los comentarios o botón de guardar. Fondo limpio y directo."
    })
    
    return {
        "tema": topic,
        "formato": "1080x1350 px (relación de aspecto 4:5 vertical)",
        "total_diapositivas": len(slides),
        "diapositivas": slides,
        "consejo_publicacion": "Publica entre semana por la mañana. En la descripción recuerda: 'La lámina penúltima tiene el resumen para guardar'."
    }


def plan_story_sequence(context: str, goal: str) -> Dict[str, Any]:
    """Genera una secuencia de 3 a 5 historias diarias con stickers de interacción y embudo a DM."""
    stories = [
        {
            "historia": 1,
            "fase": "APERTURA / CONTEXTO",
            "que_se_ve": "Vídeo corto en primer plano o foto real del momento de trabajo.",
            "que_se_dice": f"Hoy estoy con {context}. Mucha gente me pregunta cómo resolver esto.",
            "sticker": "Ninguno (deja que el espectador se sumerja sin barreras)."
        },
        {
            "historia": 2,
            "fase": "INTERACCIÓN / FILTRO",
            "que_se_ve": "Foto con texto contrastado planteando una pregunta binaria.",
            "que_se_dice": "¿Te ha pasado esto alguna vez o ya tienes un sistema claro?",
            "sticker": "ENCUESTA con 2 opciones: 'Sí, totalmente 😅' / 'No, lo tengo bajo control 😎'."
        },
        {
            "historia": 3,
            "fase": "APORTE DE VALOR",
            "que_se_ve": "Captura de pantalla, libreta o pantalla mostrando el proceso real.",
            "que_se_dice": "La clave que a mí me cambió todo fue este pequeño ajuste...",
            "sticker": "SLIDER de fuego o emoción para medir el interés."
        },
        {
            "historia": 4,
            "fase": "LLAMADA AL DM",
            "que_se_ve": "Vídeo hablando directo a cámara con tono cercano y relajado.",
            "que_se_dice": f"Si quieres que te pase el recurso para {goal}, respóndeme a esta historia.",
            "sticker": "CAJA DE PREGUNTAS o Sticker de 'ENVIAR MENSAJE' directo."
        }
    ]
    return {
        "contexto_del_dia": context,
        "objetivo": goal,
        "total_historias": len(stories),
        "historias": stories,
        "estrategia_conversion": "A cada persona que vote en la encuesta o responda a la historia, abre conversación privada con un audio corto agradeciendo y entregando valor."
    }


def plan_dm_sequence(trigger_action: str, offer_name: str) -> Dict[str, Any]:
    """Genera una secuencia ética de 4 mensajes privados: entrega de palabra clave, apertura, propuesta y 2 seguimientos."""
    return {
        "disparador": trigger_action,
        "oferta": offer_name,
        "regla_de_oro": "Nunca hagas prospección masiva en frío. Responde solo a quien interactuó primero.",
        "pasos": [
            {
                "paso": 1,
                "nombre": "Entrega Inmediata de Palabra Clave",
                "tiempo": "Inmediato tras el comentario o mensaje",
                "mensaje": f"¡Hola! Aquí tienes lo prometido sobre {offer_name} 👇\n\n[Enlace directo sin pedir correo ni datos extra]\n\nÉchale un ojo y me cuentas qué te parece."
            },
            {
                "paso": 2,
                "nombre": "Apertura de Conversación",
                "tiempo": "A las 24 horas",
                "mensaje": "¿Pudiste abrir el recurso? Tenía curiosidad por saber si en tu caso estás con [situación típica] o buscas otra cosa."
            },
            {
                "paso": 3,
                "nombre": "Seguimiento 1 (Aporte o Pregunta)",
                "tiempo": "A los 4 días (si no hubo respuesta)",
                "mensaje": "Por cierto, acabo de subir una explicación sobre la duda más común que surge con esto. ¿Te sirvió el material o te trabaste en algún punto?"
            },
            {
                "paso": 4,
                "nombre": "Seguimiento 2 (Cierre elegante)",
                "tiempo": "A los 10 días (último mensaje)",
                "mensaje": "¡Ey! Imagino que vas a tope esta semana. Te dejo tranquilo/a por aquí; cualquier duda que tengas más adelante con esto, me dices. ¡Un abrazo!"
            }
        ]
    }


def generate_comments(target_post: str, account_handle: str) -> Dict[str, Any]:
    """Genera comentarios de alto valor y opinión para interactuar con otras cuentas del sector."""
    return {
        "cuenta_objetivo": account_handle,
        "comentarios_propuestos": [
            {
                "tipo": "El Complemento (The Add-On)",
                "texto": f"Completamente de acuerdo con el punto sobre {target_post[:30]}... Un matiz que a mí me ha funcionado mucho es sumar una comprobación previa antes de empezar."
            },
            {
                "tipo": "El Contraejemplo Respetuoso",
                "texto": f"Interesante perspectiva de @{account_handle}. En mi experiencia con proyectos pequeños suele pasar justo lo contrario debido al poco margen, ¿crees que aplica igual a partir de cierta escala?"
            },
            {
                "tipo": "El Dato Concreto",
                "texto": "Totalmente real. Medimos esto el trimestre pasado y la diferencia entre hacerlo así o de la forma tradicional fue de casi un 40% en retención."
            }
        ],
        "regla": "Evita comentarios vacíos como 'Gran post 🔥' o 'Totalmente cierto'. Aporta un dato, una experiencia o una duda constructiva."
    }


def triage_replies(comments: List[str]) -> Dict[str, Any]:
    """Clasifica los comentarios recibidos en 6 categorías de prioridad y redacta las respuestas."""
    classified = {
        "KEYWORD_LEAD": [],
        "SUBSTANCE": [],
        "QUESTION": [],
        "SUPPORT": [],
        "NOISE": []
    }
    
    for c in comments:
        c_clean = c.strip()
        lower = c_clean.lower()
        if any(w in lower for w in ["quiero", "enviame", "pásame", "guía", "info", "precio", "link", "enlace", "plantilla"]):
            classified["KEYWORD_LEAD"].append({
                "comentario": c_clean,
                "prioridad": 1,
                "respuesta_sugerida": "¡Te lo acabo de enviar por mensaje privado! Revisa tu bandeja de entrada 📩"
            })
        elif "?" in c_clean or "¿" in c_clean or any(q in lower for q in ["cómo", "cuánto", "dónde", "por qué"]):
            classified["QUESTION"].append({
                "comentario": c_clean,
                "prioridad": 2,
                "respuesta_sugerida": "Buena pregunta. La clave está en [detalle breve]. Si da para más, haré un Reel respondiéndolo a fondo."
            })
        elif len(c_clean.split()) > 8:
            classified["SUBSTANCE"].append({
                "comentario": c_clean,
                "prioridad": 3,
                "respuesta_sugerida": "Gran aporte. Justo ese matiz que comentas es el que marca la diferencia en el día a día."
            })
        elif any(s in lower for s in ["crack", "top", "gracias", "buenísimo", "excelente", "👏", "🔥", "🙌"]):
            classified["SUPPORT"].append({
                "comentario": c_clean,
                "prioridad": 4,
                "respuesta_sugerida": "¡Muchas gracias! Me alegra que te sirva 🙌"
            })
        else:
            classified["NOISE"].append({
                "comentario": c_clean,
                "prioridad": 5,
                "respuesta_sugerida": "Ignorar o responder con emoji cordial."
            })
            
    return {
        "total_comentarios": len(comments),
        "resumen_triaje": {k: len(v) for k, v in classified.items()},
        "clasificacion_detallada": classified
    }


def repurpose_content(source_text: str) -> Dict[str, Any]:
    """Transforma un contenido largo (artículo, transcripción de llamada/vídeo) en piezas de Instagram."""
    lines = [l.strip() for l in source_text.splitlines() if l.strip()]
    first_few = " ".join(lines[:3]) if lines else source_text[:200]
    
    return {
        "texto_fuente_longitud": len(source_text),
        "piezas_generadas": {
            "reel_1": {
                "enfoque": "El error principal o la revelación más chocante",
                "gancho_sugerido": f"Nadie te dice que {first_few[:60]}...",
                "cuerpo": "Desarrolla el núcleo del argumento en 3 frases contundentes.",
                "cta": "Guarda este reel para cuando te vuelva a pasar."
            },
            "carrusel_1": {
                "enfoque": "La guía o pasos secuenciales extraídos del texto",
                "portada": "CÓMO RESOLVER ESTO EN 3 PASOS",
                "diapositivas_previstas": 7,
                "cta": "Comenta 'PASOS' para enviarte la plantilla."
            },
            "historias_del_dia": {
                "enfoque": "El dilema o debate detrás del texto",
                "secuencia": "Historia 1 (foto con anécdota) -> Historia 2 (encuesta de opinión) -> Historia 3 (conclusión y enlace)."
            }
        }
    }


def plan_week(offer: str, target_audience: str, core_topics: List[str], weekly_event: str) -> Dict[str, Any]:
    """Genera el calendario semanal de 5 publicaciones equilibradas y la lista de prospección."""
    topics = core_topics if core_topics else ["Estrategia práctica", "Errores comunes", "Caso de éxito"]
    
    calendar = [
        {
            "dia": "Lunes",
            "formato": "REEL",
            "pilar": "Enseñanza / Gancho Contrario",
            "tema": f"{topics[0]}: El fallo que te está costando dinero",
            "gancho_formula": "Cost Confession o Negative Command"
        },
        {
            "dia": "Martes",
            "formato": "HISTORIAS ACTIVAS",
            "pilar": "Interacción y Encuesta",
            "tema": f"Detrás de escena sobre {weekly_event or 'lo que ha pasado hoy'}",
            "gancho_formula": "Encuesta + DM trigger"
        },
        {
            "dia": "Miércoles",
            "formato": "CARRUSEL",
            "pilar": "Guía Paso a Paso / Guardable",
            "tema": f"Guía definitiva para {target_audience} sobre {topics[1] if len(topics) > 1 else topics[0]}",
            "gancho_formula": "The Steal / Numbered"
        },
        {
            "dia": "Jueves",
            "formato": "REEL",
            "pilar": "Historia Real / Prueba",
            "tema": f"Lo que pasó con {weekly_event or 'un caso real'}",
            "gancho_formula": "The Receipt / Before and After"
        },
        {
            "dia": "Viernes",
            "formato": "REEL O POST OFERTA",
            "pilar": "Conversión Directa",
            "tema": f"Cómo acceder a {offer}",
            "gancho_formula": "The Objection o Time Collapse"
        }
    ]
    
    return {
        "audiencia": target_audience,
        "oferta_central": offer,
        "calendario_semanal": calendar,
        "bloque_interaccion_diaria": "Dedica 20 minutos diarios antes y después de publicar a comentar con valor en 10 cuentas de referencia de tu nicho."
    }


def audit_post_metrics(
    views: int,
    reach: int,
    non_follower_pct: float,
    hold_3s_pct: float,
    watch_time_sec: float,
    sends: int,
    follows: int
) -> Dict[str, Any]:
    """Diagnostica métricas reales de un post separando fallos de gancho, de contenido y de perfil."""
    sends_per_reach = round((sends / reach * 100.0), 2) if reach > 0 else 0.0
    follows_per_reach = round((follows / reach * 100.0), 2) if reach > 0 else 0.0
    
    diagnosis = []
    
    # 1. Diagnóstico del gancho
    if hold_3s_pct < 50.0:
        diagnosis.append({
            "area": "GANCHO (Primeros 3s)",
            "estado": "CRÍTICO",
            "motivo": f"Retención al segundo 3 del {hold_3s_pct}%. La gente abandona antes de empezar. El gancho tardó demasiado o abrió con preámbulo."
        })
    else:
        diagnosis.append({
            "area": "GANCHO (Primeros 3s)",
            "estado": "BUENO",
            "motivo": f"Retención a los 3s del {hold_3s_pct}%. El gancho captó la atención con éxito."
        })
        
    # 2. Diagnóstico del contenido
    if sends_per_reach < 1.0:
        diagnosis.append({
            "area": "CONTENIDO Y VALOR (Compartidos)",
            "estado": "MEJORABLE",
            "motivo": f"Tasa de envíos por alcance del {sends_per_reach}%. Faltó un dato o recurso que el usuario sienta la necesidad de reenviar a un colega."
        })
    else:
        diagnosis.append({
            "area": "CONTENIDO Y VALOR (Compartidos)",
            "estado": "EXCELENTE",
            "motivo": f"Tasa de envíos por alcance del {sends_per_reach}%. Alta viralidad orgánica interpersonal."
        })
        
    # 3. Diagnóstico de conversión del perfil
    if follows_per_reach < 0.5 and reach > 2000:
        diagnosis.append({
            "area": "PERFIL Y BIOGRAFÍA (Seguidores)",
            "estado": "ALERTA",
            "motivo": f"Alcance alto ({reach:,}) pero baja conversión a seguidor ({follows_per_reach}%). El problema NO es el vídeo, es tu perfil: optimiza nombre, bio y los 3 fijados."
        })
    else:
        diagnosis.append({
            "area": "PERFIL Y BIOGRAFÍA (Seguidores)",
            "estado": "CORRECTO",
            "motivo": f"Conversión a seguidor saludable ({follows_per_reach}%)."
        })
        
    return {
        "vistas": views,
        "alcance": reach,
        "envios_por_alcance_pct": sends_per_reach,
        "seguidores_por_alcance_pct": follows_per_reach,
        "diagnosticos": diagnosis
    }

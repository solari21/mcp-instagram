"""
instagram_server.py - Servidor FastMCP oficial para Instagram con Obscura Stealth y Suite de 13 Skills.
Unifica automatización y extracción sigilosa en vivo (perfil, reels, sesión) con los motores algorítmicos
de ganchos, beat sheet, linter de feed, humanizador anti-IA, rúbrica de 100 puntos y planificación estratégica.
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

# Asegurar resolución de módulos locales
CURRENT_DIR = Path(__file__).parent.resolve()
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from mcp.server.fastmcp import FastMCP

from engine import (
    evaluate_hook,
    classify_hook,
    load_formulas,
    analyze_script,
    lint_caption,
    render_feed_box,
    clean_text,
    detect_text,
    audit_profile_data,
    analyze_reels_swipe,
    plan_carousel,
    plan_story_sequence,
    plan_dm_sequence,
    generate_comments,
    triage_replies,
    repurpose_content,
    plan_week,
    audit_post_metrics
)
from obscura_instagram import ObscuraInstagramEngine, get_credentials
from rea_instagram_engine import (
    rea_analyze_instagram_bundle,
    rea_inspect_meta_telemetry,
    rea_audit_creative_asset,
    rea_inspect_instagram_apk
)

mcp = FastMCP("instagram")


# =====================================================================
# 1. HERRAMIENTAS DE NAVEGACIÓN Y EXTRACCIÓN EN VIVO (OBSCURA STEALTH)
# =====================================================================

@mcp.tool()
def instagram_check_session() -> Dict[str, Any]:
    """
    Comprueba si la sesión activa de Instagram en Obscura Stealth está autenticada.
    Inspecciona cookies persistentes y estado de navegación.
    """
    try:
        with ObscuraInstagramEngine() as engine:
            return engine.check_session()
    except Exception as e:
        return {"autenticado": False, "error": str(e)}


@mcp.tool()
def instagram_login(username: Optional[str] = None, password: Optional[str] = None) -> Dict[str, Any]:
    """
    Inicia sesión en Instagram con Obscura Stealth utilizando credenciales de credentials.json.
    Guarda automáticamente la sesión en instagram_storage_state.json para futuras conexiones.
    """
    try:
        with ObscuraInstagramEngine() as engine:
            return engine.login(username=username, password=password)
    except Exception as e:
        return {"exito": False, "error": str(e)}


@mcp.tool()
def instagram_get_profile(handle: str) -> Dict[str, Any]:
    """
    Extrae la información pública de un perfil de Instagram en vivo mediante Obscura Stealth:
    nombre, biografía, seguidores, seguidos, total publicaciones, enlace externo y foto.
    """
    try:
        with ObscuraInstagramEngine() as engine:
            return engine.get_profile(handle)
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def instagram_get_reels(handle: str, limit: int = 12) -> Dict[str, Any]:
    """
    Extrae los reels recientes de un perfil de Instagram en vivo con Obscura Stealth:
    enlace del reel, número de visualizaciones (plays), gancho/descripción y cuenta.
    """
    try:
        with ObscuraInstagramEngine() as engine:
            return engine.get_reels(handle, limit=limit)
    except Exception as e:
        return {"error": str(e), "reels": []}


@mcp.tool()
def instagram_audit_live(handle: str) -> Dict[str, Any]:
    """
    Auditoría completa en vivo de un perfil de Instagram:
    Extrae los datos reales con Obscura Stealth y los evalúa contra la rúbrica oficial de 100 puntos y 12 ítems,
    ordenando los fallos detectados por orden de mayor impacto (fix-first).
    """
    try:
        with ObscuraInstagramEngine() as engine:
            prof_data = engine.get_profile(handle)
            if "error" in prof_data:
                return {"error": prof_data["error"]}
            audit_res = audit_profile_data(prof_data)
            audit_res["datos_extraidos_en_vivo"] = prof_data
            return audit_res
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def instagram_viral_live(handle: str, limit: int = 12) -> Dict[str, Any]:
    """
    Análisis viral y Swipe File en vivo de un perfil o competidor:
    Extrae sus últimos reels con Obscura Stealth, calcula la mediana real de la cuenta,
    el factor multiplicador de cada reel (views / mediana) y clasifica las fórmulas de gancho ganadoras.
    """
    try:
        with ObscuraInstagramEngine() as engine:
            reels_res = engine.get_reels(handle, limit=limit)
            reels_list = reels_res.get("reels", [])
            if not reels_list:
                return {"error": f"No se pudieron extraer reels de @{handle} o la cuenta no tiene reels públicos."}
            swipe_res = analyze_reels_swipe(reels_list)
            swipe_res["cuenta"] = handle
            return swipe_res
    except Exception as e:
        return {"error": str(e)}


# =====================================================================
# 2. HERRAMIENTAS DE ESTRATEGIA, CONTENIDO Y EVALUACIÓN (13 SKILLS)
# =====================================================================

@mcp.tool()
def ig_hook_score(hook: str) -> Dict[str, Any]:
    """
    Evalúa la primera frase (gancho) de un Reel sobre 100 puntos y clasifica si coincide con las 26 fórmulas virales.
    Verifica 5 pruebas empíricas: duración (<3s), datos concretos, conflicto/apuesta, carga frontal y audiencia.
    Detecta dealbreakers: saludos, ruegos de no scrollear o hashtags iniciales.
    """
    return evaluate_hook(hook)


@mcp.tool()
def ig_beats_sheet(script_text: str, target_seconds: float = 30.0, wpm: int = 165) -> Dict[str, Any]:
    """
    Convierte el guion de un Reel en un Beat Sheet temporizado antes de grabar.
    Calcula marcas de tiempo según ritmo de habla (WPM), propone texto en pantalla (<6 palabras)
    y alerta si el gancho pasa de 3s, si un beat dura más de 4s o si hay bucle de retención.
    """
    return analyze_script(script_text, target_seconds=target_seconds, wpm=wpm)


@mcp.tool()
def ig_caption_lint(caption: str, target_keywords: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Linter de textos de publicación y previsualizador del corte de 125 caracteres en el feed.
    Verifica el tope oficial de 5 hashtags (Meta dic 2025), presencia de enlaces no clicables,
    una única llamada a la acción clara y palabras clave SEO buscables.
    """
    return lint_caption(caption, target_keywords=target_keywords)


@mcp.tool()
def ig_humanize(text: str) -> Dict[str, Any]:
    """
    Elimina huellas mecánicas de IA en un borrador ejecutando 3 pasadas:
    1. Invisibles: suprime caracteres de control y formato unicode (zero-width, BOM, tag chars).
    2. Tipografía: convierte guiones largos (—) a coma, en-dash a guion y comillas curvas a rectas.
    3. Léxico: reemplaza frases hechas y clichés de IA en español e inglés por lenguaje natural.
    Alerta sobre estructuras mecánicas que requieren decisión del autor.
    """
    return clean_text(text)


@mcp.tool()
def ig_detect_ai(text: str) -> Dict[str, Any]:
    """
    Panel de 5 pruebas heurísticas locales para medir cómo de generado por máquina suena un texto (0-100):
    mide burstiness (variación de longitud de frases), especificidad (cifras/nombres), densidad de clichés,
    huella tipográfica y voz/pronombres.
    """
    return detect_text(text)


@mcp.tool()
def ig_swipe_analyze(reels_data: List[Dict[str, Any]], account_median: Optional[float] = None) -> Dict[str, Any]:
    """
    Analiza un conjunto de reels tabulados o recopilados:
    Calcula la mediana base de visualizaciones, el factor outlier (views / mediana) de cada uno,
    clasifica la fórmula de gancho empleada e identifica qué separa al tercio superior del inferior.
    """
    return analyze_reels_swipe(reels_data, account_median=account_median)


@mcp.tool()
def ig_profile_score(
    handle: str,
    name_field: str,
    bio: str,
    link: Optional[str] = None,
    highlights: Optional[List[str]] = None,
    pinned_count: int = 0
) -> Dict[str, Any]:
    """
    Puntúa un perfil de Instagram sobre 100 puntos según la rúbrica de 12 partes.
    Ordena los fallos en orden de corrección prioritaria (fix-first) y propone una versión optimizada
    del campo Nombre (30 caracteres indexables) y Biografía (150 caracteres).
    """
    prof = {
        "handle": handle,
        "name": name_field,
        "bio": bio,
        "link": link or "",
        "highlights": highlights or [],
        "pinned_count": pinned_count
    }
    return audit_profile_data(prof)


@mcp.tool()
def ig_carousel_planner(topic: str, points: Optional[List[str]] = None, cta: Optional[str] = None) -> Dict[str, Any]:
    """
    Diseña la estructura lámina a lámina de un carrusel de 1080x1350 px (4:5) de 6 a 10 diapositivas:
    portada de máximo 6 palabras, desarrollo de una idea por lámina, diapositiva de resumen guardable y CTA final.
    """
    return plan_carousel(topic, points=points or [], cta=cta or "")


@mcp.tool()
def ig_story_sequence(context: str, goal: str) -> Dict[str, Any]:
    """
    Planifica la secuencia diaria de 3 a 5 historias para Instagram:
    detalla qué se ve, qué se dice, qué sticker interactivo colocar (encuesta, preguntas, slider)
    y cómo encauzar las respuestas hacia mensajes privados (DM).
    """
    return plan_story_sequence(context, goal)


@mcp.tool()
def ig_dm_sequence(trigger_action: str, offer_name: str) -> Dict[str, Any]:
    """
    Genera una secuencia ética de 4 mensajes privados para Instagram:
    entrega de palabra clave sin fricción, apertura de conversación cualificada, propuesta de valor
    y exactamente 2 mensajes de seguimiento espaciados (a los 4 y 10 días).
    """
    return plan_dm_sequence(trigger_action, offer_name)


@mcp.tool()
def ig_comment_generator(target_post: str, account_handle: str) -> Dict[str, Any]:
    """
    Genera comentarios de alto valor para interactuar con otras cuentas del sector en los 20 min diarios.
    Aplica marcos con opinión real (el complemento, el contraejemplo respetuoso o el dato concreto),
    evitando saludos genéricos o emojis vacíos.
    """
    return generate_comments(target_post, account_handle)


@mcp.tool()
def ig_reply_triage(comments: List[str]) -> Dict[str, Any]:
    """
    Clasifica los comentarios recibidos en una publicación en 6 categorías de prioridad:
    KEYWORD_LEAD (entrega de recurso), QUESTION (preguntas clave / ideas para reels), SUBSTANCE (aporte de valor),
    SUPPORT (agradecimiento) y NOISE (spam). Redacta respuestas humanas directas.
    """
    return triage_replies(comments)


@mcp.tool()
def ig_repurpose_content(source_text: str) -> Dict[str, Any]:
    """
    Reutiliza un contenido largo (artículo, transcripción de vídeo, boletín o notas):
    extrae el núcleo y genera el esquema de 1 Reel potente, 1 Carrusel estructurado y 3 Historias diarias.
    """
    return repurpose_content(source_text)


@mcp.tool()
def ig_plan_week(offer: str, target_audience: str, core_topics: Optional[List[str]] = None, weekly_event: Optional[str] = None) -> Dict[str, Any]:
    """
    Genera el calendario semanal de 5 publicaciones equilibradas para Instagram:
    combina ganchos, enseñanza, carruseles, prueba y oferta, más el bloque de 20 min diarios de interacción.
    """
    return plan_week(offer, target_audience, core_topics=core_topics or [], weekly_event=weekly_event or "")


@mcp.tool()
def ig_audit_metrics(
    views: int,
    reach: int,
    non_follower_pct: float,
    hold_3s_pct: float,
    watch_time_sec: float,
    sends: int,
    follows: int
) -> Dict[str, Any]:
    """
    Diagnostica las métricas estadísticas de un Reel o publicación:
    separa con rigor si un fallo se debe al Gancho (retención a los 3s < 50%), al Contenido (pocos compartidos)
    o al Perfil (mucho alcance pero nadie sigue la cuenta).
    """
    return audit_post_metrics(
        views=views,
        reach=reach,
        non_follower_pct=non_follower_pct,
        hold_3s_pct=hold_3s_pct,
        watch_time_sec=watch_time_sec,
        sends=sends,
        follows=follows
    )


# =====================================================================
# 3. HERRAMIENTAS DE INGENIERÍA INVERSA Y EXTRACCIÓN AVANZADA (REA MCP)
# =====================================================================

@mcp.tool()
def instagram_rea_analyze_bundle(
    target_id: Optional[str] = None,
    cdp_endpoint: str = "http://127.0.0.1:9222",
    bundle_directory: Optional[str] = None
) -> Dict[str, Any]:
    """
    Desofusca bundles JavaScript de Instagram Web mediante REA MCP (analyze_web_bundle / analyze_javascript_application).
    Extrae los identificadores doc_id vigentes de consultas Relay/GraphQL (PolarisProfilePostsQuery, PolarisUserReelsTabQuery, etc.)
    y mapea rutas internas para realizar consultas limpias en formato JSON sin dependencia de clases CSS del DOM.
    """
    return rea_analyze_instagram_bundle(
        target_id=target_id,
        cdp_endpoint=cdp_endpoint,
        bundle_directory=bundle_directory
    )


@mcp.tool()
def instagram_rea_inspect_listeners(
    target_id: Optional[str] = None,
    selector: str = "body",
    cdp_endpoint: str = "http://127.0.0.1:9222"
) -> Dict[str, Any]:
    """
    Radiografía forense de telemetría y detectores de comportamiento de Meta mediante REA MCP (inspect_web_event_listeners).
    Inspecciona event listeners (scroll, mousemove, blur, resize) registrados en el DOM activo,
    calcula la puntuación de riesgo anti-bot y prescribe directivas de interacción sigilosa para Obscura.
    """
    return rea_inspect_meta_telemetry(
        target_id=target_id,
        selector=selector,
        cdp_endpoint=cdp_endpoint
    )


@mcp.tool()
def instagram_rea_audit_creative(
    file_path: str,
    asset_type: str = "carousel_slide"
) -> Dict[str, Any]:
    """
    Pre-vuelo y certificación binaria/estructural de creatividades para Instagram (Carruseles 4:5 y Reels 9:16).
    Verifica matemáticamente dimensiones exactas (1080x1350 px en carruseles o 1080x1920 px en Reels), aspect ratio exacto,
    límites de compresión en bytes y formato de contenedor (JPEG/PNG/MP4), evitando degradación por el algoritmo de Meta.
    """
    return rea_audit_creative_asset(
        file_path=file_path,
        asset_type=asset_type
    )


@mcp.tool()
def instagram_rea_inspect_apk(
    apk_path: Optional[str] = None
) -> Dict[str, Any]:
    """
    Inspección estática forense de la App Oficial de Instagram Android mediante REA MCP (inspect_android_package / search_android_classes).
    Extrae endpoints REST privados (/api/v1/users/{id}/info/, /api/v1/clips/user/) y cabeceras oficiales Dalvik/X-IG-App-ID
    para consultas directas sin muros de login ni checkpoints web.
    """
    return rea_inspect_instagram_apk(apk_path=apk_path)


if __name__ == "__main__":
    mcp.run()

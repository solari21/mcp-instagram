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

try:
    from mcp.server.mcpserver import MCPServer as FastMCP
except (ImportError, ModuleNotFoundError):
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
    audit_post_metrics,
    init_video_studio,
    check_video_toolchain,
    generate_voiceover_edge_tts,
    transcribe_audio_whisper,
    analyze_style_references,
    build_reel_project,
    render_reel_project,
    download_reference_video,
    list_edge_tts_voices,
    preview_edge_tts_voice,
    mix_audio_with_ducking,
    generate_cover_image,
    manage_radar,
    get_motion_presets,
    render_carousel_pngs,
    list_accounts,
    create_account,
    set_active_account,
    get_active_account,
    get_account_paths,
    update_account_voice,
    delete_account,
    record_profile_snapshot,
    get_analytics_summary,
    export_analytics_csv,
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


# =====================================================================
# 4. INTEGRACIÓN TRANSVERSAL ELEVENLABS (VOZ, SFX, MÚSICA Y HYPIT 9:16)
# =====================================================================

def _load_elevenlabs_bridge():
    import os as _os
    import sys as _sys
    from pathlib import Path as _Path
    _el_dir = _Path(_os.environ.get("ELEVENLABS_BRIDGE_DIR", "")) if _os.environ.get("ELEVENLABS_BRIDGE_DIR") else (
        _Path(_os.environ.get("USERPROFILE", _os.path.expanduser("~"))) / "Antigravity Projects" / "MCP ElevenLabs"
    )
    if _el_dir.exists() and str(_el_dir) not in _sys.path:
        _sys.path.insert(0, str(_el_dir))
    try:
        import elevenlabs_bridge as _bridge
        return _bridge
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "El módulo opcional 'elevenlabs_bridge' no está disponible en este entorno standalone. "
            "Configura ELEVENLABS_BRIDGE_DIR o instala el proyecto complementario MCP ElevenLabs."
        ) from exc


@mcp.tool()
def instagram_prepare_elevenlabs_audio(
    script_text: str,
    script_name: str = "reel_script.json",
    max_chunk_chars: int = 1200,
    language_hint: str = "es-ES",
) -> Dict[str, Any]:
    """
    Limpia el guion de un Reel/Short, estima créditos/duración para ElevenLabs
    y guarda el JSON segmentado en `MCP Instagram/elevenlabs_io/inbox/`.
    Gratuita (no consume créditos de ElevenLabs).
    """
    try:
        bridge = _load_elevenlabs_bridge()
        return bridge.clean_text_for_tts(
            text=script_text,
            max_chunk_chars=max_chunk_chars,
            language_hint=language_hint,
            save_to_project="instagram",
            script_name=script_name,
        )
    except RuntimeError as exc:
        return {"error": str(exc), "standalone": True}


@mcp.tool()
def instagram_stage_audio_for_elevenlabs(
    source_path: str,
    target_name: str = "",
) -> Dict[str, Any]:
    """
    Crea un hardlink NTFS (0 bytes extra) o copia segura de un Reel/audio dentro
    de `ELEVENLABS_MCP_BASE_PATH` (`output/_bridge/instagram/`) para usarlo con
    `speech_to_text`, `isolate_audio`, `speech_to_speech` o `video_to_music`.
    """
    try:
        bridge = _load_elevenlabs_bridge()
        return bridge.stage_file_for_elevenlabs(
            project="instagram",
            source_path=source_path,
            target_name=target_name,
        )
    except RuntimeError as exc:
        return {"error": str(exc), "standalone": True}


@mcp.tool()
def instagram_list_elevenlabs_assets(folder: str = "both") -> Dict[str, Any]:
    """
    Lista los guiones/audios de `MCP Instagram/elevenlabs_io/{inbox,outbox}`
    (locuciones es-ES, SFX y música listos para montar en Hypit 9:16).
    """
    try:
        bridge = _load_elevenlabs_bridge()
        return bridge.scan_project_audio(project="instagram", folder=folder)
    except RuntimeError as exc:
        return {"error": str(exc), "standalone": True}


# =====================================================================
# 5. MOTOR DE VÍDEO LOCAL GRATUITO (HYPERFRAMES + FFMPEG + WHISPER + EDGE TTS)
# =====================================================================

@mcp.tool()
def ig_video_doctor() -> Dict[str, Any]:
    """
    Verifica la disponibilidad y versiones reales de las 4 herramientas gratuitas
    del motor de vídeo local: HyperFrames, FFmpeg/FFprobe, Whisper (faster-whisper) y Edge TTS,
    además de las rutas de `video_studio/`.
    """
    return check_video_toolchain()


@mcp.tool()
def ig_video_init_studio(base_dir: Optional[str] = None) -> Dict[str, Any]:
    """
    Inicializa la estructura de carpetas del estudio de Reels (Paso 1):
    `raw_videos/`, `style_reference/`, `exports/` y `projects/`.
    """
    return init_video_studio(base_dir=base_dir)


@mcp.tool()
def ig_video_analyze_style(reference_dir: Optional[str] = None, write_rules: bool = True) -> Dict[str, Any]:
    """
    Analiza los reels virales en `video_studio/style_reference/` (Paso 3) con FFmpeg/FFprobe:
    mide ritmo de cortes, duración media por plano, volumen LUFS y paleta dominante,
    y genera `style_profile.json` + `style_guide.md` como regla reutilizable.
    """
    return analyze_style_references(reference_dir=reference_dir, write_rules=write_rules)


@mcp.tool()
def ig_video_generate_voiceover(
    text: str,
    output_path: Optional[str] = None,
    voice: str = "es-ES-AlvaroNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> Dict[str, Any]:
    """
    Genera voz en off neuronal gratuita en MP3 usando Edge TTS (sin consumo de créditos).
    Voces recomendadas ES-ES: `es-ES-AlvaroNeural` (masculina) o `es-ES-ElviraNeural` (femenina).
    """
    return generate_voiceover_edge_tts(
        text=text,
        output_path=output_path,
        voice=voice,
        rate=rate,
        pitch=pitch,
    )


@mcp.tool()
def ig_video_transcribe(
    audio_path: str,
    model_size: str = "base",
    language: str = "es",
    output_json: Optional[str] = None,
    output_srt: Optional[str] = None,
    initial_prompt: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Transcribe un audio o vídeo con Whisper (`faster-whisper`) generando timestamps por palabra
    para subtítulos animados, con exportación opcional a `.json` y `.srt` y pista `initial_prompt`.
    """
    return transcribe_audio_whisper(
        audio_path=audio_path,
        model_size=model_size,
        language=language,
        output_json=output_json,
        output_srt=output_srt,
        initial_prompt=initial_prompt,
    )


@mcp.tool()
def ig_video_build_reel(
    title: str,
    script_text: str = "",
    audio_path: Optional[str] = None,
    hook_text: Optional[str] = None,
    badge: str = "REEL IA",
    cta_text: str = "Guárdalo y compártelo",
    voice: str = "es-ES-AlvaroNeural",
    whisper_model: str = "base",
    language: str = "es",
    project_slug: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Flujo de 1 solo prompt (Paso 4): genera un proyecto HyperFrames 9:16 completo
    (HTML/CSS/GSAP + audio Edge TTS o audio propio/grabado + subtítulos Whisper + hoja de estilo)
    listo para vista previa (`hyperframes preview`) o render MP4.
    """
    return build_reel_project(
        title=title,
        script_text=script_text,
        audio_path=audio_path,
        hook_text=hook_text,
        badge=badge,
        cta_text=cta_text,
        voice=voice,
        whisper_model=whisper_model,
        language=language,
        project_slug=project_slug,
    )


@mcp.tool()
def ig_video_render_reel(
    project_dir: str,
    output_mp4: Optional[str] = None,
    fps: int = 30,
    quality: str = "standard",
    run_lint: bool = True,
) -> Dict[str, Any]:
    """
    Ejecuta `hyperframes lint` + `hyperframes render` para exportar el proyecto a MP4 1080x1920
    en `video_studio/exports/`, garantiza pista de audio (mux FFmpeg si hace falta) y audita
    el archivo final 9:16 con `rea_audit_creative_asset`.
    """
    return render_reel_project(
        project_dir=project_dir,
        output_mp4=output_mp4,
        fps=fps,
        quality=quality,
        run_lint=run_lint,
    )


# =====================================================================
# 6. EXTENSIONES OPEN-SOURCE DEL ESTUDIO (yt-dlp, voces, ducking, portadas, radar, presets)
# =====================================================================

@mcp.tool()
def ig_video_download_reference(
    url: str,
    output_dir: Optional[str] = None,
    max_height: int = 1080,
    use_session_cookies: bool = True,
) -> Dict[str, Any]:
    """
    Descarga un vídeo público de referencia (Reel/Short/YouTube) con `yt-dlp` (Unlicense)
    en `video_studio/style_reference/` para analizar su ritmo y estilo o transcribirlo.
    Si `use_session_cookies=True` y existe `instagram_storage_state.json`, convierte las cookies
    temporalmente a formato Netscape y las borra en `finally` al terminar.
    """
    return download_reference_video(
        url=url,
        output_dir=output_dir,
        max_height=max_height,
        use_session_cookies=use_session_cookies,
    )


@mcp.tool()
def ig_video_list_voices(
    language: str = "es",
    limit: int = 50,
) -> Dict[str, Any]:
    """
    Lista las voces neuronales gratuitas disponibles en `edge-tts` filtradas por idioma/locale
    (por ejemplo `es`, `es-ES`, `en` o `all`) junto con las recomendadas para Reels.
    """
    return list_edge_tts_voices(language=language, limit=limit)


@mcp.tool()
def ig_video_preview_voice(
    voice: str = "es-ES-AlvaroNeural",
    text: Optional[str] = None,
    output_path: Optional[str] = None,
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> Dict[str, Any]:
    """
    Genera una muestra corta en MP3 usando `edge-tts` para previsualizar una voz antes de producir un Reel.
    """
    return preview_edge_tts_voice(
        voice=voice,
        text=text,
        output_path=output_path,
        rate=rate,
        pitch=pitch,
    )


@mcp.tool()
def ig_video_mix_audio(
    voice_path: str,
    music_path: str,
    output_path: Optional[str] = None,
    music_volume: float = 0.16,
    ducking: bool = True,
    target_lufs: float = -14.0,
    fade_out_seconds: float = 1.5,
) -> Dict[str, Any]:
    """
    Mezcla voz + música de fondo con FFmpeg aplicando auto-ducking (`sidechaincompress`)
    y normalización de volumen integrada (`loudnorm` a -14 LUFS por defecto).
    """
    return mix_audio_with_ducking(
        voice_path=voice_path,
        music_path=music_path,
        output_path=output_path,
        music_volume=music_volume,
        ducking=ducking,
        target_lufs=target_lufs,
        fade_out_seconds=fade_out_seconds,
    )


@mcp.tool()
def ig_cover_generate(
    title: str,
    subtitle: str = "",
    format_type: str = "reel",
    accent_color: str = "#22D3EE",
    bg_style: str = "dark_grid",
    badge: str = "",
    footer: str = "",
    output_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Genera una portada PNG con zonas seguras para Instagram (`reel` 1080x1920,
    `carousel` 1080x1350 o `square` 1080x1080) lista para certificar con `instagram_rea_audit_creative`.
    """
    return generate_cover_image(
        title=title,
        subtitle=subtitle,
        format_type=format_type,
        accent_color=accent_color,
        bg_style=bg_style,
        badge=badge,
        footer=footer,
        output_path=output_path,
    )


@mcp.tool()
def ig_radar_manage(
    action: str = "list",
    handle: Optional[str] = None,
    category: str = "general",
    notes: str = "",
    limit: int = 12,
) -> Dict[str, Any]:
    """
    Gestiona el radar local persistente de referentes (`data/radar.json`).
    Acciones: `list`, `add`, `remove` y `scan` (escaneo en vivo con Obscura + outliers).
    """
    return manage_radar(
        action=action,
        handle=handle,
        category=category,
        notes=notes,
        limit=limit,
    )


@mcp.tool()
def ig_motion_presets(
    category: str = "all",
    query: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Devuelve presets propios de producción (HyperFrames/FFmpeg/Pillow) y el mapa
    de repositorios open-source MIT/Apache-2.0/Unlicense compatibles con el ecosistema.
    """
    return get_motion_presets(category=category, query=query)


# =====================================================================
# 7. FASE 2A: CARRUSELES 4:5 PNG, MULTI-CUENTA Y ANALÍTICAS HISTÓRICAS
# =====================================================================

@mcp.tool()
def ig_carousel_render_png(
    slides: List[Dict[str, Any]],
    theme: str = "dark_editorial",
    accent_color: str = "#22D3EE",
    handle: str = "",
    output_dir: Optional[str] = None,
    certify_rea: bool = True,
) -> Dict[str, Any]:
    """
    Renderiza un carrusel multi-lámina HTML/CSS a imágenes PNG 1080x1350 (4:5)
    usando Playwright headless y certifica cada lámina con REA (`asset_type='carousel'`).
    """
    return render_carousel_pngs(
        slides=slides,
        theme=theme,
        accent_color=accent_color,
        handle=handle,
        output_dir=output_dir,
        certify_rea=certify_rea,
    )


@mcp.tool()
def ig_account_manage(
    action: str = "list",
    slug: Optional[str] = None,
    display_name: str = "",
    handle: str = "",
    voice_notes: str = "",
    voice_content: Optional[str] = None,
    set_active: bool = False,
) -> Dict[str, Any]:
    """
    Gestiona perfiles multi-cuenta aislados (`voice.md`, `style_guide.md`, `radar.json`,
    `storage_state.json`, `analytics.db`). Acciones: `list`, `active`, `create`,
    `activate`, `paths`, `update_voice`, `delete`.
    """
    act = (action or "list").strip().lower()
    if act == "list":
        return list_accounts()
    if act == "active":
        return get_active_account()
    if act == "create":
        return create_account(
            slug=slug or "",
            display_name=display_name,
            handle=handle,
            voice_notes=voice_notes,
            set_active=set_active,
        )
    if act == "activate":
        return set_active_account(slug=slug or "")
    if act == "paths":
        try:
            return {"ok": True, "paths": get_account_paths(slug=slug)}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
    if act == "update_voice":
        return update_account_voice(slug=slug or "", content=voice_content or "")
    if act == "delete":
        return delete_account(slug=slug or "")
    return {"ok": False, "error": f"Acción no reconocida: {action}. Usa list, active, create, activate, paths, update_voice o delete."}


@mcp.tool()
def ig_analytics_summary(
    handle: Optional[str] = None,
    limit: int = 50,
) -> Dict[str, Any]:
    """
    Consulta el histórico SQLite de snapshots de perfil, métricas de reels y top outliers
    de la cuenta activa (o filtrado por `@handle`).
    """
    try:
        db_path = get_account_paths().get("analytics_db")
    except Exception:
        db_path = None
    return get_analytics_summary(handle=handle, limit=limit, db_path=db_path)


@mcp.tool()
def ig_analytics_record_snapshot(
    handle: str,
    followers: int = 0,
    following: int = 0,
    posts_count: int = 0,
    audit_score: Optional[float] = None,
    median_views: Optional[float] = None,
    outliers_count: int = 0,
    notes: str = "",
) -> Dict[str, Any]:
    """
    Registra un snapshot histórico de perfil en la base SQLite de la cuenta activa.
    """
    try:
        db_path = get_account_paths().get("analytics_db")
    except Exception:
        db_path = None
    return record_profile_snapshot(
        handle=handle,
        followers=followers,
        following=following,
        posts_count=posts_count,
        audit_score=audit_score,
        median_views=median_views,
        outliers_count=outliers_count,
        notes=notes,
        db_path=db_path,
    )


@mcp.tool()
def ig_analytics_export_csv(
    table: str = "all",
    handle: Optional[str] = None,
    output_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Exporta el histórico de analíticas SQLite a CSV UTF-8-SIG (protegido contra
    inyección de fórmulas Excel). `table`: `snapshots`, `reels` o `all`.
    """
    try:
        db_path = get_account_paths().get("analytics_db")
    except Exception:
        db_path = None
    return export_analytics_csv(
        table=table,
        handle=handle,
        output_path=output_path,
        db_path=db_path,
    )


def main() -> None:
    """Punto de entrada CLI para el servidor FastMCP de Instagram."""
    mcp.run()


if __name__ == "__main__":
    main()

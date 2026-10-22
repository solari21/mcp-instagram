# MCP Instagram & Suite Estratégica (Antigravity)

Servidor FastMCP nativo para Instagram en el ecosistema Antigravity. Combina la navegación y extracción web ultraligera y sigilosa con **Obscura Stealth** (~25 MB RAM, JA3/JA4 TLS impersonation, anti-bot evasion y persistencia de cookies), el motor algorítmico adaptado de las **13 skills canónicas** de Instagram (ganchos, beat sheet, feed linter, humanizador anti-IA, rúbrica de 100 puntos y planificación estratégica) y el motor de ingeniería inversa forense **REA MCP (`rea-agents@6.7.0`)** para extracción estructurada directa por GraphQL, API móvil oficial Android y certificación pre-vuelo de assets.

---

## 🚀 Capacidades y Herramientas (25 Tools FastMCP)

### 1. Extracción y Navegación Sigilosa en Vivo (Obscura Stealth Engine)
- `instagram_check_session`: Comprueba si la sesión activa de Instagram está autenticada y examina cookies guardadas.
- `instagram_login`: Inicio de sesión desatendido mediante formulario web y persistencia atómica en `instagram_storage_state.json`.
- `instagram_get_profile`: Extrae datos reales de cualquier cuenta pública (handle, nombre, biografía, seguidores, seguidos, posts, foto, enlaces y destacadas) mediante arquitectura dual (JSON estructurado de Meta + fallback DOM).
- `instagram_get_reels`: Extrae los reels recientes con sus visualizaciones (plays), enlaces, likes y descripciones.
- `instagram_audit_live`: Realiza una auditoría en vivo del perfil extrayendo sus datos con Obscura y evaluándolos con la rúbrica oficial de 100 puntos en orden *fix-first*.
- `instagram_viral_live`: Analiza en vivo los reels de una cuenta o competidor, calcula la mediana real, el factor outlier ($views / mediana$) y clasifica las fórmulas de gancho dominantes.

### 2. Suite Estratégica y Creación de Contenido (Las 13 Skills)
- `ig_hook_score`: Puntuación de 0 a 100 del gancho de un Reel según 5 pruebas empíricas (duración <3s, datos concretos, conflicto, carga frontal, audiencia) y clasificación contra 26 fórmulas virales.
- `ig_beats_sheet`: Desglose temporizado del guion de un Reel según ritmo de habla (WPM), sugerencia de textos en pantalla (<6 palabras) y alertas de retención (>4s por beat, ganchos largos, detección de bucles).
- `ig_caption_lint`: Linter del texto de publicación con previsualización en caja del feed de 125 caracteres, comprobación del tope oficial de 5 hashtags (Meta dic 2025), enlaces no clicables y llamadas a la acción únicas.
- `ig_humanize`: Eliminación de huellas mecánicas de IA en 3 pasadas (caracteres invisibles unicode, tipografía recta, y léxico de clichés en español e inglés).
- `ig_detect_ai`: Panel de 5 pruebas heurísticas (burstiness, especificidad, densidad de clichés, huella tipográfica y voz) con puntuación humana 0-100.
- `ig_swipe_analyze`: Compilador de Swipe File por múltiplo outlier sobre la mediana de la cuenta.
- `ig_profile_score`: Evaluación manual de perfil contra la rúbrica de 12 partes y 100 puntos.
- `ig_carousel_planner`: Planificador lámina a lámina de carruseles 1080x1350 px (4:5) de 6 a 10 diapositivas.
- `ig_story_sequence`: Secuencia diaria de 3 a 5 historias con stickers interactivos y embudo a mensaje privado (DM).
- `ig_dm_sequence`: Secuencia ética de 4 mensajes privados (entrega de palabra clave, apertura, propuesta y 2 seguimientos).
- `ig_comment_generator`: 9 marcos de comentarios con opinión real para los 20 min de interacción diaria.
- `ig_reply_triage`: Clasificación y redacción priorizada de respuestas a comentarios (Keyword, Lead, Pregunta, Aporte, Apoyo, Ruido).
- `ig_repurpose_content`: Reutilización de textos largos en 1 Reel, 1 Carrusel y 3 Historias.
- `ig_plan_week`: Calendario semanal equilibrado de 5 publicaciones y plan de interacción.
- `ig_audit_metrics`: Diagnóstico forense de métricas estadísticas (separa problemas de gancho, de contenido y de perfil).

### 3. Ingeniería Inversa y Extracción Avanzada (Sinergias REA MCP v6.7.0)
- `instagram_rea_analyze_bundle`: Desofusca estáticamente bundles JS de Instagram Web mediante REA (`analyze_web_bundle` / `analyze_javascript_application`), extrayendo los `doc_id` vigentes de Relay/GraphQL (`PolarisProfilePostsQuery`, `PolarisUserReelsTabQuery`, etc.) para consultas JSON directas y limpias sin dependencia de clases CSS del DOM.
- `instagram_rea_inspect_listeners`: Radiografía forense de telemetría y detectores de comportamiento de Meta (`inspect_web_event_listeners`). Inspecciona escuchadores activos en el DOM (scroll, mousemove, blur, resize), calcula la puntuación de riesgo anti-bot y prescribe directivas de evasión para Obscura.
- `instagram_rea_audit_creative`: Pre-vuelo y certificación binaria/estructural de creatividades (Carruseles 4:5 de 1080x1350 px y Reels 9:16 de 1080x1920 px) mediante `inspect_artifact` e inspección de cabeceras de medios (PNG/JPEG/WebP/MP4), evitando degradación por el algoritmo de compresión de Meta.
- `instagram_rea_inspect_apk`: Inspección forense de la App Android oficial (`inspect_android_package` / `search_android_classes`), accediendo al catálogo de endpoints privados (`/api/v1/users/{id}/info/`, `/api/v1/clips/user/`) y cabeceras de firma Dalvik (`X-IG-App-ID: 1217981644879628`) para bypass total de muros de login web.

---

## 🛠️ Instalación y Registro MCP

Registrado en `%USERPROFILE%\.gemini\config\mcp_config.json`:

```json
{
  "mcpServers": {
    "instagram": {
      "command": "python",
      "args": [
        "C:\\Users\\solari21.SOLARI21PC\\Antigravity Projects\\MCP Instagram\\instagram_server.py"
      ],
      "env": {
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

---

## 🔒 Credenciales y Sesión Segura

- Las credenciales residen en `credentials.json` (ignorado por Git).
- La sesión autenticada se almacena en `instagram_storage_state.json`.
- Si Instagram solicita verificación de dos factores (2FA), SMS o verificación de seguridad, ejecuta `launch_instagram_login.bat` para autenticarte en una ventana visible una única vez. Obscura reutilizará dicha sesión de forma persistente.

---

## 📖 Guía de Uso Operativa

Consulta la guía detallada con ejemplos prácticos, tablas de comandos y flujos semanales para tu cuenta en:
👉 [**GUIA_USO.md**](file:///c:/Users/solari21.SOLARI21PC/Antigravity%20Projects/MCP%20Instagram/GUIA_USO.md)

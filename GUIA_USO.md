# Guía Operativa de Uso: Servidor FastMCP Instagram (35 Tools)

Esta guía recopila el catálogo completo de las **35 herramientas FastMCP** integradas en [`instagram_server.py`](./instagram_server.py), las **skills globales** vinculadas (`instagram-automation`, `hypit-video-cloning` y `elevenlabs-automation`), la sinergia con **`MCP ElevenLabs`** y **ejemplos prácticos** listos para usar.

---

## Arquitectura General

```mermaid
flowchart TD
    User["Usuario / Agente Antigravity"] --> Server["Servidor FastMCP 'instagram' (35 Tools)"]

    subgraph B1["Bloque 1: Extracción en Vivo (6 Tools)"]
        Obscura["obscura_instagram.py<br/>Obscura Stealth (JA3/JA4)"]
    end

    subgraph B2["Bloque 2: 13 Skills Estratégicas (15 Tools)"]
        Engine["hook_scorer · beat_sheet · caption_linter<br/>humanizer · ai_detector · profile_auditor<br/>swipe_analyzer · strategy_planner"]
    end

    subgraph B3["Bloque 3: Ingeniería Inversa & Certificación (4 Tools)"]
        REA["rea_instagram_engine.py<br/>GraphQL · Telemetría · APK · Audit 4:5/9:16"]
    end

    subgraph B4["Bloque 4: Puente ElevenLabs (3 Tools)"]
        EL["elevenlabs_io/{inbox,outbox}<br/>Voz clonada · SFX · Música · Diarización"]
    end

    subgraph B5["Bloque 5: Motor de Vídeo Local 0€ (7 Tools)"]
        Vid["engine/video_engine.py<br/>HyperFrames · FFmpeg · Whisper · Edge TTS"]
    end

    Server --> B1
    Server --> B2
    Server --> B3
    Server --> B4
    Server --> B5
    B4 -- "audio_path (voz premium)" --> B5
    B5 -- "asset_type='reel_video' (9:16)" --> B3
```

---

## Seguridad y Gestión de Sesión

- Credenciales en [`credentials.json`](./credentials.json) (ignorado por Git).
- Sesión persistente en `instagram_storage_state.json`.
- Si Instagram solicita 2FA/checkpoint, ejecutar [`launch_instagram_login.bat`](./launch_instagram_login.bat) una sola vez.
- Ningún secreto ni ruta de usuario hardcodeada debe almacenarse en documentación o `meta.json`.

---

## Resumen de Todas las Skills y Funcionalidades (35 Tools)

### Skills Globales Vinculadas
- **`instagram-automation`**: flujo completo de auditoría, ganchos, guiones, humanización y certificación con Obscura + REA.
- **`hypit-video-cloning`**: clonado y generación por lotes de Reels/Shorts con SVML anclado a palabras y FFmpeg.
- **`elevenlabs-automation`**: puente transversal de audio IA premium (clonación, SFX, música, diarización) y capa gratuita local (`elevenlabs_local_tts`, `elevenlabs_local_stt`).

### Bloque 1 · Extracción y Navegación en Vivo (Obscura Stealth — 6 tools)

| # | Herramienta FastMCP | Qué hace |
| :---: | :--- | :--- |
| 01 | `instagram_check_session` | Comprueba si la sesión activa de Instagram sigue autenticada. |
| 02 | `instagram_login` | Inicia sesión desatendida y persiste `instagram_storage_state.json`. |
| 03 | `instagram_get_profile` | Extrae perfil público (handle, nombre, bio, seguidores, seguidos, posts, enlaces). |
| 04 | `instagram_get_reels` | Extrae los últimos reels con visualizaciones (plays), enlaces y descripciones. |
| 05 | `instagram_audit_live` | Audita un perfil en vivo contra la rúbrica de 100 puntos en orden *fix-first*. |
| 06 | `instagram_viral_live` | Calcula la mediana real de reels y detecta *outliers* (ej. > 2.5x) y sus fórmulas de gancho. |

### Bloque 2 · Suite Estratégica de Contenido (Las 13 Skills — 15 tools)

| # | Herramienta FastMCP | Qué hace |
| :---: | :--- | :--- |
| 07 | `ig_hook_score` | Puntúa el gancho de un Reel (0–100) contra 26 fórmulas virales y 5 pruebas empíricas. |
| 08 | `ig_beats_sheet` | Convierte un guion en Beat Sheet temporizado a WPM con textos en pantalla (<6 palabras) y alertas de retención. |
| 09 | `ig_caption_lint` | Previsualiza el corte de 125 caracteres del feed y valida el tope de 5 hashtags (Meta dic 2025). |
| 10 | `ig_humanize` | Limpia huellas de IA en 3 pasadas (unicode invisible, tipografía recta y clichés ES/EN). |
| 11 | `ig_detect_ai` | Panel de 5 pruebas heurísticas (burstiness, concreción, clichés, huella y voz, 0–100). |
| 12 | `ig_swipe_analyze` | Calcula la mediana y el múltiplo *outlier* sobre una lista de reels recopilados. |
| 13 | `ig_profile_score` | Evalúa manualmente un perfil (12 ítems / 100 pts) y propone Nombre SEO y Biografía. |
| 14 | `ig_carousel_planner` | Diseña carruseles 1080×1350 (4:5) de 6–10 láminas con portada, resumen guardable y CTA. |
| 15 | `ig_story_sequence` | Secuencia diaria de 3–5 historias con stickers interactivos y embudo hacia DM. |
| 16 | `ig_dm_sequence` | Secuencia ética de 4 mensajes privados (entrega, apertura y 2 seguimientos espaciados). |
| 17 | `ig_comment_generator` | 9 marcos de comentarios con opinión real y datos concretos (sin frases vacías). |
| 18 | `ig_reply_triage` | Clasifica comentarios en 6 categorías (`KEYWORD_LEAD`, `QUESTION`, `SUBSTANCE`, `SUPPORT`, `NOISE`). |
| 19 | `ig_repurpose_content` | Transforma un texto largo en 1 Reel, 1 Carrusel y 3 Historias estructuradas. |
| 20 | `ig_plan_week` | Calendario semanal equilibrado de 5 publicaciones + bloque diario de 20 min de interacción. |
| 21 | `ig_audit_metrics` | Diagnostica métricas separando fallos de gancho (<50% retención 3s), contenido o perfil. |

### Bloque 3 · Ingeniería Inversa y Certificación (REA MCP — 4 tools)

| # | Herramienta FastMCP | Qué hace |
| :---: | :--- | :--- |
| 22 | `instagram_rea_analyze_bundle` | Extrae `doc_id` vigentes de Relay/GraphQL de Instagram Web sin depender de clases CSS. |
| 23 | `instagram_rea_inspect_listeners` | Radiografía telemetría anti-bot en el DOM y prescribe evasión adaptativa para Obscura. |
| 24 | `instagram_rea_audit_creative` | Certifica formato binario, aspect ratio y peso de carruseles (`4:5`, `1080×1350`) y reels (`9:16`, `1080×1920`). |
| 25 | `instagram_rea_inspect_apk` | Inspecciona endpoints privados y cabeceras Dalvik (`X-IG-App-ID`) de la app Android oficial. |

### Bloque 4 · Puente Transversal ElevenLabs (3 tools)

| # | Herramienta FastMCP | Qué hace |
| :---: | :--- | :--- |
| 26 | `instagram_prepare_elevenlabs_audio` | Limpia el guion, estima créditos/duración y guarda el JSON segmentado en `elevenlabs_io/inbox/`. |
| 27 | `instagram_stage_audio_for_elevenlabs` | Crea un hardlink NTFS (0 bytes extra) hacia `MCP ElevenLabs/output/_bridge/instagram/`. |
| 28 | `instagram_list_elevenlabs_assets` | Lista los guiones y audios disponibles en `elevenlabs_io/{inbox,outbox}`. |

### Bloque 5 · Motor de Vídeo Local Gratuito (HyperFrames + FFmpeg + Whisper + Edge TTS — 7 tools)

Carpeta del estudio: `video_studio/{raw_videos,style_reference,exports,projects}/` + `style_guide.md` + `style_profile.json`.

| # | Herramienta FastMCP | Qué hace |
| :---: | :--- | :--- |
| 29 | `ig_video_doctor` | Verifica disponibilidad y versiones reales de HyperFrames, FFmpeg/FFprobe, Whisper y Edge TTS. |
| 30 | `ig_video_init_studio` | Crea de forma idempotente `video_studio/{raw_videos,style_reference,exports,projects}/`. |
| 31 | `ig_video_analyze_style` | Analiza reels virales de `style_reference/` (paleta real en 8 fotogramas, tema claro/oscuro, cortes, LUFS) y genera `style_guide.md` + `style_profile.json`. |
| 32 | `ig_video_generate_voiceover` | Genera locución neuronal gratuita en MP3 con **Edge TTS** (`es-ES-AlvaroNeural`, `es-ES-ElviraNeural`, etc.). |
| 33 | `ig_video_transcribe` | Transcribe audio/vídeo offline con **Whisper (`faster-whisper`)** con timestamps por palabra, `initial_prompt` breve (glosario) y exportación `.json`/`.srt`. |
| 34 | `ig_video_build_reel` | Flujo de **1 solo prompt**: acepta guion (Edge TTS) o `audio_path` propio/ElevenLabs y genera el proyecto HyperFrames 9:16 con subtítulos palabra a palabra y contraste adaptativo. |
| 35 | `ig_video_render_reel` | Ejecuta `hyperframes lint` + `hyperframes render` a MP4 `1080×1920` en `video_studio/exports/`, garantiza audio y certifica con `rea_audit_creative_asset(asset_type="reel_video")`. |

---

## Ejemplos Prácticos de Aplicación

### 1. Fábrica de Reels semanales a coste 0 €
1. `instagram_viral_live(handle="referente_ia")` → detecta qué ganchos multiplican la mediana.
2. `ig_hook_score` + `ig_humanize` + `ig_beats_sheet` → pule gancho, quita clichés de IA y mide el ritmo.
3. `ig_video_build_reel(title="...", script_text="...", voice="es-ES-AlvaroNeural")` → voz Edge TTS + subtítulos Whisper + composición HyperFrames 9:16.
4. `ig_video_render_reel(project_dir="...")` → MP4 `1080×1920` certificado con `rea_audit_creative_asset(asset_type="reel_video")`.
5. `ig_caption_lint(caption="...")` → copy validado (125 caracteres + máx. 5 hashtags).

### 2. Reel con tu propia voz grabada
1. Graba una nota de voz (`.mp3`, `.wav`, `.m4a`…) y déjala en `video_studio/raw_videos/`.
2. Llama a `ig_video_build_reel(title="...", audio_path="video_studio/raw_videos/mi_voz.m4a", hook_text="...")`.
3. Whisper sincroniza tus palabras exactas y HyperFrames monta el vídeo con tu `style_guide.md`.
4. Renderiza con `ig_video_render_reel(...)` — sin línea de tiempo manual.

### 3. Reel de calidad estudio (Híbrido ElevenLabs + Motor Local)
1. `instagram_prepare_elevenlabs_audio(script_text="...")` → estima créditos y segmenta el guion.
2. Genera la locución clonada, SFX o música en `MCP ElevenLabs` (`elevenlabs_io/outbox/`).
3. `ig_video_build_reel(title="...", audio_path="elevenlabs_io/outbox/locucion.mp3")` → subtítulos Whisper + animación HyperFrames gratis.
4. `ig_video_render_reel(...)` → pagas solo por la voz premium si lo necesitas; el montaje y render son 0 €.

### 4. Reutilización de contenido técnico o educativo
1. Pasa un `README.md`, artículo o apuntes a `ig_repurpose_content(source_text="...")`.
2. Obtienes el esquema de **1 Reel + 1 Carrusel + 3 Stories**.
3. Produce el Reel en MP4 con el **Bloque 5** y certifica las láminas `1080×1350` del carrusel con `instagram_rea_audit_creative`.

### 5. Clonado de estilo visual desde referentes virales
1. Guarda 2 o 3 reels virales (`.mp4`) en `video_studio/style_reference/`.
2. Ejecuta `ig_video_analyze_style()`.
3. Se actualizan automáticamente `style_profile.json` y `style_guide.md` (tema claro/oscuro, acento real, cadencia de cortes, LUFS) y los siguientes reels heredan esa estética.

---

## Sinergia con `MCP ElevenLabs` (Gratuito vs. Premium)

| Caso de uso | Herramienta recomendada | Coste |
| :--- | :--- | :---: |
| Voz en off rápida ES-ES / borradores | `ig_video_generate_voiceover` / `elevenlabs_local_tts` (**Edge TTS**) | **0 €** |
| Subtítulos / transcripción rápida offline | `ig_video_transcribe` / `elevenlabs_local_stt` (**Whisper local**) | **0 €** |
| Voz clonada / máxima naturalidad editorial | `MCP ElevenLabs` (`text_to_speech` / `voice_clone`) | Créditos |
| Diarización de múltiples hablantes | `MCP ElevenLabs` (`speech_to_text` Scribe) | Créditos |
| Efectos de sonido (SFX) / música IA | `MCP ElevenLabs` (`text_to_sound_effects` / `compose_music`) | Créditos |
| Montaje visual 9:16 + render MP4 | `MCP Instagram` (`ig_video_build_reel` + `ig_video_render_reel`) | **0 €** |


---

## Bloque 6 · Extensiones Open-Source del Estudio (v1.1.0 — 7 Nuevas Herramientas)

| Herramienta | Propósito | Parámetros Clave |
| :--- | :--- | :--- |
| `ig_video_download_reference` | Descarga Reels de Instagram, Shorts o vídeos públicos con `yt-dlp` a `video_studio/style_reference/`. | `url`, `output_dir`, `max_height=1080`, `use_session_cookies=True` |
| `ig_video_list_voices` | Lista voces neuronales gratuitas de `edge-tts` filtradas por idioma/locale. | `language="es"`, `limit=50` |
| `ig_video_preview_voice` | Genera muestra corta en MP3 para escuchar una voz antes de producir un Reel. | `voice="es-ES-AlvaroNeural"`, `text`, `output_path` |
| `ig_video_mix_audio` | Mezcla voz + música de fondo en FFmpeg con auto-ducking (`sidechaincompress`) y `loudnorm` (-14 LUFS). | `voice_path`, `music_path`, `music_volume=0.16`, `ducking=True`, `target_lufs=-14.0` |
| `ig_cover_generate` | Genera portadas PNG (`reel` 1080×1920, `carousel` 1080×1350, `square` 1080×1080) con zonas seguras. | `title`, `subtitle`, `format_type="reel"`, `accent_color="#22D3EE"`, `bg_style="dark_grid"`, `badge`, `footer` |
| `ig_radar_manage` | Radar local persistente (`data/radar.json`) de cuentas de referencia con escaneo en vivo (`Obscura` + `swipe_analyzer`). | `action="list|add|remove|scan"`, `handle`, `category`, `notes`, `limit=12` |
| `ig_motion_presets` | Catálogo propio de presets (HyperFrames/FFmpeg/Pillow) y referencias MIT/Apache-2.0/Unlicense. | `category="all"`, `query` |

### Sesión de Instagram para Reels protegidos por login
1. Ejecuta una sola vez `launch_instagram_login.bat` e inicia sesión en esa ventana (detecta automáticamente la cookie `sessionid`).
2. `instagram_storage_state.json` queda guardado localmente (ignorado por `.gitignore`).
3. Cuando llamas a `ig_video_download_reference(url="https://www.instagram.com/reel/...", use_session_cookies=True)`, las cookies se convierten a un archivo Netscape temporal (`--cookies`) y se **eliminan siempre en `finally`**.


---

## Bloque 7 · Studio Fase 2A (v1.2.0 — 5 Nuevas Herramientas + Web App Local)

| Herramienta | Propósito |
| :--- | :--- |
| `ig_carousel_render_png` | Renderiza carruseles HTML/CSS → PNG `1080×1350` (4:5) con Playwright headless, 3 temas y certificación REA `carousel_slide`. |
| `ig_account_manage` | Gestiona perfiles aislados (`voice.md`, `style_guide.md`, `radar.json`, `storage_state.json`, `analytics.db`). |
| `ig_analytics_summary` | Consulta el histórico SQLite WAL de snapshots de perfil, métricas de reels y top outliers. |
| `ig_analytics_record_snapshot` | Registra un snapshot histórico de perfil en la base SQLite de la cuenta activa. |
| `ig_analytics_export_csv` | Exporta snapshots/reels a CSV UTF-8-SIG blindado contra inyección de fórmulas Excel. |

### Arrancar la App Web Local Studio
Ejecuta `start_studio.bat` y abre **`http://127.0.0.1:8765`** para usar las 7 vistas visuales (*Estudio de Reels*, *Portadas & Carruseles*, *Radar & Outliers*, *Estrategia & Copy*, *Analíticas Históricas*, *Cuentas & Voz* y *Ajustes / Doctor*).

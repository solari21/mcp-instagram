# 🚀 MCP Instagram: Servidor Profesional de Contexto de Modelo (MCP)

<p align="left">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg?logo=python&logoColor=white" alt="Python" height="20"></a>
  <a href="https://modelcontextprotocol.io/"><img src="https://img.shields.io/badge/MCP%20SDK-FastMCP-8A2BE2.svg" alt="MCP SDK" height="20"></a>
  <a href="https://github.com/solari21/mcp-instagram/releases"><img src="https://img.shields.io/github/v/release/solari21/mcp-instagram?logo=github&color=blue" alt="GitHub Release" height="20"></a>
  <a href="https://github.com/users/solari21/projects/3"><img src="https://img.shields.io/badge/Roadmap-Projects%20V2-orange?logo=github" alt="Roadmap Projects V2" height="20"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT" height="20"></a>
  <a href="https://github.com/solari21/mcp-instagram/pulls"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome" height="20"></a>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-Activo-orange?style=for-the-badge&logo=readme&logoColor=white" alt="Versión en Español" /></a>
  &nbsp;&nbsp;
  <a href="README_EN.md"><img src="https://img.shields.io/badge/English-Switch-blue?style=for-the-badge&logo=googletranslate&logoColor=white" alt="Switch to English" /></a>
</p>

**MCP Instagram** es un servidor open-source construido sobre el **Model Context Protocol (MCP)** y **FastMCP** (compatible con SDK 1.x y 2.x). Reúne en un único servidor **47 herramientas** para estrategia editorial, auditoría en vivo con **Obscura Stealth**, ingeniería inversa defensiva con **REA (`rea-agents@6.7.0`)**, puente opcional de audio con **ElevenLabs**, **motor local gratuito (0 €)** de Reels 9:16 (**HyperFrames + FFmpeg + Whisper + Edge TTS**), **extensiones open-source de estudio** (`yt-dlp`, voces, *ducking* -14 LUFS, portadas Pillow, radar y presets) y la **Fase 2A: App Web Local Studio (`React + Vite + Tailwind` + `FastAPI` con SSE en tiempo real)** incluyendo carruseles 4:5 multi-lámina certificados con REA, soporte multi-cuenta, histórico SQLite/CSV y auditoría CI **Strix** (`ubuntu-latest`, 0 Docker local).

A diferencia de scripts opacos orientados al scraping masivo, **MCP Instagram** sigue una filosofía estricta de **Human-in-the-Loop (HITL)**: analiza, puntúa, humaniza, monta y certifica cada pieza, dejando siempre la publicación final y las conversaciones en manos del usuario.

> [!TIP]
> **Manual Operativo Completo**: Para consultar ejemplos prácticos, tablas de referencia y flujos semanales para las 47 herramientas, revisa la **[Guía Operativa de Uso (GUIA_USO.md)](./GUIA_USO.md)**.

---

## 🌟 ¿Por qué MCP Instagram? (Comparativa)

| Característica / Capacidad | Scripts básicos de scraping | Skills sueltas sin servidor | 🚀 **MCP Instagram (Este Proyecto)** |
|---|:---:|:---:|:---:|
| **Herramientas MCP Integradas** | 1–3 | 0 (prompts sueltos) | **47 herramientas tipadas en FastMCP + Web Studio** |
| **Navegación & Extracción en Vivo** | ❌ Frágil / Chrome pesado | ❌ Sin conexión real | ✅ **Obscura Stealth (~25 MB RAM, JA3/JA4 + fallback dual JSON/DOM)** |
| **Suite Estratégica (13 Skills)** | ❌ No | ⚠️ Manual, solo inglés | ✅ **Bilingüe ES/EN (26 fórmulas de gancho, Beat Sheet, rúbrica /100)** |
| **Filtro Anti-IA Local (0 €)** | ❌ No | ⚠️ Genérico | ✅ **3 pasadas + panel de 5 pruebas (burstiness, slop ES/EN, voz)** |
| **Linter de Feed Meta Dic 2025** | ❌ No | ❌ No | ✅ **Corte 125 car + tope oficial de 5 hashtags** |
| **Ingeniería Inversa & Pre-vuelo REA** | ❌ CSS frágil | ❌ No | ✅ **Relay GraphQL `doc_id`, catálogo Android, telemetría y auditoría 4:5/9:16** |
| **Producción de Reels 9:16 Local (0 €)** | ❌ No | ❌ No | ✅ **HyperFrames + FFmpeg + Whisper + Edge TTS con `lint` y certificación** |
| **Empaquetado & Descarga Directa** | ❌ Clonar y parchear | ❌ No | ✅ **Wheel (`.whl`), tarball (`.tar.gz`) y CI/CD en GitHub Releases** |

---

## 🏛️ Arquitectura del Sistema (5 Capas)

El servidor está desacoplado en cinco capas modulares para separar los clientes MCP, el enrutado FastMCP, los cuatro bloques de capacidades y la persistencia local de sesiones y recursos:

<p align="center">
  <img src="assets/infografia_mcp_instagram.png?v=1.2.0" alt="Arquitectura Modular de 5 Capas de MCP Instagram (v1.2.0 · 47 herramientas + Web Studio)" width="850">
</p>

---

## 🔄 Diagrama de Flujo Operativo (End-to-End)

Secuencia operativa desde la detección de *outliers* en vivo hasta la exportación de un MP4 vertical `1080×1920` certificado y un *copy* listo para publicar:

<p align="center">
  <img src="assets/diagrama_flujo_mcp_instagram.png?v=1.2.0" alt="Flujo Operativo End-to-End MCP Instagram (v1.2.0 · 47 herramientas + Web Studio)" width="850">
</p>

---

## 🛠️ Catálogo Completo de Herramientas (47 Herramientas)

### Bloque 1 · Navegación y Extracción en Vivo (Obscura Stealth — 6 tools)
* `instagram_check_session`: Comprueba si la sesión activa sigue autenticada e inspecciona cookies guardadas.
* `instagram_login`: Inicio de sesión desatendido con persistencia en `instagram_storage_state.json`.
* `instagram_get_profile`: Extrae datos públicos de un perfil (nombre, bio, seguidores, seguidos, posts, enlaces) con arquitectura dual (JSON estructurado + fallback DOM).
* `instagram_get_reels`: Extrae reels recientes con visualizaciones (*plays*), enlaces, likes y descripciones.
* `instagram_audit_live`: Combina extracción real con la rúbrica oficial de 100 puntos en orden *fix-first*.
* `instagram_viral_live`: Calcula la mediana real de una cuenta, el factor *outlier* (`views / mediana`) y clasifica las fórmulas dominantes.

### Bloque 2 · Suite Estratégica de Contenido (Las 13 Skills — 15 tools)
* `ig_hook_score`: Evalúa ganchos (0–100) con 5 pruebas empíricas y 26 fórmulas virales bilingües ES/EN.
* `ig_beats_sheet`: Temporiza el guion a WPM con textos en pantalla (<6 palabras) y alertas de retención (>4 s por beat, detección de bucles).
* `ig_caption_lint`: Previsualiza el corte de 125 caracteres del feed y valida el tope oficial de 5 hashtags (Meta dic 2025).
* `ig_humanize`: Limpia huellas de IA en 3 pasadas (caracteres unicode invisibles, tipografía recta y clichés ES/EN).
* `ig_detect_ai`: Panel de 5 pruebas heurísticas (burstiness, especificidad, densidad de clichés, huella y voz, 0–100).
* `ig_swipe_analyze`: Compilador de *Swipe File* ordenado por múltiplo *outlier* sobre la mediana.
* `ig_profile_score`: Evaluación manual de perfil (12 criterios / 100 pts) con propuesta SEO de Nombre y Bio.
* `ig_carousel_planner`: Planificación lámina a lámina de carruseles `1080×1350` (4:5) de 6 a 10 diapositivas.
* `ig_story_sequence`: Arco diario de 3–5 historias con stickers interactivos y embudo hacia DM.
* `ig_dm_sequence`: Secuencia ética de 4 mensajes privados (entrega, apertura y 2 seguimientos espaciados).
* `ig_comment_generator`: 9 marcos de comentarios con opinión real y datos concretos.
* `ig_reply_triage`: Triaje de respuestas en 6 categorías (`KEYWORD_LEAD`, `QUESTION`, `SUBSTANCE`, `SUPPORT`, `NOISE`).
* `ig_repurpose_content`: Convierte textos largos en 1 Reel, 1 Carrusel y 3 Historias estructuradas.
* `ig_plan_week`: Calendario equilibrado de 5 publicaciones semanales + bloque diario de 20 min de interacción.
* `ig_audit_metrics`: Diagnóstico diferencial que separa fallos de gancho, de contenido y de perfil.

### Bloque 3 · Ingeniería Inversa y Pre-vuelo Binario (REA MCP v6.7.0 — 4 tools)
* `instagram_rea_analyze_bundle`: Desofusca bundles JS de Instagram Web para extraer `doc_id` vigentes de Relay/GraphQL sin depender de clases CSS.
* `instagram_rea_inspect_listeners`: Radiografía *event listeners* de telemetría en el DOM y prescribe directivas de evasión para Obscura.
* `instagram_rea_audit_creative`: Inspección binaria de cabeceras (PNG/JPEG/WebP/MP4) certificando relación de aspecto (`4:5`, `9:16`) y peso antes de publicar.
* `instagram_rea_inspect_apk`: Inspección estática de APKs Android y catálogo de endpoints REST privados (`/api/v1/users/{id}/info/`, cabeceras Dalvik).

### Bloque 4 · Puente Transversal ElevenLabs (Opcional — 3 tools)
* `instagram_prepare_elevenlabs_audio`: Limpia y segmenta un guion para ElevenLabs, estima créditos y guarda el JSON en `elevenlabs_io/inbox/`.
* `instagram_stage_audio_for_elevenlabs`: Crea un hardlink NTFS (0 bytes extra) o copia segura hacia `ELEVENLABS_BRIDGE_DIR`.
* `instagram_list_elevenlabs_assets`: Lista guiones y audios disponibles en `elevenlabs_io/{inbox,outbox}`.

### Bloque 5 · Motor de Vídeo Local Gratuito (0 € — 7 tools)
* `ig_video_doctor`: Verifica disponibilidad y versiones reales de HyperFrames, FFmpeg/FFprobe, Whisper (`faster-whisper`) y Edge TTS.
* `ig_video_init_studio`: Crea la estructura idempotente `video_studio/{raw_videos,style_reference,exports,projects}/`.
* `ig_video_analyze_style`: Analiza reels de `style_reference/` (8 fotogramas para paleta/tema real, cortes FFmpeg y loudness LUFS) y genera `style_profile.json` + `style_guide.md`.
* `ig_video_generate_voiceover`: Genera locución neuronal gratuita en MP3 con Edge TTS (`es-ES-AlvaroNeural`, `es-ES-ElviraNeural`, etc.).
* `ig_video_transcribe`: Transcribe audio/vídeo offline con `faster-whisper` y marcas por palabra (`.json` y `.srt`).
* `ig_video_build_reel`: Flujo de **1 solo prompt** (acepta guion para Edge TTS o `audio_path` propio/ElevenLabs) que construye un proyecto HyperFrames 9:16 con subtítulos palabra a palabra y contraste adaptativo.
* `ig_video_render_reel`: Ejecuta `hyperframes lint` + `hyperframes render` a MP4 `1080×1920`, asegura pista de audio con FFmpeg y certifica el resultado con `rea_audit_creative_asset(asset_type="reel_video")`.

### Bloque 6 · Extensiones Open-Source del Estudio (Clean-Room — 7 tools)
* `ig_video_download_reference`: Descarga Reels de Instagram, Shorts o vídeos públicos con `yt-dlp` (Unlicense), protección anti-SSRF, rutas seguras y conversión efímera `instagram_storage_state.json` → `cookies.txt` Netscape (borrada siempre en `finally`).
* `ig_video_list_voices`: Lista voces neuronales gratuitas de `edge-tts` filtradas por idioma/locale (`es`, `es-ES`, `en`, `all`) destacando las recomendadas.
* `ig_video_preview_voice`: Genera una muestra rápida en MP3 con `edge-tts` para escuchar la voz antes de producir un Reel.
* `ig_video_mix_audio`: Mezcla voz + música de fondo en FFmpeg con auto-ducking (`sidechaincompress`), bucle ajustado a la voz y normalización `loudnorm` (-14 LUFS).
* `ig_cover_generate`: Generador programático de portadas PNG con Pillow (`reel` `1080×1920`, `carousel` `1080×1350`, `square` `1080×1080`) con zonas seguras y 3 estilos (`dark_grid`, `midnight_minimal`, `bold_contrast`).
* `ig_radar_manage`: Radar local persistente (`data/radar.json`) con `list`, `add`, `remove` y `scan` en vivo (Obscura + `swipe_analyzer`) y respaldo `.bak` si el JSON se corrompe.
* `ig_motion_presets`: Catálogo propio de presets de producción (HyperFrames/FFmpeg/Pillow) y mapa de repositorios MIT/Apache-2.0/Unlicense compatibles.

### Bloque 7 · Studio Fase 2A: Carruseles 4:5, Multi-Cuenta & Analíticas (5 tools + Web App)
* `ig_carousel_render_png`: Renderiza carruseles multi-lámina HTML/CSS → PNG `1080×1350` (4:5) con Playwright headless, 3 temas (`dark_editorial`, `clean_light`, `bold_gradient`), escape XSS, staging atómico y certificación REA `carousel_slide` por lámina.
* `ig_account_manage`: Gestiona perfiles multi-cuenta aislados (`voice.md`, `style_guide.md`, `style_profile.json`, `radar.json`, `storage_state.json`, `analytics.db`) con `RLock`, escrituras atómicas y anti-symlink.
* `ig_analytics_summary`: Consulta el histórico SQLite WAL de snapshots de perfil, métricas de reels y top outliers por cuenta.
* `ig_analytics_record_snapshot`: Registra un snapshot histórico de perfil en la base SQLite de la cuenta activa.
* `ig_analytics_export_csv`: Exporta snapshots/reels a CSV UTF-8-SIG blindado contra inyección de fórmulas Excel.

### 🖥️ App Web Local Studio (`start_studio.bat` — Fase 2A)
Lanza `http://127.0.0.1:8765` con **React + Vite + Tailwind CSS + FastAPI + SSE en tiempo real** (46 rutas API, CSRF/`Origin` hardening y 7 vistas: *Estudio de Reels*, *Portadas & Carruseles*, *Radar & Outliers*, *Estrategia & Copy*, *Analíticas Históricas*, *Cuentas & Voz* y *Ajustes / Doctor* 9/9 `OK`).
```bat
start_studio.bat
```

---

## 📦 Descarga e Instalación

### Opción 1 · Instalación directa desde Binario Precompilado (`.whl`) — Recomendada

Descarga el paquete oficial desde [**GitHub Releases**](https://github.com/solari21/mcp-instagram/releases) o instálalo en una sola línea:

```bash
pip install https://github.com/solari21/mcp-instagram/releases/download/v1.2.0/mcp_instagram-1.2.0-py3-none-any.whl
```

Extras opcionales:
```bash
# Asistente interactivo 2FA (Playwright)
pip install "mcp-instagram[interactive] @ https://github.com/solari21/mcp-instagram/releases/download/v1.0.0/mcp_instagram-1.0.0-py3-none-any.whl"
playwright install chromium

# Motor de vídeo local gratuito (Edge TTS + Whisper)
pip install "mcp-instagram[video] @ https://github.com/solari21/mcp-instagram/releases/download/v1.0.0/mcp_instagram-1.0.0-py3-none-any.whl"
```

### Opción 2 · Instalación desde Código Fuente (Instalador Asistido)

```bash
git clone https://github.com/solari21/mcp-instagram.git
cd mcp-instagram
```

* **Windows**: Ejecuta `install.bat`
* **Linux / macOS**: Ejecuta `chmod +x install.sh && ./install.sh`

### Configuración de Variables de Entorno

Copia `.env.example` a `.env` (ignorado por Git):

```env
# Opcional: solo si utilizas extracción autenticada o asistente 2FA
INSTAGRAM_USER="tu_usuario"
INSTAGRAM_PASS="tu_password_seguro"
INSTAGRAM_CREDS_FILE="./credentials.json"
INSTAGRAM_STORAGE_STATE_FILE="./instagram_storage_state.json"

# Opcional: rutas a motores externos
OBSCURA_BIN_PATH="C:\ruta\a\obscura.exe"
ELEVENLABS_BRIDGE_DIR="C:\ruta\a\MCP ElevenLabs"
```

---

## 🔌 Integración con Clientes MCP

### 1. Claude Desktop (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "instagram": {
      "command": "mcp-instagram",
      "env": {
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

### 2. Antigravity / Cursor / Cline (`mcp_config.json`)

```json
{
  "mcpServers": {
    "instagram": {
      "command": "python",
      "args": ["-m", "instagram_server"],
      "env": {
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

---

## 🔄 Integración Continua y Distribución (CI/CD)

* **CI - Build & Lint Verification (`ci.yml`)**: Valida sintaxis Python (`compileall`), ejecuta la batería de pruebas de las 15 herramientas estratégicas, compila `.whl` y `.tar.gz` y verifica metadatos con `twine check dist/*` en matriz **Ubuntu y Windows × Python 3.10 / 3.11 / 3.12**.
* **Build & Release Package Distribution (`publish_package.yml`)**: Se dispara en cada `push` a `main`, al publicar una Release o manualmente (`workflow_dispatch`). Resuelve versión y tag mediante `.github/scripts/resolve_version.py`, evita duplicar *changelogs*, compila artefactos y publica/actualiza la Release oficial con `softprops/action-gh-release@v3` (compatible con Node 24).

---

## 🛡️ Filosofía Human-in-the-Loop y Uso Ético

> [!NOTE]
> **Declaración de Uso Ético:** Este servidor **no está diseñado para spam, scraping masivo ni bots de DMs en frío**. Nace para productividad editorial personal, análisis de referencia respetuoso y producción local de vídeo bajo supervisión humana directa.

1. **Supervisión Humana**: El servidor redacta, audita, limpia clichés de IA y renderiza borradores locales; la publicación final siempre la decide y ejecuta la persona.
2. **Protección de Credenciales**: `credentials.json`, `.env` y `instagram_storage_state.json` están excluidos de Git y nunca se empaquetan en Releases ni wheels.
3. **Límites Oficiales de la Plataforma**: El linter respeta el tope de 5 hashtags (Meta dic 2025) y el certificador binario exige `4:5` (`1080×1350`) y `9:16` (`1080×1920`).

---

## ⚖️ Descargo de Responsabilidad Legal

> [!IMPORTANT]
> Proyecto desarrollado con fines **educativos, de investigación sobre Model Context Protocol (MCP) y productividad personal supervisada**.
> * **No Afiliación**: No está afiliado, respaldado ni patrocinado por Meta Platforms, Inc. ni Instagram.
> * **Responsabilidad del Usuario**: Cada usuario es responsable de cumplir los Términos de Servicio de Instagram.

---

## 🗺️ Hoja de Ruta (Roadmap)

Seguimiento interactivo disponible en [**GitHub Projects #3 - MCP Instagram Roadmap**](https://github.com/users/solari21/projects/3) y en [`TODO.md`](./TODO.md).

### ✅ Implementado (v1.2.0 — Fase 2A Completa)
- [x] **App Web Local Studio (`React + Vite + Tailwind` + `FastAPI` + SSE)**: 7 vistas completas, 46 rutas API, barra de progreso SSE en tiempo real, protección CSRF/`Sec-Fetch-Site`/`Origin` y `start_studio.bat`.
- [x] **Renderizador de Carruseles PNG 4:5 multi-lámina** (`engine/carousel_renderer.py` + `ig_carousel_render_png`): Playwright headless, 3 temas, staging atómico y certificación REA `carousel_slide`.
- [x] **Soporte Multi-Cuenta** (`engine/accounts.py` + `ig_account_manage`): perfiles aislados con `RLock`, escrituras atómicas `os.replace` y anti-symlink.
- [x] **Exportador Histórico de Analíticas** (`engine/analytics_store.py` + `ig_analytics_*`): SQLite WAL + CSV UTF-8-SIG anti-inyección de fórmulas.
- [x] **Auditoría de Seguridad CI (Strix)**: workflow bajo demanda `.github/workflows/strix_security_audit.yml` en `ubuntu-latest` (0 Docker local).
- [x] **86/86 pruebas reales en verde** (`33/33` E2E Studio + `38/38` Media Studio + `15/15` Strategic Tools) + QA visual en navegador real (**0 errores consola/HTTP**) + auditoría adversarial completada.

### ✅ Implementado (v1.1.0)
- [x] **Servidor FastMCP Dual (SDK 1.x / 2.x)** con **42 herramientas** tipadas y punto de entrada CLI (`mcp-instagram`).
- [x] **Extensiones Open-Source del Estudio (Bloque 6, 7 tools)**: `yt-dlp` con anti-SSRF y puente efímero de cookies `instagram_storage_state.json` → Netscape, catálogo/previsualización de voces `edge-tts`, mezcla FFmpeg con auto-ducking + `loudnorm` (-14 LUFS), portadas Pillow (9:16, 4:5, 1:1), radar local (`data/radar.json`) y presets open-source.
- [x] **Hardening y Auditoría Adversarial**: escape `json.dumps()` en `obscura_instagram.py`, detección de login por cookie `sessionid` en `interactive_instagram_login.py`, **38/38** pruebas reales en `tests/test_media_studio_extensions.py` y AST limpio.

### ✅ Implementado (v1.0.0)
- [x] **Obscura Stealth Engine** (6 tools): extracción dual JSON/DOM, persistencia de sesión y auditorías/outliers en vivo.
- [x] **Suite Estratégica de 13 Skills** (15 tools): 26 fórmulas virales bilingües ES/EN, Beat Sheet, linter 125 car / 5 hashtags, humanizador 3 pasadas, detector IA 5 pruebas, carruseles, stories, DMs y triaje.
- [x] **Integración REA v6.7.0** (4 tools): Relay GraphQL `doc_id`, catálogo API móvil Android, telemetría DOM y certificación binaria `4:5`/`9:16`.
- [x] **Puente Opcional ElevenLabs** (3 tools) con degradación elegante en instalaciones standalone.
- [x] **Motor de Vídeo Local Gratuito** (7 tools): HyperFrames + FFmpeg + Whisper (`faster-whisper`) + Edge TTS con `lint` y certificación REA.
- [x] **Distribución Oficial CI/CD**: paquetes `.whl` y `.tar.gz`, scripts `install.bat`/`install.sh`, documentación bilingüe y GitHub Releases automatizadas.

### 📋 Próximas Funcionalidades (Fase 2 & Fase 3)
- [x] **Fase 2.1 · Selector visual de color (Popover)**: mapa/degradado interactivo, paleta rápida de marca y hex sincronizado en vivo (*Portadas* y *Carruseles*).
- [x] **Fase 2.2 · Fondos propios + Gemini Imagen**: imágenes de fondo propias (con *blur*/oscurecido de contraste) y generación desde prompt con **Gemini** para Portadas y Carruseles.
- [ ] **Fase 2.3 · Reels con B-roll / Imágenes + Imagen Local + Voz Clonada Local (0 €)**: vídeos B-roll e imágenes de fondo (con efecto *Ken Burns* zoom/paneo suave) bajo subtítulos HyperFrames + generación local de fondos (**FLUX.1-schnell / SDXL Turbo**) + clonación local (**F5-TTS / Chatterbox Multilingual**, CUDA 12.8+ RTX 5080) con música y *ducking* `-14 LUFS`.
- [ ] **Fase 2.4 · Publicación Asistida HITL (Modo B navegador)**: botón **Publicar** con modal de confirmación en 2 fases (*Reel / Post / Carrusel / Story*, copy 125 car + 5 hashtags, REA) usando la sesión local.
- [ ] **Fase 3 · App de Escritorio (`Tauri v2`)**: empaquetado ligero en WebView2 nativo de Windows (~50–100 MB RAM frente a Electron) con sidecar Python/FFmpeg.
- [ ] **Tests E2E Playwright automatizados en CI** para `web/frontend/`.

---

## 🎖️ Créditos y Reconocimientos Open Source

* **[Jesús Moronta](https://github.com/solari21)**: Arquitectura global del servidor FastMCP, adaptación bilingüe ES/EN, integración de Obscura Stealth, sinergias REA, motor local de vídeo 9:16 y empaquetado de distribución.
* **[Jake Schincariol](https://github.com/Jakeschincariol)** (`instagram-agent-skill`): Inspiración metodológica de las 13 skills estratégicas, catálogo de ganchos, rúbrica de perfil de 100 puntos y reglas editoriales.
* **[morluto/rea](https://github.com/morluto/rea)**: Marco de ingeniería inversa e inspección binaria para las 4 sinergias forenses.
* **[MCP ElevenLabs](https://github.com/elevenlabs/elevenlabs-mcp)** (`elevenlabs-mcp`): Servidor oficial y ecosistema de integración de audio IA para locuciones, clonación de voz, efectos de sonido (SFX) y música del Bloque 4.
* **[FastMCP](https://github.com/jlowin/fastmcp)**: Framework Python para servidores MCP.
* **HyperFrames, FFmpeg, faster-whisper, Edge TTS, yt-dlp y Pillow**: Toolchain open-source y gratuito que impulsa los Bloques 5 y 6 de producción local.

---

## 📄 Licencia

Distribuido bajo la Licencia **MIT**. Consulta [LICENSE](./LICENSE) para más detalles.

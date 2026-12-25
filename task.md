# Tareas: Servidor MCP Instagram con Obscura y Suite de 13 Skills

- [x] **Fase 1: Planificación y Diseño de Arquitectura**
  - [x] Análisis del repositorio upstream (`Jakeschincariol/instagram-agent-skill`) y sus 13 skills
  - [x] Definición del Listón de Aceptación (0 mocks, 0 stubs, soporte nativo español/inglés, integración Obscura Stealth, validación AST limpia, registro MCP)
  - [x] Creación de `task.md` y estructura de carpetas

- [x] **Fase 2: Datos, Plantillas y Motores de Estrategia (Las 13 Skills)**
  - [x] Migrar y enriquecer `data/hooks.json` (26 fórmulas de ganchos con soporte bilingüe ES/EN)
  - [x] Enriquecer `data/slop.json` añadiendo el léxico de IA en español (solucionando la limitación histórica del repo original)
  - [x] Migrar `data/rubric.json` (rúbrica de perfil de 100 puntos y 12 ítems)
  - [x] Crear plantilla `templates/voice.md` en español/inglés
  - [x] Desarrollar motores algorítmicos puros (`engine/`):
    - `hook_scorer.py`: Puntuación 0-100, 5 propiedades, dealbreakers, fórmulas
    - `beat_sheet.py`: Temporización, ritmo WPM, pausas >4s, gancho >3s, bucles
    - `caption_linter.py`: Caja de corte 125 caracteres, tope 5 hashtags (Meta dic 2025), CTAs
    - `humanizer.py`: 3 pasadas (caracteres invisibles, tipografía, frases hechas ES/EN)
    - `ai_detector.py`: Panel de 5 pruebas (burstiness, especificidad, densidad slop, fingerprint, voz)
    - `profile_auditor.py`: Evaluación 100 puntos, reescritura de bio priorizada
    - `swipe_analyzer.py`: Mediana de cuenta, múltiplo outlier, fórmulas virales
    - `strategy_planner.py`: Carruseles 1080x1350, historias diarias, secuencias DM, comentarios de valor, triaje de respuestas, reutilización semanal y calendario

- [x] **Fase 3: Integración con Obscura Stealth Browser**
  - [x] Configuración segura de credenciales `credentials.json` (user: `***` / pass: `***`)
  - [x] Implementar `obscura_instagram.py`:
    - Conexión stdio JSON-RPC a `obscura.exe --stealth mcp`
    - Gestión y persistencia de sesión (`instagram_storage_state.json`)
    - Login desatendido y detección de desafíos
    - Scraper sigiloso de perfiles y reels
    - Auditoría en vivo (`audit_profile_live`) y análisis viral en vivo (`analyze_reels_live`)
  - [x] Script auxiliar `interactive_instagram_login.py` y lanzador batch para 2FA

- [x] **Fase 4: Servidor FastMCP Unificado (`instagram_server.py`)**
  - [x] Crear servidor FastMCP `instagram` con 21 herramientas unificadas
  - [x] Registrar en `%USERPROFILE%\.gemini\config\mcp_config.json`
  - [x] Generar esquemas MCP y verificar paridad biunívoca (21 herramientas)

- [x] **Fase 5: Verificación Integral y Gauntlet Loop (Árbitro Adversarial)**
  - [x] Ejecutar suite completa de tests reales (`test_engine.py`, `test_server_load.py`)
  - [x] Validar sintaxis y AST (`verify_ast_clean.py`) en el 100% de archivos
  - [x] Comprobar que no hay stubs ni placeholders (código de producción completo)

- [x] **Fase 6: Gobernanza, Skill Global y Cierre**
  - [x] Crear skill global `%USERPROFILE%\.gemini\config\skills\instagram-automation\SKILL.md` (< 400 caracteres en descripción)
  - [x] Registrar en Sección V de `AGENTS.md` (Margen libre: 299 Bytes, < 24.000 B CRLF)
  - [x] Validar con `agents_guardian.py` (0 errores críticos, 0 GEMINI.md, 100% AST limpio)
  - [x] Subsanar incidente en repo hermano (`telegram-ai-summary-template`: error en `if:` con secrets)
  - [x] Generar `walkthrough.md` con evidencias de ejecución

- [x] **Fase 7: Batería de Pruebas Empíricas 100% Exhaustiva (15/15 Funcionalidades Estratégicas)**
  - [x] Creación de `tests/test_15_strategic_tools.py` cubriendo las 15 herramientas estratégicas
  - [x] Ejecución de suite unitaria con 15 aserciones estrictas (0 fallos, 0 errores, 100% OK)
  - [x] Ejecución directa sobre el servidor FastMCP (`instagram_server.py`) con las 15 llamadas de herramientas (15/15 PASS)
  - [x] Validación estática completa de AST con `verify_ast_clean.py` en todos los módulos (0 NameError, 0 referencias indefinidas)
  - [x] Auditoría del ecosistema con `agents_guardian.py` (0 GEMINI.md, 100% schemas coincidentes)

- [x] **Fase 8: Integración Sinergística con REA MCP (Las 4 Sinergias) y Gauntlet Loop Adversarial**
  - [x] Desarrollar `rea_instagram_engine.py` con cliente stdio JSON-RPC contra REA (`rea-agents@6.7.0`):
    - [x] Sinergia 1: Desofuscación de GraphQL `doc_id` y queries de Relay (`analyze_web_bundle` y `analyze_javascript_application`)
    - [x] Sinergia 2: Extracción e introspección de endpoints privados de la App Android oficial (`inspect_android_package`, `search_android_classes` y catálogo móvil de alta fidelidad)
    - [x] Sinergia 3: Radiografía forense de telemetría de Meta (`inspect_web_event_listeners`) y cálculo de riesgo anti-bot
    - [x] Sinergia 4: Pre-vuelo y certificación binaria de creatividades para Carruseles (4:5 / 1080x1350) y Reels (9:16 / 1080x1920) con `inspect_artifact`
  - [x] Enriquecer `obscura_instagram.py` con extracción resiliente de perfil y reels vía APIs estructuradas
  - [x] Actualizar `instagram_server.py` registrando las 4 nuevas herramientas FastMCP (total 25 herramientas)
  - [x] Generar los esquemas JSON MCP en `%USERPROFILE%\.gemini\antigravity\mcp\instagram\` (paridad 100%)
  - [x] Crear y ejecutar la batería de pruebas 100% real `tests/test_rea_instagram_integration.py` (7/7 PASS)
  - [x] Ejecutar Árbitro Adversarial implacable bajo protocolo `autonomous-adversarial-loop`
  - [x] Validación estática de AST (`verify_ast_clean.py`) y ecosistema global (`agents_guardian.py`)
  - [x] Sincronizar documentación: `walkthrough.md`, `README.md`, `SKILL.md` y `AGENTS.md`


- [x] **Fase 9: Integración de Producción de Vídeo Corto por Lotes (Hypit - 2026-12-02)**
  - [x] Crear Skill Global `hypit-video-cloning` (`~/.gemini/config/skills/hypit-video-cloning/SKILL.md`) para descomposición SVML anclada a palabras y generación de variantes Reels/Shorts
  - [x] Vincular flujo con `instagram-automation` (`instagram_viral_live`, `ig_hook_score`, `ig_beats_sheet`, `ig_humanize` y certificación 9:16 con `instagram_rea_audit_creative`)
  - [x] Registrar entrada 28 en Sección V de `AGENTS.md`

- [x] **Integración Auditoría Ofensiva `strix-security-audit` (2026-12-02)**
  - [x] Registrada skill global bajo demanda (`strix-security-audit`) sin dependencia de Docker Desktop en Windows
  - [x] Flujo dual pre-release: análisis local (`verify_ast_clean.py`, `uvx bandit`/`pip-audit`, `Obscura`/`REA`) + Strix completo opcional en GitHub Actions (`ubuntu-latest`)

- [x] **Fase 10: Motor de Vídeo Local Gratuito — Reel `DhNtj38Nr9C` (2026-12-21)**
  - [x] Extracción y transcripción completa del reel `https://www.instagram.com/reel/DhNtj38Nr9C/` (`@diegoeldemarketing`)
  - [x] Instalación de herramientas gratuitas reales: `FFmpeg/FFprobe 9.1` (`Gyan.FFmpeg` vía winget), `HyperFrames 0.10.59` (`npx`, telemetría desactivada), `edge-tts 7.4.2` y `faster-whisper 1.2.1` (en `.venv-video` Python 3.12)
  - [x] Creación de estructura `video_studio/` (`raw_videos/`, `style_reference/`, `exports/`, `projects/`)
  - [x] Implementación de `engine/video_engine.py` y exportación en `engine/__init__.py`
  - [x] Registro de 7 nuevas herramientas FastMCP (`ig_video_doctor`, `ig_video_init_studio`, `ig_video_analyze_style`, `ig_video_generate_voiceover`, `ig_video_transcribe`, `ig_video_build_reel`, `ig_video_render_reel`) en `instagram_server.py`
  - [x] Corrección de `asset_type="reel_video"` en llamada a `rea_audit_creative_asset()`
  - [x] Batería real end-to-end `tests/test_video_engine.py` (6/6 PASS en 24.383 s, 0 mocks, `lint_rc=0`, `rea_certified=True`, cobertura temporal 92.5%)
  - [x] Auditoría Gauntlet Loop con Árbitro Adversarial independiente (3 rondas -> **APROBADO**)
  - [x] Validación AST limpia (`verify_ast_clean.py`) y sincronización documental (`README.md`, `task.md`, `walkthrough.md`, `GUIA_USO.md`)
  - [x] Actualización completa de `GUIA_USO.md` a las 35 herramientas (5 bloques, 5 ejemplos prácticos y sinergia con `MCP ElevenLabs`)
  - [x] Capa gratuita local (`elevenlabs_local_fallback.py`: Edge TTS + Whisper local) integrada en `MCP ElevenLabs` con 4 nuevas tools (`elevenlabs_local_*`), 7/7 tests reales (`8.490 s`) y dictamen **APROBADO** del Árbitro Adversarial (2 rondas)

- [x] **Fase 12: Extensión Transversal a `MCP Linkedin`, `MCP Telegram` y `DOSA - Moodle` (2026-12-21)**
  - [x] Creado cliente stdlib multi-intérprete `MCP ElevenLabs/elevenlabs_local_client.py` (con `CREATE_NO_WINDOW`, sin `python -c`, sin duplicar dependencias)
  - [x] `MCP Linkedin/linkedin_server.py`: añadidas `linkedin_generate_voice_local`, `linkedin_build_video_pill` (prefijo `linkedin-`) y `linkedin_render_video_pill`
  - [x] `MCP Telegram/telegram_server.py`: añadidas `telegram_transcribe_voice_local` (`output_stem`/`allow_external`) y `telegram_generate_voice_reply_local` (`pitch`)
  - [x] `DOSA - Moodle/moodle_server.py`: extraídos helpers de módulo y añadidas `moodle_generate_podcast_local`, `moodle_transcribe_class_audio_local`, `moodle_build_video_pill_local` (prefijo `moodle-`, `hook_text`) y `moodle_render_video_pill_local`
  - [x] Suite real `MCP ElevenLabs/tests/test_cross_project_local_media.py`: **5/5 PASS en 24.267 s** (Python 3.14, 0 mocks, render MP4 real `linkedin_render_video_pill` + `rea_certified=True`, rutas de error y `tearDownClass`)
  - [x] Auditoría Gauntlet Loop transversal (2 rondas -> **APROBADO**)

- [x] **Fase 13: Publicación Open-Source en GitHub (`solari21/mcp-instagram` v1.0.0) — 2026-12-21**
  - [x] Sanitización de rutas, credenciales y handles (`obscura_instagram.py`, `interactive_instagram_login.py`, `templates/voice.md`, `GUIA_USO.md`, `task.md`, `walkthrough.md`)
  - [x] Degradación elegante (`standalone: True`) en las 3 tools opcionales de ElevenLabs y punto de entrada CLI `main()` (`mcp-instagram`)
  - [x] Helper portable de recursos `engine/_paths.py` compatible con código fuente y paquetes `.whl`
  - [x] Diagramas editoriales SVG/PNG en `assets/` (`infografia_mcp_instagram`, `diagrama_flujo_mcp_instagram`)
  - [x] Empaquetado y CI/CD (`pyproject.toml`, `MANIFEST.in`, `LICENSE`, `.env.example`, `install.bat`, `install.sh`, `TODO.md`, `.github/workflows/ci.yml`, `publish_package.yml`, `.github/scripts/resolve_version.py`)
  - [x] Documentación bilingüe paritaria (`README.md` y `README_EN.md`) + `GUIA_USO.md`
  - [x] Build de binarios (`dist/mcp_instagram-1.0.0-py3-none-any.whl` y `.tar.gz`), pruebas en venv aislado (`WHEEL_SMOKE_PASS`, 35 tools, `mcp-instagram.exe`), `test_15_strategic_tools.py` (15/15 PASS), `test_rea_instagram_integration.py` (7/7 PASS) y AST limpio
  - [x] Auditoría Gauntlet Loop con Árbitro Adversarial desacoplado (2 rondas -> **APROBADO**, `TOTAL_HITS=0`)
  - [x] Repositorio público `solari21/mcp-instagram`, topics, Projects V2 #3 (`https://github.com/users/solari21/projects/3`) y Release oficial `v1.0.0`
  - [x] Rediseño de diagramas en tema oscuro (estética `MCP Linkedin`: `infografia_mcp_instagram` y `diagrama_flujo_mcp_instagram`, SVG/PNG 2x) y crédito a `MCP ElevenLabs` en `README.md` y `README_EN.md` (commit `160eeea`)
  - [x] **Publicación en LinkedIn + Primer Comentario (Gauntlet Loop 2 rondas → APROBADO)** — `https://www.linkedin.com/feed/update/urn:li:activity:7540918756017872896/`
    - [x] Infografía oscura `assets/infografia_mcp_instagram.png` adjunta y crédito a **ElevenLabs MCP (`elevenlabs-mcp`)**
    - [x] Primer comentario expandido y verificado con los 3 enlaces exactos (repo, Release `v1.0.0`, Projects V2 #3) y saltos `<p>` preservados
    - [x] Eliminado auto-enlace accidental de `install.sh`, hashtags en 1 sola línea, `REA v6.7.0` y mención al roadmap en CTA
    - [x] Verificado en `/in/jlmoronta/recent-activity/all/`: **0 duplicados** (`mcp_instagram_post_occurrences: 1`)
  - [x] Hashtags del post principal actualizados a `#MCP #Instagram #OpenSource #Automatizacion #ModelContextProtocol` (verificados en 1 sola línea en `linkedin_post_hashtags_r3.png`)


## Extensión Clean-Room Open-Source (Fase 1) + Investigación App (Fase 2) — 2026-12-25
- [x] Análisis estático seguro de `NiloStudio-Setup-1.2.8.exe` (NSIS-3 Unicode, `NotSigned`, stack OSS en `THIRD_PARTY_NOTICES.md`, sin copiar código/prompts propietarios).
- [x] Implementación propia de `engine/media_studio.py` con 7 capacidades open-source:
  - `ig_video_download_reference` (`yt-dlp`, anti-SSRF, `--`, `output_dir` seguro).
  - `ig_video_list_voices` + `ig_video_preview_voice` (`edge-tts`).
  - `ig_video_mix_audio` (FFmpeg `sidechaincompress` auto-ducking + `loudnorm` -14 LUFS).
  - `ig_cover_generate` (Pillow 9:16, 4:5 y 1:1 con zonas seguras).
  - `ig_radar_manage` (`data/radar.json` + Obscura + `swipe_analyzer` con respaldo de corruptos).
  - `ig_motion_presets` (presets propios + referencias MIT/Apache-2.0).
- [x] Registro de las 7 herramientas en `engine/__init__.py` e `instagram_server.py`.
- [x] Pruebas reales end-to-end (`tests/test_media_studio_extensions.py`: **37 PASSED / 0 FAILED**), regresión (`test_15_strategic_tools.py`: **15/15 OK**) y auditoría AST limpia.
- [x] Auditoría adversarial (árbitro) completada y todos los hallazgos HIGH/MEDIUM/LOW corregidos (incluyendo escape `json.dumps()` en `obscura_instagram.py`).
- [x] Investigación comparativa de arquitectura Fase 2 (Web App local vs Tauri v2 vs Electron vs WebView2).

- [x] Puente efímero de cookies `instagram_storage_state.json` → Netscape `cookies.txt` en `download_reference_video` (`use_session_cookies=True`, limpieza garantizada en `finally`, `tests/test_media_studio_extensions.py`: **38 PASSED / 0 FAILED**).
- [ ] Pendiente login interactivo único (`launch_instagram_login.bat`) para generar `instagram_storage_state.json` (el intento headless se colgó >60 s por posible verificación/2FA).
- [x] Fix de detección de sesión en `interactive_instagram_login.py` (ahora verifica directamente la cookie `sessionid` en `context.cookies()` además de `aria-label` ES/EN).
- [x] `instagram_storage_state.json` creado y verificado (`sessionid` + `ds_user_id` presentes, 9 cookies, conversión efímera Netscape OK con 11 líneas).
- [x] Commit `e274909`, tag `v1.1.0`, push a `origin/main`, binarios `dist/mcp_instagram-1.1.0-*` generados, workflow `Build & Release Package Distribution` (#51811528381) en **success** y Projects #3 actualizado (`v1.1.0` en `Done`, `Phase 2A`/`2B` en `Todo`).
- [x] Diagramas visuales actualizados a `v1.1.0` (42 herramientas, 6 bloques): `assets/infografia_mcp_instagram.{svg,png}` y `assets/diagrama_flujo_mcp_instagram.{svg,png}` re-renderizados en Retina 2x y verificados visualmente (`?v=1.1.0` en `README.md`/`README_EN.md`).

## Backend Core (Carousel Renderer, Multi-Account, Analytics Store & Strix CI)
- [x] `engine/carousel_renderer.py`: renderizado HTML/CSS -> PNG 1080x1350 (4:5 exacto, `device_scale_factor=1`) vía Playwright Chromium headless, 4 tipos de slide (`cover`, `content`, `summary`, `cta`), 3 temas (`dark_editorial`, `clean_light`, `bold_gradient`), escape XSS estricto (`html.escape`), bloqueo de red externa (`page.route`), validación de hex/conteo/ruta segura y certificación REA opcional (`rea_audit_creative_asset(asset_type="carousel")`).
- [x] `engine/accounts.py`: aislamiento multi-cuenta bajo `accounts/<slug>/` con `active.json`, regex estricto `^[a-z0-9][a-z0-9_-]{0,31}$`, auto-provisión de `default` copiando `templates/voice.md` sin borrar el original, 11 rutas aisladas en `get_account_paths`, actualización de voz y guardias en `delete_account`.
- [x] `engine/analytics_store.py`: almacén SQLite parametrizado (`profile_snapshots`, `reel_metrics`) con cierre explícito (`contextlib.closing`), cálculo automático de mediana y outliers, KPIs en `get_analytics_summary` y exportación CSV `utf-8-sig` con mitigación de formula injection (`=+-@\t\r`).
- [x] `.github/workflows/strix_security_audit.yml`: auditoría bajo demanda (`workflow_dispatch`, sin Docker local) con `static-security` (`compileall`, `bandit -ll`, `pip-audit`) y `strix-redteam` opcional (`usestrix/strix`, omitido limpiamente si falta `LLM_API_KEY`).
- [x] Verificación completa: `py_compile`, `verify_ast_clean.py` (0 referencias indefinidas en los 3 módulos), `yaml.safe_load` del workflow y suite E2E (incluyendo render real de 4 slides + 2 temas extra certificados `CERTIFICADO` por REA).

## Backend Web FastAPI & SSE (`web/backend/`) — 2026-12-25
- [x] `web/backend/__init__.py` y `web/backend/requirements.txt` (`fastapi`, `uvicorn`, `python-multipart`, `pydantic`).
- [x] `web/backend/jobs.py`: gestor thread-safe de trabajos asíncronos con buffer de logs acotado (200), retención máxima (100 finalizados), timestamps `Europe/Madrid` con fallback y streaming SSE (`progress`, `done`, `error`, heartbeat 15s).
- [x] `web/backend/main.py`: API FastAPI v1.2.0 con 46 endpoints `/api/*` (50 rutas con OpenAPI/docs), CORS estricto localhost (`5173`/`8765`), cabeceras de seguridad (`nosniff`, `DENY`, `no-referrer`), servidor multimedia seguro `/api/media/{bucket}/{rel_path}` con whitelist y anti-traversal (`is_relative_to`), importaciones perezosas alineadas con `engine.accounts` (`accounts/`), `engine.carousel_renderer` y `engine.analytics_store` (lista `reels` en `record_reel_metrics` y `table` `all|snapshots|reels` en `export_analytics_csv`), SPA fallback para `web/frontend/dist`.
- [x] Verificación: `py_compile`, `verify_ast_clean.py` (0 referencias indefinidas en los 3 módulos) y `scratch/verify_web_backend.py` (`ALL_BACKEND_CHECKS_PASSED`).

## Frontend Web React + Vite + Tailwind (`web/frontend/`) — 2026-12-25
- [x] Inicialización del proyecto en `web/frontend/` (`package.json`, `vite.config.js` con proxy `/api` → `http://127.0.0.1:8765`, `postcss.config.js`, `tailwind.config.js` v3 con paleta dark editorial, `index.html`, `src/index.css`).
- [x] Componentes base reutilizables: `src/api.js` (wrapper fetch + SSE EventSource + `resolveMediaUrl`), `Badge.jsx`, `Toast.jsx`, `JobDrawer.jsx` (progreso SSE en tiempo real + logs + enlaces de descarga), `Sidebar.jsx` (colapsable `240px`/`72px`), `TopBar.jsx` (selector cuenta activa, pill jobs en vivo, dot Doctor).
- [x] 7 vistas completas conectadas al contrato real de `web/backend/main.py` y `engine/*`:
  - `ReelsStudio.jsx` (voces Edge TTS + `<audio controls>`, descarga `yt-dlp` con `use_session_cookies`, build/render SSE con `script_text`/`cta_text`/`project_dir`, galería `exports`/`audio_mixes`/`voice_previews`).
  - `CoversCarousels.jsx` (Portada Rápida Pillow `format_type` + maqueta CSS con Zona Segura Grid IG 1:1 + badge `REA Certified`, Carrusel Multi-Lámina 4:5 Playwright + REA con progreso SSE y miniaturas `slides_media`, galería `covers` + `carousels`).
  - `RadarView.jsx` (alta/borrado `@handle`, tabla leyendo `last_scan`, escaneo SSE con auto-refresco, top outliers `multiplo_outlier` y descarga 1-clic `yt-dlp`).
  - `StrategyCopy.jsx` (Evaluador de ganchos gauge `/100`, humanizador + detector IA 5 pruebas, Feed Linter con vista previa móvil 125 car `"…más"` y contador `# X / 5`, Plan Semanal `calendario_semanal` y Beat Sheet `script_text`).
  - `AnalyticsView.jsx` (`GET /api/analytics`, KPIs, gráfico SVG de barras + línea de tendencia, snapshot manual, tablas y exportación CSV).
  - `AccountsView.jsx` (grid aislado, crear/activar/eliminar, editor `voice.md` y vista previa `style_guide.md`).
  - `DoctorView.jsx` (tarjetas FFmpeg/FFprobe/HyperFrames/Whisper/Edge TTS/yt-dlp/Obscura/Playwright/`session_exists` + explorador de presets y licencias OSS).
- [x] Build de producción verificado: `npm run build` (`vite v6.4.6`) con **0 errores**, `1590 modules transformed`, `dist/index.html` generado (`2.69s`).

### Pulido QA & Auditoría Frontend (`web/frontend/`) — 2026-12-25
- [x] `src/api.js`: eliminado fallback muerto `/api/media?path=...` (`return null`) y cierre garantizado `es.close()` en listeners SSE (`done`, `completed`, `failed`, `error`).
- [x] `src/App.jsx`: `mainRef` con reset de scroll (`scrollTo(0, 0)`) al cambiar `activeView`, `evaluateDoctorHealth` basado en `doc.all_ready` + `playwright` + `doc.session_exists` (sin cortocircuito en `doc.ok`), y prioridad `is_active` en `loadAccounts`.
- [x] `RadarView.jsx`, `ReelsStudio.jsx`, `CoversCarousels.jsx`: deduplicación de jobs terminales con `useRef(new Set())` para evitar bucles de refetch por ticks SSE.
- [x] `CoversCarousels.jsx`: `bold_gradient` reemplazado por `bold_contrast` en `BG_STYLES` (Portada Rápida Pillow) y `handle` inicializado en `""` con `placeholder="@tu_cuenta"`.
- [x] `AnalyticsView.jsx`: `o.hook || o.caption || '(Sin texto)'` y badge `o.formula` en Top Outliers, formulario de snapshot ampliado (`Score` `md:col-span-3`, `Notas` `md:col-span-9`) y etiquetas X-axis sin truncar handles cortos como `@solari21`.
- [x] `AccountsView.jsx`, `TopBar.jsx`, `Sidebar.jsx`: prioridad `acc.is_active`, `whitespace-nowrap shrink-0` en `Crear perfil` y `Sidebar` `w-64` (`text-[13px]`, `whitespace-nowrap`) para evitar truncado de `"Portadas & Carruseles"`.
- [x] `DoctorView.jsx`: lectura real de `doctor?.obscura` (`ok`, `path`) y grid OSS `md:grid-cols-2` con pills de licencia `shrink-0 whitespace-nowrap`.
- [x] `StrategyCopy.jsx`: mapeo en español acentuado de métricas de ganchos (`Duración 3s`, `Audiencia / Dirección`, `Especificidad`, etc.) y detector IA.
- [x] Build de verificación: `npm run build` (`vite v6.4.6`) **0 errores**, `1590 modules transformed`, `dist/index.html` (`0.86 kB`, `3.03s`).

## Hardening Adversarial (`engine/` + Strix CI) — 2026-12-25
- [x] `engine/accounts.py`: `_ACCOUNTS_LOCK` (`threading.RLock`), `_atomic_write_text` (`mkstemp` + `fsync` + `os.replace`) para `active.json`/`account.json`/`voice.md`, `mkdir(exist_ok=False)` en `create_account`, bloqueo `is_symlink()` en `delete_account`, fallback `os.path.commonpath` + `os.path.normcase` en `_is_within_root` y límite `256 * 1024` bytes UTF-8 en `update_account_voice`.
- [x] `engine/analytics_store.py`: `_is_within_root` con `os.path.commonpath` + `os.path.normcase`, `PRAGMA journal_mode=WAL;`, `_csv_safe` ampliado contra formula injection (espacios previos, `|`, fullwidth `\uff1d/\uff0b/\uff0d/\uff20`, `\t/\r/\n`), coerción `None → 0`, validación `math.isfinite` y parseo explícito de `is_outlier` string.
- [x] `engine/carousel_renderer.py`: `_is_within_root` con `os.path.commonpath` + `os.path.normcase`, `asset_type="carousel_slide"`, `timeout=15000` en `set_content`/`screenshot`, cierre `context.close()` en `try/finally`, render atómico en `.staging_<stamp>` con limpieza en `finally`, `rea_checked` y `all_certified=None` si `certify_rea=False`.
- [x] `.github/workflows/strix_security_audit.yml`: array bash `TARGETS=()` con `"${TARGETS[@]}"`, ejecución única JSON + resumen `jq` para `bandit`/`pip-audit`, `actions/setup-python@v6` (`3.12`) en `strix-redteam`, pin `"strix-agent>=0.1,<1.0"` y retirada de `|| true` redundante.
- [x] Verificación: `py_compile`, `verify_ast_clean.py` (0 referencias indefinidas en los 3 módulos), `yaml.safe_load` y smoke script de hardening (symlink real bloqueado, WAL, CSV injection, floats no finitos, `is_outlier`, límite UTF-8 256 KB).


## Hardening Adversarial (`web/backend/jobs.py` & `web/backend/main.py`) — 2026-12-25
- [x] `web/backend/jobs.py`: `ThreadPoolExecutor(max_workers=4, thread_name_prefix="ig_studio_job")`, contador monotónico `_seq` en `JobRecord`/`JobManager` para poda ordenada de trabajos finalizados y `list_jobs`, bloqueo de sobrescritura sobre estados terminales en `update_job`, supresión de re-emisión SSE terminal en `append_log`, y `"status": "failed"` en `event: error` para `job_id` desconocido en `subscribe_sse`.
- [x] `web/backend/main.py`: middleware CSRF/cross-site (`Sec-Fetch-Site: cross-site` y `Origin` no permitido → `403` en métodos no seguros y `/api/analytics/export-csv`), estado real de `obscura` en `GET /api/doctor`, defaults `0` + `audit_score` (0..100) + validación `snap_res.get("ok")` en `POST /api/analytics/snapshot`, `style_guide_md` y `paths` en `GET /api/accounts/{slug}/files`, `BackgroundTask` de borrado del CSV temporal en `GET /api/analytics/export-csv`, `_is_rea_certified` estricto (`aprobado and veredicto == "CERTIFICADO"`), metadatos de `api_radar_scan` en `notes`, regex `_ACCOUNT_SLUG_RE` (`^[a-z0-9][a-z0-9_-]{0,31}$`) con propagación `HTTPException(400)` en `get_account_paths`, cotas `Field(...)` en modelos Pydantic, `_sanitize_output_filename` seguro y `media_url` consistente en `api_covers_generate` y `api_audio_mix`.
- [x] Verificación: `py_compile`, `verify_ast_clean.py` (0 referencias indefinidas en ambos archivos) y `.venv-web\Scripts\python.exe` `verify_backend_hardening.py` (`TESTCLIENT_CSRF=PASS`, `ALL_HARDENING_CHECKS=PASS`).
- [x] Fase 2A completa (`v1.2.0`): App Web Local Studio (`React + Vite + Tailwind` + `FastAPI` + SSE), `carousel_renderer.py`, `accounts.py`, `analytics_store.py`, `.github/workflows/strix_security_audit.yml`, **86/86 pruebas reales** (`33/33` E2E + `38/38` Media + `15/15` Strategic), QA visual navegador (**9/9 Doctor OK**, 0 errores consola/HTTP), auditoría adversarial corregida y docs actualizadas.
- [x] Roadmap reorganizado en `TODO.md`, `README.md`, `README_EN.md` y GitHub Projects #3: **Fase 2** (`2.1` Popover de color, `2.2` Fondos propios + Gemini Imagen, `2.3` Reels B-roll + Voz clonada local RTX 5080, `2.4` Publicación asistida HITL Modo B navegador) y **Fase 3** (App de escritorio `Tauri v2` / WebView2).
- [x] **Fase 2.1** completada: `web/frontend/src/components/ColorPickerPopover.jsx` integrado en *Portada Rápida* y *Carrusel Multi-Lámina 4:5* (`CoversCarousels.jsx`), build `vite` en `1.39s` (0 errores), `TODO.md` y GitHub Projects #3 actualizados a `Done`.
- [x] **Fase 2.2** completada: subida de fondos propios + generación con **Gemini Imagen** (`generate_gemini_background` REST `v1beta`), *blur* y oscurecido de contraste en Pillow (`generate_cover_image`) y Playwright (`render_carousel_pngs`), endpoints `/api/backgrounds*`, `BackgroundPicker.jsx`, **8/8 E2E PASSED**, AST limpio, build `vite` en `1.75s`.
- [x] Roadmap **Fase 2.3** actualizado con generación de imágenes local 0 € (**FLUX.1-schnell / SDXL Turbo** en RTX 5080) en `TODO.md`, `README.md`, `README_EN.md` y GitHub Projects #3 (`Phase 2.1` y `2.2` marcados como completados en ambos READMEs).
- [x] Diagramas de arquitectura y flujo actualizados a `v1.2.0` (47 herramientas, 7 bloques, Web Studio FastAPI/React/SSE, ColorPicker, Fondos/Gemini, SQLite WAL/CSV, Strix CI), re-renderizados en Retina 2x y subidos a GitHub con `?v=1.2.0`.
- [x] Añadido soporte de **imágenes de fondo (con efecto *Ken Burns*: zoom/paneo suave)** en Reels al roadmap de **Fase 2.3** (`TODO.md`, `README.md`, `README_EN.md`, GitHub Projects #3).


## 📋 Pendiente — Fase 2.3, Fase 2.4 y Fase 3
- [ ] **Fase 2.3 · Reels con B-roll / Imágenes + Imagen Local + Voz Clonada Local (0 €, RTX 5080)**
  - [ ] Vídeos de fondo / B-roll propios o libres (Pexels/Pixabay) bajo subtítulos de HyperFrames + mezcla con *ducking* `-14 LUFS`.
  - [ ] Imágenes de fondo en Reels con efecto *Ken Burns* (zoom/paneo suave y oscurecido de contraste).
  - [ ] Generación local de imágenes/fondos (0 €) con **FLUX.1-schnell** / **SDXL Turbo** en **RTX 5080 (16 GB VRAM)**.
  - [ ] Clonación de voz local (0 €) en `.venv-voice` con **F5-TTS** / **Chatterbox Multilingual** (**CUDA 12.8+** para Blackwell `sm_120`).
- [ ] **Fase 2.4 · Publicación Asistida HITL (Modo B navegador)**
  - [ ] Botón **Publicar** en Reels, Portadas y Carruseles con modal de confirmación en 2 fases (*Reel / Post / Carrusel / Story*, vista previa, copy 125 car + 5 hashtags, certificación REA y sesión `instagram_storage_state.json`).
- [ ] **Fase 3 · App de Escritorio (`Tauri v2` / WebView2)**
  - [ ] Empaquetado nativo ligero en Windows (~50–100 MB RAM frente a Electron) con sidecar Python/FFmpeg.
  - [ ] Tests E2E Playwright automatizados en CI para `web/frontend/`.

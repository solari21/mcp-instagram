# TODO & Roadmap — MCP Instagram

Tablero interactivo sincronizado con [**GitHub Projects #3 — MCP Instagram Roadmap & Development**](https://github.com/users/solari21/projects/3).

---

## ✅ Done (v1.1.0)

- [x] Bloque 6 · **Extensiones Open-Source Clean-Room del Estudio** (`engine/media_studio.py`, 7 nuevas tools → **42 herramientas** en total):
  - `ig_video_download_reference`: descarga Reels/Shorts/YouTube con `yt-dlp` (Unlicense), protección anti-SSRF, separador `--`, rutas seguras y puente efímero de cookies `instagram_storage_state.json` → Netscape (borrado garantizado en `finally`).
  - `ig_video_list_voices` + `ig_video_preview_voice`: catálogo filtrado y previsualización MP3 real con `edge-tts`.
  - `ig_video_mix_audio`: mezcla voz + música de fondo en FFmpeg con auto-ducking (`sidechaincompress`) y `loudnorm` (-14 LUFS), validación de `has_audio` y valores finitos.
  - `ig_cover_generate`: portadas PNG (`reel` 1080×1920, `carousel` 1080×1350, `square` 1080×1080) con Pillow, zonas seguras y ajuste de texto robusto.
  - `ig_radar_manage`: radar local persistente (`data/radar.json`) con `list`, `add`, `remove` y `scan` en vivo (Obscura + `swipe_analyzer`) y respaldo `.bak` ante JSON corrupto.
  - `ig_motion_presets`: catálogo propio de presets (HyperFrames/FFmpeg/Pillow) y referencias MIT/Apache-2.0/Unlicense.
- [x] Hardening `obscura_instagram.py`: escape `json.dumps(clean_handle)` en `get_profile` y `get_reels`.
- [x] Fix `interactive_instagram_login.py`: detección fiable de sesión mediante cookie `sessionid` en `context.cookies()` + `aria-label` ES/EN.
- [x] Auditoría adversarial completa (árbitro) + suite real `tests/test_media_studio_extensions.py` (**38 PASSED / 0 FAILED**), regresión `test_15_strategic_tools.py` (**15/15 OK**) y AST limpio.
- [x] `.gitignore` blindado (`NiloStudio/`, `data/radar.json`, `video_studio/{covers,audio_mixes,voice_previews}/`).
- [x] Documentación bilingüe (`README.md`, `README_EN.md`), `GUIA_USO.md`, `task.md`, `walkthrough.md` y Release `v1.1.0`.

## ✅ Done (v1.0.0)

- [x] Servidor FastMCP dual (SDK 1.x / 2.x) con **35 herramientas** tipadas y punto de entrada CLI (`mcp-instagram`).
- [x] Bloque 1 · **Obscura Stealth Engine** (6 tools): sesión persistente, perfil/reels dual JSON+DOM, auditoría en vivo y análisis de *outliers*.
- [x] Bloque 2 · **Suite Estratégica de 13 Skills** (15 tools): 26 fórmulas ES/EN, Beat Sheet WPM, linter 125 car / 5 hashtags (Meta dic 2025), humanizador 3 pasadas, detector IA 5 pruebas, carruseles, stories, DMs, comentarios, triaje, reciclaje, calendario y métricas.
- [x] Bloque 3 · **Sinergias REA v6.7.0** (4 tools): `doc_id` GraphQL Relay, catálogo móvil Android, telemetría DOM y certificación binaria `4:5`/`9:16`.
- [x] Bloque 4 · **Puente Opcional ElevenLabs** (3 tools) con degradación elegante en entorno standalone.
- [x] Bloque 5 · **Motor de Vídeo Local Gratuito** (7 tools): HyperFrames + FFmpeg + Whisper (`faster-whisper`) + Edge TTS con `lint` y certificación REA `reel_video`.
- [x] Resolución portable de recursos (`engine/_paths.py`) compatible con código fuente y paquetes `.whl` instalados.
- [x] Diagramas editoriales SVG/PNG en `assets/` (`infografia_mcp_instagram`, `diagrama_flujo_mcp_instagram`).
- [x] Empaquetado oficial (`pyproject.toml`, `MANIFEST.in`, `LICENSE`, `.env.example`, `install.bat`, `install.sh`).
- [x] Workflows CI/CD (`.github/workflows/ci.yml` y `publish_package.yml` con Node 24 y `.github/scripts/resolve_version.py`).
- [x] Release oficial `v1.0.0` con artefactos `.whl` y `.tar.gz` auditados.

---

## 📋 Todo (Fase 2 & Backlog)

- [ ] **Fase 2A · App Web Local (`React + Vite + Tailwind` + `FastAPI`)**: Interfaz intuitiva con progreso SSE/WebSockets en tiempo real reutilizando `engine/`, `obscura_instagram.py` y `rea_instagram_engine.py` (pantallas: Estudio de Reels, Portadas & Carruseles, Radar & Outliers, Estrategia & Copy, Doctor/Ajustes).
- [ ] **Fase 2B · Empaquetado Desktop (`Tauri v2`)**: Envolver la UI de Fase 2A en WebView2 nativo de Windows (~50–100 MB RAM frente a Electron) con sidecar Python/FFmpeg.
- [ ] **Renderizador de Carruseles PNG 4:5 multi-lámina**: Exportar carruseles completos HTML/CSS → PNG `1080×1350` certificados con REA.
- [ ] **Soporte Multi-Cuenta**: Perfiles aislados de `voice.md`, `style_guide.md`, `radar.json` y sesiones por cuenta.
- [ ] **Exportador Histórico de Analíticas**: Guardar evolución de métricas y *outliers* en SQLite / CSV.
- [ ] **Auditoría de Seguridad CI (Strix)**: Workflow opcional bajo demanda en `ubuntu-latest` previo a releases mayores.

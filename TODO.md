# TODO & Roadmap — MCP Instagram

Tablero interactivo sincronizado con [**GitHub Projects #3 — MCP Instagram Roadmap & Development**](https://github.com/users/solari21/projects/3).

---

## ✅ Fase 1 Completada (`v1.0.0` → `v1.2.0`)

- [x] **v1.2.0 · Web App Local Studio (`React + Vite + Tailwind` + `FastAPI` + `SSE`)**: 7 vistas completas, 46 rutas API, barra de progreso SSE en tiempo real, protección CSRF/`Sec-Fetch-Site`/`Origin` y `start_studio.bat`.
- [x] **Renderizador de Carruseles PNG 4:5 multi-lámina** (`engine/carousel_renderer.py` + `ig_carousel_render_png`): Playwright headless, 3 temas, escape XSS, staging atómico y certificación REA `carousel_slide`.
- [x] **Soporte Multi-Cuenta** (`engine/accounts.py` + `ig_account_manage`): perfiles aislados (`voice.md`, `style_guide.md`, `radar.json`, `storage_state.json`, `analytics.db`), `RLock`, escrituras atómicas `os.replace`, anti-symlink y límite de 256 KB.
- [x] **Exportador Histórico de Analíticas** (`engine/analytics_store.py` + `ig_analytics_*`): SQLite WAL + CSV UTF-8-SIG anti-inyección de fórmulas Excel.
- [x] **Auditoría de Seguridad CI (Strix)** (`.github/workflows/strix_security_audit.yml`): `workflow_dispatch` en `ubuntu-latest` (0 Docker local).
- [x] **v1.1.0 · Bloque 6 Studio OSS (`engine/media_studio.py`, 7 tools)**: `yt-dlp` (anti-SSRF + cookies efímeras Netscape), voces/previews `edge-tts`, mezcla FFmpeg con auto-ducking (`-14 LUFS`), portadas Pillow (9:16/4:5/1:1), radar local (`data/radar.json`) y presets OSS.
- [x] **v1.0.0 · Núcleo MCP Instagram**: servidor FastMCP dual (SDK 1.x / 2.x), Obscura Stealth (6), 13 Skills (15), REA v6.7.0 (4), ElevenLabs bridge (3), Vídeo Local 0 € (7), CI/CD y diagramas editoriales.
- [x] **47 herramientas FastMCP** + **86/86 pruebas reales en verde** (`33/33` E2E Studio + `38/38` Media Studio + `15/15` Strategic Tools) + QA visual en navegador real (**9/9 Doctor OK**, 0 errores consola/HTTP).

---

## 📋 Fase 2 — Evolución Creativa, Voz y Publicación HITL (Próximas Subfases)

- [x] **Fase 2.1 · Selector visual de color (Popover interactivo)**: mapa/degradado de color (clic y arrastre), paleta rápida de marca y código hexadecimal sincronizado en vivo en *Portadas* y *Carruseles* (`ColorPickerPopover.jsx`).
- [x] **Fase 2.2 · Fondos personalizados y generación con Gemini**: subir o elegir imagen de fondo propia (con *blur*/oscurecido automático de alto contraste) y generar fondos desde prompt con **Gemini Imagen** para Portadas y Carruseles (`4:5`, `9:16`, `1:1`) (`BackgroundPicker.jsx`, `generate_gemini_background`).
- [ ] **Fase 2.3 · Reels con B-roll + Generación de Imagen Local + Voz Clonada Local (0 €, RTX 5080)**:
  - Soporte de **vídeos de fondo / B-roll** e **imágenes de fondo (con efecto Ken Burns: zoom/paneo suave y oscurecido de contraste)** propios, generados en local o de banco libre (Pexels/Pixabay gratuito) bajo los subtítulos dinámicos de HyperFrames, mezclando voz + música con *ducking* `-14 LUFS`.
  - Generación de fondos/imágenes 100 % local y gratuita en **RTX 5080 (16 GB VRAM)** con **FLUX.1-schnell** / **SDXL Turbo** (alternativa 0 € al botón de Gemini Imagen, sin API ni cuotas).
  - Clonación de voz 100 % local y gratuita (`.venv-voice` con **F5-TTS** / **Chatterbox Multilingual**, PyTorch **CUDA 12.8+** para **RTX 5080 / Blackwell `sm_120`**, 16 GB VRAM), integrada como tercera opción junto a `edge-tts` y ElevenLabs.
- [ ] **Fase 2.4 · Publicación Asistida HITL (Modo B navegador)**: botón **Publicar** en Reels, Portadas y Carruseles con modal de confirmación en 2 fases (selección de formato *Reel / Post / Carrusel / Story*, vista previa, copy validado 125 car + 5 hashtags, certificación REA y confirmación explícita usando `instagram_storage_state.json`).

---

## 🖥️ Fase 3 — App de Escritorio (`Tauri v2` / WebView2)

- [ ] **Empaquetado Desktop ligero (`Tauri v2`)**: envolver la UI web completa en WebView2 nativo de Windows (~50–100 MB RAM frente a Electron) con sidecar Python/FFmpeg.
- [ ] **Tests E2E Playwright automatizados en CI** para `web/frontend/`.

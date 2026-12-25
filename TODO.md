# TODO & Roadmap — MCP Instagram

Tablero interactivo sincronizado con [**GitHub Projects #3 — MCP Instagram Roadmap & Development**](https://github.com/users/solari21/projects/3).

---

## ✅ Done (v1.2.0 — Fase 2A Completa)

- [x] **Fase 2A · App Web Local (`React + Vite + Tailwind` + `FastAPI`)**:
  - Backend `web/backend/` con **46 rutas API**, **SSE en tiempo real** (`ThreadPoolExecutor`, keepalive, cierre inmediato en errores), CORS estricto a `localhost`, middleware CSRF/`Sec-Fetch-Site`/`Origin`, servicio seguro de media (`/api/media/{bucket}/...`) y SPA estática servida en `http://127.0.0.1:8765` (`start_studio.bat`).
  - Frontend `web/frontend/` en tema oscuro editorial con **7 vistas**: *Estudio de Reels*, *Portadas & Carruseles*, *Radar & Outliers*, *Estrategia & Copy*, *Analíticas Históricas*, *Cuentas & Voz* y *Ajustes / Doctor* (**9/9 checks OK**).
- [x] **Renderizador de Carruseles PNG 4:5 multi-lámina** (`engine/carousel_renderer.py` + `ig_carousel_render_png`): HTML/CSS → PNG `1080×1350` con Playwright headless, 3 temas (`dark_editorial`, `clean_light`, `bold_gradient`), escape XSS, staging atómico y certificación REA `carousel_slide` por lámina.
- [x] **Soporte Multi-Cuenta** (`engine/accounts.py` + `ig_account_manage`): perfiles aislados (`voice.md`, `style_guide.md`, `style_profile.json`, `radar.json`, `storage_state.json`, `analytics.db`), `RLock`, escrituras atómicas `os.replace`, anti-symlink y límite de 256 KB en `voice.md`.
- [x] **Exportador Histórico de Analíticas** (`engine/analytics_store.py` + `ig_analytics_*`): SQLite WAL parametrizado (`profile_snapshots`, `reel_metrics`), rechazo de `NaN`/`Inf`, CSV `utf-8-sig` blindado contra inyección de fórmulas Excel (incluyendo `\n`, espacios iniciales, `|` y operadores *fullwidth*).
- [x] **Auditoría de Seguridad CI (Strix)** (`.github/workflows/strix_security_audit.yml`): workflow bajo demanda (`workflow_dispatch`) en `ubuntu-latest` (0 Docker local) con `compileall` + `bandit` + `pip-audit` + job condicional `usestrix/strix`.
- [x] **47 herramientas FastMCP** + **86/86 pruebas reales en verde** (`33/33` E2E Studio + `38/38` Media Studio + `15/15` Strategic Tools) + **QA visual en navegador real (0 errores consola / HTTP)** + **Auditoría adversarial completada**.

## ✅ Done (v1.1.0)

- [x] Bloque 6 · **Extensiones Open-Source Clean-Room del Estudio** (`engine/media_studio.py`, 7 tools → **42 herramientas**): `yt-dlp` (anti-SSRF + cookies efímeras Netscape), voces/previews `edge-tts`, mezcla FFmpeg con auto-ducking (-14 LUFS), portadas Pillow 9:16/4:5/1:1, radar local (`data/radar.json`) y presets OSS.
- [x] Hardening `obscura_instagram.py` (`json.dumps`) + detección de cookie `sessionid` en `interactive_instagram_login.py`.

## ✅ Done (v1.0.0)

- [x] Servidor FastMCP dual (SDK 1.x / 2.x), Obscura Stealth (6), 13 Skills (15), REA v6.7.0 (4), ElevenLabs bridge (3), Vídeo Local 0 € (7), CI/CD y diagramas editoriales.

---

## 📋 Todo (Fase 2B & Backlog Futuro)

- [ ] **Fase 2B · Empaquetado Desktop (`Tauri v2`)**: Envolver la UI de Fase 2A en WebView2 nativo de Windows (~50–100 MB RAM frente a Electron) con sidecar Python/FFmpeg.
- [ ] **Edición en lote / cola de publicación asistida** (siempre Human-in-the-Loop).
- [ ] **Tests E2E Playwright automatizados en CI** para `web/frontend/`.

# TODO & Roadmap — MCP Instagram

Tablero interactivo sincronizado con [**GitHub Projects #3 — MCP Instagram Roadmap & Development**](https://github.com/users/solari21/projects/3).

---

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
- [x] Documentación bilingüe sincronizada (`README.md` y `README_EN.md`) + `GUIA_USO.md`.
- [x] Release oficial `v1.0.0` con artefactos `.whl` y `.tar.gz` auditados.

---

## 📋 Todo (Backlog)

- [ ] **Renderizador de Carruseles PNG 4:5**: Exportar láminas HTML/CSS directamente a imágenes `1080×1350` certificadas con REA.
- [ ] **Soporte Multi-Cuenta**: Perfiles aislados de `voice.md`, `style_guide.md` y sesiones por cuenta.
- [ ] **Exportador Histórico de Analíticas**: Guardar evolución de métricas y *outliers* en SQLite / CSV.
- [ ] **Auditoría de Seguridad CI (Strix)**: Workflow opcional bajo demanda en `ubuntu-latest` previo a releases mayores.

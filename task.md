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
  - [x] Configuración segura de credenciales `credentials.json` (user: solari21 / pass: ***)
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
  - [x] Crear skill global `C:\Users\solari21.SOLARI21PC\.gemini\config\skills\instagram-automation\SKILL.md` (< 400 caracteres en descripción)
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

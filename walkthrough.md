# Resumen y Walkthrough: Servidor FastMCP Instagram & Suite Estratégica

Se ha completado la creación, adaptación técnica y despliegue del servidor **MCP Instagram** en Antigravity, adaptando las 13 skills originales del repositorio de Jake Schincariol (`Jakeschincariol/instagram-agent-skill`) y dotándolas de capacidades en vivo mediante **Obscura Stealth Browser**.

---

## 🌟 Resumen de Arquitectura

```mermaid
flowchart TD
    User["Agente / Usuario"] --> FastMCP["Servidor FastMCP 'instagram' (21 Tools)"]
    
    subgraph Live["Navegación & Extracción en Vivo"]
        FastMCP --> Obscura["obscura_instagram.py"]
        Obscura --> Engine["Obscura Stealth Engine (~25 MB RAM)"]
        Engine --> IGWeb["Instagram Web (TLS JA3/JA4 / Anti-Bot)"]
        Obscura --> StorageState["instagram_storage_state.json"]
    end

    subgraph Core["Suite Estratégica (13 Skills)"]
        FastMCP --> HookScorer["hook_scorer.py (26 Fórmulas + 5 Pruebas)"]
        FastMCP --> BeatSheet["beat_sheet.py (Temporización WPM + Bucles)"]
        FastMCP --> CaptionLinter["caption_linter.py (Feed 125 car + 5 Hashtags)"]
        FastMCP --> Humanizer["humanizer.py (3 Pasadas Anti-IA + Slop ES/EN)"]
        FastMCP --> AIDetector["ai_detector.py (Burstiness, Concreción, Voz)"]
        FastMCP --> ProfileAuditor["profile_auditor.py (Rúbrica 100 pts Fix-First)"]
        FastMCP --> SwipeAnalyzer["swipe_analyzer.py (Múltiplo Outlier vs Mediana)"]
        FastMCP --> StrategyPlanner["strategy_planner.py (Carruseles, Stories, DMs, Triaje)"]
    end
```

---

## 🛠️ Herramientas Desplegadas (21 Tools FastMCP)

### 1. Extracción y Automatización en Vivo (Obscura Stealth)
1. `instagram_check_session`: Verifica si la sesión está autenticada y analiza cookies.
2. `instagram_login`: Inicio de sesión desatendido con credenciales seguras.
3. `instagram_get_profile`: Extrae datos completos de perfil público (handle, bio, seguidores, posts, link, foto).
4. `instagram_get_reels`: Extrae los últimos reels con sus visualizaciones (plays), descripciones y enlaces.
5. `instagram_audit_live`: Extrae el perfil en vivo y calcula su puntuación /100 según la rúbrica oficial.
6. `instagram_viral_live`: Extrae los reels en vivo, calcula la mediana real y genera el *Swipe File* clasificado por ganchos.

### 2. Creación y Optimización de Contenido (Las 13 Skills Originales Adaptadas)
7. `ig_hook_score`: Puntuación de ganchos (0-100) contra 26 fórmulas y 5 pruebas empíricas.
8. `ig_beats_sheet`: Desglose temporizado del guion de Reels (WPM, pausas >4s, bucles de retención).
9. `ig_caption_lint`: Linter de publicaciones con caja de corte de 125 caracteres y tope de 5 hashtags.
10. `ig_humanize`: Limpieza de huellas de IA en 3 pasadas (invisibles, tipografía y léxico ES/EN).
11. `ig_detect_ai`: Panel de 5 pruebas heurísticas con puntuación humana de 0 a 100.
12. `ig_swipe_analyze`: Ránking de reels por múltiplo outlier ($views / mediana$).
13. `ig_profile_score`: Auditoría manual de perfil y propuesta optimizada de Nombre indexable y Bio.
14. `ig_carousel_planner`: Estructura lámina a lámina de carruseles 1080x1350 px (portada, desarrollo, resumen, CTA).
15. `ig_story_sequence`: Plan de 3 a 5 historias diarias con stickers interactivos y embudo a DM.
16. `ig_dm_sequence`: Secuencia ética de 4 mensajes privados sin prospección en frío.
17. `ig_comment_generator`: 9 marcos de comentarios con opinión y datos para los 20 min de interacción.
18. `ig_reply_triage`: Clasificación y redacción de respuestas a comentarios en 6 categorías de prioridad.
19. `ig_repurpose_content`: Reutilización de un texto largo en 1 Reel, 1 Carrusel y 3 Historias.
20. `ig_plan_week`: Calendario semanal equilibrado de 5 publicaciones y plan de interacción.
21. `ig_audit_metrics`: Diagnóstico de métricas (separa problemas de gancho, de contenido y de perfil).

---

## 🛡️ Mejoras Clave Respecto al Repositorio Original

1. **Soporte Bilingüe Nativo en Español**: En el repositorio original, el léxico de IA y las fórmulas estaban diseñadas en inglés. Hemos enriquecido `hooks.json` y `slop.json` con patrones en español (eliminando clichés como *"en el vertiginoso mundo de hoy"*, *"no es solo X sino también Y"*, saludos iniciales y falsas urgencias).
2. **Acceso Web Real con Obscura Stealth**: Frente a las limitaciones de Claude donde el usuario debía introducir capturas a mano, ahora Antigravity puede navegar sigilosamente, extraer perfiles y calcular la mediana de visualizaciones directamente.
3. **Persistencia y Control de Desafíos 2FA**:
   - `credentials.json` configurado para usuario `solari21` y contraseña protegida (`***`).
   - `launch_instagram_login.bat` disponible para completar checkpoints o 2FA una sola vez, guardando la sesión para Obscura.

---

## ⚡ Evidencias de Validación y Auditoría

- **Pruebas de Motores Algorítmicos**:
  - `hook_scorer`: Calificación de 90/100 para ganchos empíricos fuertes; detección inmediata de dealbreakers.
  - `beat_sheet`: Desglose exacto a 165 WPM con marcas de tiempo, advertencias de pausas >4s y detección de bucles.
  - `caption_linter`: Renderizado de la caja de 125 caracteres del feed, detección de exceso de hashtags (7 > 5) y hashtags genéricos (`#fyp`, `#viral`).
  - `humanizer` y `ai_detector`: Limpieza de 8 caracteres/clichés y evaluación de naturalidad humana.
  - `profile_auditor`: Puntuación de perfil /100 y priorización de fallos *fix-first*.
  - `swipe_analyzer`: Cálculo de mediana y factor outlier (8.2x).
- **Validación AST**: 100% de archivos Python auditados con `verify_ast_clean.py` arrojando `[PASS] 0 undefined references. Clean AST!`.
- **Ecosistema y Guardian**:
  - `🟢 [MCP Schemas]`: 21 esquemas JSON exportados y correspondencia 100% biunívoca en `mcp_config.json`.
  - `🟢 [GEMINI.md]`: 0 archivos detectados.
  - `AGENTS.md`: Registrada la entrada 22 con un margen libre de **367 Bytes** (23.633 B < 24.000 B CRLF).
  - Skill global canónica creada en `%USERPROFILE%\.gemini\config\skills\instagram-automation\SKILL.md`.

---

## 🔄 Incidencia Resuelta en GitHub Actions (`telegram-ai-summary-template`)

Durante la sesión se subsanó un error en el repositorio público `telegram-ai-summary-template` reportado en el workflow `full_day_summary.yml`:
- **Causa Raíz**: GitHub Actions no admite el contexto `${{ secrets }}` dentro de expresiones `if:` a nivel de job (`jobs.<job_id>.if`).
- **Solución Aplicada**:
  1. Reemplazo de la condición de nivel de job por filtro de repositorio agnóstico: `if: github.repository != 'solari21/telegram-ai-summary-template' || github.event_name != 'schedule'`.
  2. Inserción de verificación defensiva en bash dentro del paso de ejecución (`if [ -z "$TELEGRAM_STRING_SESSION" ] || [ -z "$GEMINI_API_KEY" ]; then exit 0; fi`), evitando fallos en forks no configurados.
  3. Propagación idéntica a `daily_summary.yml` y sincronización con el repositorio gemelo `reconectados-summary-bot`. Ambos repositorios comiteados y subidos a `main`.

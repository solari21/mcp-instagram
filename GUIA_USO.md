# Guía Operativa de Uso: Servidor FastMCP Instagram para @solari21

Esta guía detalla el funcionamiento, la arquitectura y los casos de uso prácticos de las **21 herramientas** integradas en el servidor FastMCP [`instagram_server.py`](file:///c:/Users/solari21.SOLARI21PC/Antigravity%20Projects/MCP%20Instagram/instagram_server.py), adaptando las 13 habilidades estratégicas de creación de contenido y combinándolas con el motor de navegación sigilosa **Obscura Stealth Browser**.

---

## 🏗️ Arquitectura del Sistema

```mermaid
flowchart TD
    User["Usuario / Agente Antigravity"] --> Server["Servidor FastMCP 'instagram' (21 Herramientas)"]

    subgraph Live["Extracción y Automatización en Vivo (Obscura Stealth)"]
        Server --> ObscuraCtrl["obscura_instagram.py"]
        ObscuraCtrl --> ObscuraBin["obscura.exe --stealth mcp (~25 MB RAM)"]
        ObscuraBin --> IG["Instagram Web (TLS JA3/JA4, Headers Reales)"]
        ObscuraCtrl --> SessionFile["instagram_storage_state.json"]
    end

    subgraph Engine["Suite de Estrategia y Algoritmos (13 Skills)"]
        Server --> Hook["hook_scorer.py (26 Fórmulas Virales)"]
        Server --> Beat["beat_sheet.py (WPM, Pausas y Bucles)"]
        Server --> Linter["caption_linter.py (Feed 125 car y 5 Hashtags)"]
        Server --> Human["humanizer.py (3 Pasadas Anti-IA)"]
        Server --> AIDetect["ai_detector.py (Panel de 5 Pruebas Heurísticas)"]
        Server --> Profile["profile_auditor.py (Rúbrica 100 Puntos)"]
        Server --> Swipe["swipe_analyzer.py (Factor Outlier vs Mediana)"]
        Server --> Strategy["strategy_planner.py (Carruseles, Stories, DMs, Triaje)"]
    end
```

---

## 🔐 Seguridad y Gestión de Sesión

> [!IMPORTANT]
> **Protección de Credenciales (Regla II.27)**:
> - Las credenciales residen en [`credentials.json`](file:///c:/Users/solari21.SOLARI21PC/Antigravity%20Projects/MCP%20Instagram/credentials.json) (`user: solari21`, contraseña protegida).
> - Este archivo está incluido en `.gitignore` para evitar cualquier filtración a repositorios remotos.
> - La sesión persistente se almacena de forma encriptada/local en `instagram_storage_state.json`. Si Instagram solicita 2FA interactivo o un checkpoint de seguridad, se ejecuta [`launch_instagram_login.bat`](file:///c:/Users/solari21.SOLARI21PC/Antigravity%20Projects/MCP%20Instagram/launch_instagram_login.bat) una sola vez para resolverlo en ventana visible.

---

## 📋 Catálogo Completo de Herramientas FastMCP (21 Tools)

### Bloque 1: Automatización y Extracción en Vivo con Obscura Stealth

| # | Herramienta FastMCP | Objetivo Práctico para `@solari21` | Prompt de Ejemplo en Antigravity | Resultado Clave Obtenido |
|:---:|:---|:---|:---|:---|
| **01** | `instagram_check_session` | Comprobar si la sesión de `@solari21` está activa sin abrir navegadores pesados. | *"Verifica si mi sesión de Instagram sigue activa en Obscura."* | Diagnóstico JSON con cookies activas (`sessionid`), usuario logueado y validez. |
| **02** | `instagram_login` | Renovación desatendedida de sesión con `credentials.json` si caduca la cookie. | *"Inicia sesión en mi cuenta `@solari21` usando mis credenciales guardadas."* | Navega con huella Chrome 124 stealth, autentica y actualiza `instagram_storage_state.json`. |
| **03** | `instagram_get_profile` | Extraer datos públicos de tu perfil o inspeccionar cuentas de referencia técnica. | *"Extrae los datos públicos actuales de mi perfil `@solari21`."* | Biografía exacta, enlace web externo, URL de foto de perfil HD, recuento de posts y seguidores. |
| **04** | `instagram_get_reels` | Obtener las reproducciones reales de tus últimos reels para auditorías. | *"Tráeme las reproducciones y enlaces de los últimos 12 reels de mi cuenta `@solari21`."* | Tabla con visualizaciones reales (plays), descripciones, URLs y fechas de publicación. |
| **05** | `instagram_audit_live` | Auditoría en vivo de tu perfil contra la rúbrica oficial de 100 puntos. | *"Audita mi perfil `@solari21` en vivo y dime mi puntuación según la rúbrica."* | Extrae tu perfil en tiempo real, puntúa sobre 100 y entrega el orden de corrección (*fix-first*). |
| **06** | `instagram_viral_live` | Extraer reels de un referente tech y detectar qué ganchos multiplican su mediana. | *"Analiza en vivo los reels de `@referente_ia` y sácame los que superan 3x su mediana."* | Descarga reels, calcula la mediana real de la cuenta y compila el *Swipe File* con fórmulas virales. |

---

### Bloque 2: Creación, Guiones y Pulido Anti-IA

| # | Herramienta FastMCP | Objetivo Práctico para `@solari21` | Prompt de Ejemplo en Antigravity | Resultado Clave Obtenido |
|:---:|:---|:---|:---|:---|
| **07** | `ig_hook_score` | Puntuar el gancho de un reel antes de grabarlo (0 a 100 pts) y detectar dealbreakers. | *"Evalúa este gancho: 'Nadie te dice que tus scripts en PowerShell van a fallar si usas python -c'."* | Puntuación numérica (ej. 90/100), fórmula identificada (#3 *Nobody Tells You*) y validación de las 5 pruebas. |
| **08** | `ig_beats_sheet` | Convertir un guion en un Beat Sheet con marcas de tiempo (165 WPM) y textos en pantalla. | *"Hazme el beat sheet de este guion sobre servidores MCP para un reel de 25 segundos."* | Tabla segundo a segundo (`0-2s: Hook`, `3-8s: Conflicto`), texto en pantalla (<6 palabras) y bucle de retención. |
| **09** | `ig_caption_lint` | Asegurar que el copy no supere los 5 hashtags (Meta dic 2025) y corte bien en feed. | *"Pasa el linter a esta descripción: 'Configura agentes en Windows. #ia #mcp #python #tech #dev #viral #fyp'."* | Previsualización de los primeros 125 caracteres visibles y alerta de exceso de hashtags o enlaces no clicables. |
| **10** | `ig_humanize` | Eliminar huellas mecánicas de IA, caracteres invisibles (U+200B) y clichés en español. | *"Humaniza este texto: 'En el vertiginoso mundo actual—es crucial sumergirse en el nuevo paradigma'."* | 3 pasadas automáticas: elimina `—`, sustituye clichés por lenguaje directo y purga unicode oculto. |
| **11** | `ig_detect_ai` | Panel de 5 pruebas para certificar si el texto suena a humano o a plantilla de LLM. | *"Comprueba la puntuación humana de este guion antes de que empiece a grabarlo."* | Mide variación de frases (*burstiness*), concreción de cifras/fechas y densidad de slop (0 a 100). |

---

### Bloque 3: Estrategia, Formatos y Carruseles

| # | Herramienta FastMCP | Objetivo Práctico para `@solari21` | Prompt de Ejemplo en Antigravity | Resultado Clave Obtenido |
|:---:|:---|:---|:---|:---|
| **12** | `ig_carousel_planner` | Diseñar un carrusel vertical 1080x1350 px (4:5) con lámina guardable y CTA. | *"Crea un carrusel de 6 diapositivas: '3 pasos para conectar agentes locales con Obscura en Windows'."* | Estructura lámina a lámina: portada (<6 palabras), 3 láminas de valor, lámina resumen guardable y CTA. |
| **13** | `ig_story_sequence` | Diseñar la secuencia diaria de 4 historias con stickers para generar conversación. | *"Prepara mis historias de hoy: estoy montando un servidor FastMCP y quiero que me escriban por privado."* | H1: contexto de trabajo, H2: sticker de encuesta binaria, H3: pantalla real, H4: caja de preguntas o llamada al DM. |
| **14** | `ig_repurpose_content` | Transformar un tutorial técnico largo, README o código en múltiples formatos. | *"Reutiliza este README de FastMCP y sácame 1 Reel, 1 Carrusel y 3 Historias para la semana."* | Desglose automático en gancho para Reel, esquema de 7 láminas para carrusel y arco de debate para stories. |
| **15** | `ig_plan_week` | Calendario semanal balanceado (5 días) y asignación del bloque de interacción. | *"Planifica mi semana: automatización con IA y agentes para desarrolladores y docentes."* | Calendario Lunes a Viernes (3 reels, 1 carrusel, 1 historia activa) y pauta de 20 min/día de interacción. |
| **16** | `ig_comment_generator` | Generar comentarios con sustancia y datos para interactuar en otras cuentas. | *"Dame 3 comentarios de valor para este post de `@creadortech` que afirma que 'los agentes de IA son lentos'."* | 3 alternativas sin frases vacías ni *"¡Gran post!"*, basadas en anécdotas reales, métricas o preguntas reflexivas. |

---

### Bloque 4: Conversión, Triaje y Métricas

| # | Herramienta FastMCP | Objetivo Práctico para `@solari21` | Prompt de Ejemplo en Antigravity | Resultado Clave Obtenido |
|:---:|:---|:---|:---|:---|
| **17** | `ig_reply_triage` | Clasificar comentarios de tus publicaciones y redactar respuestas prioritarias. | *"Clasifica estos 10 comentarios de mi último reel y redacta la respuesta a cada uno."* | Separa por categorías (`KEYWORD_LEAD`, `QUESTION`, `SUBSTANCE`, `SUPPORT`, `NOISE`) y propone respuestas directas. |
| **18** | `ig_dm_sequence` | Diseñar la secuencia de 4 mensajes privados para quien pida un recurso en comentarios. | *"Crea la secuencia de DM para quien comente 'AGENTE' solicitando mi plantilla de servidor FastMCP."* | Mensaje 1 (entrega inmediata del enlace), Mensaje 2 (seguimiento a 4 días), Mensaje 3 (seguimiento a 10 días). |
| **19** | `ig_profile_score` | Evaluar manualmente un perfil y reescribir Nombre SEO (30 car) y Biografía (150 car). | *"Audita estos datos de mi bio: 'Profesor de FP y creador de agentes IA' y reescríbelos para SEO."* | Propone nombre indexable en buscador de IG (ej. `Jesús \| Agentes IA & Python`) y bio en 3 líneas con gancho y CTA. |
| **20** | `ig_swipe_analyze` | Analizar una lista manual de reels con visualizaciones y calcular outliers. | *"Tengo estos 5 reels con visualizaciones [500k, 25k, 30k, 180k, 20k]. Haz el análisis de outliers."* | Calcula la mediana matemática base (30k), clasifica el reel de 500k como outlier de 16.7x y extrae la fórmula ganadora. |
| **21** | `ig_audit_metrics` | Diagnóstico diferencial tras publicar: saber si falló el gancho, el contenido o el perfil. | *"Mi último reel tuvo 60.000 visualizaciones pero solo 12 seguidores nuevos. Audita las métricas."* | Diagnostica que el gancho y el vídeo fueron excelentes (retención alta), pero la biografía o fijados fallaron en convertir. |

---

## 🗓️ Flujo de Trabajo Semanal Recomendado para @solari21

```mermaid
flowchart TD
    subgraph Planificacion["LUNES: Planificación y Benchmarking"]
        A1["ig_plan_week\nCalendario de 5 publicaciones"] --> A2["instagram_viral_live\nAuditar reels de referentes y alimentar Swipe File"]
    end

    subgraph Produccion["MARTES A JUEVES: Producción y Publicación"]
        B1["ig_hook_score + ig_beats_sheet\nPuntuar ganchos (>80 pts) y generar Beat Sheet"] --> B2["ig_humanize + ig_detect_ai\nEliminar slop y validar puntuación humana"]
        B2 --> B3["ig_caption_lint\nAjustar corte 125 car en feed y 5 hashtags"]
    end

    subgraph Interaccion["DIARIO: Comunidad y Conversión"]
        C1["ig_comment_generator\n20 min diarios interactuando con 10 cuentas"]
        C2["ig_reply_triage\nClasificar y responder comentarios"]
        C3["ig_dm_sequence\nEntregar recursos a leads sin spam"]
    end

    subgraph Cierre["VIERNES: Diagnóstico y Mejora"]
        D1["instagram_get_reels + ig_audit_metrics\nDiagnóstico de métricas (Gancho vs Perfil)"]
    end

    Planificacion --> Produccion --> Interaccion --> Cierre
```

---

## 💡 Ejemplos de Flujo Completo Paso a Paso

### Caso A: Crear un Reel Técnico sobre Agentes en Windows
1. **Gancho**: Usar `ig_hook_score`:
   > *"Nadie te dice que tus primeros 30 scripts de automatización van a fallar si no controlas el entorno de ejecución."* -> **Nota: 87.5/100 (Fórmula #3 - Nobody Tells You)**.
2. **Guion**: Usar `ig_beats_sheet` fijando 25 segundos y 165 WPM:
   - Segundo 0 a 2: Gancho directo a cámara.
   - Segundo 3 a 10: Mostrar en pantalla el error clásico de comillas en terminal.
   - Segundo 11 a 20: Enseñar la solución mediante el wrapper MCP.
   - Segundo 21 a 25: Llamada a la acción: *"Comenta SCRIPT y te paso el código"*.
3. **Copy**: Usar `ig_caption_lint` para verificar que el texto no se corte mal en el feed y contenga solo 4 hashtags relevantes (`#python #agentesia #windows11 #automatizacion`).
4. **Triaje tras publicar**: Cuando lleguen 20 comentarios, pasar la lista por `ig_reply_triage` para atender primero a quienes pidieron la palabra clave y a las preguntas técnicas sustanciales.

---

### Caso B: Auditoría de Perfil y Optimización para Búsquedas
1. **Extracción en vivo**: Ejecutar `instagram_audit_live` para `@solari21`.
2. **Diagnóstico**: Si el campo Nombre actual es solo tu nombre personal, el buscador de Instagram no indexa tu temática.
3. **Optimización con `ig_profile_score`**:
   - **Campo Nombre propuesto (30 caracteres)**: `Jesús | Agentes IA & Python`
   - **Línea 1 Bio**: *"Ayudo a programadores y docentes a automatizar flujos con agentes IA."*
   - **Línea 2 Bio**: *"Servidores FastMCP locales + herramientas en Windows 11."*
   - **Línea 3 Bio (CTA)**: *"Comenta AGENTE en mi último reel para la guía 👇"*

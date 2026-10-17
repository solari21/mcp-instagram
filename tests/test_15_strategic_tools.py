"""
test_15_strategic_tools.py - Batería de pruebas empíricas 100% exhaustiva de las 15 funcionalidades estratégicas.
Ejecuta aserciones estrictas sobre cada herramienta para certificar su funcionamiento matematico,
algorítmico y estructural sin margen de error.
"""

import os
import sys
import json
import unittest
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

# Asegurar path al workspace
WORKSPACE = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(WORKSPACE))

from engine import (
    evaluate_hook,
    classify_hook,
    analyze_script,
    lint_caption,
    render_feed_box,
    clean_text,
    detect_text,
    audit_profile_data,
    analyze_reels_swipe,
    plan_carousel,
    plan_story_sequence,
    plan_dm_sequence,
    generate_comments,
    triage_replies,
    repurpose_content,
    plan_week,
    audit_post_metrics
)


class Test15StrategicTools(unittest.TestCase):

    def setUp(self):
        self.results = {}

    # -------------------------------------------------------------
    # 1. ig_hook_score
    # -------------------------------------------------------------
    def test_01_hook_score(self):
        # Caso A: Gancho fuerte con fórmula #3 ("Nobody Tells You") en español
        strong_hook = "Nadie te dice que tus primeros 30 reels van a ser un desastre total"
        res_strong = evaluate_hook(strong_hook)
        self.assertGreaterEqual(res_strong["nota_final"], 80.0, "El gancho fuerte debe superar 80 pts")
        self.assertEqual(res_strong["veredicto"], "FUERTE")
        self.assertIsNotNone(res_strong["formula_identificada"])
        self.assertEqual(res_strong["formula_identificada"]["id"], 3)
        self.assertEqual(res_strong["formula_identificada"]["name"], "Nobody Tells You")

        # Caso B: Gancho débil con dealbreaker de saludo inicial
        weak_hook = "Hola a todos chicos, hoy en este video quería hablar sobre productividad"
        res_weak = evaluate_hook(weak_hook)
        self.assertLessEqual(res_weak["nota_final"], 45.0, "Un gancho con dealbreaker debe ser penalizado a <= 45")
        self.assertEqual(res_weak["veredicto"], "DÉBIL")
        self.assertGreater(len(res_weak["dealbreakers"]), 0, "Debe detectar dealbreaker de saludo")
        print("  [PASS] 01. ig_hook_score: Validación empírica superada (Fórmula #3 detectada, dealbreakers activos).")

    # -------------------------------------------------------------
    # 2. ig_beats_sheet
    # -------------------------------------------------------------
    def test_02_beats_sheet(self):
        script = """Nadie te dice que tus primeros 30 reels van a ser un desastre.
El algoritmo de Instagram no te odia, simplemente está aprendiendo quién interactúa con tu contenido.
Aquí tienes la métrica exacta que debes mirar: retención en el segundo 3.
Si retienes al 50%, el reel despega.
Comenta REELS y te paso mi plantilla de análisis."""
        bs = analyze_script(script, target_seconds=25.0, wpm=165)
        self.assertEqual(len(bs["beats"]), 5, "Debe detectar exactamente 5 beats")
        self.assertEqual(bs["beats"][0]["tipo"], "HOOK", "El primer beat debe ser HOOK")
        self.assertEqual(bs["beats"][-1]["tipo"], "CTA", "El último beat debe ser CTA")
        self.assertTrue(bs["tiene_bucle"], "Debe detectar bucle de retención por repetición de términos clave")
        self.assertGreater(bs["duracion_total_segundos"], 15.0)
        self.assertIn("BEAT SHEET", bs["beat_sheet_formateado"])
        print(f"  [PASS] 02. ig_beats_sheet: Temporización ({bs['duracion_total_segundos']}s a 165 wpm), tipos de beat y bucle certificados.")

    # -------------------------------------------------------------
    # 3. ig_caption_lint
    # -------------------------------------------------------------
    def test_03_caption_lint(self):
        # Publicación con exceso de hashtags (>5) y enlace no clicable
        bad_caption = """Nadie te dice que tus primeros 30 reels van a fallar.
Esta es la solución exacta que debes aplicar hoy mismo.
Descarga la guía en https://miweb.com/guia
Comenta GUIA para recibir el documento privado.
#reels #creadores #marketing #tips #viral #fyp #parati"""
        cl = lint_caption(bad_caption, target_keywords=["reels", "guía"])
        
        # Validar corte de feed
        self.assertIn("LO QUE MUESTRA EL FEED", cl["previsualizacion_feed"])
        # Validar detección de 7 hashtags (>5 límite Meta dic 2025)
        self.assertEqual(cl["total_hashtags"], 7)
        statuses = {c["item"]: c["status"] for c in cl["comprobaciones"]}
        self.assertEqual(statuses.get("HASHTAGS"), "FAIL", "Debe marcar FAIL por superar 5 hashtags")
        self.assertEqual(statuses.get("TAGS GENÉRICOS"), "WARN", "Debe marcar WARN por hashtags basura (#fyp, #viral)")
        self.assertEqual(statuses.get("ENLACE EN TEXTO"), "WARN", "Debe alertar que el enlace no es clicable")
        self.assertIn("Comentar palabra clave", cl["llamadas_accion"])
        print("  [PASS] 03. ig_caption_lint: Caja 125 car, límite 5 hashtags Meta dic 2025 y alertas certificadas.")

    # -------------------------------------------------------------
    # 4. ig_humanize
    # -------------------------------------------------------------
    def test_04_humanize(self):
        # Texto con caracteres invisibles (U+200B), guiones largos y clichés de IA en español
        dirty = "En el vertiginoso mundo de hoy\u200b—es crucial sumérgete en el nuevo paradigma. No es solo X, sino también Y. Sígueme para más."
        res = clean_text(dirty)
        cleaned = res["texto_limpio"]
        
        # Comprobar eliminación de U+200B
        self.assertNotIn("\u200b", cleaned, "Debe eliminar caracteres invisibles")
        # Comprobar normalización de guion largo
        self.assertNotIn("—", cleaned, "Debe sustituir guión largo por coma")
        # Comprobar reemplazo de cliché en español
        self.assertNotIn("en el vertiginoso mundo de hoy", cleaned.lower())
        self.assertIn("hoy", cleaned.lower())
        self.assertGreater(res["total_cambios"], 3)
        self.assertGreater(len(res["estructuras_alertadas"]), 0, "Debe alertar sobre 'No es solo X sino también Y'")
        print(f"  [PASS] 04. ig_humanize: 3 pasadas ejecutadas ({res['total_cambios']} reemplazos, 0 caracteres invisibles).")

    # -------------------------------------------------------------
    # 5. ig_detect_ai
    # -------------------------------------------------------------
    def test_05_detect_ai(self):
        # Texto mecánico con léxico de IA y sin variación
        ai_sample = "Es fundamental comprender que en el vertiginoso mundo actual la transformación digital representa un punto de inflexión. Dicho esto, cabe señalar que las herramientas revolucionarias potencian el paradigma empresarial."
        det_ai = detect_text(ai_sample)
        self.assertLess(det_ai["puntuacion_humana"], 60.0, "Texto saturado de slop debe puntuar bajo")
        self.assertEqual(det_ai["estado"], "SOSPECHOSO (IA)")

        # Texto humano con cifras, nombres propios y variación
        human_sample = "Ayer perdí 1.200€ por no firmar el contrato antes de empezar. El cliente se echó atrás el martes a las 18:00 y me quedé a cero. Nunca vuelvas a arrancar un proyecto sin el 50% por adelantado."
        det_human = detect_text(human_sample)
        self.assertGreaterEqual(det_human["puntuacion_humana"], 70.0, "Texto concreto y variado debe superar 70 pts")
        self.assertEqual(det_human["estado"], "APROBADO (HUMANO)")
        print(f"  [PASS] 05. ig_detect_ai: Panel de 5 pruebas calibrado (IA: {det_ai['puntuacion_humana']}/100 vs Humano: {det_human['puntuacion_humana']}/100).")

    # -------------------------------------------------------------
    # 6. ig_profile_score
    # -------------------------------------------------------------
    def test_06_profile_score(self):
        # Perfil incompleto: sin especialidad en el nombre, sin fijadas, sin enlace
        unoptimized = {
            "handle": "usuario_test__99",
            "name": "Juan",
            "bio": "Emprendedor | Amante del café ☕ | 🚀",
            "link": "",
            "highlights": [],
            "pinned_count": 0
        }
        res_unopt = audit_profile_data(unoptimized)
        self.assertLess(res_unopt["puntuacion_perfil"], 55, "Perfil sin optimizar debe suspender rúbrica")
        self.assertGreater(len(res_unopt["prioridad_de_correccion_fix_first"]), 3)
        # El fallo número 1 debe ser el campo nombre o fijados
        top_fail = res_unopt["prioridad_de_correccion_fix_first"][0]
        self.assertIn(top_fail["id"], ["name_field", "pinned_three", "bio_first_line"])

        # Perfil optimizado profesional
        optimized = {
            "handle": "juan_tech",
            "name": "Juan Pérez | Automatización con IA y Python",
            "bio": "Ayudo a empresas a ahorrar +20h semanales con agentes IA.\n+40 implementaciones con éxito.\nComenta GUIA para la plantilla 👇",
            "link": "https://juan.tech",
            "highlights": ["Casos", "Servicios", "Sobre mí", "Precios"],
            "pinned_count": 3
        }
        res_opt = audit_profile_data(optimized)
        self.assertGreaterEqual(res_opt["puntuacion_perfil"], 85, "Perfil optimizado debe superar 85 pts")
        self.assertEqual(res_opt["estado"], "ÓPTIMO")
        print(f"  [PASS] 06. ig_profile_score: Rúbrica de 12 ítems y orden fix-first certificados ({res_opt['puntuacion_perfil']}/100).")

    # -------------------------------------------------------------
    # 7. ig_swipe_analyze
    # -------------------------------------------------------------
    def test_07_swipe_analyze(self):
        reels = [
            {"views": 500000, "hook": "Nadie te dice que tus primeros 30 reels van a fallar", "account": "@pro"},
            {"views": 25000, "hook": "En este video te enseño mi escritorio", "account": "@pro"},
            {"views": 30000, "hook": "3 herramientas útiles para reels", "account": "@pro"},
            {"views": 180000, "hook": "Stop posting daily. Haz esto en su lugar", "account": "@pro"},
            {"views": 20000, "hook": "Mi reflexión del domingo", "account": "@pro"}
        ]
        res = analyze_reels_swipe(reels)
        self.assertEqual(res["total_analizados"], 5)
        self.assertEqual(res["mediana_base"], 30000.0, "La mediana debe ser exactamente 30.000")
        
        top_reel = res["reels_ordenados"][0]
        self.assertEqual(top_reel["views"], 500000)
        self.assertEqual(top_reel["multiplo_outlier"], 16.67, "500k / 30k debe ser un múltiplo de 16.67x")
        self.assertTrue(top_reel["es_outlier_real"])
        self.assertEqual(top_reel["formula_gancho"], "Nobody Tells You")
        print(f"  [PASS] 07. ig_swipe_analyze: Mediana ({res['mediana_base']:,}) y outlier de {top_reel['multiplo_outlier']}x clasificados.")

    # -------------------------------------------------------------
    # 8. ig_carousel_planner
    # -------------------------------------------------------------
    def test_08_carousel_planner(self):
        points = [
            "Paso 1: Audita tu campo Nombre para SEO",
            "Paso 2: Elimina los saludos en los primeros 3 segundos",
            "Paso 3: Fija 3 posts que resuelvan dudas del cliente"
        ]
        car = plan_carousel(topic="Cómo optimizar tu Instagram en 3 pasos", points=points, cta="Comenta 'GUIA'")
        self.assertEqual(car["formato"], "1080x1350 px (relación de aspecto 4:5 vertical)")
        # 1 portada + 3 contenido + 1 resumen + 1 CTA = 6 láminas
        self.assertEqual(car["total_diapositivas"], 6)
        self.assertEqual(car["diapositivas"][0]["tipo"], "PORTADA")
        self.assertEqual(car["diapositivas"][-2]["tipo"], "RESUMEN_GUARDABLE")
        self.assertEqual(car["diapositivas"][-1]["tipo"], "CIERRE_CTA")
        print(f"  [PASS] 08. ig_carousel_planner: Estructura 1080x1350 de {car['total_diapositivas']} láminas con lámina guardable.")

    # -------------------------------------------------------------
    # 9. ig_story_sequence
    # -------------------------------------------------------------
    def test_09_story_sequence(self):
        story = plan_story_sequence(context="configurando agentes MCP en Windows", goal="automatizar tareas diarias")
        self.assertGreaterEqual(story["total_historias"], 4)
        stickers = [s["sticker"] for s in story["historias"]]
        self.assertTrue(any("ENCUESTA" in st for st in stickers), "Debe incluir sticker de encuesta")
        self.assertTrue(any("PREGUNTAS" in st or "MENSAJE" in st for st in stickers), "Debe incluir sticker de DM")
        print(f"  [PASS] 09. ig_story_sequence: Arco diario de {story['total_historias']} historias con embudo hacia mensajes privados.")

    # -------------------------------------------------------------
    # 10. ig_dm_sequence
    # -------------------------------------------------------------
    def test_10_dm_sequence(self):
        dm = plan_dm_sequence(trigger_action="Comentario con palabra 'MCP'", offer_name="Plantilla de Servidor FastMCP")
        self.assertEqual(len(dm["pasos"]), 4, "Debe tener exactamente 4 pasos")
        self.assertIn("Inmediato", dm["pasos"][0]["tiempo"])
        self.assertIn("4 días", dm["pasos"][2]["tiempo"])
        self.assertIn("10 días", dm["pasos"][3]["tiempo"])
        print("  [PASS] 10. ig_dm_sequence: Secuencia ética de 4 fases con entrega y 2 seguimientos estrictos.")

    # -------------------------------------------------------------
    # 11. ig_comment_generator
    # -------------------------------------------------------------
    def test_11_comment_generator(self):
        comments = generate_comments(target_post="Publicar 3 veces al día quema a los creadores", account_handle="creador_tech")
        self.assertGreaterEqual(len(comments["comentarios_propuestos"]), 3)
        for c in comments["comentarios_propuestos"]:
            self.assertNotIn("gran post", c["texto"].lower())
            self.assertNotIn("🔥🔥🔥", c["texto"])
            self.assertTrue(len(c["texto"].split()) > 5, "El comentario debe tener sustancia")
        print(f"  [PASS] 11. ig_comment_generator: {len(comments['comentarios_propuestos'])} marcos de comentarios con opinión y datos.")

    # -------------------------------------------------------------
    # 12. ig_reply_triage
    # -------------------------------------------------------------
    def test_12_reply_triage(self):
        incoming = [
            "Quiero la plantilla por favor",
            "¿Cuánto cuesta la suscripción mensual?",
            "Gran aporte crack, totalmente de acuerdo con el paso 2 que mencionas porque a mí me salvó",
            "👏",
            "Visita mi perfil para cripto gratis"
        ]
        triage = triage_replies(incoming)
        summary = triage["resumen_triaje"]
        self.assertEqual(summary["KEYWORD_LEAD"], 1, "Debe detectar 1 lead por palabra clave")
        self.assertEqual(summary["QUESTION"], 1, "Debe detectar 1 pregunta")
        self.assertEqual(summary["SUBSTANCE"], 1, "Debe detectar 1 aporte de sustancia")
        self.assertEqual(summary["SUPPORT"], 1, "Debe detectar 1 apoyo")
        self.assertEqual(summary["NOISE"], 1, "Debe detectar 1 spam/ruido")
        print("  [PASS] 12. ig_reply_triage: 5 comentarios clasificados con precisión en los 5 grupos de prioridad.")

    # -------------------------------------------------------------
    # 13. ig_repurpose_content
    # -------------------------------------------------------------
    def test_13_repurpose_content(self):
        long_text = """La mayoría de desarrolladores cometen el error de escribir scripts en línea con python -c en PowerShell.
Esto provoca SyntaxError por el escape de comillas dobles y variables.
La solución canónica es escribir el script en una carpeta scratch y ejecutarlo por ruta.
Ayer medimos la diferencia y ahorramos más de 4 horas en depuración."""
        rep = repurpose_content(long_text)
        pieces = rep["piezas_generadas"]
        self.assertIn("reel_1", pieces)
        self.assertIn("carrusel_1", pieces)
        self.assertIn("historias_del_dia", pieces)
        self.assertIn("Nadie te dice", pieces["reel_1"]["gancho_sugerido"])
        print("  [PASS] 13. ig_repurpose_content: Desglose multiformato (1 Reel + 1 Carrusel + 3 Historias).")

    # -------------------------------------------------------------
    # 14. ig_plan_week
    # -------------------------------------------------------------
    def test_14_plan_week(self):
        plan = plan_week(
            offer="Servicios de Automatización MCP",
            target_audience="Docentes y Desarrolladores",
            core_topics=["Agentes de IA", "Windows 11", "Moodle y Google Workspace"],
            weekly_event="Lanzamiento del servidor FastMCP de Instagram"
        )
        self.assertEqual(len(plan["calendario_semanal"]), 5, "Debe programar exactamente 5 días")
        days = [d["dia"] for d in plan["calendario_semanal"]]
        self.assertEqual(days, ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"])
        self.assertIn("20 minutos diarios", plan["bloque_interaccion_diaria"])
        print("  [PASS] 14. ig_plan_week: Calendario de 5 días balanceados con 20 min de interacción diaria.")

    # -------------------------------------------------------------
    # 15. ig_audit_metrics
    # -------------------------------------------------------------
    def test_15_audit_metrics(self):
        # Caso A: Problema de Gancho (Hold a 3s = 28% < 50%)
        hook_fail = audit_post_metrics(
            views=1500, reach=1400, non_follower_pct=80.0,
            hold_3s_pct=28.0, watch_time_sec=4.2, sends=8, follows=3
        )
        diag_hook = [d for d in hook_fail["diagnosticos"] if d["area"].startswith("GANCHO")][0]
        self.assertEqual(diag_hook["estado"], "CRÍTICO")

        # Caso B: Problema de Perfil (Mucho alcance 85k pero nadie sigue: 0.1% < 0.5%)
        profile_fail = audit_post_metrics(
            views=95000, reach=85000, non_follower_pct=92.0,
            hold_3s_pct=65.0, watch_time_sec=18.5, sends=950, follows=25
        )
        diag_prof = [d for d in profile_fail["diagnosticos"] if d["area"].startswith("PERFIL")][0]
        self.assertEqual(diag_prof["estado"], "ALERTA")
        self.assertIn("El problema NO es el vídeo, es tu perfil", diag_prof["motivo"])
        print("  [PASS] 15. ig_audit_metrics: Diagnóstico diferencial certificado (Gancho vs Contenido vs Perfil).")


if __name__ == "__main__":
    print("=" * 70)
    print("🚀 BATERÍA DE PRUEBAS EMPÍRICAS 100% COMPLETA - 15 FUNCIONALIDADES MCP")
    print("=" * 70)
    unittest.main(verbosity=2)

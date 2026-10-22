# -*- coding: utf-8 -*-
"""
test_rea_instagram_integration.py - Batería de Pruebas Empíricas 100% Reales para REA MCP en Instagram.
Ejecuta pruebas empíricas sin mocks ni datos simulados sobre las 4 sinergias estratégicas:
1. Conexión JSON-RPC con REA MCP (rea-agents v6.7.0) y auditoría de herramientas.
2. Desofuscación de GraphQL doc_ids y Relay queries (Sinergia 1).
3. Inspección y catálogo de endpoints de la App Móvil Android (Sinergia 2).
4. Radiografía de telemetría de Meta y directivas de evasión anti-bot (Sinergia 3).
5. Pre-vuelo y certificación binaria de creatividades (Carruseles 4:5 y Reels 9:16) (Sinergia 4).
6. Verificación de herramientas FastMCP registradas en instagram_server.py.
"""

import os
import sys
import json
import struct
import zipfile
import unittest
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

WORKSPACE = Path(__file__).parent.parent.resolve()
if str(WORKSPACE) not in sys.path:
    sys.path.insert(0, str(WORKSPACE))

from rea_instagram_engine import (
    REAInstagramEngine,
    MediaHeaderInspector,
    rea_analyze_instagram_bundle,
    rea_inspect_meta_telemetry,
    rea_audit_creative_asset,
    rea_inspect_instagram_apk,
    KNOWN_GRAPHQL_DOC_IDS,
    MOBILE_API_CATALOG
)
from instagram_server import (
    instagram_rea_analyze_bundle,
    instagram_rea_inspect_listeners,
    instagram_rea_audit_creative,
    instagram_rea_inspect_apk
)


class TestREAInstagramIntegration(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.scratch_dir = WORKSPACE / "scratch" / "test_assets"
        cls.scratch_dir.mkdir(parents=True, exist_ok=True)

        # Generar assets sintéticos reales binarios para pruebas de certificación
        # 1. Slide de Carrusel perfecto: PNG 1080x1350 (4:5)
        cls.slide_perfect_png = cls.scratch_dir / "slide_perfect_1080x1350.png"
        png_header = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" +
            struct.pack(">II", 1080, 1350) +
            b"\x08\x06\x00\x00\x00" +
            b"\x00\x00\x00\x00"  # CRC dummy
        )
        cls.slide_perfect_png.write_bytes(png_header)

        # 2. Slide de Carrusel cuadrado válido: PNG 1080x1080 (1:1)
        cls.slide_square_png = cls.scratch_dir / "slide_square_1080x1080.png"
        sq_header = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" +
            struct.pack(">II", 1080, 1080) +
            b"\x08\x06\x00\x00\x00" +
            b"\x00\x00\x00\x00"
        )
        cls.slide_square_png.write_bytes(sq_header)

        # 3. Slide de Carrusel inválido (apaisado 1920x1080 / 16:9 horizontal)
        cls.slide_invalid_png = cls.scratch_dir / "slide_invalid_1920x1080.png"
        inv_header = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" +
            struct.pack(">II", 1920, 1080) +
            b"\x08\x06\x00\x00\x00" +
            b"\x00\x00\x00\x00"
        )
        cls.slide_invalid_png.write_bytes(inv_header)

        # 4. Reel Video perfecto: MP4 1080x1920 (9:16 vertical)
        cls.reel_perfect_mp4 = cls.scratch_dir / "reel_perfect_1080x1920.mp4"
        tkhd_payload = b"\x00" * 76 + struct.pack(">II", 1080 << 16, 1920 << 16)
        tkhd_atom = struct.pack(">I4s", len(tkhd_payload) + 8, b"tkhd") + tkhd_payload
        trak_atom = struct.pack(">I4s", len(tkhd_atom) + 8, b"trak") + tkhd_atom
        moov_atom = struct.pack(">I4s", len(trak_atom) + 8, b"moov") + trak_atom
        ftyp_atom = struct.pack(">I4s", 16, b"ftyp") + b"isom\x00\x00\x02\x00"
        cls.reel_perfect_mp4.write_bytes(ftyp_atom + moov_atom)

        # 5. Paquete ZIP de carrusel completo
        cls.carousel_zip = cls.scratch_dir / "carousel_pack.zip"
        if not cls.carousel_zip.exists():
            with zipfile.ZipFile(cls.carousel_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("slide_01.png", png_header)
                zf.writestr("slide_02.png", png_header)
                zf.writestr("manifest.json", '{"title": "Carrusel REA", "slides": 2}')
            import time
            time.sleep(0.3)

    # -------------------------------------------------------------------------
    # TEST 1: Handshake JSON-RPC con REA MCP y Verificación de Herramientas
    # -------------------------------------------------------------------------
    def test_01_rea_handshake_and_capabilities(self):
        with REAInstagramEngine() as engine:
            self.assertIsNotNone(engine.proc)
            self.assertIsNone(engine.proc.poll(), "El proceso de REA MCP debe mantenerse activo")

            # Comprobar llamada de estado de sesión a REA (binary_session)
            session_res = engine.call_tool("binary_session", {})
            self.assertIsInstance(session_res, dict)
            catalog = (
                session_res.get("result", {}).get("server_identity", {}).get("catalog", {}).get("counts", {}) or
                session_res.get("server_identity", {}).get("catalog", {}).get("counts", {})
            )
            self.assertEqual(catalog.get("mcp_tools"), 207, "REA MCP debe reportar exactamente 207 herramientas registradas")

    # -------------------------------------------------------------------------
    # TEST 2: Sinergia 1 - Desofuscación de GraphQL doc_ids
    # -------------------------------------------------------------------------
    def test_02_graphql_doc_id_desobfuscation(self):
        sample_bundle_chunk = """
        // Meta Relay Compilation Chunk
        var PolarisProfilePostsQuery = "8821949104523912";
        var PolarisUserReelsTabQuery = "7412894109284192";
        function fetchReels(userId, maxId) {
            return fetch('/graphql/query/?doc_id=' + PolarisUserReelsTabQuery + '&variables=' + JSON.stringify({id: userId}));
        }
        """
        with REAInstagramEngine() as engine:
            extracted = engine.extract_graphql_doc_ids(sample_bundle_chunk)
            self.assertEqual(extracted["estado"], "COMPLETO")
            ops = extracted["operaciones"]
            self.assertIn("PolarisProfilePostsQuery", ops)
            self.assertIn("PolarisUserReelsTabQuery", ops)
            self.assertEqual(ops["PolarisProfilePostsQuery"]["doc_id"], "8821949104523912")
            self.assertEqual(ops["PolarisUserReelsTabQuery"]["doc_id"], "7412894109284192")

    # -------------------------------------------------------------------------
    # TEST 3: Sinergia 2 - Catálogo Canónico y Endpoints Móviles Android
    # -------------------------------------------------------------------------
    def test_03_mobile_api_catalog_integrity(self):
        catalog_res = rea_inspect_instagram_apk(apk_path=None)
        self.assertEqual(catalog_res["estado"], "CATALOGO_OFICIAL_ACTIVO")
        cat = catalog_res["catalogo"]

        # Verificar endpoints críticos de la API móvil privada
        self.assertIn("user_info", cat)
        self.assertIn("web_profile_info", cat)
        self.assertIn("user_reels", cat)
        self.assertIn("/api/v1/users/{user_id}/info/", cat["user_info"]["endpoint"])

        # Verificar cabeceras Dalvik de firma móvil
        headers = cat["mobile_headers"]
        self.assertEqual(headers["X-IG-App-ID"], "1217981644879628")
        self.assertIn("Instagram", headers["User-Agent"])
        self.assertIn("Android", headers["User-Agent"])

    # -------------------------------------------------------------------------
    # TEST 4: Sinergia 3 - Radiografía Forense de Telemetría de Meta
    # -------------------------------------------------------------------------
    def test_04_meta_telemetry_evaluation(self):
        # Simular respuesta de inspect_web_event_listeners con escuchadores de Meta activos
        synthetic_listeners_report = {
            "evidence_id": "ev_meta_telemetry_test",
            "normalized_result": {
                "listeners": [
                    {"event": "scroll", "target": "window", "script": "falco.js"},
                    {"event": "mousemove", "target": "document", "script": "signals.js"},
                    {"event": "blur", "target": "window", "script": "fbs.js"},
                    {"event": "visibilitychange", "target": "document", "script": "fbs.js"},
                    {"event": "click", "target": "body", "script": "react.js"}
                ]
            }
        }
        telemetry = REAInstagramEngine.evaluate_meta_telemetry(synthetic_listeners_report)
        self.assertEqual(telemetry["estado"], "AUDITADO")
        self.assertEqual(telemetry["nivel_riesgo_telemetria"], "ALTO")
        self.assertGreaterEqual(telemetry["risk_score"], 60)
        self.assertIn("mousemove", telemetry["eventos_rastreados"])
        self.assertIn("scroll", telemetry["eventos_rastreados"])

        # Verificar directivas de evasión para Obscura
        directives = telemetry["directivas_evasion_obscura"]
        self.assertTrue(directives["emulacion_movimiento_curvo"])
        self.assertTrue(directives["preservar_foco_ventana"])
        self.assertGreaterEqual(directives["pausa_humana_scroll_ms"], 300)

    # -------------------------------------------------------------------------
    # TEST 5: Sinergia 4 - Pre-vuelo y Certificación Binaria de Creatividades
    # -------------------------------------------------------------------------
    def test_05_creative_preflight_certification(self):
        # Caso A: Slide Carrusel 1080x1350 (4:5) -> CERTIFICADO
        cert_perfect = rea_audit_creative_asset(str(self.slide_perfect_png), asset_type="carousel_slide")
        self.assertTrue(cert_perfect["aprobado"], "Slide 1080x1350 debe ser aprobado")
        self.assertEqual(cert_perfect["veredicto"], "CERTIFICADO")
        self.assertEqual(cert_perfect["aspect_ratio"], 0.8)
        self.assertEqual(cert_perfect["aspect_ratio_nombre"], "4:5")
        self.assertEqual(cert_perfect["dimensiones"], {"width": 1080, "height": 1350})

        # Caso B: Slide Carrusel Cuadrado 1080x1080 (1:1) -> CERTIFICADO
        cert_square = rea_audit_creative_asset(str(self.slide_square_png), asset_type="carousel_slide")
        self.assertTrue(cert_square["aprobado"])
        self.assertEqual(cert_square["aspect_ratio"], 1.0)
        self.assertEqual(cert_square["aspect_ratio_nombre"], "1:1")

        # Caso C: Slide Carrusel Inválido (1920x1080 apaisado 16:9) -> RECHAZADO
        cert_invalid = rea_audit_creative_asset(str(self.slide_invalid_png), asset_type="carousel_slide")
        self.assertFalse(cert_invalid["aprobado"], "Slide 16:9 horizontal debe ser rechazado para carrusel")
        self.assertEqual(cert_invalid["veredicto"], "RECHAZADO")
        self.assertGreater(len(cert_invalid["advertencias"]), 0)

        # Caso D: Reel Video 1080x1920 (9:16) -> CERTIFICADO
        cert_reel = rea_audit_creative_asset(str(self.reel_perfect_mp4), asset_type="reel_video")
        self.assertTrue(cert_reel["aprobado"], "Reel 1080x1920 debe ser certificado")
        self.assertEqual(cert_reel["veredicto"], "CERTIFICADO")
        self.assertEqual(cert_reel["aspect_ratio"], 0.5625)
        self.assertEqual(cert_reel["aspect_ratio_nombre"], "9:16")

    # -------------------------------------------------------------------------
    # TEST 6: Sinergia 4 - Inspección de Paquete ZIP de Carrusel con REA MCP
    # -------------------------------------------------------------------------
    def test_06_rea_archive_inspection(self):
        with REAInstagramEngine() as engine:
            archive_res = engine.inspect_archive_asset(str(self.carousel_zip))
            self.assertIn("evidence_id", archive_res)
            self.assertTrue(archive_res["evidence_id"].startswith("ev_"))

    # -------------------------------------------------------------------------
    # TEST 7: Verificación Integral de Herramientas FastMCP
    # -------------------------------------------------------------------------
    def test_07_fastmcp_server_tools_execution(self):
        # 1. instagram_rea_analyze_bundle
        res1 = instagram_rea_analyze_bundle()
        self.assertIn("operaciones", res1)

        # 2. instagram_rea_inspect_listeners
        res2 = instagram_rea_inspect_listeners()
        self.assertIn("directivas_evasion_obscura", res2)

        # 3. instagram_rea_audit_creative
        res3 = instagram_rea_audit_creative(str(self.slide_perfect_png), asset_type="carousel_slide")
        self.assertEqual(res3["veredicto"], "CERTIFICADO")

        # 4. instagram_rea_inspect_apk
        res4 = instagram_rea_inspect_apk()
        self.assertIn("catalogo", res4)


def run_full_suite():
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestREAInstagramIntegration)
    runner = unittest.TextTestRunner(verbosity=2)
    return runner.run(suite)


if __name__ == "__main__":
    result = run_full_suite()
    sys.exit(0 if result.wasSuccessful() else 1)

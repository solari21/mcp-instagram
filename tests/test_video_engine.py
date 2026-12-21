"""
tests/test_video_engine.py - Pruebas reales end-to-end del motor de vídeo local gratuito.
Sin mocks ni stubs: ejecuta FFmpeg, FFprobe, Edge TTS, Whisper (faster-whisper) y HyperFrames
para producir y certificar Reels MP4 reales 1080x1920 con audio y subtítulos palabra a palabra.
"""

import json
import sys
import unittest
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.video_engine import (
    analyze_style_references,
    build_reel_project,
    check_video_toolchain,
    generate_voiceover_edge_tts,
    init_video_studio,
    probe_media,
    render_reel_project,
)
import instagram_server


class TestVideoEngineReal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project_slug = "test-smoke-reel"
        cls.audio_project_slug = "test-user-audio-reel"
        cls.script = (
            "Ahora puedes montar reels animados gratis en tu ordenador. "
            "Solo necesitas cuatro herramientas: HyperFrames, FFmpeg, Whisper y Edge TTS. "
            "Guarda este vídeo para probarlo hoy."
        )

    def test_01_init_studio(self):
        res = init_video_studio()
        self.assertTrue(res["ok"], f"init_video_studio falló: {res}")
        for key in ("raw_videos", "style_reference", "exports", "projects"):
            self.assertTrue(Path(res["folders"][key]).is_dir(), f"Falta carpeta {key}")

    def test_02_doctor_toolchain(self):
        doc = check_video_toolchain()
        print("\n[DOCTOR]", json.dumps(doc["tools"], ensure_ascii=False, indent=2))
        self.assertTrue(doc["all_ready"], f"Toolchain incompleto: {doc}")
        for tool in ("ffmpeg", "ffprobe", "hyperframes", "edge_tts", "whisper"):
            self.assertTrue(doc["tools"][tool]["available"], f"{tool} no disponible")

    def test_03_analyze_style_references(self):
        res = analyze_style_references(write_rules=True)
        self.assertTrue(res.get("ok"), f"analyze_style_references falló: {res}")
        self.assertGreaterEqual(res["profile"]["source_count"], 1)
        self.assertTrue(Path(res["profile_path"]).is_file())
        self.assertTrue(Path(res["guide_path"]).is_file())
        pal = res["profile"]["palette"]
        self.assertIn(pal.get("theme"), ("light", "dark"))
        print(
            f"\n[STYLE] theme={pal.get('theme')} fuentes={res['profile']['source_count']} "
            f"accent={pal['accent']} avg_shot={res['profile']['pacing']['avg_shot_seconds']}s "
            f"lufs={res['profile']['pacing']['target_lufs']}"
        )

    def test_04_build_and_render_real_reel(self):
        built = build_reel_project(
            title="Motor de Vídeo Gratis Antigravity",
            script_text=self.script,
            badge="REEL TEST",
            cta_text="Guárdalo y pruébalo",
            voice="es-ES-AlvaroNeural",
            whisper_model="base",
            language="es",
            project_slug=self.project_slug,
        )
        self.assertTrue(built.get("ok"), f"build_reel_project falló: {built}")
        index_html = Path(built["index_html"])
        self.assertTrue(index_html.is_file())
        self.assertTrue(Path(built["audio_path"]).is_file())
        self.assertTrue(Path(built["subtitles_srt"]).is_file())
        self.assertGreaterEqual(
            built["word_count"],
            int(0.85 * len(self.script.split())),
            f"Cobertura de palabras insuficiente: {built}",
        )
        subs_data = json.loads(Path(built["subtitles_json"]).read_text(encoding="utf-8"))
        last_word_end = max((float(w["end"]) for w in subs_data.get("words", [])), default=0.0)
        self.assertGreaterEqual(
            last_word_end,
            0.80 * float(built["duration_sec"]),
            f"Subtítulos truncados antes del final: {last_word_end}s / {built['duration_sec']}s",
        )
        srt_text = Path(built["subtitles_srt"]).read_text(encoding="utf-8")
        self.assertGreaterEqual(srt_text.count("-->"), 4, "subtitles.srt debe tener bloques cortos de 3-4 palabras")
        self.assertIn("guarda", srt_text.lower())
        self.assertIn("hoy", srt_text.lower())

        # Validar contraste seguro y ausencia de rutas de usuario en meta.json
        html_src = index_html.read_text(encoding="utf-8")
        self.assertNotIn("background: rgba(11, 15, 26, 0.80)", html_src)
        self.assertIn("--caption-bg:", html_src)
        self.assertIn("--caption-ink:", html_src)
        meta_raw = (Path(built["project_dir"]) / "meta.json").read_text(encoding="utf-8")
        self.assertNotIn("solari21", meta_raw)
        self.assertNotIn(" && ", meta_raw)

        print(
            f"\n[BUILD] theme={built.get('style_theme')} dur={built['duration_sec']}s "
            f"words={built['word_count']} transcript={built['transcript_preview']!r}"
        )

        rendered = render_reel_project(
            project_dir=built["project_dir"],
            fps=30,
            quality="draft",
            run_lint=True,
            fail_on_lint_error=False,
        )
        print(
            f"\n[RENDER] ok={rendered.get('ok')} lint_rc={rendered.get('lint', {}).get('returncode')} "
            f"size={rendered.get('size_bytes')} muxed={rendered.get('muxed_audio_fallback')} "
            f"rea_keys={list((rendered.get('rea_audit') or {}).keys())}"
        )
        self.assertTrue(rendered.get("ok"), f"render_reel_project falló: {rendered}")
        self.assertTrue(rendered.get("lint", {}).get("ran"))
        self.assertEqual(rendered.get("lint", {}).get("returncode"), 0, f"Lint falló: {rendered.get('lint')}")
        self.assertIsInstance(rendered.get("rea_audit"), dict)
        self.assertNotIn("error", rendered["rea_audit"])
        self.assertNotIn("warning", rendered["rea_audit"])
        self.assertTrue(rendered.get("rea_certified"), f"No certificado por REA: {rendered['rea_audit']}")

        out_mp4 = Path(rendered["output_mp4"])
        self.assertTrue(out_mp4.is_file())
        self.assertGreater(out_mp4.stat().st_size, 50_000)

        probe = probe_media(str(out_mp4))
        self.assertTrue(probe["has_video"], "El MP4 final no tiene pista de vídeo")
        self.assertTrue(probe["has_audio"], "El MP4 final no tiene pista de audio")
        self.assertEqual(probe["width"], 1080)
        self.assertEqual(probe["height"], 1920)
        self.assertGreater(probe["duration_sec"], 3.0)

    def test_05_user_audio_path_flow(self):
        studio = init_video_studio()
        raw_audio = Path(studio["folders"]["raw_videos"]) / "test_voice_input.mp3"
        vo = generate_voiceover_edge_tts(
            text="Prueba de flujo con audio propio del usuario en MCP Instagram.",
            output_path=str(raw_audio),
            voice="es-ES-ElviraNeural",
        )
        self.assertTrue(vo.get("ok"), f"Edge TTS falló: {vo}")
        built = build_reel_project(
            title="Reel con Audio Propio",
            audio_path=str(raw_audio),
            hook_text="Flujo real con tu propia voz",
            badge="VOZ PROPIA",
            cta_text="Comenta tu tema",
            whisper_model="base",
            language="es",
            project_slug=self.audio_project_slug,
        )
        self.assertTrue(built.get("ok"), f"build_reel_project(audio_path) falló: {built}")
        self.assertGreater(built["word_count"], 5)
        self.assertTrue(Path(built["index_html"]).is_file())
        meta = json.loads((Path(built["project_dir"]) / "meta.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["voiceover"]["engine"], "user_audio")
        self.assertNotIn("solari21", json.dumps(meta))

    def test_06_mcp_tools_registered(self):
        expected = {
            "ig_video_doctor",
            "ig_video_init_studio",
            "ig_video_analyze_style",
            "ig_video_generate_voiceover",
            "ig_video_transcribe",
            "ig_video_build_reel",
            "ig_video_render_reel",
        }
        for name in expected:
            self.assertTrue(hasattr(instagram_server, name), f"Falta tool en instagram_server: {name}")


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""
tests/test_media_studio_extensions.py - Pruebas reales end-to-end de engine/media_studio.py.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PIL import Image, ImageDraw

from engine.media_studio import (
    _find_yt_dlp,
    _load_ttf_font,
    _storage_state_to_netscape_cookies,
    _wrap_text,
    download_reference_video,
    generate_cover_image,
    get_motion_presets,
    list_edge_tts_voices,
    manage_radar,
    mix_audio_with_ducking,
    preview_edge_tts_voice,
)
from engine.video_engine import resolve_ffmpeg_bin


def main() -> int:
    passed = 0
    failed = 0

    def check(name: str, condition: bool, detail: str = "") -> None:
        nonlocal passed, failed
        if condition:
            passed += 1
            print(f"[PASS] {name}" + (f" -> {detail}" if detail else ""))
        else:
            failed += 1
            print(f"[FAIL] {name}" + (f" -> {detail}" if detail else ""))

    with tempfile.TemporaryDirectory(prefix="mcp_ig_studio_") as tmpdir:
        tmp = Path(tmpdir)

        # 1. Presets y referencias OSS
        presets_all = get_motion_presets("all")
        check("presets_all_ok", presets_all.get("ok") and presets_all.get("total_presets", 0) >= 6, f"total={presets_all.get('total_presets')}")
        presets_audio = get_motion_presets("audio")
        check("presets_audio_filter", presets_audio.get("ok") and presets_audio.get("total_presets", 0) >= 1)
        presets_search = get_motion_presets("all", query="remotion")
        check("presets_search_remotion_note", presets_search.get("total_presets", 0) >= 1)

        # 2. Validación de seguridad en yt-dlp
        yt = _find_yt_dlp()
        check("yt_dlp_binary_found", bool(yt), str(yt))
        bad_file = download_reference_video("file:///etc/passwd", output_dir=str(tmp))
        check("yt_dlp_rejects_file_scheme", not bad_file.get("ok"))
        bad_js = download_reference_video("javascript:alert(1)", output_dir=str(tmp))
        check("yt_dlp_rejects_js_scheme", not bad_js.get("ok"))
        bad_empty = download_reference_video("", output_dir=str(tmp))
        check("yt_dlp_rejects_empty", not bad_empty.get("ok"))
        bad_loop = download_reference_video("http://127.0.0.1:8080/video.mp4", output_dir=str(tmp))
        check("yt_dlp_blocks_ssrf_loopback", not bad_loop.get("ok"))
        bad_meta = download_reference_video("http://169.254.169.254/latest/meta-data/", output_dir=str(tmp))
        check("yt_dlp_blocks_ssrf_metadata", not bad_meta.get("ok"))
        bad_creds = download_reference_video("https://user:pass@example.com/v.mp4", output_dir=str(tmp))
        check("yt_dlp_blocks_embedded_creds", not bad_creds.get("ok"))
        bad_trav = download_reference_video("https://example.com/v.mp4", output_dir=r"C:\Windows\System32\evil")
        check("yt_dlp_blocks_path_traversal", not bad_trav.get("ok"))
        # Netscape cookie conversion (temp file created cleanly, CRLF/LF injection skipped)
        fake_state = tmp / "storage_state.json"
        import json as _json
        fake_state.write_text(_json.dumps({
            "cookies": [
                {"domain": ".instagram.com", "name": "sessionid", "value": "abc123", "path": "/", "secure": True, "expires": 1900000000},
                {"domain": ".instagram.com", "name": "bad\nname", "value": "evil", "path": "/", "secure": True, "expires": -1},
            ]
        }), encoding="utf-8")
        ck_path, ck_err = _storage_state_to_netscape_cookies(fake_state)
        ck_ok = False
        if ck_path and ck_path.exists():
            txt = ck_path.read_text(encoding="utf-8")
            ck_ok = "# Netscape HTTP Cookie File" in txt and "sessionid\tabc123" in txt and "bad\nname" not in txt
            ck_path.unlink(missing_ok=True)
        check("netscape_cookie_converter_ok", ck_ok and not ck_err)

        # 3. Catálogo de voces edge-tts real
        voices_es = list_edge_tts_voices(language="es", limit=30)
        check(
            "edge_tts_list_voices_es",
            voices_es.get("ok") and voices_es.get("total_matched", 0) >= 10,
            f"matched={voices_es.get('total_matched')}, returned={voices_es.get('returned')}",
        )
        check(
            "edge_tts_has_alvaro",
            any(v["short_name"] == "es-ES-AlvaroNeural" for v in voices_es.get("voices", [])),
        )

        # 4. Previsualización real MP3 con edge-tts
        voice_mp3 = tmp / "preview_alvaro.mp3"
        prev = preview_edge_tts_voice(
            voice="es-ES-AlvaroNeural",
            text="Prueba real del estudio de Instagram con voces gratuitas.",
            output_path=str(voice_mp3),
        )
        check(
            "edge_tts_preview_mp3",
            prev.get("ok") and voice_mp3.exists() and voice_mp3.stat().st_size > 2000,
            f"bytes={voice_mp3.stat().st_size if voice_mp3.exists() else 0}",
        )

        # 5. Mezcla real con FFmpeg (música sintética + voz + ducking + loudnorm)
        ffmpeg = resolve_ffmpeg_bin()
        check("ffmpeg_resolved", bool(ffmpeg), str(ffmpeg))
        music_wav = tmp / "music_bed.wav"
        subprocess.run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", "sine=frequency=220:duration=2", str(music_wav)],
            capture_output=True,
            check=True,
        )
        video_only_mp4 = tmp / "silent_video.mp4"
        subprocess.run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=2", str(video_only_mp4)],
            capture_output=True,
            check=True,
        )
        mix_no_audio_music = mix_audio_with_ducking(str(voice_mp3), str(video_only_mp4))
        check("ffmpeg_mix_rejects_no_audio_music", not mix_no_audio_music.get("ok"))
        mix_nan = mix_audio_with_ducking(str(voice_mp3), str(music_wav), music_volume=float("nan"))
        check("ffmpeg_mix_rejects_nan", not mix_nan.get("ok"))
        mix_bad_out = mix_audio_with_ducking(str(voice_mp3), str(music_wav), output_path=r"C:\Windows\Temp\evil_mix.mp3")
        check("ffmpeg_mix_blocks_path_traversal", not mix_bad_out.get("ok"))
        mix_duck_mp3 = tmp / "mix_duck.mp3"
        mix_res = mix_audio_with_ducking(
            voice_path=str(voice_mp3),
            music_path=str(music_wav),
            output_path=str(mix_duck_mp3),
            music_volume=0.18,
            ducking=True,
            target_lufs=-14.0,
        )
        check(
            "ffmpeg_mix_ducking_ok",
            mix_res.get("ok") and mix_duck_mp3.exists() and mix_duck_mp3.stat().st_size > 5000,
            f"dur={mix_res.get('duration_seconds')}s, bytes={mix_res.get('size_bytes')}",
        )
        mix_noduck_mp3 = tmp / "mix_noduck.mp3"
        mix_noduck = mix_audio_with_ducking(
            voice_path=str(voice_mp3),
            music_path=str(music_wav),
            output_path=str(mix_noduck_mp3),
            music_volume=0.15,
            ducking=False,
            target_lufs=-14.0,
        )
        check("ffmpeg_mix_noduck_ok", mix_noduck.get("ok") and mix_noduck_mp3.exists())
        mix_missing = mix_audio_with_ducking(str(tmp / "no.mp3"), str(music_wav))
        check("ffmpeg_mix_missing_voice_error", not mix_missing.get("ok"))

        # 6. Generador real de portadas 9:16, 4:5 y 1:1
        for fmt, expected_size, style in [
            ("reel", (1080, 1920), "dark_grid"),
            ("carousel", (1080, 1350), "bold_contrast"),
            ("square", (1080, 1080), "midnight_minimal"),
        ]:
            out_png = tmp / f"cover_{fmt}.png"
            cov = generate_cover_image(
                title="5 errores que matan la retención en tus Reels",
                subtitle="Guía práctica con datos reales y sin relleno",
                format_type=fmt,
                accent_color="#22D3EE",
                bg_style=style,
                badge="GUÍA PRÁCTICA",
                footer="@solari21",
                output_path=str(out_png),
            )
            dims_ok = False
            if out_png.exists():
                with Image.open(out_png) as im:
                    dims_ok = im.size == expected_size
            check(
                f"cover_{fmt}_{style}",
                cov.get("ok") and dims_ok and out_png.stat().st_size > 10000,
                f"size={expected_size}, bytes={cov.get('size_bytes')}",
            )
        cov_bad_fmt = generate_cover_image("Titulo", format_type="banner")
        check("cover_invalid_format_rejected", not cov_bad_fmt.get("ok"))
        cov_empty = generate_cover_image("   ")
        check("cover_empty_title_rejected", not cov_empty.get("ok"))
        # _wrap_text edge cases
        dummy_im = Image.new("RGB", (600, 400))
        dummy_draw = ImageDraw.Draw(dummy_im)
        font_test = _load_ttf_font(48, bold=True)
        wrapped_one = _wrap_text(dummy_draw, "Una frase muy larga que no cabe en una sola linea", font_test, 260, max_lines=1)
        check("wrap_text_max_lines_1_ellipsis", len(wrapped_one) == 1 and wrapped_one[0].endswith("…"), repr(wrapped_one))
        wrapped_word = _wrap_text(dummy_draw, "SUPERCALIFRAGILISTICOESPIALIDOSO", font_test, 260, max_lines=3)
        w_box = dummy_draw.textbbox((0, 0), wrapped_word[0], font=font_test)
        check("wrap_text_single_word_fits", (w_box[2] - w_box[0]) <= 260, repr(wrapped_word))

        # 7. Radar local persistente aislado
        radar_file = str(tmp / "radar_test.json")
        r_list0 = manage_radar(action="list", radar_path=radar_file)
        check("radar_initial_empty", r_list0.get("ok") and r_list0.get("total") == 0)
        r_add = manage_radar(action="add", handle="@EjemploDev", category="tech", notes="Referente IA", radar_path=radar_file)
        check("radar_add_ok", r_add.get("ok") and r_add.get("account", {}).get("handle") == "ejemplodev")
        r_upd = manage_radar(action="add", handle="ejemplodev", category="ai", radar_path=radar_file)
        check("radar_update_dedup", r_upd.get("ok") and r_upd.get("status") == "updated" and r_upd.get("total") == 1)
        r_bad = manage_radar(action="add", handle="bad handle!!", radar_path=radar_file)
        check("radar_invalid_handle_rejected", not r_bad.get("ok"))
        r_rem = manage_radar(action="remove", handle="@ejemplodev", radar_path=radar_file)
        check("radar_remove_ok", r_rem.get("ok") and r_rem.get("removed") == 1 and r_rem.get("total") == 0)
        r_unk = manage_radar(action="explode", radar_path=radar_file)
        check("radar_unknown_action_rejected", not r_unk.get("ok"))
        corrupt_radar = tmp / "radar_corrupt.json"
        corrupt_radar.write_text("{broken json", encoding="utf-8")
        r_corrupt = manage_radar(action="list", radar_path=str(corrupt_radar))
        backups = list(tmp.glob("radar_corrupt.corrupt.*.bak"))
        check("radar_corrupt_creates_backup", r_corrupt.get("ok") and len(backups) == 1, f"backups={len(backups)}")
        from engine.swipe_analyzer import analyze_reels_swipe
        sw = analyze_reels_swipe([
            {"views": 1000, "hook": "Video normal uno", "account": "@a"},
            {"views": 1200, "hook": "Video normal dos", "account": "@a"},
            {"views": 15000, "hook": "5 errores que matan tu retencion", "account": "@a"},
        ])
        check("swipe_contract_keys_verified", "mediana_base" in sw and "reels_ordenados" in sw and any(r.get("es_outlier_real") for r in sw["reels_ordenados"]))

        # 8. Verificación de registro en instagram_server
        import instagram_server
        registered = [
            "ig_video_download_reference",
            "ig_video_list_voices",
            "ig_video_preview_voice",
            "ig_video_mix_audio",
            "ig_cover_generate",
            "ig_radar_manage",
            "ig_motion_presets",
        ]
        missing = [fn for fn in registered if not hasattr(instagram_server, fn)]
        check("server_registers_all_7_tools", not missing, f"missing={missing}")

    print(f"\n=== RESULTADO: {passed} PASSED / {failed} FAILED ===")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

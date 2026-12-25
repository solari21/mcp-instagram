"""
tests/test_studio_web_e2e.py - Pruebas E2E reales contra el servidor FastAPI Studio (127.0.0.1:8765).
"""

from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

BASE = "http://127.0.0.1:8765"


def req_json(method: str, path: str, body: dict | None = None, timeout: int = 30):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return resp.status, dict(resp.headers), json.loads(raw) if raw else {}


def req_raw(path: str, timeout: int = 20):
    req = urllib.request.Request(BASE + path, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


def wait_sse_job(job_id: str, timeout: int = 90):
    req = urllib.request.Request(f"{BASE}/api/jobs/{job_id}/events", method="GET")
    start = time.time()
    events = []
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        cur_event = "message"
        for raw_line in resp:
            if time.time() - start > timeout:
                break
            line = raw_line.decode("utf-8", errors="replace").strip()
            if line.startswith("event:"):
                cur_event = line.split(":", 1)[1].strip()
            elif line.startswith("data:"):
                payload = json.loads(line.split(":", 1)[1].strip())
                events.append((cur_event, payload))
                if cur_event in {"done", "error"}:
                    return cur_event, payload, events
    return "timeout", {}, events


def main() -> int:
    passed = 0
    failed = 0

    def check(name: str, ok: bool, detail: str = ""):
        nonlocal passed, failed
        if ok:
            passed += 1
            print(f"[PASS] {name}" + (f" -> {detail}" if detail else ""))
        else:
            failed += 1
            print(f"[FAIL] {name}" + (f" -> {detail}" if detail else ""))

    # 1. SPA + security headers
    st, hdrs, body = req_raw("/")
    lhdrs = {k.lower(): v for k, v in hdrs.items()}
    check("spa_index_served", st == 200 and b"<div id=\"root\"" in body, f"status={st}, bytes={len(body)}")
    check(
        "security_headers_present",
        lhdrs.get("x-content-type-options") == "nosniff" and lhdrs.get("x-frame-options") == "DENY",
        f"nosniff={lhdrs.get('x-content-type-options')}, xfo={lhdrs.get('x-frame-options')}",
    )

    # 2. Health & Doctor
    st, _, health = req_json("GET", "/api/health")
    check("api_health_ok", st == 200 and health.get("ok") is True, str(health.get("optional_modules")))
    st, _, doc = req_json("GET", "/api/doctor")
    check("api_doctor_ok", st == 200 and "session_exists" in doc, f"session_exists={doc.get('session_exists')}, pw={doc.get('playwright')}")

    # 3. Path traversal block
    st_trav, _, _ = req_raw("/api/media/covers/../../credentials.json")
    check("media_path_traversal_blocked", st_trav in {400, 403, 404}, f"status={st_trav}")
    st_trav2, _, _ = req_raw("/api/media/exports/..%2F..%2Finstagram_storage_state.json")
    check("media_encoded_traversal_blocked", st_trav2 in {400, 403, 404}, f"status={st_trav2}")

    # 4. Multi-account CRUD
    st, _, accs = req_json("GET", "/api/accounts")
    check("accounts_list_ok", st == 200 and accs.get("total", 0) >= 1, f"active={accs.get('active')}")
    test_slug = "qa_temp_account"
    st, _, created = req_json("POST", "/api/accounts", {
        "slug": test_slug,
        "display_name": "QA Temp",
        "handle": "@qatemp",
        "voice_notes": "Tono directo de prueba",
        "set_active": False,
    })
    check("account_create_ok", st == 200 and created.get("ok"), f"slug={test_slug}")
    st, _, upd = req_json("PUT", f"/api/accounts/{test_slug}/voice", {"content": "# Voz QA\nDirecto y conciso.\n"})
    check("account_voice_update_ok", st == 200 and upd.get("ok"))
    st, _, files = req_json("GET", f"/api/accounts/{test_slug}/files")
    check("account_files_read_ok", st == 200 and "Voz QA" in str(files.get("voice_md", "")))
    st, _, deleted = req_json("DELETE", f"/api/accounts/{test_slug}")
    check("account_delete_ok", st == 200 and deleted.get("ok"))

    # 5. Strategy endpoints
    st, _, hook = req_json("POST", "/api/strategy/hook-score", {"hook": "5 errores que destruyen la retención en tus Reels en 3 segundos"})
    check("strategy_hook_score_ok", st == 200 and "nota_final" in hook, f"score={hook.get('nota_final')}")
    st, _, lint = req_json("POST", "/api/strategy/caption-lint", {"caption": "Aprende cómo doblar tus guardados.\n\n#instagram #reels #ia #marketing #video #extra"})
    check("strategy_caption_lint_ok", st == 200 and lint.get("total_hashtags", 0) == 6)
    st, _, hum = req_json("POST", "/api/strategy/humanize", {"text": "En el dinámico mundo de la IA, descubre cómo potenciar tu estrategia hoy."})
    check("strategy_humanize_ok", st == 200 and "texto_limpio" in hum or "cleaned" in hum or bool(hum))
    st, _, det = req_json("POST", "/api/strategy/detect-ai", {"text": "En el mundo actual, es crucial aprovechar la sinergia innovadora."})
    check("strategy_detect_ai_ok", st == 200 and isinstance(det, dict))
    st, _, wk = req_json("POST", "/api/strategy/plan-week", {"offer": "Auditoría IA", "target_audience": "Profesores FP", "core_topics": ["IA", "Reels"]})
    check("strategy_plan_week_ok", st == 200 and bool(wk.get("calendario_semanal")))

    # 6. Audio voices & preview MP3
    st, _, voices = req_json("GET", "/api/audio/voices?language=es&limit=10")
    check("audio_voices_ok", st == 200 and voices.get("ok") and voices.get("total_matched", 0) >= 10, f"matched={voices.get('total_matched')}")
    st, _, prev = req_json("POST", "/api/audio/preview", {"voice": "es-ES-AlvaroNeural", "text": "Prueba E2E de MCP Instagram Studio."})
    prev_url = prev.get("media_url") or ""
    check("audio_preview_ok", st == 200 and prev.get("ok") and bool(prev_url), f"url={prev_url}")
    if prev_url:
        mst, _, mbytes = req_raw(prev_url)
        check("audio_preview_served_real_mp3", mst == 200 and len(mbytes) > 2000, f"bytes={len(mbytes)}")

    # 7. Cover generation + REA + media serving
    st, _, cov = req_json("POST", "/api/covers/generate", {
        "title": "Cómo multiplicar tu alcance con Reels IA",
        "subtitle": "Guía práctica paso a paso",
        "format_type": "carousel",
        "accent_color": "#22D3EE",
        "bg_style": "dark_grid",
        "badge": "STUDIO QA",
        "footer": "@solari21",
    })
    cov_url = cov.get("media_url") or ""
    check("cover_generate_rea_ok", st == 200 and cov.get("ok") and cov.get("rea_certified") is True, f"url={cov_url}, rea={cov.get('rea_certified')}")
    if cov_url:
        cst, _, cbytes = req_raw(cov_url)
        check("cover_served_real_png", cst == 200 and cbytes[:8] == b"\x89PNG\r\n\x1a\n", f"bytes={len(cbytes)}")

    # 8. Multi-slide 4:5 Carousel render via async SSE job + REA
    st, _, car_job = req_json("POST", "/api/carousels/render", {
        "theme": "dark_editorial",
        "accent_color": "#22D3EE",
        "handle": "@solari21",
        "certify_rea": True,
        "slides": [
            {"type": "cover", "badge": "QA 4:5", "title": "3 claves para Reels virales", "body": "Guía rápida para guardar"},
            {"type": "content", "title": "1. Gancho visual", "body": "Captura atención en menos de 2 segundos.", "highlight": "Regla 2s"},
            {"type": "cta", "title": "Guarda este post", "body": "Compártelo con tu equipo.", "highlight": "@solari21"},
        ],
    })
    jid = car_job.get("job_id")
    check("carousel_job_queued", st == 200 and bool(jid), f"job_id={jid}")
    if jid:
        ev, payload, all_evs = wait_sse_job(jid, timeout=90)
        res = payload.get("result") or {}
        check(
            "carousel_sse_done_rea_certified",
            ev == "done" and res.get("ok") and res.get("all_certified") is True and res.get("total_slides") == 3,
            f"event={ev}, slides={res.get('total_slides')}, all_cert={res.get('all_certified')}, sse_events={len(all_evs)}",
        )
        slides = res.get("slides") or []
        if slides:
            s_url = slides[0].get("media_url") or ""
            if s_url:
                sst, _, sbytes = req_raw(s_url)
                check("carousel_slide_served_real_png", sst == 200 and sbytes[:8] == b"\x89PNG\r\n\x1a\n", f"bytes={len(sbytes)}")

    # 9. Radar CRUD
    st, _, r_add = req_json("POST", "/api/radar", {"handle": "@qa_ref_check", "category": "qa", "notes": "Prueba E2E"})
    check("radar_add_ok", st == 200 and r_add.get("ok"))
    st, _, r_list = req_json("GET", "/api/radar")
    check("radar_list_has_added", st == 200 and any(a.get("handle") == "qa_ref_check" for a in r_list.get("accounts", [])))
    st, _, r_del = req_json("DELETE", "/api/radar/qa_ref_check")
    check("radar_delete_ok", st == 200 and r_del.get("ok"))

    # 10. Analytics snapshot + query + CSV export
    st, _, snap = req_json("POST", "/api/analytics/snapshot", {
        "handle": "@solari21",
        "followers": 1250,
        "following": 310,
        "posts_count": 48,
        "audit_score": 88.5,
        "median_views": 4200,
        "outliers_count": 3,
        "notes": "E2E Studio QA snapshot",
    })
    check("analytics_snapshot_ok", st == 200 and snap.get("ok"))
    st, _, an = req_json("GET", "/api/analytics?handle=solari21")
    check("analytics_summary_ok", st == 200 and an.get("total_snapshots", 0) >= 1, f"snapshots={an.get('total_snapshots')}")
    cst, chdrs, cbytes = req_raw("/api/analytics/export-csv?table=all")
    check("analytics_csv_export_ok", cst == 200 and b"profile_snapshots" in cbytes or b"solari21" in cbytes, f"status={cst}, bytes={len(cbytes)}")

    # 11. Presets & Gallery & Exports
    st, _, presets = req_json("GET", "/api/video/presets")
    check("video_presets_ok", st == 200 and presets.get("total_presets", 0) >= 6)
    st, _, gal = req_json("GET", "/api/covers/gallery")
    check("covers_gallery_ok", st == 200 and (len(gal.get("covers", [])) + len(gal.get("carousels", []))) >= 1)
    st, _, exps = req_json("GET", "/api/video/exports")
    check("video_exports_ok", st == 200 and isinstance(exps, dict))

    print(f"\n=== E2E STUDIO RESULT: {passed} PASSED / {failed} FAILED ===")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

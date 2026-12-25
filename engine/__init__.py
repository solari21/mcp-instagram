"""
Módulo de motores de contenido, ganchos y analítica para MCP Instagram.
"""

from .hook_scorer import evaluate_hook, classify_hook, load_formulas
from .beat_sheet import analyze_script
from .caption_linter import lint_caption, render_feed_box
from .humanizer import clean_text
from .ai_detector import detect_text
from .profile_auditor import audit_profile_data
from .swipe_analyzer import analyze_reels_swipe
from .strategy_planner import (
    plan_carousel,
    plan_story_sequence,
    plan_dm_sequence,
    generate_comments,
    triage_replies,
    repurpose_content,
    plan_week,
    audit_post_metrics
)
from .video_engine import (
    init_video_studio,
    check_video_toolchain,
    probe_media,
    generate_voiceover_edge_tts,
    transcribe_audio_whisper,
    analyze_style_references,
    load_style_profile,
    build_reel_project,
    render_reel_project,
)
from .media_studio import (
    download_reference_video,
    list_edge_tts_voices,
    preview_edge_tts_voice,
    mix_audio_with_ducking,
    generate_cover_image,
    generate_gemini_background,
    manage_radar,
    get_motion_presets,
)
from .carousel_renderer import render_carousel_pngs
from .accounts import (
    list_accounts,
    create_account,
    set_active_account,
    get_active_account,
    get_account_paths,
    update_account_voice,
    delete_account,
)
from .analytics_store import (
    init_analytics_db,
    record_profile_snapshot,
    record_reel_metrics,
    get_analytics_summary,
    export_analytics_csv,
)

__all__ = [
    "evaluate_hook",
    "classify_hook",
    "load_formulas",
    "analyze_script",
    "lint_caption",
    "render_feed_box",
    "clean_text",
    "detect_text",
    "audit_profile_data",
    "analyze_reels_swipe",
    "plan_carousel",
    "plan_story_sequence",
    "plan_dm_sequence",
    "generate_comments",
    "triage_replies",
    "repurpose_content",
    "plan_week",
    "audit_post_metrics",
    "init_video_studio",
    "check_video_toolchain",
    "probe_media",
    "generate_voiceover_edge_tts",
    "transcribe_audio_whisper",
    "analyze_style_references",
    "load_style_profile",
    "build_reel_project",
    "render_reel_project",
    "download_reference_video",
    "list_edge_tts_voices",
    "preview_edge_tts_voice",
    "mix_audio_with_ducking",
    "generate_cover_image",
    "generate_gemini_background",
    "manage_radar",
    "get_motion_presets",
    "render_carousel_pngs",
    "list_accounts",
    "create_account",
    "set_active_account",
    "get_active_account",
    "get_account_paths",
    "update_account_voice",
    "delete_account",
    "init_analytics_db",
    "record_profile_snapshot",
    "record_reel_metrics",
    "get_analytics_summary",
    "export_analytics_csv",
]

# 🚀 MCP Instagram: Professional Model Context Protocol (MCP) Server

<p align="left">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue.svg?logo=python&logoColor=white" alt="Python" height="20"></a>
  <a href="https://modelcontextprotocol.io/"><img src="https://img.shields.io/badge/MCP%20SDK-FastMCP-8A2BE2.svg" alt="MCP SDK" height="20"></a>
  <a href="https://github.com/solari21/mcp-instagram/releases"><img src="https://img.shields.io/github/v/release/solari21/mcp-instagram?logo=github&color=blue" alt="GitHub Release" height="20"></a>
  <a href="https://github.com/users/solari21/projects/3"><img src="https://img.shields.io/badge/Roadmap-Projects%20V2-orange?logo=github" alt="Roadmap Projects V2" height="20"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT" height="20"></a>
  <a href="https://github.com/solari21/mcp-instagram/pulls"><img src="https://img.shields.io/badge/PRs-welcome-brightgreen.svg" alt="PRs Welcome" height="20"></a>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-Switch-orange?style=for-the-badge&logo=readme&logoColor=white" alt="Switch to Spanish" /></a>
  &nbsp;&nbsp;
  <a href="README_EN.md"><img src="https://img.shields.io/badge/English-Active-blue?style=for-the-badge&logo=googletranslate&logoColor=white" alt="English Version" /></a>
</p>

**MCP Instagram** is an open-source server built on the **Model Context Protocol (MCP)** and **FastMCP** (dual SDK 1.x / 2.x support). It unifies **47 tools** for content strategy, live extraction via **Obscura Stealth**, defensive reverse engineering with **REA (`rea-agents@6.7.0`)**, an optional **ElevenLabs** audio bridge, a **free local (€0) 9:16 Reels production engine** (**HyperFrames + FFmpeg + Whisper + Edge TTS**), **clean-room open-source studio extensions** (`yt-dlp`, voices, auto-ducking -14 LUFS, Pillow covers, radar, presets), and **Phase 2A: Local Web Studio (`React + Vite + Tailwind` + `FastAPI` with live SSE)** including multi-slide 4:5 REA-certified carousels, multi-account isolation, SQLite/CSV analytics, and on-demand **Strix** CI security audit (`ubuntu-latest`, 0 local Docker).

Unlike opaque scraping scripts, **MCP Instagram** enforces a **Human-in-the-Loop (HITL)** philosophy: it analyzes, scores, humanizes, builds, and certifies every asset while keeping final publishing and conversations firmly under human control.

> [!TIP]
> **Full Operating Guide**: For practical examples, command tables, and weekly workflows covering all 47 tools, see **[GUIA_USO.md](./GUIA_USO.md)** (Spanish).

---

## 🌟 Why MCP Instagram? (Comparison)

| Feature / Capability | Basic scraping scripts | Loose prompt skills | 🚀 **MCP Instagram (This Project)** |
|---|:---:|:---:|:---:|
| **Integrated MCP Tools** | 1–3 | 0 (no server) | **47 typed FastMCP tools + Web Studio** |
| **Live Navigation & Extraction** | ❌ Fragile / heavy Chrome | ❌ No live data | ✅ **Obscura Stealth (~25 MB RAM, JA3/JA4 + dual JSON/DOM fallback)** |
| **Strategic Suite (13 Skills)** | ❌ No | ⚠️ Manual, English-only | ✅ **Bilingual ES/EN (26 hook formulas, Beat Sheet, /100 rubric)** |
| **Local Anti-AI Filter (€0)** | ❌ No | ⚠️ Generic | ✅ **3-pass cleaner + 5-check detector (burstiness, ES/EN slop, voice)** |
| **Meta Dec 2025 Feed Linter** | ❌ No | ❌ No | ✅ **125-char fold preview + official 5-hashtag cap** |
| **REA Reverse Engineering & Pre-flight** | ❌ Brittle CSS | ❌ No | ✅ **GraphQL Relay `doc_id`, Android API catalog, telemetry & 4:5/9:16 audit** |
| **Local 9:16 Reels Engine (€0)** | ❌ No | ❌ No | ✅ **HyperFrames + FFmpeg + Whisper + Edge TTS with `lint` & certification** |
| **Packaging & Binary Downloads** | ❌ Clone & patch | ❌ No | ✅ **Wheel (`.whl`), tarball (`.tar.gz`) & CI/CD GitHub Releases** |

---

## 🏛️ System Architecture (5 Layers)

The server is decoupled into five modular layers separating MCP clients, FastMCP routing, the four capability blocks, and local session/resource persistence:

<p align="center">
  <img src="assets/infografia_mcp_instagram.png?v=1.2.0" alt="MCP Instagram 5-Layer Modular Architecture (v1.2.0 · 47 tools + Web Studio)" width="850">
</p>

---

## 🔄 End-to-End Operational Workflow

Operational pipeline from live outlier research to a certified `1080×1920` vertical MP4 and a feed-validated caption:

<p align="center">
  <img src="assets/diagrama_flujo_mcp_instagram.png?v=1.2.0" alt="MCP Instagram End-to-End Workflow (v1.2.0 · 47 tools + Web Studio)" width="850">
</p>

---

## 🛠️ Complete Tool Catalog (47 Tools)

### Block 1 · Live Navigation & Extraction (Obscura Stealth — 6 tools)
* `instagram_check_session`: Verifies whether the active session is authenticated and inspects saved cookies.
* `instagram_login`: Unattended login with persistence to `instagram_storage_state.json`.
* `instagram_get_profile`: Fetches public profile data (name, bio, followers, following, posts, links) with dual structured-JSON + DOM fallback.
* `instagram_get_reels`: Extracts recent reels with play counts, URLs, likes, and captions.
* `instagram_audit_live`: Combines live profile extraction with the 100-point *fix-first* rubric.
* `instagram_viral_live`: Computes account median views, outlier multiples (`views / median`), and dominant hook formulas.

### Block 2 · Strategic Content Suite (13 Skills — 15 tools)
* `ig_hook_score`: Scores Reel hooks (0–100) across 5 empirical tests and 26 bilingual ES/EN formulas.
* `ig_beats_sheet`: Times scripts by WPM with on-screen text suggestions (<6 words) and retention alerts (>4 s per beat, loop detection).
* `ig_caption_lint`: Previews the 125-character feed fold and validates the official 5-hashtag cap (Meta Dec 2025).
* `ig_humanize`: Removes AI fingerprints in 3 passes (invisible unicode, straight typography, ES/EN slop lexicon).
* `ig_detect_ai`: 5-check heuristic panel (burstiness, specificity, slop density, fingerprint, voice; 0–100).
* `ig_swipe_analyze`: Swipe File builder ranked by outlier multiple over median views.
* `ig_profile_score`: Manual profile audit (12 criteria / 100 pts) with SEO Name & Bio rewrites.
* `ig_carousel_planner`: Slide-by-slide blueprint for `1080×1350` (4:5) carousels (6–10 slides).
* `ig_story_sequence`: Daily 3–5 story arc with interactive stickers and DM funnel.
* `ig_dm_sequence`: Ethical 4-message DM sequence (delivery, opener, and 2 spaced follow-ups).
* `ig_comment_generator`: 9 comment frameworks grounded in concrete opinions and data.
* `ig_reply_triage`: Classifies replies into 6 priority buckets (`KEYWORD_LEAD`, `QUESTION`, `SUBSTANCE`, `SUPPORT`, `NOISE`).
* `ig_repurpose_content`: Turns long-form copy into 1 Reel, 1 Carousel, and 3 Stories.
* `ig_plan_week`: Balanced 5-post weekly calendar plus a daily 20-minute engagement block.
* `ig_audit_metrics`: Differential diagnosis separating hook, content, and profile bottlenecks.

### Block 3 · Reverse Engineering & Binary Pre-flight (REA MCP v6.7.0 — 4 tools)
* `instagram_rea_analyze_bundle`: Deobfuscates Instagram Web JS bundles to extract active Relay/GraphQL `doc_id`s without brittle CSS classes.
* `instagram_rea_inspect_listeners`: Audits DOM telemetry event listeners and prescribes adaptive evasion settings for Obscura.
* `instagram_rea_audit_creative`: Binary header inspection (PNG/JPEG/WebP/MP4) certifying aspect ratios (`4:5`, `9:16`) and file size before posting.
* `instagram_rea_inspect_apk`: Static Android APK inspection and official mobile REST API catalog (`/api/v1/users/{id}/info/`, Dalvik headers).

### Block 4 · ElevenLabs Cross-Project Bridge (Optional — 3 tools)
* `instagram_prepare_elevenlabs_audio`: Cleans and chunks a script for ElevenLabs, estimates credits, and saves JSON to `elevenlabs_io/inbox/`.
* `instagram_stage_audio_for_elevenlabs`: Creates an NTFS hardlink (0 extra bytes) or safe copy into `ELEVENLABS_BRIDGE_DIR`.
* `instagram_list_elevenlabs_assets`: Lists scripts and audio assets inside `elevenlabs_io/{inbox,outbox}`.

### Block 5 · Free Local Video Engine (€0 — 7 tools)
* `ig_video_doctor`: Checks real availability and versions of HyperFrames, FFmpeg/FFprobe, Whisper (`faster-whisper`), and Edge TTS.
* `ig_video_init_studio`: Idempotently scaffolds `video_studio/{raw_videos,style_reference,exports,projects}/`.
* `ig_video_analyze_style`: Analyzes reference reels (8 frames for real palette/theme, FFmpeg scene cuts, LUFS loudness) and generates `style_profile.json` + `style_guide.md`.
* `ig_video_generate_voiceover`: Generates free neural MP3 voiceovers with Edge TTS (`es-ES-AlvaroNeural`, `es-ES-ElviraNeural`, etc.).
* `ig_video_transcribe`: Offline word-level transcription with `faster-whisper` (`.json` and `.srt`).
* `ig_video_build_reel`: **Single-prompt workflow** (accepts script for Edge TTS or custom/ElevenLabs `audio_path`) generating a 9:16 HyperFrames project with word-by-word captions and adaptive contrast.
* `ig_video_render_reel`: Runs `hyperframes lint` + `hyperframes render` to `1080×1920` MP4, ensures an FFmpeg audio track, and certifies the file via `rea_audit_creative_asset(asset_type="reel_video")`.

### Block 6 · Clean-Room Open-Source Studio Extensions (7 tools)
* `ig_video_download_reference`: Downloads public Instagram Reels, Shorts, or videos with `yt-dlp` (Unlicense), SSRF protection, safe output paths, and ephemeral `instagram_storage_state.json` → Netscape `cookies.txt` conversion (always deleted in `finally`).
* `ig_video_list_voices`: Lists free `edge-tts` neural voices filtered by language/locale (`es`, `es-ES`, `en`, `all`) highlighting recommended voices.
* `ig_video_preview_voice`: Generates a quick MP3 preview sample with `edge-tts` before producing a Reel.
* `ig_video_mix_audio`: Mixes voice + background music via FFmpeg with auto-ducking (`sidechaincompress`), exact-duration looping, and `loudnorm` (-14 LUFS).
* `ig_cover_generate`: Programmatic PNG cover generator via Pillow (`reel` `1080×1920`, `carousel` `1080×1350`, `square` `1080×1080`) with Instagram safe zones and 3 styles (`dark_grid`, `midnight_minimal`, `bold_contrast`).
* `ig_radar_manage`: Persistent local radar (`data/radar.json`) supporting `list`, `add`, `remove`, and live `scan` (Obscura + `swipe_analyzer`) with automatic `.bak` backup on corrupt JSON.
* `ig_motion_presets`: Original production presets (HyperFrames/FFmpeg/Pillow) plus an attributed map of compatible MIT/Apache-2.0/Unlicense open-source repositories.

### Block 7 · Phase 2A Studio: 4:5 Carousels, Multi-Account & Analytics (5 tools + Web App)
* `ig_carousel_render_png`: Renders multi-slide HTML/CSS → `1080×1350` (4:5) PNG carousels via headless Playwright with 3 themes (`dark_editorial`, `clean_light`, `bold_gradient`), XSS escaping, atomic staging, and per-slide REA `carousel_slide` certification.
* `ig_account_manage`: Isolated multi-account profiles (`voice.md`, `style_guide.md`, `style_profile.json`, `radar.json`, `storage_state.json`, `analytics.db`) with `RLock`, atomic `os.replace` writes, and symlink guards.
* `ig_analytics_summary`: Queries the WAL-mode SQLite history of profile snapshots, reel metrics, and top outliers for the active account.
* `ig_analytics_record_snapshot`: Records a profile snapshot into the active account's SQLite store.
* `ig_analytics_export_csv`: Exports snapshots/reels to UTF-8-SIG CSV hardened against Excel formula injection.

### 🖥️ Local Web App Studio (`start_studio.bat` — Phase 2A)
Launches `http://127.0.0.1:8765` with **React + Vite + Tailwind CSS + FastAPI + live SSE** (46 API routes, CSRF/`Origin` hardening, and 7 views: *Reels Studio*, *Covers & Carousels*, *Radar & Outliers*, *Strategy & Copy*, *Historical Analytics*, *Accounts & Voice*, and *Settings / Doctor* 9/9 `OK`).
```bat
start_studio.bat
```

---

## 📦 Download & Installation

### Option 1 · Direct Install from Prebuilt Binary (`.whl`) — Recommended

Download official builds from [**GitHub Releases**](https://github.com/solari21/mcp-instagram/releases) or install directly:

```bash
pip install https://github.com/solari21/mcp-instagram/releases/download/v1.2.0/mcp_instagram-1.2.0-py3-none-any.whl
```

Optional extras:
```bash
# Interactive 2FA assistant (Playwright)
pip install "mcp-instagram[interactive] @ https://github.com/solari21/mcp-instagram/releases/download/v1.0.0/mcp_instagram-1.0.0-py3-none-any.whl"
playwright install chromium

# Free local video engine (Edge TTS + Whisper)
pip install "mcp-instagram[video] @ https://github.com/solari21/mcp-instagram/releases/download/v1.0.0/mcp_instagram-1.0.0-py3-none-any.whl"
```

### Option 2 · Install from Source (Assisted Installer)

```bash
git clone https://github.com/solari21/mcp-instagram.git
cd mcp-instagram
```

* **Windows**: Run `install.bat`
* **Linux / macOS**: Run `chmod +x install.sh && ./install.sh`

### Environment Variables

Copy `.env.example` to `.env` (git-ignored):

```env
# Optional: only required for authenticated extraction or 2FA login helper
INSTAGRAM_USER="your_username"
INSTAGRAM_PASS="your_password"
INSTAGRAM_CREDS_FILE="./credentials.json"
INSTAGRAM_STORAGE_STATE_FILE="./instagram_storage_state.json"

# Optional: paths to external engines
OBSCURA_BIN_PATH="C:\path\to\obscura.exe"
ELEVENLABS_BRIDGE_DIR="C:\path\to\MCP ElevenLabs"
```

---

## 🔌 MCP Client Integration

### 1. Claude Desktop (`claude_desktop_config.json`)

```json
{
  "mcpServers": {
    "instagram": {
      "command": "mcp-instagram",
      "env": {
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

### 2. Antigravity / Cursor / Cline (`mcp_config.json`)

```json
{
  "mcpServers": {
    "instagram": {
      "command": "python",
      "args": ["-m", "instagram_server"],
      "env": {
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1"
      }
    }
  }
}
```

---

## 🔄 Continuous Integration & Distribution (CI/CD)

* **CI - Build & Lint Verification (`ci.yml`)**: Runs syntax checks (`compileall`), executes the 15-tool strategic unit test suite, builds `.whl` and `.tar.gz`, and checks metadata via `twine check dist/*` across **Ubuntu & Windows × Python 3.10 / 3.11 / 3.12**.
* **Build & Release Package Distribution (`publish_package.yml`)**: Triggered on `push` to `main`, release publication, or `workflow_dispatch`. Resolves tag/version via `.github/scripts/resolve_version.py`, prevents duplicate changelogs, builds artifacts, and uploads them via `softprops/action-gh-release@v3` (Node 24 native).

---

## 🛡️ Human-in-the-Loop Philosophy & Ethical Use

> [!NOTE]
> **Ethical Use Statement:** This server is **not intended for spam, bulk scraping, or cold DM bots**. It exists for personal editorial productivity, respectful benchmark analysis, and local video production under direct human supervision.

1. **Human Oversight**: The server drafts, scores, de-slops, and renders local assets; final publishing always remains with the human operator.
2. **Credential Safety**: `credentials.json`, `.env`, and `instagram_storage_state.json` are excluded from Git and never bundled into wheels or Releases.
3. **Platform Limits**: The linter enforces Meta's 5-hashtag cap (Dec 2025), and binary pre-flight checks target native `4:5` (`1080×1350`) and `9:16` (`1080×1920`) formats.

---

## ⚖️ Legal Disclaimer

> [!IMPORTANT]
> Developed for **educational purposes, Model Context Protocol (MCP) research, and supervised personal productivity**.
> * **No Affiliation**: Not affiliated with, endorsed by, or sponsored by Meta Platforms, Inc. or Instagram.
> * **User Responsibility**: Users are solely responsible for complying with Instagram's Terms of Service.

---

## 🗺️ Roadmap

Interactive Kanban board available at [**GitHub Projects #3 - MCP Instagram Roadmap**](https://github.com/users/solari21/projects/3) and in [`TODO.md`](./TODO.md).

### ✅ Shipped (v1.2.0 — Phase 2A Complete)
- [x] **Local Web App Studio (`React + Vite + Tailwind` + `FastAPI` + SSE)**: 7 complete views, 46 API routes, live SSE progress drawer, CSRF/`Sec-Fetch-Site`/`Origin` hardening, and `start_studio.bat`.
- [x] **Multi-Slide 4:5 Carousel PNG Renderer** (`engine/carousel_renderer.py` + `ig_carousel_render_png`): headless Playwright, 3 themes, atomic staging, and REA `carousel_slide` certification.
- [x] **Multi-Account Support** (`engine/accounts.py` + `ig_account_manage`): isolated profiles with `RLock`, atomic `os.replace` writes, and symlink guards.
- [x] **Historical Analytics Exporter** (`engine/analytics_store.py` + `ig_analytics_*`): SQLite WAL + formula-injection-safe UTF-8-SIG CSV.
- [x] **Strix CI Security Audit**: on-demand `.github/workflows/strix_security_audit.yml` on `ubuntu-latest` (0 local Docker).
- [x] **86/86 real tests passing** (`33/33` E2E Studio + `38/38` Media Studio + `15/15` Strategic Tools) + live browser QA (**0 console/HTTP errors**) + adversarial audit completed.

### ✅ Shipped (v1.1.0)
- [x] **Dual FastMCP Server (SDK 1.x / 2.x)** with **42 typed tools** and CLI entrypoint (`mcp-instagram`).
- [x] **Open-Source Studio Extensions (Block 6, 7 tools)**: `yt-dlp` with SSRF protection & ephemeral `instagram_storage_state.json` → Netscape cookies bridge, `edge-tts` voice catalog/previews, FFmpeg auto-ducking + `loudnorm` (-14 LUFS) mixing, Pillow covers (9:16, 4:5, 1:1), local radar (`data/radar.json`), and open-source presets.
- [x] **Hardening & Adversarial Audit**: `json.dumps()` escaping in `obscura_instagram.py`, `sessionid` cookie detection in `interactive_instagram_login.py`, **38/38** real E2E tests in `tests/test_media_studio_extensions.py`, and clean AST checks.

### ✅ Shipped (v1.0.0)
- [x] **Obscura Stealth Engine** (6 tools): dual JSON/DOM extraction, session persistence, and live audits/outliers.
- [x] **13-Skill Strategic Suite** (15 tools): 26 bilingual ES/EN viral formulas, Beat Sheet, 125-char / 5-hashtag linter, 3-pass humanizer, 5-check AI detector, carousels, stories, DMs, and reply triage.
- [x] **REA v6.7.0 Integration** (4 tools): GraphQL Relay `doc_id`s, Android API catalog, DOM telemetry analysis, and `4:5`/`9:16` binary certification.
- [x] **Optional ElevenLabs Bridge** (3 tools) with graceful standalone error handling.
- [x] **Free Local Video Engine** (7 tools): HyperFrames + FFmpeg + Whisper (`faster-whisper`) + Edge TTS with `lint` and REA certification.
- [x] **Official CI/CD Distribution**: `.whl` and `.tar.gz` artifacts, `install.bat`/`install.sh`, bilingual docs, and automated GitHub Releases.

### 📋 Upcoming (Phase 2 & Phase 3)
- [x] **Phase 2.1 · Interactive Color Picker Popover**: draggable color map/gradient, quick brand palette, and live-synced hex input (*Covers* & *Carousels*).
- [x] **Phase 2.2 · Custom Backgrounds + Gemini Imagen**: upload/pick custom background images (with auto blur/darken contrast scrim) and prompt-based generation via **Gemini** for Covers & Carousels.
- [ ] **Phase 2.3 · Reels with B-roll / Images + Local Image Gen + Local Voice Cloning (€0)**: custom/free B-roll videos and background images (with smooth *Ken Burns* zoom/pan) under HyperFrames captions + local background generation (**FLUX.1-schnell / SDXL Turbo**) + local voice cloning (**F5-TTS / Chatterbox Multilingual**, CUDA 12.8+ RTX 5080) mixed with `-14 LUFS` ducking.
- [ ] **Phase 2.4 · Assisted HITL Publishing (Browser Mode B)**: **Publish** button with 2-phase confirmation modal (*Reel / Post / Carousel / Story*, 125-char + 5-hashtag copy, REA check) using the local session.
- [ ] **Phase 3 · Desktop App (`Tauri v2`)**: lightweight Windows WebView2 wrapper (~50–100 MB RAM vs Electron) with Python/FFmpeg sidecar.
- [ ] **Automated Playwright E2E tests in CI** for `web/frontend/`.

---

## 🎖️ Open Source Credits

* **[Jesús Moronta](https://github.com/solari21)**: FastMCP architecture, bilingual ES/EN adaptation, Obscura Stealth integration, REA synergies, local 9:16 video engine, and release engineering.
* **[Jake Schincariol](https://github.com/Jakeschincariol)** (`instagram-agent-skill`): Methodological inspiration for the 13 strategic skills, hook catalog, 100-point profile rubric, and editorial rules.
* **[morluto/rea](https://github.com/morluto/rea)**: Reverse engineering and binary inspection framework powering the 4 forensic synergies.
* **[MCP ElevenLabs](https://github.com/elevenlabs/elevenlabs-mcp)** (`elevenlabs-mcp`): Official AI audio MCP server and integration ecosystem for voiceovers, voice cloning, sound effects (SFX), and music in Block 4.
* **[FastMCP](https://github.com/jlowin/fastmcp)**: Python framework for MCP servers.
* **HyperFrames, FFmpeg, faster-whisper, Edge TTS, yt-dlp & Pillow**: Open-source / free toolchain powering Blocks 5 & 6 local production.

---

## 📄 License

Distributed under the **MIT License**. See [LICENSE](./LICENSE) for details.

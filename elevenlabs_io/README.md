# ElevenLabs IO — MCP Instagram (`instagram`)

**Rol de integración:** Reels / Shorts (pipeline Hypit 9:16 + clónado viral)

## Estructura

- **`inbox/`**: archivos producidos por este proyecto para enviar a ElevenLabs (Audios de Reels virales, clips MP4 para video_to_music o Scribe STT).
- **`outbox/`**: audios generados por ElevenLabs listos para consumir por este proyecto (Locuciones es-ES, SFX de transición y música de fondo).

## Uso con `ELEVENLABS_MCP_BASE_PATH`

Las herramientas upstream (`speech_to_text`, `isolate_audio`, `speech_to_speech`, `video_to_music`, `upload_music_for_inpainting`) solo leen ficheros dentro de `MCP ElevenLabs\output`.

Usa las herramientas puente del MCP `elevenlabs`:

1. **Entrada hacia ElevenLabs**: `elevenlabs_stage_file(project="instagram", source_path="<archivo_en_inbox>")` → crea un hardlink NTFS (0 bytes extra) dentro de `output/_bridge/instagram/` y devuelve `staged_path`.
2. **Salida hacia este proyecto**: `elevenlabs_export_to_project(source_path="<archivo_en_output>", project="instagram")` → entrega el audio en `outbox/` con verificación SHA-256.
3. **Inspección**: `elevenlabs_scan_project_audio(project="instagram")`.

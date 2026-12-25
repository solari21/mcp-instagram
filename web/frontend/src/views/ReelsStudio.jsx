import React, { useEffect, useRef, useState } from 'react';
import {
  Clapperboard,
  Mic,
  Download,
  Play,
  Film,
  Volume2,
  Loader2,
  FolderOpen,
  Link2,
  ShieldCheck,
  RefreshCw,
  CheckCircle2,
  Sparkles,
  FileAudio,
  FileVideo,
} from 'lucide-react';
import Badge from '../components/Badge.jsx';
import { apiFetch, resolveMediaUrl, formatBytes, formatDateTime } from '../api.js';

const DEFAULT_VOICES = [
  { id: 'es-ES-AlvaroNeural', name: 'Álvaro (ES · España · Masculina)', language: 'es-ES' },
  { id: 'es-ES-ElviraNeural', name: 'Elvira (ES · España · Femenina)', language: 'es-ES' },
  { id: 'es-ES-XimenaNeural', name: 'Ximena (ES · España · Femenina)', language: 'es-ES' },
  { id: 'es-MX-JorgeNeural', name: 'Jorge (ES · México · Masculina)', language: 'es-MX' },
  { id: 'es-MX-DaliaNeural', name: 'Dalia (ES · México · Femenina)', language: 'es-MX' },
  { id: 'es-AR-TomasNeural', name: 'Tomás (ES · Argentina · Masculina)', language: 'es-AR' },
];

export default function ReelsStudio({ onStartJob, jobs = [], toast }) {
  const [title, setTitle] = useState('3 ajustes que duplican la retención');
  const [badge, setBadge] = useState('REEL LAB');
  const [cta, setCta] = useState('Guarda este Reel y comenta GUÍA');
  const [script, setScript] = useState(
    'El 80% pierde la mitad de su audiencia en 2 segundos.\nCambia tu primera frase a una cifra concreta.\nMete un corte visual cada 2.5 segundos.\nCierra con una sola llamada a la acción.',
  );
  const [voices, setVoices] = useState(DEFAULT_VOICES);
  const [voice, setVoice] = useState('es-ES-AlvaroNeural');
  const [rate, setRate] = useState('+8%');
  const [previewAudioUrl, setPreviewAudioUrl] = useState('');
  const [previewLoading, setPreviewLoading] = useState(false);

  // Reference downloader
  const [refUrl, setRefUrl] = useState('');
  const [useSessionCookies, setUseSessionCookies] = useState(true);
  const [refLoading, setRefLoading] = useState(false);

  // Build & render
  const [buildLoading, setBuildLoading] = useState(false);
  const [renderLoading, setRenderLoading] = useState(false);
  const [projectPath, setProjectPath] = useState('');
  const [buildResult, setBuildResult] = useState(null);

  // Exports gallery
  const [exportsList, setExportsList] = useState([]);
  const [exportsLoading, setExportsLoading] = useState(false);
  const processedReelJobs = useRef(new Set());

  const activeReelJob = jobs.find(
    (j) =>
      ['reel_render', 'video_render', 'video_build', 'download_reference', 'video_download'].includes(String(j.kind || j.type || '').toLowerCase()) &&
      !['completed', 'done', 'success', 'succeeded', 'failed', 'error', 'cancelled'].includes(String(j.status || '').toLowerCase()),
  );

  // Capture project_dir once when video_build finishes, and refresh exports once per completed job
  useEffect(() => {
    let shouldReloadExports = false;
    jobs.forEach((j) => {
      const kind = String(j.kind || j.type || '').toLowerCase();
      const status = String(j.status || '').toLowerCase();
      if (!j.id || processedReelJobs.current.has(j.id)) return;
      if (!['completed', 'done', 'success', 'succeeded'].includes(status)) return;

      if (kind === 'video_build' && j.result) {
        processedReelJobs.current.add(j.id);
        setBuildResult(j.result);
        const pDir = j.result.project_dir || j.result.project_path || '';
        if (pDir) setProjectPath(pDir);
      } else if (['video_render', 'reel_render', 'download_reference', 'audio_mix'].includes(kind)) {
        processedReelJobs.current.add(j.id);
        shouldReloadExports = true;
      }
    });
    if (shouldReloadExports) {
      loadExports();
    }
  }, [jobs]);

  const loadVoices = async () => {
    try {
      const data = await apiFetch('/audio/voices?language=es');
      const list = Array.isArray(data) ? data : data?.voices || data?.items || [];
      if (list.length > 0) {
        const normalized = list.map((v) => ({
          id: v.id || v.short_name || v.name || v.voice,
          name: v.label || v.friendly_name || v.name || v.short_name || v.id,
          language: v.locale || v.language || 'es',
        }));
        setVoices(normalized);
        if (!normalized.some((x) => x.id === voice)) {
          setVoice(normalized[0].id);
        }
      }
    } catch {
      // Keep fallback voice list silently so UI stays usable offline
    }
  };

  const loadExports = async () => {
    setExportsLoading(true);
    try {
      const data = await apiFetch('/video/exports');
      const items = Array.isArray(data)
        ? data
        : [
            ...(data?.exports || data?.videos || []),
            ...(data?.audio_mixes || []),
            ...(data?.voice_previews || []),
          ];
      setExportsList(items);
    } catch {
      setExportsList([]);
    } finally {
      setExportsLoading(false);
    }
  };

  useEffect(() => {
    loadVoices();
    loadExports();
  }, []);

  const handlePreviewVoice = async () => {
    if (!script.trim()) {
      toast?.warning('Guion vacío', 'Escribe un texto para escuchar la muestra de voz.');
      return;
    }
    setPreviewLoading(true);
    try {
      const sampleText = script.split('\n')[0].trim() || script.slice(0, 140);
      const res = await apiFetch('/audio/preview', {
        method: 'POST',
        body: { text: sampleText, voice, rate },
      });
      const url = resolveMediaUrl(res);
      if (url) {
        setPreviewAudioUrl(`${url}${url.includes('?') ? '&' : '?'}t=${Date.now()}`);
        toast?.success('Voz generada', `Muestra lista con ${voice}.`);
      } else {
        toast?.warning('Sin URL de audio', 'El backend respondió sin ruta reproducible.');
      }
    } catch (err) {
      toast?.error('Error al generar voz', err.message);
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleDownloadReference = async (e) => {
    e.preventDefault();
    if (!refUrl.trim()) {
      toast?.warning('URL requerida', 'Introduce un enlace de Instagram, Shorts o YouTube.');
      return;
    }
    setRefLoading(true);
    try {
      const res = await apiFetch('/video/download-reference', {
        method: 'POST',
        body: { url: refUrl.trim(), use_session_cookies: useSessionCookies },
      });
      if (res?.job_id) {
        onStartJob?.(res.job_id, {
          title: `Descarga yt-dlp: ${refUrl.trim().slice(0, 42)}`,
          type: 'download_reference',
          stage: 'Iniciando yt-dlp...',
        });
        toast?.info('Descarga en curso', 'Sigue el progreso SSE en el panel de trabajos.');
      } else {
        toast?.success('Referencia descargada', res?.output_path || 'Vídeo guardado en style_reference/.');
        loadExports();
      }
    } catch (err) {
      toast?.error('Error en descarga', err.message);
    } finally {
      setRefLoading(false);
    }
  };

  const handleBuild = async () => {
    setBuildLoading(true);
    try {
      const res = await apiFetch('/video/build', {
        method: 'POST',
        body: {
          title: title.trim(),
          badge: badge.trim(),
          cta_text: cta.trim(),
          script_text: script.trim(),
          voice,
          language: 'es',
        },
      });
      if (res?.job_id) {
        onStartJob?.(res.job_id, {
          title: `Build Reel: ${title.trim().slice(0, 32)}`,
          kind: 'video_build',
          type: 'video_build',
          stage: 'Generando locución Edge TTS + Whisper + HyperFrames...',
        });
        toast?.info('Build iniciado', 'Al completarse se habilitará el botón Renderizar MP4.');
      } else {
        setBuildResult(res);
        const path = res?.project_dir || res?.project_path || '';
        if (path) setProjectPath(path);
        toast?.success('Proyecto construido', 'Composición HyperFrames generada y lista para renderizar.');
      }
    } catch (err) {
      toast?.error('Error al construir', err.message);
    } finally {
      setBuildLoading(false);
    }
  };

  const handleRender = async () => {
    if (!projectPath.trim()) {
      toast?.warning('Construye primero el proyecto', 'Pulsa "Construir Proyecto" para generar project_dir antes de renderizar.');
      return;
    }
    setRenderLoading(true);
    try {
      const res = await apiFetch('/video/render', {
        method: 'POST',
        body: {
          project_dir: projectPath.trim(),
          fps: 30,
          quality: 'standard',
          run_lint: true,
        },
      });
      if (res?.job_id) {
        onStartJob?.(res.job_id, {
          title: `Render MP4: ${title.trim().slice(0, 32)}`,
          kind: 'video_render',
          type: 'reel_render',
          stage: 'Iniciando FFmpeg + HyperFrames...',
        });
        toast?.info('Render iniciado', 'El vídeo MP4 se certificará con REA al terminar.');
      } else {
        toast?.success('Render completado', res?.output_mp4 || res?.output_path || 'MP4 exportado correctamente.');
        loadExports();
      }
    } catch (err) {
      toast?.error('Error al renderizar', err.message);
    } finally {
      setRenderLoading(false);
    }
  };

  const wordCount = script.trim() ? script.trim().split(/\s+/).length : 0;
  const estSeconds = Math.max(3, Math.round(wordCount / 2.75));

  return (
    <div className="space-y-6">
      {/* Reference Downloader Strip */}
      <form
        onSubmit={handleDownloadReference}
        className="studio-card flex flex-col gap-3 p-4 lg:flex-row lg:items-center"
      >
        <div className="flex shrink-0 items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-coralBrand/30 bg-coralBrand/10 text-coralBrand">
            <Link2 className="h-4 w-4" />
          </div>
          <div>
            <p className="text-xs font-semibold text-white">Referencia rápida (yt-dlp)</p>
            <p className="text-[11px] text-slate-400">Reels, Shorts o YouTube → <span className="font-mono">style_reference/</span></p>
          </div>
        </div>

        <input
          type="url"
          value={refUrl}
          onChange={(e) => setRefUrl(e.target.value)}
          placeholder="https://www.instagram.com/reel/..."
          className="studio-input flex-1"
        />

        <label className="flex shrink-0 cursor-pointer items-center gap-2 rounded-lg border border-borderline bg-canvas/70 px-3 py-2 text-xs text-slate-300">
          <input
            type="checkbox"
            checked={useSessionCookies}
            onChange={(e) => setUseSessionCookies(e.target.checked)}
            className="h-3.5 w-3.5 accent-cyanBrand"
          />
          Cookies sesión IG
        </label>

        <button type="submit" disabled={refLoading} className="studio-btn-secondary shrink-0">
          {refLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Download className="h-4 w-4" />}
          Descargar
        </button>
      </form>

      {/* Active Job Progress Inline Banner */}
      {activeReelJob && (
        <div className="rounded-xl border border-cyanBrand/40 bg-cyanBrand/10 p-4 shadow-glowCyan">
          <div className="mb-2 flex items-center justify-between gap-3">
            <div className="flex items-center gap-2 text-sm font-semibold text-cyanBrand">
              <Loader2 className="h-4 w-4 animate-spin" />
              <span>{activeReelJob.title}</span>
            </div>
            <span className="font-mono text-xs font-semibold text-white">
              {Math.round(Number(activeReelJob.progress || 10))}%
            </span>
          </div>
          <div className="h-2 w-full overflow-hidden rounded-full bg-canvas/80">
            <div
              className="h-full rounded-full bg-gradient-to-r from-cyanBrand to-emeraldBrand transition-all duration-300"
              style={{ width: `${Math.max(5, Number(activeReelJob.progress || 10))}%` }}
            />
          </div>
          <p className="mt-1.5 font-mono text-[11px] text-slate-300">
            {activeReelJob.stage || activeReelJob.message || 'Procesando en segundo plano...'}
          </p>
        </div>
      )}

      {/* Main Composer Grid */}
      <div className="grid gap-6 xl:grid-cols-12">
        {/* Left: Script & Metadata */}
        <section className="studio-card space-y-4 p-5 xl:col-span-7">
          <div className="flex items-center justify-between border-b border-borderline pb-3">
            <div className="flex items-center gap-2.5">
              <Clapperboard className="h-5 w-5 text-cyanBrand" />
              <h2 className="text-base font-semibold text-white">Compositor de Reel (9:16)</h2>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant="cyan" mono>{wordCount} palabras</Badge>
              <Badge variant="amber" mono>~{estSeconds}s</Badge>
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div className="sm:col-span-2">
              <label className="studio-label">Título del Reel</label>
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="studio-input"
                placeholder="Ej. 3 errores que matan tu retención"
              />
            </div>
            <div>
              <label className="studio-label">Badge superior</label>
              <input
                type="text"
                value={badge}
                onChange={(e) => setBadge(e.target.value)}
                className="studio-input font-mono uppercase"
                placeholder="PRO TIP"
              />
            </div>
          </div>

          <div>
            <label className="studio-label">Guion (1 idea corta por línea)</label>
            <textarea
              rows={7}
              value={script}
              onChange={(e) => setScript(e.target.value)}
              className="studio-input resize-y font-sans leading-relaxed"
              placeholder="Escribe tu gancho y desarrollo..."
            />
          </div>

          <div>
            <label className="studio-label">Llamada a la acción (CTA cierre)</label>
            <input
              type="text"
              value={cta}
              onChange={(e) => setCta(e.target.value)}
              className="studio-input"
              placeholder="Comenta GUÍA y te la envío"
            />
          </div>

          {/* Voice Selection + Preview */}
          <div className="rounded-xl border border-borderline bg-canvas/60 p-4">
            <div className="mb-3 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Mic className="h-4 w-4 text-emeraldBrand" />
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-300">
                  Locución Neuronal (Edge TTS)
                </span>
              </div>
              <Badge variant="emerald" mono>Gratuita · Local</Badge>
            </div>

            <div className="grid gap-3 sm:grid-cols-12">
              <div className="sm:col-span-6">
                <select
                  value={voice}
                  onChange={(e) => setVoice(e.target.value)}
                  className="studio-input"
                >
                  {voices.map((v) => (
                    <option key={v.id} value={v.id}>
                      {v.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="sm:col-span-2">
                <input
                  type="text"
                  value={rate}
                  onChange={(e) => setRate(e.target.value)}
                  className="studio-input text-center font-mono"
                  title="Velocidad Edge TTS (ej. +8%)"
                  placeholder="+8%"
                />
              </div>
              <div className="sm:col-span-4">
                <button
                  type="button"
                  onClick={handlePreviewVoice}
                  disabled={previewLoading}
                  className="studio-btn-secondary w-full"
                >
                  {previewLoading ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Volume2 className="h-4 w-4 text-emeraldBrand" />
                  )}
                  Escuchar muestra
                </button>
              </div>
            </div>

            {previewAudioUrl && (
              <div className="mt-3 flex items-center gap-3 rounded-lg border border-emeraldBrand/25 bg-surface px-3 py-2">
                <FileAudio className="h-4 w-4 shrink-0 text-emeraldBrand" />
                <audio controls src={previewAudioUrl} className="h-8 w-full" />
              </div>
            )}
          </div>
        </section>

        {/* Right: Build, Render & Mini Preview */}
        <section className="flex flex-col gap-5 xl:col-span-5">
          <div className="studio-card space-y-4 p-5">
            <div className="flex items-center justify-between border-b border-borderline pb-3">
              <div className="flex items-center gap-2">
                <Film className="h-5 w-5 text-amberBrand" />
                <h2 className="text-base font-semibold text-white">Build & Render MP4</h2>
              </div>
              <Badge variant="slate" mono>1080×1920</Badge>
            </div>

            {/* Live miniature 9:16 storyboard preview */}
            <div className="flex items-center justify-center rounded-xl border border-borderline bg-canvas/90 p-4">
              <div className="bg-editorial-grid relative flex aspect-[9/16] w-44 flex-col justify-between overflow-hidden rounded-2xl border border-cyanBrand/35 bg-gradient-to-b from-[#0f172a] via-[#0b1120] to-[#080c16] p-3.5 shadow-glowCyan">
                <div className="flex items-center justify-between">
                  <span className="rounded-full bg-cyanBrand/20 px-2 py-0.5 font-mono text-[8px] font-bold uppercase tracking-widest text-cyanBrand">
                    {badge || 'REEL'}
                  </span>
                  <span className="font-mono text-[8px] text-slate-500">9:16</span>
                </div>
                <div className="space-y-2 text-center">
                  <p className="line-clamp-3 text-xs font-extrabold leading-tight text-white">
                    {title || 'Tu titular de impacto'}
                  </p>
                  <p className="line-clamp-3 text-[9px] leading-snug text-slate-300">
                    {script.split('\n')[0]}
                  </p>
                </div>
                <div className="rounded-lg border border-amberBrand/30 bg-amberBrand/15 px-2 py-1 text-center text-[8px] font-semibold text-amber-200">
                  {cta || 'CTA'}
                </div>
              </div>
            </div>

            {projectPath && (
              <div className="flex items-center gap-2 rounded-lg border border-emeraldBrand/30 bg-emeraldBrand/10 px-3 py-2 text-xs text-emerald-200">
                <CheckCircle2 className="h-4 w-4 shrink-0" />
                <span className="truncate font-mono" title={projectPath}>
                  Proyecto: {projectPath}
                </span>
              </div>
            )}

            <div className="grid gap-3 sm:grid-cols-2">
              <button
                type="button"
                onClick={handleBuild}
                disabled={buildLoading}
                className="studio-btn-secondary w-full"
              >
                {buildLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4 text-amberBrand" />}
                Construir Proyecto
              </button>
              <button
                type="button"
                onClick={handleRender}
                disabled={renderLoading}
                className="studio-btn-primary w-full"
              >
                {renderLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
                Renderizar MP4 (SSE)
              </button>
            </div>

            {buildResult && (
              <div className="rounded-lg border border-borderline bg-canvas/70 p-3 font-mono text-[11px] text-slate-300">
                <p className="mb-1 text-slate-400">Última compilación:</p>
                <div className="flex flex-wrap gap-2">
                  {buildResult.lint_rc === 0 && (
                    <Badge variant="emerald" icon={ShieldCheck}>Lint OK</Badge>
                  )}
                  {buildResult.duration_s && (
                    <Badge variant="cyan" mono>{Number(buildResult.duration_s).toFixed(1)}s</Badge>
                  )}
                  {buildResult.voice && <Badge variant="slate" mono>{buildResult.voice}</Badge>}
                </div>
              </div>
            )}
          </div>
        </section>
      </div>

      {/* Persistent Gallery of Exported MP4s & Audio Mixes */}
      <section className="studio-card p-5">
        <div className="mb-4 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <FolderOpen className="h-5 w-5 text-cyanBrand" />
            <div>
              <h2 className="text-base font-semibold text-white">Galería de Exports (MP4 & Audio Mixes)</h2>
              <p className="text-xs text-slate-400">Artefactos persistidos en <span className="font-mono">video_studio/exports</span> y <span className="font-mono">audio_mixes</span></p>
            </div>
          </div>
          <button type="button" onClick={loadExports} disabled={exportsLoading} className="studio-btn-ghost text-xs">
            <RefreshCw className={`h-3.5 w-3.5 ${exportsLoading ? 'animate-spin' : ''}`} />
            Actualizar
          </button>
        </div>

        {exportsList.length === 0 ? (
          <div className="rounded-xl border border-dashed border-borderline bg-canvas/40 px-6 py-10 text-center">
            <FileVideo className="mx-auto mb-2 h-8 w-8 text-slate-600" />
            <p className="text-sm font-medium text-slate-300">Aún no hay vídeos o mezclas exportadas</p>
            <p className="mt-1 text-xs text-slate-500">
              Pulsa <span className="text-cyanBrand">Renderizar MP4 (SSE)</span> para generar tu primer Reel certificado.
            </p>
          </div>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {exportsList.map((item, idx) => {
              const name = item.filename || item.name || String(item.path || '').split(/[\\/]/).pop() || `Export #${idx + 1}`;
              const isAudio = /\.(mp3|wav|m4a|aac|ogg)$/i.test(name) || item.type === 'audio';
              const mediaUrl = resolveMediaUrl(item);
              return (
                <article
                  key={item.path || item.url || idx}
                  className="overflow-hidden rounded-xl border border-borderline bg-canvas/70 transition hover:border-cyanBrand/40"
                >
                  <div className="flex h-36 items-center justify-center bg-[#070A12]">
                    {isAudio ? (
                      <div className="w-full px-4">
                        <FileAudio className="mx-auto mb-2 h-8 w-8 text-emeraldBrand" />
                        {mediaUrl && <audio controls src={mediaUrl} className="h-8 w-full" />}
                      </div>
                    ) : mediaUrl ? (
                      <video controls preload="metadata" src={mediaUrl} className="h-full w-full object-contain" />
                    ) : (
                      <FileVideo className="h-8 w-8 text-slate-600" />
                    )}
                  </div>
                  <div className="space-y-2 p-3.5">
                    <div className="flex items-start justify-between gap-2">
                      <p className="truncate text-sm font-semibold text-slate-100" title={name}>{name}</p>
                      <Badge variant={item.rea_certified ? 'emerald' : isAudio ? 'cyan' : 'slate'} mono>
                        {item.rea_certified ? 'REA OK' : isAudio ? 'AUDIO' : 'MP4'}
                      </Badge>
                    </div>
                    <div className="flex items-center justify-between text-[11px] text-slate-400">
                      <span className="font-mono">{formatBytes(item.size_bytes || item.size)}</span>
                      <span>{formatDateTime(item.modified_at || item.created_at)}</span>
                    </div>
                    {mediaUrl && (
                      <a href={mediaUrl} download={name} className="studio-btn-secondary w-full py-1.5 text-xs">
                        <Download className="h-3.5 w-3.5" />
                        Descargar
                      </a>
                    )}
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}

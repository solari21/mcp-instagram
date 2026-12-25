import React from 'react';
import {
  X,
  Loader2,
  CheckCircle2,
  XCircle,
  Terminal,
  Trash2,
  Download,
  ExternalLink,
  Activity,
} from 'lucide-react';
import Badge from './Badge.jsx';
import { formatDateTime, resolveMediaUrl } from '../api.js';

function getJobTone(status) {
  const s = String(status || '').toLowerCase();
  if (['completed', 'done', 'success', 'succeeded'].includes(s)) return { badge: 'emerald', label: 'Completado', icon: CheckCircle2 };
  if (['failed', 'error', 'cancelled'].includes(s)) return { badge: 'rose', label: 'Error', icon: XCircle };
  return { badge: 'cyan', label: 'En ejecución', icon: Loader2 };
}

function extractResultLinks(job) {
  const links = [];
  const res = job?.result;
  if (!res || typeof res !== 'object') return links;
  const candidates = [
    ['Vídeo MP4', res.output_mp4 || res.output_path || res.mp4_path || res.video_path || res.video_url || res.media_url],
    ['Portada PNG', res.cover_path || res.image_path || res.png_path],
    ['Audio Mix', res.audio_path || res.output_audio],
    ['Informe JSON', res.report_path],
  ];
  for (const [label, path] of candidates) {
    if (path && typeof path === 'string') {
      links.push({ label, href: resolveMediaUrl(path), raw: path });
    }
  }
  const slidesList = Array.isArray(res.slides_media) ? res.slides_media : Array.isArray(res.slides) ? res.slides : [];
  if (slidesList.length) {
    slidesList.slice(0, 4).forEach((s, idx) => {
      const p = s?.media_url || s?.url || s?.image_url || s?.absolute_path || s?.path || s?.png_path;
      if (p) links.push({ label: `Lámina ${idx + 1}`, href: resolveMediaUrl(p), raw: p });
    });
  }
  return links;
}

export default function JobDrawer({ open, onClose, jobs = [], onClearCompleted }) {
  if (!open) return null;

  const runningCount = jobs.filter((j) => !['completed', 'done', 'success', 'succeeded', 'failed', 'error', 'cancelled'].includes(String(j.status || '').toLowerCase())).length;

  return (
    <div className="fixed inset-0 z-40 flex justify-end bg-black/50 backdrop-blur-[2px]" onClick={onClose}>
      <aside
        className="animate-slide-in-right flex h-full w-full max-w-md flex-col border-l border-borderline bg-surface shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between border-b border-borderline px-5 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-cyanBrand/30 bg-cyanBrand/10 text-cyanBrand">
              <Activity className="h-4 w-4" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-white">Trabajos en Tiempo Real (SSE)</h2>
              <p className="text-xs text-slate-400">
                {runningCount > 0 ? `${runningCount} activo(s)` : 'Sin procesos en curso'} · {jobs.length} total
              </p>
            </div>
          </div>
          <div className="flex items-center gap-1.5">
            {jobs.length > 0 && (
              <button
                type="button"
                onClick={onClearCompleted}
                className="studio-btn-ghost px-2 py-1 text-xs"
                title="Limpiar finalizados"
              >
                <Trash2 className="h-3.5 w-3.5" />
                Limpiar
              </button>
            )}
            <button
              type="button"
              onClick={onClose}
              className="rounded-lg p-1.5 text-slate-400 transition hover:bg-elevated hover:text-white"
              aria-label="Cerrar panel de trabajos"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        <div className="flex-1 space-y-3 overflow-y-auto p-4">
          {jobs.length === 0 ? (
            <div className="flex h-64 flex-col items-center justify-center rounded-xl border border-dashed border-borderline p-6 text-center">
              <Terminal className="mb-2.5 h-8 w-8 text-slate-600" />
              <p className="text-sm font-medium text-slate-300">No hay trabajos registrados</p>
              <p className="mt-1 text-xs text-slate-500">
                Los renders de Reels, carruseles 4:5, descargas yt-dlp y escaneos de Radar mostrarán su progreso SSE aquí.
              </p>
            </div>
          ) : (
            jobs.map((job) => {
              const tone = getJobTone(job.status);
              const StatusIcon = tone.icon;
              const pct = Math.max(0, Math.min(100, Number(job.progress ?? (tone.badge === 'emerald' ? 100 : 12))));
              const isRunning = tone.badge === 'cyan';
              const logs = Array.isArray(job.logs) ? job.logs : job.log ? [job.log] : [];
              const links = extractResultLinks(job);

              return (
                <div
                  key={job.id}
                  className="rounded-xl border border-borderline bg-canvas/70 p-3.5 transition hover:border-slate-600/80"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold text-slate-100">
                        {job.title || job.type || `Job ${String(job.id).slice(0, 8)}`}
                      </p>
                      <p className="mt-0.5 font-mono text-[11px] text-slate-500">
                        #{String(job.id).slice(0, 10)} · {formatDateTime(job.updated_at || job.created_at)}
                      </p>
                    </div>
                    <Badge variant={tone.badge}>
                      <StatusIcon className={`h-3 w-3 ${isRunning ? 'animate-spin' : ''}`} />
                      {tone.label}
                    </Badge>
                  </div>

                  {/* Progress Bar */}
                  <div className="mt-3">
                    <div className="mb-1 flex items-center justify-between text-[11px]">
                      <span className="truncate text-slate-400">{job.stage || job.message || (isRunning ? 'Procesando...' : 'Finalizado')}</span>
                      <span className="font-mono font-medium text-slate-200">{Math.round(pct)}%</span>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-elevated">
                      <div
                        className={`h-full rounded-full transition-all duration-300 ${
                          tone.badge === 'emerald'
                            ? 'bg-emeraldBrand'
                            : tone.badge === 'rose'
                              ? 'bg-roseBrand'
                              : 'bg-gradient-to-r from-cyanBrand to-sky-400'
                        }`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>

                  {/* Error */}
                  {job.error && (
                    <div className="mt-2.5 rounded-lg border border-roseBrand/30 bg-roseBrand/10 px-2.5 py-2 font-mono text-[11px] text-rose-200">
                      {String(job.error)}
                    </div>
                  )}

                  {/* Logs */}
                  {logs.length > 0 && (
                    <div className="mt-2.5 max-h-28 overflow-y-auto rounded-lg border border-borderline bg-[#080B14] p-2 font-mono text-[10px] leading-relaxed text-slate-400">
                      {logs.slice(-12).map((line, i) => (
                        <div key={i} className="whitespace-pre-wrap break-words">
                          <span className="mr-1.5 text-cyanBrand/70">&gt;</span>
                          {typeof line === 'string' ? line : line?.message || JSON.stringify(line)}
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Result Links */}
                  {links.length > 0 && (
                    <div className="mt-2.5 flex flex-wrap gap-1.5">
                      {links.map((lk, idx) => (
                        <a
                          key={idx}
                          href={lk.href}
                          target="_blank"
                          rel="noreferrer"
                          download
                          className="inline-flex items-center gap-1 rounded-md border border-cyanBrand/30 bg-cyanBrand/10 px-2 py-1 text-[11px] font-medium text-cyanBrand transition hover:bg-cyanBrand/20"
                        >
                          <Download className="h-3 w-3" />
                          {lk.label}
                          <ExternalLink className="h-2.5 w-2.5 opacity-70" />
                        </a>
                      ))}
                    </div>
                  )}
                </div>
              );
            })
          )}
        </div>
      </aside>
    </div>
  );
}

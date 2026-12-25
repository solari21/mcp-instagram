import React, { useEffect, useState } from 'react';
import {
  Stethoscope,
  RefreshCw,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Cpu,
  Cookie,
  Layers,
} from 'lucide-react';
import Badge from '../components/Badge.jsx';
import { apiFetch } from '../api.js';

const EXPECTED_CHECKS = [
  { key: 'ffmpeg', label: 'FFmpeg' },
  { key: 'ffprobe', label: 'FFprobe' },
  { key: 'hyperframes', label: 'HyperFrames' },
  { key: 'whisper', label: 'Whisper (faster-whisper)' },
  { key: 'edge_tts', label: 'Edge TTS' },
  { key: 'yt_dlp', label: 'yt-dlp' },
  { key: 'obscura', label: 'Obscura Stealth' },
  { key: 'playwright', label: 'Playwright' },
  { key: 'instagram_session', label: 'Sesión Instagram (Cookies)' },
];

function extractToolStatus(doctorData, key) {
  if (!doctorData || typeof doctorData !== 'object') return null;
  if (key === 'instagram_session' && typeof doctorData.session_exists === 'boolean') {
    return {
      ok: doctorData.session_exists,
      detail: doctorData.session_exists ? 'instagram_storage_state.json activo' : 'Sin sesión guardada (ejecuta login)',
    };
  }
  if (key === 'obscura' && doctorData.obscura !== undefined) {
    const obs = doctorData.obscura;
    if (typeof obs === 'boolean') return { ok: obs, detail: obs ? 'Disponible' : 'No detectado' };
    if (typeof obs === 'object' && obs !== null) {
      const ok = Boolean(obs.ok ?? obs.available ?? obs.installed ?? false);
      const detail = obs.path || obs.version || obs.message || (ok ? 'Listo' : 'No detectado');
      return { ok, detail: String(detail) };
    }
  }
  const sources = [doctorData.tools, doctorData.toolchain?.tools, doctorData.checks, doctorData.dependencies, doctorData];
  for (const src of sources) {
    if (!src || typeof src !== 'object') continue;
    const hit =
      src[key] ??
      src[key.replace(/_/g, '-')] ??
      src[key === 'instagram_session' ? 'session' : ''] ??
      src[key === 'whisper' ? 'faster_whisper' : ''];
    if (hit !== undefined) {
      if (typeof hit === 'boolean') return { ok: hit, detail: hit ? 'Disponible' : 'No detectado' };
      if (typeof hit === 'string') return { ok: true, detail: hit };
      if (typeof hit === 'object' && hit !== null) {
        const ok = Boolean(hit.available ?? hit.ok ?? hit.installed ?? hit.valid ?? hit.authenticated ?? hit.exists ?? false);
        const detail = hit.version || hit.path || hit.message || hit.status || (ok ? 'Listo' : 'No disponible');
        return { ok, detail: String(detail) };
      }
    }
  }
  return null;
}

export default function DoctorView({ onDoctorLoaded, toast }) {
  const [doctor, setDoctor] = useState(null);
  const [presets, setPresets] = useState([]);
  const [ossRefs, setOssRefs] = useState([]);
  const [categoryFilter, setCategoryFilter] = useState('all');
  const [loading, setLoading] = useState(false);

  const loadAll = async () => {
    setLoading(true);
    try {
      const [docRes, preRes] = await Promise.allSettled([
        apiFetch('/doctor'),
        apiFetch('/video/presets'),
      ]);
      if (docRes.status === 'fulfilled') {
        setDoctor(docRes.value);
        onDoctorLoaded?.(docRes.value);
      } else {
        toast?.error('Error en Doctor', docRes.reason?.message || 'Backend inaccesible');
      }
      if (preRes.status === 'fulfilled') {
        const val = preRes.value;
        setPresets(Array.isArray(val) ? val : val?.presets || val?.items || []);
        setOssRefs(
          Array.isArray(val?.oss_references)
            ? val.oss_references
            : Array.isArray(val?.oss_ecosystem)
              ? val.oss_ecosystem
              : val?.references || [],
        );
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  const categories = ['all', ...new Set(presets.map((p) => p.category).filter(Boolean))];
  const filteredPresets = categoryFilter === 'all' ? presets : presets.filter((p) => p.category === categoryFilter);

  return (
    <div className="space-y-6">
      {/* Header Strip */}
      <div className="studio-card flex flex-wrap items-center justify-between gap-4 p-5">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-roseBrand/30 bg-roseBrand/10 text-rose-300">
            <Stethoscope className="h-5 w-5" />
          </div>
          <div>
            <h2 className="text-base font-semibold text-white">Diagnóstico de Dependencias Locales</h2>
            <p className="text-xs text-slate-400">Comprobación real de binarios multimedia, navegadores stealth y cookies</p>
          </div>
        </div>
        <button type="button" onClick={loadAll} disabled={loading} className="studio-btn-secondary">
          <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
          Re-comprobar Doctor
        </button>
      </div>

      {/* Status Cards Grid */}
      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {EXPECTED_CHECKS.map((chk) => {
          const info = extractToolStatus(doctor, chk.key);
          const ok = info?.ok === true;
          const unknown = info === null;
          const Icon = chk.key === 'instagram_session' ? Cookie : unknown ? AlertTriangle : ok ? CheckCircle2 : XCircle;
          const borderTone = unknown
            ? 'border-borderline'
            : ok
              ? 'border-emeraldBrand/35'
              : 'border-amberBrand/40';
          const iconTone = unknown ? 'text-slate-500' : ok ? 'text-emeraldBrand' : 'text-amberBrand';

          return (
            <div key={chk.key} className={`studio-card flex items-start gap-3.5 p-4 ${borderTone}`}>
              <Icon className={`mt-0.5 h-5 w-5 shrink-0 ${iconTone}`} />
              <div className="min-w-0 flex-1">
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-sm font-semibold text-white">{chk.label}</h3>
                  <Badge variant={unknown ? 'slate' : ok ? 'emerald' : 'amber'} mono>
                    {unknown ? 'N/A' : ok ? 'OK' : 'WARN'}
                  </Badge>
                </div>
                <p className="mt-1 truncate font-mono text-[11px] text-slate-400" title={info?.detail || ''}>
                  {info?.detail || 'Pendiente de respuesta de /api/doctor'}
                </p>
              </div>
            </div>
          );
        })}
      </section>

      {/* Motion & OSS Presets Explorer */}
      <section className="studio-card space-y-4 p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-borderline pb-4">
          <div className="flex items-center gap-2.5">
            <Layers className="h-5 w-5 text-cyanBrand" />
            <div>
              <h2 className="text-base font-semibold text-white">Presets de Movimiento & Ecosistema Open-Source</h2>
              <p className="text-xs text-slate-400">Catálogo local de presets HyperFrames/FFmpeg/Pillow con licencias auditadas</p>
            </div>
          </div>

          <div className="flex flex-wrap gap-1.5">
            {categories.map((cat) => (
              <button
                key={cat}
                type="button"
                onClick={() => setCategoryFilter(cat)}
                className={`rounded-full border px-3 py-1 text-xs font-medium capitalize transition ${
                  categoryFilter === cat
                    ? 'border-cyanBrand/50 bg-cyanBrand/15 text-cyanBrand'
                    : 'border-borderline bg-canvas text-slate-400 hover:text-white'
                }`}
              >
                {cat === 'all' ? 'Todos' : cat}
              </button>
            ))}
          </div>
        </div>

        {filteredPresets.length === 0 ? (
          <p className="py-8 text-center text-xs text-slate-500">Sin presets disponibles para este filtro.</p>
        ) : (
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            {filteredPresets.map((p) => (
              <article key={p.id} className="flex flex-col justify-between gap-3 rounded-xl border border-borderline bg-canvas/70 p-4">
                <div className="space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <Badge variant="cyan" mono>{p.category || 'preset'}</Badge>
                    <Badge variant="slate" icon={Cpu} mono>{p.engine || 'studio'}</Badge>
                  </div>
                  <h3 className="text-sm font-semibold text-white">{p.name}</h3>
                  <p className="text-xs leading-relaxed text-slate-400">{p.description}</p>
                </div>
                {p.oss_ref && (
                  <div className="border-t border-borderline/60 pt-2">
                    <Badge variant="emerald" mono>{p.oss_ref}</Badge>
                  </div>
                )}
              </article>
            ))}
          </div>
        )}

        {ossRefs.length > 0 && (
          <div className="border-t border-borderline pt-4">
            <h3 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
              Referencias Open-Source Declaradas
            </h3>
            <div className="grid gap-2.5 sm:grid-cols-1 md:grid-cols-2">
              {ossRefs.map((ref, idx) => (
                <div key={idx} className="flex items-center justify-between gap-3 rounded-lg border border-borderline bg-canvas/60 px-3 py-2 text-xs">
                  <span className="truncate font-mono text-slate-200" title={ref.repo}>{ref.repo}</span>
                  <Badge variant="amber" mono className="shrink-0 whitespace-nowrap">{ref.license}</Badge>
                </div>
              ))}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}

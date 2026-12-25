import React, { useEffect, useState } from 'react';
import {
  BarChart3,
  Download,
  RefreshCw,
  Plus,
  Loader2,
  Flame,
  TrendingUp,
} from 'lucide-react';
import Badge from '../components/Badge.jsx';
import { apiFetch, formatNumber, formatDateTime } from '../api.js';

function TrendBarChart({ snapshots = [] }) {
  if (!snapshots.length) {
    return (
      <div className="flex h-48 items-center justify-center rounded-xl border border-dashed border-borderline bg-canvas/40 text-xs text-slate-500">
        Registra al menos un snapshot para visualizar la curva histórica.
      </div>
    );
  }
  const ordered = [...snapshots].slice(-16);
  const values = ordered.map((s) => Number(s.followers ?? s.median_views ?? s.views ?? s.audit_score ?? 0));
  const maxVal = Math.max(1, ...values);
  const width = 680;
  const height = 186;
  const padX = 40;
  const padY = 22;
  const innerW = width - padX * 2;
  const innerH = height - padY * 2;
  const barW = Math.max(12, Math.min(34, innerW / ordered.length - 8));

  const points = ordered
    .map((_, i) => {
      const x = padX + (innerW / Math.max(1, ordered.length)) * (i + 0.5);
      const y = height - padY - (values[i] / maxVal) * innerH;
      return `${x},${y}`;
    })
    .join(' ');

  return (
    <div className="overflow-x-auto">
      <svg viewBox={`0 0 ${width} ${height}`} className="h-48 w-full min-w-[420px]">
        <defs>
          <linearGradient id="igBarGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#22D3EE" stopOpacity="0.85" />
            <stop offset="100%" stopColor="#22D3EE" stopOpacity="0.18" />
          </linearGradient>
        </defs>
        {[0, 0.25, 0.5, 0.75, 1].map((lvl) => {
          const y = height - padY - lvl * innerH;
          return (
            <line key={lvl} x1={padX} y1={y} x2={width - padX} y2={y} stroke="#23304A" strokeDasharray="3 4" strokeWidth="1" />
          );
        })}
        {ordered.map((s, i) => {
          const x = padX + (innerW / Math.max(1, ordered.length)) * (i + 0.5);
          const barH = Math.max(4, (values[i] / maxVal) * innerH);
          const y = height - padY - barH;
          return (
            <g key={s.id || i}>
              <rect x={x - barW / 2} y={y} width={barW} height={barH} rx="5" fill="url(#igBarGrad)" />
              <text x={x} y={height - 4} textAnchor="middle" fill="#64748B" fontSize="9.5" fontFamily="JetBrains Mono, monospace">
                {(() => {
                  const raw = String(s.handle || '').replace(/^@/, '');
                  if (!raw) return `#${i + 1}`;
                  return raw.length > 14 ? `@${raw.slice(0, 12)}…` : `@${raw}`;
                })()}
              </text>
            </g>
          );
        })}
        {ordered.length > 1 && (
          <polyline fill="none" stroke="#10B981" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" points={points} />
        )}
      </svg>
    </div>
  );
}

export default function AnalyticsView({ toast }) {
  const [summary, setSummary] = useState(null);
  const [snapshots, setSnapshots] = useState([]);
  const [outliers, setOutliers] = useState([]);
  const [loading, setLoading] = useState(false);

  // Manual snapshot form
  const [handle, setHandle] = useState('');
  const [followers, setFollowers] = useState('');
  const [medianViews, setMedianViews] = useState('');
  const [auditScore, setAuditScore] = useState('');
  const [notes, setNotes] = useState('');
  const [saving, setSaving] = useState(false);

  const loadAnalytics = async () => {
    setLoading(true);
    try {
      const data = await apiFetch('/analytics');
      setSummary(data);
      setSnapshots(Array.isArray(data?.snapshots) ? data.snapshots : []);
      setOutliers(Array.isArray(data?.top_outliers) ? data.top_outliers : []);
    } catch {
      setSummary(null);
      setSnapshots([]);
      setOutliers([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics();
  }, []);

  const handleSaveSnapshot = async (e) => {
    e.preventDefault();
    const clean = handle.trim().replace(/^@/, '');
    if (!clean) {
      toast?.warning('Handle requerido', 'Indica la cuenta para guardar el snapshot.');
      return;
    }
    setSaving(true);
    try {
      await apiFetch('/analytics/snapshot', {
        method: 'POST',
        body: {
          handle: clean,
          followers: Number(followers) || 0,
          median_views: Number(medianViews) || 0,
          audit_score: auditScore === '' ? null : Number(auditScore),
          notes: notes.trim(),
        },
      });
      setFollowers('');
      setMedianViews('');
      setAuditScore('');
      setNotes('');
      toast?.success('Snapshot guardado', `Registro histórico añadido para @${clean}.`);
      loadAnalytics();
    } catch (err) {
      toast?.error('Error al guardar snapshot', err.message);
    } finally {
      setSaving(false);
    }
  };

  const kpis = [
    { label: 'Snapshots', value: summary?.total_snapshots ?? snapshots.length, color: 'text-cyanBrand' },
    { label: 'Reels', value: summary?.total_reels ?? 0, color: 'text-sky-300' },
    { label: 'Outliers', value: summary?.total_outliers ?? outliers.length, color: 'text-amber-300' },
    { label: 'Mediana', value: formatNumber(summary?.latest_median_views ?? 0), color: 'text-emerald-300' },
    { label: 'Audit Score', value: summary?.avg_audit_score ?? '—', color: 'text-coralBrand' },
  ];

  return (
    <div className="space-y-6">
      {/* KPI Strip */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {kpis.map((k) => (
          <div key={k.label} className="studio-card p-4">
            <p className="text-[11px] font-medium uppercase tracking-wider text-slate-400">{k.label}</p>
            <p className={`mt-1.5 font-mono text-2xl font-bold ${k.color}`}>{k.value}</p>
          </div>
        ))}
      </div>

      {/* Trend Chart + Export */}
      <section className="studio-card p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <TrendingUp className="h-5 w-5 text-emeraldBrand" />
            <div>
              <h2 className="text-base font-semibold text-white">Evolución Histórica de Snapshots</h2>
              <p className="text-xs text-slate-400">SQLite local · Barras: seguidores/mediana · Línea: tendencia</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button type="button" onClick={loadAnalytics} disabled={loading} className="studio-btn-ghost text-xs">
              <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
              Refrescar
            </button>
            <a
              href="/api/analytics/export-csv?table=all"
              download="mcp_instagram_analytics.csv"
              className="studio-btn-secondary text-xs"
            >
              <Download className="h-3.5 w-3.5 text-cyanBrand" />
              Exportar CSV
            </a>
          </div>
        </div>
        <TrendBarChart snapshots={snapshots} />
      </section>

      {/* Manual Snapshot Form */}
      <form onSubmit={handleSaveSnapshot} className="studio-card grid gap-3 p-4 md:grid-cols-12 md:items-end">
        <div className="md:col-span-3">
          <label className="studio-label">Handle</label>
          <input type="text" value={handle} onChange={(e) => setHandle(e.target.value)} placeholder="@cuenta" className="studio-input font-mono" />
        </div>
        <div className="md:col-span-3">
          <label className="studio-label">Seguidores</label>
          <input type="number" value={followers} onChange={(e) => setFollowers(e.target.value)} placeholder="12500" className="studio-input font-mono" />
        </div>
        <div className="md:col-span-3">
          <label className="studio-label">Mediana views</label>
          <input type="number" value={medianViews} onChange={(e) => setMedianViews(e.target.value)} placeholder="4200" className="studio-input font-mono" />
        </div>
        <div className="md:col-span-3">
          <label className="studio-label">Score</label>
          <input type="number" min={0} max={100} value={auditScore} onChange={(e) => setAuditScore(e.target.value)} placeholder="82" className="studio-input font-mono" />
        </div>
        <div className="md:col-span-9">
          <label className="studio-label">Notas</label>
          <input type="text" value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Cambio de bio / nueva serie" className="studio-input" />
        </div>
        <div className="md:col-span-3">
          <button type="submit" disabled={saving} className="studio-btn-primary w-full whitespace-nowrap">
            {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Plus className="h-4 w-4" />}
            Registrar
          </button>
        </div>
      </form>

      {/* Snapshots & Outliers Tables */}
      <div className="grid gap-6 xl:grid-cols-2">
        <section className="studio-card overflow-hidden">
          <div className="flex items-center gap-2 border-b border-borderline px-5 py-3.5">
            <BarChart3 className="h-4 w-4 text-cyanBrand" />
            <h3 className="text-sm font-semibold text-white">Snapshots ({snapshots.length})</h3>
          </div>
          <div className="max-h-80 overflow-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-borderline bg-canvas/60 text-[10px] uppercase tracking-wider text-slate-400">
                <tr>
                  <th className="px-4 py-2.5">Cuenta</th>
                  <th className="px-3 py-2.5 text-right">Seguidores</th>
                  <th className="px-3 py-2.5 text-right">Mediana</th>
                  <th className="px-3 py-2.5 text-center">Score</th>
                  <th className="px-4 py-2.5">Fecha</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-borderline/60">
                {snapshots.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="px-4 py-8 text-center text-slate-500">Sin snapshots aún</td>
                  </tr>
                ) : (
                  snapshots.map((s, i) => (
                    <tr key={s.id || i} className="hover:bg-elevated/40">
                      <td className="px-4 py-2.5 font-mono text-white">@{String(s.handle || '').replace(/^@/, '')}</td>
                      <td className="px-3 py-2.5 text-right font-mono text-slate-200">{formatNumber(s.followers)}</td>
                      <td className="px-3 py-2.5 text-right font-mono text-emerald-300">{formatNumber(s.median_views)}</td>
                      <td className="px-3 py-2.5 text-center font-mono">{s.audit_score ?? '—'}</td>
                      <td className="px-4 py-2.5 text-slate-400">{formatDateTime(s.recorded_at || s.captured_at || s.created_at)}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>

        <section className="studio-card overflow-hidden">
          <div className="flex items-center gap-2 border-b border-borderline px-5 py-3.5">
            <Flame className="h-4 w-4 text-amberBrand" />
            <h3 className="text-sm font-semibold text-white">Top Outliers ({outliers.length})</h3>
          </div>
          <div className="max-h-80 overflow-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-borderline bg-canvas/60 text-[10px] uppercase tracking-wider text-slate-400">
                <tr>
                  <th className="px-4 py-2.5">Cuenta</th>
                  <th className="px-3 py-2.5 text-right">Views</th>
                  <th className="px-3 py-2.5 text-center">Múltiplo</th>
                  <th className="px-4 py-2.5">Fecha</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-borderline/60">
                {outliers.length === 0 ? (
                  <tr>
                    <td colSpan={4} className="px-4 py-8 text-center text-slate-500">Sin outliers registrados</td>
                  </tr>
                ) : (
                  outliers.map((o, i) => (
                    <tr key={o.id || i} className="hover:bg-elevated/40">
                      <td className="px-4 py-2.5">
                        <p className="font-mono text-cyanBrand">@{String(o.handle || '').replace(/^@/, '')}</p>
                        <p className="mt-0.5 line-clamp-1 text-[11px] text-slate-300">
                          {o.hook || o.caption || '(Sin texto)'}
                        </p>
                        {o.formula && (
                          <Badge variant="slate" mono className="mt-1 whitespace-nowrap">
                            {o.formula}
                          </Badge>
                        )}
                      </td>
                      <td className="px-3 py-2.5 text-right font-mono text-slate-200">{formatNumber(o.views)}</td>
                      <td className="px-3 py-2.5 text-center">
                        <Badge variant="amber" mono>
                          {(o.outlier_multiple ?? o.multiple) ? `${Number(o.outlier_multiple ?? o.multiple).toFixed(1)}×` : 'HIT'}
                        </Badge>
                      </td>
                      <td className="px-4 py-2.5 text-slate-400">{formatDateTime(o.recorded_at || o.captured_at || o.created_at)}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  );
}
